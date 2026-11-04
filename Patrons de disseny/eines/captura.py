#!/usr/bin/env python3
"""Compila i executa de veritat cada versió de codi d’una lliçó i en desa la sortida a `captura.json`.

    python "Patrons de disseny/eines/captura.py" "Patrons de disseny/11-strategy"
    python "Patrons de disseny/eines/captura.py" "Patrons de disseny"     # tota la sèrie

Cada programa s’executa sol, en una carpeta temporal. C, C++, Objective-C, Java, Python, JavaScript i
Rust fan servir les eines de l’ordinador; Go, Haskell i Erlang, un contenidor de Docker. Si un programa
falla, la captura s’atura i ho explica. El pseudocodi no s’executa.
"""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from llico import ORDRES, clau_codi, linies_de  # noqa: E402

CONTENIDORS = {'go': 'golang:1.23-alpine', 'hs': 'haskell:9-slim', 'erl': 'erlang:27-alpine'}
TEMPS_MAX = 120


def executa(nom, codi):
    llengua, base = nom.rsplit('.', 1)[1], nom.rsplit('.', 1)[0]
    ordre = ORDRES[llengua].format(f=nom, b=base)
    with tempfile.TemporaryDirectory() as carpeta:
        (Path(carpeta)/nom).write_text(codi + '\n', encoding='utf-8')
        real = ordre
        if llengua in CONTENIDORS:
            real = ['docker', 'run', '--rm', '-v', f'{carpeta}:/w', '-w', '/w', CONTENIDORS[llengua], 'sh', '-c', ordre]
        r = subprocess.run(real, shell=isinstance(real, str), cwd=carpeta, capture_output=True, text=True, timeout=TEMPS_MAX)
    if r.returncode:
        raise SystemExit(f'{nom} ha fallat ({r.returncode}):\n{r.stdout}\n{r.stderr}\n{codi}')
    return ordre, r.stdout.rstrip('\n').split('\n') if r.stdout.strip() else []


def captura(carpeta):
    ll = yaml.safe_load((carpeta/'llico.yaml').read_text(encoding='utf-8'))
    desti, vell = carpeta/'captura.json', {}
    if desti.exists():
        vell = json.loads(desti.read_text(encoding='utf-8'))
    nou = {}
    for pas in ll['passos']:
        for a in pas['accions']:
            if 'codi' not in a or a['codi'].endswith('.pseudo'):
                continue
            linies = linies_de(a)
            clau = clau_codi(a['codi'], linies)
            if clau in vell:
                nou[clau] = vell[clau]
                continue
            ordre, sortida = executa(a['codi'], '\n'.join(linies))
            nou[clau] = {'ordre': ordre, 'sortida': sortida}
            print(f'  {a["codi"]}: {sortida[:3]}', flush=True)
    desti.write_text(json.dumps(nou, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')


def main():
    cami = Path(sys.argv[1]).resolve()
    carpetes = sorted(f.parent for f in cami.glob('[0-9][0-9]-*/llico.yaml')) if (cami/'serie.yaml').exists() else [cami]
    for carpeta in carpetes:
        print(f'— {carpeta.name}', flush=True)
        captura(carpeta)


if __name__ == '__main__':
    main()
