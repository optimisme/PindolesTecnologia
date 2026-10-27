#!/usr/bin/env python3
"""Captura sortides reals del laboratori: escriu ordres a una bash del laptop amb una PTY.

    python SSH/eines/captura.py guio.txt > sortida.txt

Cada línia del guió és una acció:

    > ordre      escriu l’ordre i Retorn, i espera que la sortida s’aturi
    ! secret     escriu una contrasenya i Retorn (la terminal no la mostra)
    ? regex      espera fins que la sortida coincideix amb l’expressió
    = text       envia el text tal qual, sense Retorn (amb escapaments: «\\r~.» talla ssh)
    $ ordre      executa una ordre a l’ordinador (per exemple, `docker compose pause server`)
    % ordre      executa una ordre a l’ordinador i n’afegeix la sortida, entre «### ordinador» i
                 «### fi», per mostrar-la a la terminal de l’ordinador

Les claus i les empremtes canvien a cada captura: les de les lliçons produïdes es desen a
SSH/build/captura/ (fora de Git) per tornar-les a posar al laboratori.
"""
import os
from pathlib import Path
import pty
import re
import select
import subprocess
import sys
import time

# On s’atura la lectura: el prompt de bash o d’sftp, la continuació (>), una contrasenya (també la
# de sudo) o una pregunta.
PROMPTS = r"(\$ |password: |password for \w+: |': |\): |\? |sftp> |\n> )$"
COMPOSE = ['docker', 'compose', '-f', str(Path(__file__).resolve().parents[1]/'recursos'/'compose.yaml')]


def main():
    pid, fd = pty.fork()
    if pid == 0:
        os.execvp('docker', COMPOSE + ['exec', '-e', 'TERM=dumb', '-e', 'PS1=\\u@\\h:\\w$ ', 'laptop',
                                       'bash', '--norc', '-i'])
    sortida = b''

    def llegeix(quiet=.4, fins=PROMPTS, temps=15):
        """Llegeix fins que la sortida acaba en un prompt (o coincideix amb `fins`) i s’atura."""
        nonlocal sortida
        darrer = inici = time.time()
        while time.time() - inici < temps:
            if select.select([fd], [], [], .05)[0]:
                try:
                    sortida += os.read(fd, 4096)
                except OSError:
                    return
                darrer = time.time()
            final = sortida.decode(errors='replace')[-400:]
            if re.search(fins, final) and time.time() - darrer > quiet:
                return

    def escriu(text):
        try:
            os.write(fd, text.encode() + b'\r')
            return True
        except OSError:
            return False

    llegeix()
    for linia in Path(sys.argv[1]).read_text(encoding='utf-8').splitlines():
        if not linia or linia.startswith('#'):
            continue
        tipus, text = linia[0], linia[2:]
        if tipus in '>!':
            if not escriu(text):
                break
            llegeix()
        elif tipus == '?':
            llegeix(fins=text, temps=120, quiet=.5)
        elif tipus == '=':
            os.write(fd, text.encode().decode('unicode_escape').encode())
            llegeix(fins=r'[\s\S]', quiet=1.5, temps=4)
        elif tipus == '$':
            subprocess.run(text, shell=True, cwd=Path(__file__).resolve().parents[1]/'recursos',
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            time.sleep(2)
        elif tipus == '%':
            fet = subprocess.run(text, shell=True, cwd=Path(__file__).resolve().parents[1]/'recursos',
                                 capture_output=True, text=True)
            sortida += f'\n### ordinador: {text}\n{fet.stdout}{fet.stderr}### fi\n'.encode()
    escriu('exit')
    llegeix(fins=r'[\s\S]', quiet=.5, temps=3)
    sys.stdout.write(sortida.decode(errors='replace').replace('\r\n', '\n').replace('\r', ''))


if __name__ == '__main__':
    main()
