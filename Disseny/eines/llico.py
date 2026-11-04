#!/usr/bin/env python3
"""Produeix un vídeo de la sèrie de Disseny a partir de `NN-nom/llico.yaml`.

Segueix la guia d’estil (README.md): capçalera amb sintonia, «Què aprendràs», frase del
punt de partida, passos amb la seva pantalla, la zona «Què passa» i la pantalla del mòbil,
i el resum final. Cada moment dura el que dura la frase que el narra. No hi ha terminal
ni codi: les accions són frases i canvis d’estat.

    python Disseny/eines/llico.py Disseny/16-contrast          # vídeo sense veu
    python Disseny/eines/llico.py Disseny/16-contrast --veu    # amb la veu d’Azure
    python Disseny/eines/llico.py Disseny/16-contrast --fotos  # només el full de contacte
    python Disseny/eines/llico.py Disseny                      # totes les lliçons

Format de `llico.yaml`:

    titol: Contrast
    capcalera: [Contrast, Mesura si el text es llegeix]
    apren: [..., ..., ...]               # «Què aprendràs» (motor/apren.py)
    estat: {pantalla: {...}}             # estat inicial (vegeu vistes.py)
    inici_parlat: ...
    passos:
      - titol: ...
        objectiu: ...
        parlat: "Pas u: ..."
        accions:
          - diu: Una frase.
            estat: {mesura: {...}, marca: {...}}   # canvis en començar la frase
            resultat: Una segona frase, amb el mateix estat.
          - estat: {...}                 # un canvi sense veu
            espera: 1.2
    resum: [..., ..., ...]
    practica: ...

Les claus d’`estat` se substitueixen tal qual (`null` les treu), tret de `pantalla`, que es
fusiona: `{pantalla: {elements: {detall: {color: "#6B635A"}}}}` només canvia aquest color.
"""
import argparse
import hashlib
from pathlib import Path
import subprocess
import sys

import yaml
from PIL import Image

ARREL = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ARREL))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from motor.animacio import Linia, Pintor, renderitza  # noqa: E402
from motor import apren  # noqa: E402
from motor.guions import Language  # noqa: E402
from motor.guions import plain as _plain  # noqa: E402
from motor.serie import spoken_number  # noqa: E402
from motor.tema import Tema  # noqa: E402
import capcalera  # noqa: E402
import vistes  # noqa: E402

LECTURA = 15      # caràcters per segon estimats quan no hi ha veu
PAUSA = .8        # silenci després de cada frase


plain = _plain


class Veu:
    """Locució de cada frase amb Azure; torna quant dura i recorda on comença."""

    def __init__(self, config, carpeta, activa):
        veu = config['veu']
        self.idioma, self.carpeta, self.activa, self.clips = Language(config), carpeta, activa, []
        self.config = {'voice': veu['nom'], 'language_rates': veu['velocitats'],
                       'language_switch_pause_ms': veu['pausa_canvi_idioma_ms'],
                       'speech_endpoint': veu.get('endpoint')}

    def diu(self, t, text):
        if not self.activa:
            return len(plain(text)) / LECTURA
        from motor.veu import synthesize
        narracio, segments = self.idioma.segments(text)
        escena = {'id': 'v' + hashlib.sha1(narracio.encode()).hexdigest()[:12], 'narration': narracio,
                  'segments': segments}
        wav, paraules = synthesize(escena, self.config, self.carpeta)
        self.clips.append((t, wav))
        return paraules[-1]['end'] + .1



def fusiona(a, b):
    """`b` damunt d’`a`, clau a clau als diccionaris."""
    if not isinstance(a, dict) or not isinstance(b, dict):
        return b
    return {**a, **{k: fusiona(a.get(k), v) for k, v in b.items()}}


def aplica(e, canvis, carpeta=None):
    for clau, valor in (canvis or {}).items():
        if valor is None:
            e.pop(clau, None)
        elif clau == 'pantalla':
            e[clau] = fusiona(e.get(clau, {}), valor)
        elif clau == 'captura' and carpeta:
            e[clau] = {**valor, 'cami': str(carpeta/'captures')}
        else:
            e[clau] = valor


class Guio:
    """Construeix la línia de temps avançant un rellotge al ritme de la locució."""

    def __init__(self, tema, inicial, veu, carpeta):
        self.tema, self.e, self.linia, self.t, self.veu, self.carpeta = tema, inicial, Linia(durada=.7), 0, veu, carpeta

    def clau(self, opcions=None, estat=None, **canvis):
        aplica(self.e, estat, self.carpeta)
        self.e.update(canvis)
        self.linia.clau(self.t, vistes.objectes(self.e, self.tema), **(opcions or {}))

    def diu(self, text, minim=2.4, **canvis):
        """Una frase de la veu: el moment dura el que dura la frase i una pausa."""
        self.clau(subtitol=plain(text), **canvis)
        self.t += max(minim, self.veu.diu(self.t + .2, text) + .2 + PAUSA)

    def pas(self, targeta, text, **canvis):
        """Pantalla de pas: es buida, mostra el pas i després hi torna tot (sense la marca)."""
        self.e.pop('marca', None)
        self.diu(text, minim=3.6, targeta=targeta, **canvis)
        self.t += 1.0
        self.clau({'retard': .5, 'escalonat': .05, 'escalonat_max': .6}, targeta=None)
        self.t += 1.6

    def accio(self, a):
        if 'diu' in a:
            self.diu(a['diu'], estat=a.get('estat'))
            if a.get('resultat'):
                self.diu(a['resultat'])
        else:
            self.clau(estat=a.get('estat'))
            self.t += a.get('espera', 1.2)


def guio(carpeta, config, tema, veu):
    ll = yaml.safe_load((carpeta/'llico.yaml').read_text(encoding='utf-8'))
    numero, passos = int(carpeta.name[:2]), ll['passos']
    titol, subtitol = ll['capcalera']
    inicial = {'llico': (numero, ll['titol']), 'pas': (0, len(passos)), 'fets': 0}
    g = Guio(tema, inicial, veu, carpeta)
    aplica(g.e, ll.get('estat'), carpeta)
    for t, objectes, opcions in capcalera.targeta(tema, numero, titol, subtitol):
        g.linia.clau(t, objectes, **opcions)
    # Després de la sintonia, la veu anuncia la lliçó i la targeta es manté.
    g.t = capcalera.DURADA
    presentacio = f'{spoken_number(numero)}. {ll.get("presentacio", ll["titol"])}.'
    g.linia.clau(g.t, list(g.linia.claus[-1]['objectes'].values())
                 + [o for o in vistes.objectes({**g.e, 'subtitol': plain(presentacio)}, tema)
                    if o['id'].startswith('subtitol')])
    g.t += max(2.2, veu.diu(g.t + .15, presentacio) + .15 + .7)
    g.e['progres'] = (g.t, None)    # el final es coneix en acabar el guió
    apren.narra(g, ll, plain)
    g.clau()
    g.t += .9
    g.diu(ll['inici_parlat'])
    for n, pas in enumerate(passos, 1):
        g.pas({'n': n, 'total': len(passos), 'titol': pas['titol'], 'objectiu': pas['objectiu']}, pas['parlat'],
              pas=(n, len(passos)), fets=n - 1)
        for accio in pas['accions']:
            g.accio(accio)
        g.clau(fets=n)
    final = g.t
    # Resum: les tres idees, una per frase, i l’acció de pràctica.
    # La pràctica pot dur un text per a la pantalla diferent del que es diu: {text, parlat}.
    practica = ll['practica'] if isinstance(ll['practica'], dict) else {'text': ll['practica'],
                                                                         'parlat': ll['practica']}
    resum = {'idees': [plain(i) for i in ll['resum']], 'practica': plain(practica['text']), 'visibles': 0}
    g.diu('En resum.', minim=1.6, resum=resum)
    for k, idea in enumerate(ll['resum'], 1):
        g.diu(idea, resum={**resum, 'visibles': k})
    g.diu(f'Per practicar: {practica["parlat"]}', resum={**resum, 'visibles': 4})
    g.t += 1.5
    for clau in g.linia.claus:
        if 'progres' in clau['objectes']:
            clau['objectes']['progres']['final'] = final
    return g.linia, g.t


def produeix(carpeta, config, tema, args):
    carpeta = carpeta.resolve()
    sortida, build = carpeta/'output', carpeta/'build'
    sortida.mkdir(exist_ok=True)
    build.mkdir(exist_ok=True)
    veu = Veu(config, carpeta/'audio', args.veu)
    linia, durada = guio(carpeta, config, tema, veu)
    pintor = Pintor(tema)
    pintor.tipus.update(vistes.tipus(pintor))
    moments = [capcalera.DURADA * .6] + [durada * k / 11 for k in range(1, 11)] + [durada - .5]
    if args.fotos:
        captures = {t: pintor.fotograma(linia.en(t), t) for t in moments}
    else:
        muda, sintonia = build/'sense-audio.mp4', build/'sintonia.wav'
        captures = renderitza(linia, pintor, durada, config['fps'], muda, moments)
        capcalera.genera_sintonia(build/'sintonia-original.wav')
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', build/'sintonia-original.wav', '-af',
                        'loudnorm=I=-18:TP=-2:LRA=7', '-ar', '48000', '-ac', '2', sintonia], check=True)
        # Sintonia i frases, cadascuna al seu instant, en una sola pista.
        entrades, filtres = ['-i', sintonia], []
        for i, (t, wav) in enumerate(veu.clips, start=1):
            entrades += ['-i', wav]
            filtres.append(f'[{i}:a]adelay={round(t * 1000)}:all=1[v{i}]')
        mescla = ''.join(f'[v{i}]' for i in range(1, len(veu.clips) + 1))
        filtres.append(f'[0:a]{mescla}amix=inputs={len(veu.clips) + 1}:normalize=0:dropout_transition=0,'
                       f'apad,atrim=duration={durada}[a]')
        pista = build/'pista.wav'
        subprocess.run(['ffmpeg', '-y', '-v', 'error', *entrades, '-filter_complex', ';'.join(filtres),
                        '-map', '[a]', '-ar', '48000', '-c:a', 'pcm_s16le', pista], check=True)
        videos = carpeta.parent/config.get('videos', 'output')
        videos.mkdir(exist_ok=True)
        video = videos/f'{carpeta.name}.mp4'
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', muda, '-i', pista, '-map', '0:v', '-map', '1:a',
                        '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart',
                        video], check=True)
        print(f'{video} ({durada // 60:.0f} min {durada % 60:02.0f} s, {"amb" if args.veu else "sense"} veu)')
    # Miniatura de YouTube: la targeta del títol, completa i encara sense subtítols.
    miniatura = pintor.fotograma(linia.en(capcalera.DURADA - .05), capcalera.DURADA - .05)
    miniatura.convert('RGB').resize((1280, 720), Image.LANCZOS).save(sortida/'miniatura.jpg', quality=92)
    w, h = 960, 540
    full = Image.new('RGB', (2 * w, (len(captures) + 1) // 2 * h), 'black')
    for i, im in enumerate(captures.values()):
        full.paste(im.resize((w, h), Image.LANCZOS), ((i % 2) * w, (i // 2) * h))
    full.save(sortida/'full-de-contacte.jpg', quality=88)
    print(f'Full de contacte: {sortida/"full-de-contacte.jpg"}')


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('cami', type=Path, help='Carpeta d’una lliçó (Disseny/16-contrast) o de la sèrie')
    parser.add_argument('--veu', action='store_true', help='Genera la locució amb Azure')
    parser.add_argument('--fotos', action='store_true', help='Només el full de contacte, sense vídeo')
    args = parser.parse_args()
    serie = args.cami if (args.cami/'serie.yaml').exists() else args.cami.parent
    config = yaml.safe_load((serie/'serie.yaml').read_text(encoding='utf-8'))
    tema = Tema.de_serie(config)
    llicons = sorted(serie.glob('[0-9][0-9]-*/llico.yaml')) if args.cami == serie else [args.cami/'llico.yaml']
    for fitxer in llicons:
        print(f'— {fitxer.parent.name}', flush=True)
        produeix(fitxer.parent, config, tema, args)


if __name__ == '__main__':
    main()
