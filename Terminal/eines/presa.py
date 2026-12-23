#!/usr/bin/env python3
"""Grava totes les frases d’un personatge en una sola presa d’ElevenLabs i la talla per frases.

    .venv/bin/python Terminal/eines/presa.py Terminal/dialegs/29-permisos                    # el text de cada presa
    .venv/bin/python Terminal/eines/presa.py Terminal/dialegs/29-permisos nil presa.mp3 paraules.json

La primera forma escriu el text que cal gravar, amb una frase per paràgraf; les que ja hi són no surten.
La segona talla la presa amb `paraules.json`, la llista [{text, start, end}] que dona ElevenLabs, i desa cada
frase on la busca `dialeg.py --veu`. El personatge ha de tenir les mateixes frases pendents que en gravar-la.
Sense `paraules.json` (en preses llargues ElevenLabs no el dona) es guia per les pauses i la llargada de les frases,
i s’atura si no ho veu clar.
"""
from array import array
import argparse
import json
import math
from pathlib import Path
import re
import subprocess

import yaml

import dialeg
import veu_eleven
from motor.tema import Tema


class Recull(dialeg.Veus):
    """En lloc de gravar les frases, apunta les que falten."""

    def __init__(self, carpeta):
        super().__init__(carpeta/'audio/dialeg', 'eleven')
        self.falten = {}

    def diu(self, t, qui, a):
        parlat, velocitat, wav = self.prepara(qui, a)
        if velocitat != 1:
            raise SystemExit(f'«{parlat}» té una velocitat pròpia, i una presa sencera no la pot tenir.')
        if not wav.exists():
            self.falten.setdefault(qui, {})[wav] = parlat
        return 1


def pauses(pcm):
    """Els silencis de 70 ms o més: [(inici, final)] en segons."""
    pas = veu_eleven.SR // 100
    nivells = [math.sqrt(sum(v * v for v in pcm[i:i + pas]) / pas) for i in range(0, len(pcm) - pas, pas)]
    llindar = sorted(nivells)[int(len(nivells) * .9)] * .05
    trobades, inici = [], None
    for i, nivell in enumerate(nivells + [llindar]):
        if nivell < llindar:
            inici = i if inici is None else inici
        elif inici is not None:
            if i - inici >= 7:
                trobades.append((inici / 100, i / 100))
            inici = None
    return trobades


def talls_per_pauses(textos, pcm, pes_pausa):
    """Les pauses que separen les frases: les més llargues que donen a cada frase una durada raonable."""
    total = len(pcm) / veu_eleven.SR
    silencis = pauses(pcm)
    inici = silencis[0][1] if silencis[0][0] < .05 else 0
    silencis = [s for s in silencis if s[0] > .1 and s[1] < total - .05]
    pesos = [len(t) + 3 + 4 * len(re.findall(r'[,:.!?](?= )', t)) for t in textos]
    ritme = (total - inici) / sum(pesos)
    millors = {-1: (0, [])}
    for n, pes in enumerate(pesos):
        nous = {}
        for j in [len(silencis)] if n == len(pesos) - 1 else range(len(silencis)):
            final = total if j == len(silencis) else silencis[j][0]
            premi = 0 if j == len(silencis) else 4 * pes_pausa * min(silencis[j][1] - silencis[j][0], .8)
            opcions = []
            for i, (cost, cami) in millors.items():
                durada = final - (inici if i == -1 else silencis[i][1])
                if i < j and durada > .2:
                    opcions.append((cost + 20 * math.log(durada / (ritme * pes)) ** 2 - premi, cami + [j]))
            if opcions:
                nous[j] = min(opcions)
        millors = nous
    if not millors:
        raise SystemExit('La presa té menys pauses que frases.')
    return [sum(silencis[j]) / 2 for j in millors[len(silencis)][1][:-1]]


def talls_per_paraules(textos, pcm, paraules):
    paraules = [p for p in paraules if p.get('type', 'word') == 'word']
    if [p['text'] for p in paraules] != ' '.join(textos).split():
        raise SystemExit('Les paraules de la presa no són les de les frases pendents.')
    sr = veu_eleven.SR
    pas = sr // 50

    def silenci(a, b):
        """El punt més fluix entre dues paraules, on es talla."""
        candidats = range(int(max(0, a - .12) * sr), int((b + .12) * sr) - pas, pas // 4)
        return (min(candidats, key=lambda i: sum(map(abs, pcm[i:i + pas]))) + pas // 2) / sr

    talls, i = [], 0
    for text in textos[:-1]:
        i += len(text.split())
        talls.append(silenci(paraules[i - 1]['end'], paraules[i]['start']))
    return talls


def talla(frases, mp3, paraules):
    sr = veu_eleven.SR
    textos = list(frases.values())
    pcm = array('h', subprocess.run(['ffmpeg', '-v', 'error', '-i', mp3, '-f', 's16le', '-ar', str(sr), '-ac', '1', '-'],
                                    capture_output=True, check=True).stdout)
    if paraules:
        talls = talls_per_paraules(textos, pcm, json.loads(paraules.read_text(encoding='utf-8')))
    else:
        proves = [talls_per_pauses(textos, pcm, pes) for pes in (2, 3, 6)]
        curtes = [t for t in proves[0] if any(a <= t <= b and b - a < .25 for a, b in pauses(pcm))]
        if curtes or any(prova != proves[0] for prova in proves):
            raise SystemExit('Les pauses no deixen clar on acaba cada frase; calen els temps de les paraules.')
        talls = proves[0]
    talls = [0, *(round(t * sr) for t in talls), len(pcm)]
    for (wav, text), a, b in zip(frases.items(), talls, talls[1:]):
        wav.parent.mkdir(parents=True, exist_ok=True)
        veu_eleven.desa(pcm[a:b].tobytes(), wav)
        print(f'  {(b - a) / sr:5.2f} s  {text}')


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('cami', type=Path)
    parser.add_argument('qui', nargs='?', choices=dialeg.NOMS)
    parser.add_argument('mp3', nargs='?', type=Path)
    parser.add_argument('paraules', nargs='?', type=Path)
    args = parser.parse_args()
    carpeta = args.cami.resolve()
    recull = Recull(carpeta)
    dialeg.guio(carpeta, Tema.de_serie(yaml.safe_load((dialeg.serie(carpeta)/'serie.yaml').read_text(encoding='utf-8'))), recull)
    if args.qui:
        if not args.mp3:
            parser.error('Falta la presa.')
        talla(recull.falten.get(args.qui, {}), args.mp3, args.paraules)
        return
    for qui, frases in recull.falten.items():
        text = '\n\n'.join(frases.values())
        print(f'== {dialeg.NOMS[qui]} · {veu_eleven.VEUS[qui]} · {len(frases)} frases, {len(text)} caràcters\n{text}\n')


if __name__ == '__main__':
    main()
