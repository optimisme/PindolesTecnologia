#!/usr/bin/env python3
"""Veus d’ElevenLabs (model eleven_v4, que parla català) per a eines/dialeg.py.

    .venv/bin/python Terminal/eines/veu_eleven.py --clau     desa la clau a .env sense mostrar-la
    .venv/bin/python Terminal/eines/veu_eleven.py            grava quatre frases a output/prova-elevenlabs/

Les veus són de la biblioteca: per l’API, demanen un pla de pagament i tenir-les a «My Voices».
Cada caràcter gasta un crèdit. Les paraules angleses s’escriuen en anglès: aquestes veus les diuen bé.
"""
from array import array
from getpass import getpass
import json
import os
from pathlib import Path
import subprocess
import sys
from urllib.error import HTTPError
from urllib.request import Request, urlopen
import wave

ARREL = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ARREL))
from motor.credencials import load_speech_environment  # noqa: E402

API, MODEL, SR = 'https://api.elevenlabs.io', 'eleven_v4', 24000
NIVELL = .09          # volum mitjà de cada frase, igual per a les dues veus
# Veus de la biblioteca d’ElevenLabs, triades d’oïda.
VEUS = {'ona': 'wwjcRqvD8HTFsOs1fkFm',      # Ona - Customer Service, Catalan
        'pau': 'q4qwq5jNxjDi8UoNUCsM',      # Àlex - Catalan Teacher, Clear & Warm
        'berta': '73OWXyo27BCcqGfSeE8P',    # Eli
        'nil': 'fTfoPZ1IWyahVIb25WKi',      # Dani - Warm Catalan Narrator
        'shell': 'RX8mZNc4GFknROLlNmXp'}    # Montserrat - Conversational
PROVA = [('ona', 'He de fer una ordre amb tots aquests noms. Els escric d’un en un?'),
         ('pau', 'No cal. Prova un comodí, l’asterisc.'),
         ('ona', 'Escric echo, i un asterisc.'),
         ('pau', 'Recorda que echo escriu el que rep. Què sortirà a la pantalla?')]


def demana(cami, cos=None):
    load_speech_environment()
    clau = os.environ.get('ELEVENLABS_API_KEY', '').strip()
    if not clau:
        raise SystemExit('Falta la clau: executa aquest fitxer amb --clau.')
    peticio = Request(API + cami, json.dumps(cos).encode() if cos else None,
                      {'xi-api-key': clau, 'Content-Type': 'application/json'})
    try:
        with urlopen(peticio, timeout=120) as resposta:
            return resposta.read()
    except HTTPError as error:
        raise SystemExit(f'ElevenLabs ha respost {error.code}: {error.read().decode()[:400]}') from None


def retalla(pcm):
    """Sense el silenci dels extrems i amb el mateix volum a cada frase."""
    y = array('h', pcm)
    pas = SR // 100
    nivells = [max(map(abs, y[i:i + pas])) for i in range(0, len(y), pas)]
    sona = [i for i, n in enumerate(nivells) if n > .02 * max(nivells)]
    y = y[max(0, sona[0] - 4) * pas:(sona[-1] + 10) * pas]
    mitjana = (sum(v * v for v in y) / len(y)) ** .5 / 32767
    guany = min(NIVELL / mitjana, .95 * 32767 / max(map(abs, y)))
    vora = [min(1, i / 240, (len(y) - 1 - i) / 480) for i in range(len(y))]
    return array('h', (round(v * guany * f) for v, f in zip(y, vora)))


def diu(text, qui, velocitat, wav):
    """Desa la frase a `wav`."""
    pcm = demana(f'/v1/text-to-speech/{VEUS[qui]}?output_format=pcm_{SR}',
                 {'text': text, 'model_id': MODEL, 'language_code': 'ca'})
    if velocitat != 1:
        pcm = subprocess.run(['ffmpeg', '-v', 'error', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af',
                              f'atempo={velocitat}', '-f', 's16le', '-'], input=pcm, capture_output=True,
                             check=True).stdout
    desa(pcm, wav)


def desa(pcm, wav):
    part = wav.with_suffix('.part')
    with wave.open(str(part), 'wb') as w:
        w.setparams((1, 2, SR, 0, 'NONE', ''))
        w.writeframes(retalla(pcm).tobytes())
    part.replace(wav)


def desa_clau():
    clau = getpass('Enganxa la clau d’ElevenLabs (no es veurà): ').strip()
    if not clau or not clau.isascii() or any(c.isspace() or c in '"\'#' for c in clau):
        raise SystemExit('La clau no és vàlida.')
    env = ARREL/'.env'
    linies = env.read_text().splitlines() if env.exists() else []
    linies = [x for x in linies if not x.startswith('ELEVENLABS_API_KEY=')]
    env.touch(mode=0o600)
    env.write_text('\n'.join(linies + [f'ELEVENLABS_API_KEY={clau}']) + '\n')
    print('Clau desada a .env, que Git no inclou.')


if __name__ == '__main__':
    if '--clau' in sys.argv:
        desa_clau()
    else:
        carpeta = ARREL/'output/prova-elevenlabs'
        carpeta.mkdir(parents=True, exist_ok=True)
        for i, (qui, text) in enumerate(PROVA, 1):
            diu(text, qui, 1, carpeta/f'{i}-{qui}.wav')
            print(carpeta/f'{i}-{qui}.wav')
