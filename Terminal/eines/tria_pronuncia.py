#!/usr/bin/env python3
"""Pàgina per triar d’oïda com es diu cada paraula de pronuncia.txt.

    Terminal/eines/build/veu/venv/bin/python Terminal/eines/tria_pronuncia.py

Grava cada opció dins de «La paraula és …» (la veu no va bé amb paraules soles) i desa una pàgina
amb tots els sons a dins: output/pronuncia.html. Els clips fets es reaprofiten.
"""
import base64
import hashlib
import json
from pathlib import Path
import subprocess
import sys

EINES = Path(__file__).resolve().parent
CLIPS = EINES/'build/pronuncia'
SORTIDA = EINES.parents[1]/'output/pronuncia.html'
QUI = 'pau'


def llegeix():
    grups = []
    for linia in (EINES/'pronuncia.txt').read_text(encoding='utf-8').splitlines()[2:]:
        if linia.startswith('#'):
            grups.append({'titol': linia[1:].strip(), 'paraules': []})
        elif linia.strip():
            paraula, *opcions = [p.strip() for p in linia.split(' | ')]
            opcions = [[x.strip() for x in o.split(' = ')] for o in opcions]
            grups[-1]['paraules'].append({'w': paraula, 'o': [{'t': t, 'ipa': ipa} for t, ipa in opcions]})
    return grups


def main():
    CLIPS.mkdir(parents=True, exist_ok=True)
    grups, veu, coneguts = llegeix(), None, set(json.loads((EINES/'build/veu/config.json').read_text())['phoneme_id_map'])
    opcions = [o for g in grups for p in g['paraules'] for o in p['o']]
    for o in opcions:
        if set(o['ipa']) - coneguts:
            raise SystemExit(f'La veu no té aquests fonemes: {o}')
        m4a = CLIPS/f'{hashlib.sha1((QUI + o["ipa"]).encode()).hexdigest()[:14]}.m4a'
        if not m4a.exists():
            veu = veu or subprocess.Popen([sys.executable, EINES/'veu_local.py'], stdin=subprocess.PIPE,
                                          stdout=subprocess.PIPE, text=True)
            wav = m4a.with_suffix('.wav')
            print(json.dumps({'text': f'La paraula és ‹{o["ipa"]}›.', 'qui': QUI, 'velocitat': 1.0,
                              'wav': str(wav)}), file=veu.stdin, flush=True)
            if not veu.stdout.readline():
                raise RuntimeError(f'La síntesi ha fallat: {o}')
            subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', wav, '-c:a', 'aac', '-b:a', '48k', m4a], check=True)
            wav.unlink()
        o['a'] = base64.b64encode(m4a.read_bytes()).decode()
    SORTIDA.parent.mkdir(exist_ok=True)
    pagina = (EINES/'pronuncia.html').read_text(encoding='utf-8')
    SORTIDA.write_text(pagina.replace('/*DADES*/[]', json.dumps(grups, ensure_ascii=False)), encoding='utf-8')
    print(f'{SORTIDA}: {sum(len(g["paraules"]) for g in grups)} paraules, {len(opcions)} opcions, '
          f'{SORTIDA.stat().st_size / 1e6:.1f} MB')


if __name__ == '__main__':
    main()
