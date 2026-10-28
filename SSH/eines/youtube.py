#!/usr/bin/env python3
"""Fitxes per publicar a YouTube: títol, descripció, capítols, etiquetes i llista.

Per a cada lliçó escriu `NN-nom/youtube.md` a partir del `llico.yaml`, i `YOUTUBE.md`, l’ordre
de la llista de reproducció. Els capítols surten del mateix guió que el vídeo, amb la veu de
`audio/`: no es demana res a Azure. Si a una frase li falta la veu, el vídeo publicat no és el
del guió actual, i la fitxa ho diu.

    python SSH/eines/youtube.py SSH
    python SSH/eines/youtube.py SSH --comprova    # falla si alguna fitxa no és al dia
"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import llico  # noqa: E402
from motor.veu import VERSION, make_ssml  # noqa: E402

TITOL_MAX = 100
CAPITOL_MIN = 10    # YouTube no accepta capítols de menys de 10 s


class SenseVeu(Exception):
    pass


class VeuDesada(llico.Veu):
    """La veu ja produïda: torna quant dura cada frase, i falla si no és a `audio/`."""

    def diu(self, t, text):
        narracio, segments = self.idioma.segments(text)
        escena = {'id': 'v' + hashlib.sha1(narracio.encode()).hexdigest()[:12], 'narration': narracio,
                  'segments': segments}
        meta = self.carpeta/f"{escena['id']}.json"
        signatura = hashlib.sha256((VERSION + make_ssml(escena, self.config)).encode()).hexdigest()
        if not meta.exists() or json.loads(meta.read_text())['signature'] != signatura:
            raise SenseVeu(narracio)
        return json.loads(meta.read_text())['words'][-1]['end'] + .1


def marca(segons):
    segons = int(segons)
    return f'{segons // 60}:{segons % 60:02}'


def capitols(llista, durada):
    """El primer a 0:00, i cadascun de 10 s com a mínim (si no, s’ajunta amb l’anterior)."""
    fusionats = []
    for inici, titol in llista:
        if fusionats and inici - fusionats[-1][0] < CAPITOL_MIN:
            continue
        fusionats.append((inici, titol))
    if len(fusionats) > 1 and durada - fusionats[-1][0] < CAPITOL_MIN:
        fusionats.pop()
    return fusionats if len(fusionats) >= 3 else []


def subtitol(text):
    """«Un port del servidor» → «un port del servidor»; «ProxyJump» i «ssh -A» es queden igual."""
    primera = text.split()[0]
    return text[0].lower() + text[1:] if primera[1:] == primera[1:].lower() and primera[0].isupper() else text


def ordres(ll):
    vistes, llista = set(), []
    for pas in ll['passos']:
        for accio in pas['accions']:
            ordre = accio.get('ordre')
            if ordre is None:
                continue
            text = '\n  '.join(ordre) if isinstance(ordre, list) else ordre
            if text not in vistes:
                vistes.add(text)
                llista.append(text)
    return llista


def durada_video(video):
    if not video.exists():
        return None
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
                                          '-of', 'csv=p=0', str(video)]))


def fitxa(serie, config, tema, carpeta, anterior, seguent):
    ll = yaml.safe_load((carpeta/'llico.yaml').read_text(encoding='utf-8'))
    numero = carpeta.name[:2]
    titol_curt, sub = ll['capcalera']
    titol = f'{titol_curt}: {subtitol(sub)} · {config["nom"]} {numero}'
    if len(titol) > TITOL_MAX:
        titol = f'{titol_curt} · {config["nom"]} {numero}'
    practica = ll['practica']['text'] if isinstance(ll['practica'], dict) else ll['practica']
    descripcio = [llico.plain(ll['inici_parlat']), '']
    if ordres(ll):
        descripcio += ['Ordres que surten al vídeo:', *[f'  {o}' for o in ordres(ll)], '']
    descripcio += ['Practica-ho: ' + practica[0].upper() + practica[1:], '',
                   'Idees clau:', *[f'  - {llico.plain(i)}' for i in ll['resum']], '']
    video = serie/config['videos']/f'{carpeta.name}.mp4'
    real = durada_video(video)
    avis = None
    try:
        linia, durada = llico.guio(carpeta, config, tema, VeuDesada(config, carpeta/'audio', True))
    except SenseVeu as frase:
        linia, durada, avis = None, None, f'Falta la veu de «{frase}»: cal produir el vídeo amb `--veu`.'
    if linia and real is None:
        avis = 'Encara no hi ha el vídeo: cal produir-lo amb `--veu`.'
    elif linia and abs(real - durada) > .5:
        avis = f'El vídeo dura {real:.1f} s i el guió {durada:.1f} s: cal tornar-lo a produir.'
    marques = capitols(linia.capitols, durada) if linia and not avis else []
    if marques:
        descripcio += ['Capítols:', *[f'{marca(s)} {t}' for s, t in marques], '']
    if anterior:
        descripcio.append(f'Lliçó anterior: {anterior}')
    if seguent:
        descripcio.append(f'Lliçó següent: {seguent}')
    descripcio += ['', f'Llista: {config["youtube"]["llista"]}. Subtítols en català dins del vídeo.']
    linies = [f'# YouTube · lliçó {numero}', '',
              'Generat per `python SSH/eines/youtube.py SSH`. No l’editeu a mà: canvieu el `llico.yaml` '
              'o `serie.yaml`.', '',
              f'**Títol** ({len(titol)}/{TITOL_MAX} caràcters)', '', '```text', titol, '```', '',
              '**Descripció**', '', '```text', *descripcio, '```', '',
              f'**Etiquetes:** {", ".join(config["youtube"]["etiquetes"] + [titol_curt.lower()])}  ',
              f'**Llista:** {config["youtube"]["llista"]}, posició {int(numero) + 1}  ',
              '**Idioma del vídeo:** català  ',
              f'**Vídeo:** `{serie.name}/{config["videos"]}/{carpeta.name}.mp4`  ',
              f'**Miniatura:** `{serie.name}/{carpeta.name}/output/miniatura.jpg`', '']
    if avis:
        linies += [f'> {avis}', '']
    return '\n'.join(linies), not avis


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('serie', type=Path)
    parser.add_argument('--comprova', action='store_true', help='Només comprova que les fitxes són al dia')
    args = parser.parse_args()
    serie = args.serie.resolve()
    config = yaml.safe_load((serie/'serie.yaml').read_text(encoding='utf-8'))
    tema = llico.Tema.de_serie(config)
    carpetes = sorted(serie.glob('[0-9][0-9]-*/llico.yaml'))
    noms = [f'{c.parent.name[:2]} · {yaml.safe_load(c.read_text(encoding="utf-8"))["titol"]}' for c in carpetes]
    sortides, llista = {}, []
    for i, fitxer in enumerate(carpetes):
        text, a_punt = fitxa(serie, config, tema, fitxer.parent, noms[i - 1] if i else None,
                             noms[i + 1] if i + 1 < len(noms) else None)
        sortides[fitxer.parent/'youtube.md'] = text
        nom = fitxer.parent.name
        llista.append(f'| {i + 1} | {noms[i][5:]} | [youtube.md]({nom}/youtube.md) | {"sí" if a_punt else "no"} |')
    sortides[serie/'YOUTUBE.md'] = '\n'.join(
        [f'# Llista de YouTube · {config["youtube"]["llista"]}', '',
         'Ordre de publicació. Generat per `python SSH/eines/youtube.py SSH`.', '',
         '| Posició | Lliçó | Fitxa | A punt per publicar |', '| ---: | --- | --- | --- |', *llista]) + '\n'
    canviades = [p for p, text in sortides.items() if not p.exists() or p.read_text() != text]
    if args.comprova:
        if canviades:
            sys.exit('Fitxes de YouTube desactualitzades: ' + ', '.join(str(p) for p in canviades))
        return
    for cami in canviades:
        cami.write_text(sortides[cami])
    pendents = sum(1 for fila in llista if fila.endswith('| no |'))
    print(f'{len(carpetes)} fitxes de YouTube i la llista al dia; {pendents} lliçons no són a punt.')


if __name__ == '__main__':
    main()
