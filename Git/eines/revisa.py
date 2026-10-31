#!/usr/bin/env python3
"""Revisa el text parlat de les lliçons abans de produir-ne la veu.

    python Git/eines/revisa.py Git                  # totes les lliçons
    python Git/eines/revisa.py Git/04-tres-zones    # una lliçó

Avisa de trossos catalans curts entre termes anglesos («a», «i», «el»), que la veu llegeix
sols (`Language.trossos_curts`), de preguntes, i de hashos dins de la narració: els hashos no
es llegeixen mai, es diu quin commit és i surten a la pantalla. També avisa d’una
nota, un ressaltat o un paquet amb una coma sense cometes (`{text: una, dues}`), que YAML
talla per la coma.
"""
from pathlib import Path
import re
import sys

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from motor.guions import Language  # noqa: E402

ADRECA = re.compile(r'\b(?=[0-9a-f]*\d)(?=[0-9a-f]*[a-f])[0-9a-f]{7,40}\b')


def frases(ll):
    yield f'Lliçó. {ll.get("presentacio", ll["titol"])}.'
    yield ll['inici_parlat']
    for pas in ll['passos']:
        yield pas['parlat']
        for a in pas['accions']:
            for clau in ('diu', 'presenta', 'resultat'):
                if a.get(clau):
                    yield a[clau]
            for part in a.get('parts', []):
                yield part[2]
            for ed in a.get('editor', []):
                yield ed['diu']
                if ed.get('abans'):
                    yield ed['abans']
    yield 'En resum.'
    yield from ll['resum']
    practica = ll['practica']
    yield 'Per practicar: ' + (practica['parlat'] if isinstance(practica, dict) else practica)


def talls(x):
    """Diccionaris de l’estat amb una clau sense valor: un text amb una coma sense cometes."""
    if isinstance(x, dict):
        if any(v is None for v in x.values()) and 'text' in x:
            yield x
        for v in x.values():
            yield from talls(v)
    elif isinstance(x, list):
        for v in x:
            yield from talls(v)


def main():
    cami = Path(sys.argv[1])
    serie = cami if (cami/'serie.yaml').exists() else cami.parent
    idioma = Language(yaml.safe_load((serie/'serie.yaml').read_text(encoding='utf-8')))
    llicons = sorted(serie.glob('[0-9][0-9]-*/llico.yaml')) if cami == serie else [cami/'llico.yaml']
    errors = 0
    for fitxer in llicons:
        ll = yaml.safe_load(fitxer.read_text(encoding='utf-8'))
        for d in talls(ll):
            errors += 1
            print(f'{fitxer.parent.name}: text tallat per una coma (cal posar-lo entre cometes)\n    {d}')
        # Llistes [a, b, c] amb una coma sense cometes: la capçalera o una part amb un element de més.
        trossos = [ll['capcalera']] if len(ll['capcalera']) != 2 else []
        trossos += [p for pas in ll['passos'] for a in pas['accions'] for p in a.get('parts', [])
                    if len(p) > 4 or (len(p) == 4 and not isinstance(p[3], dict))]
        for t in trossos:
            errors += 1
            print(f'{fitxer.parent.name}: llista partida per una coma (cal posar-ne el text entre cometes)\n    {t}')
        for text in frases(ll):
            avisos = []
            if curts := idioma.trossos_curts(text):
                avisos.append(f'trossos curts {curts}')
            if '?' in text:
                avisos.append('pregunta')
            if ADRECA.search(idioma.segments(text)[0]):
                avisos.append('hash a la veu')
            if avisos:
                errors += 1
                print(f'{fitxer.parent.name}: {"; ".join(avisos)}\n    {idioma.segments(text)[0]}')
    print(f'{len(llicons)} lliçons, {errors} frases per revisar.')
    sys.exit(1 if errors else 0)


if __name__ == '__main__':
    main()
