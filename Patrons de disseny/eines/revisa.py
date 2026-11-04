#!/usr/bin/env python3
"""Revisa les lliçons abans de produir-les.

    python "Patrons de disseny/eines/revisa.py" "Patrons de disseny"
    python "Patrons de disseny/eines/revisa.py" "Patrons de disseny/11-strategy"

Avisa de trossos catalans curts entre termes anglesos, que la veu llegeix sols, de preguntes, de frases
massa llargues per als subtítols, de xifres a la veu i de `[[...]]` sense tancar.
"""
from pathlib import Path
import re
import sys

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from motor.guions import Language  # noqa: E402

MAX_FRASE = 175


def frases(ll):
    yield f'Lliçó. {ll.get("presentacio", ll["titol"])}.'
    yield ll['inici_parlat']
    for pas in ll['passos']:
        yield pas['parlat']
        for a in pas['accions']:
            if a.get('diu'):
                yield a['diu']
    yield from ll['resum']
    practica = ll['practica']
    yield 'Per practicar: ' + (practica['parlat'] if isinstance(practica, dict) else practica)


def main():
    cami = Path(sys.argv[1])
    serie = cami if (cami/'serie.yaml').exists() else cami.parent
    idioma = Language(yaml.safe_load((serie/'serie.yaml').read_text(encoding='utf-8')))
    llicons = sorted(serie.glob('[0-9][0-9]-*/llico.yaml')) if cami == serie else [cami/'llico.yaml']
    errors = 0
    for fitxer in llicons:
        ll = yaml.safe_load(fitxer.read_text(encoding='utf-8'))
        if len(ll['resum']) != 3 or len(ll['capcalera']) != 2:
            errors += 1
            print(f'{fitxer.parent.name}: cal un resum de tres idees i una capçalera de dos textos')
        for text in frases(ll):
            avisos = []
            if curts := idioma.trossos_curts(text):
                avisos.append(f'trossos curts {curts}')
            if '?' in text:
                avisos.append('pregunta')
            if len(text.replace('[[', '').replace(']]', '')) > MAX_FRASE:
                avisos.append('frase massa llarga')
            if text.count('[[') != text.count(']]'):
                avisos.append('marques sense tancar')
            if re.search(r'\d', re.sub(r'\[\[.*?\]\]', '', text)):
                avisos.append('xifres: cal escriure-les amb lletres')
            if avisos:
                errors += 1
                print(f'{fitxer.parent.name}: {"; ".join(avisos)}\n    {text}')
    print(f'{len(llicons)} lliçons, {errors} frases per revisar.')
    sys.exit(1 if errors else 0)


if __name__ == '__main__':
    main()
