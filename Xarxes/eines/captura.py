#!/usr/bin/env python3
"""Captura sortides reals del laboratori: escriu ordres a la bash de cada màquina amb una PTY.

    python Xarxes/eines/captura.py guio.txt > sortida.txt

És el controlador de la sèrie d’SSH amb una diferència: un guió pot fer servir diverses
màquines alhora (una terminal a dalt i una a sota). `@server` canvia la màquina on
escrivim i n’obre la bash si encara no hi és. Cada línia del guió és una acció:

    @maquina     escriu a la bash d’aquesta màquina (laptop com a ermessenda; les altres, root);
                 `@ordinador` és una bash a l’ordinador, a la carpeta del laboratori (prompt «$»)
    > ordre      escriu l’ordre i Retorn, i espera que la sortida s’aturi en un prompt
    & ordre      escriu l’ordre i Retorn, i no espera el prompt (tcpdump, nc -l...)
    = text       envia el text tal qual, sense Retorn (amb escapaments: «\\x03» és Control C)
    ? regex      espera fins que la sortida coincideix amb l’expressió
    $ ordre      executa una ordre a l’ordinador, fora de càmera (docker compose ...)

La sortida porta cada tros amb la màquina on es va escriure: «### @server».
"""
import os
from pathlib import Path
import pty
import re
import select
import subprocess
import sys
import time

PROMPTS = r"([$#] |password: |\? |\n> )$"
RECURSOS = Path(__file__).resolve().parents[1]/'recursos'/'network-lab'
COMPOSE = ['docker', 'compose', '-f', str(RECURSOS/'compose.yaml')]


class Bash:
    """La bash interactiva d’una màquina del laboratori."""

    def __init__(self, maquina):
        self.maquina, self.text = maquina, b''
        self.pid, self.fd = pty.fork()
        if self.pid == 0 and maquina == 'ordinador':
            os.chdir(RECURSOS)
            os.execvpe('bash', ['bash', '--norc', '-i'], {**os.environ, 'TERM': 'dumb', 'PS1': '$ '})
        if self.pid == 0:
            os.execvp('docker', COMPOSE + ['exec', '-e', 'TERM=dumb', '-e', 'PS1=\\u@\\h:\\w\\$ ', maquina,
                                           'bash', '--norc', '-i'])
        self.llegeix()

    def llegeix(self, quiet=.4, fins=PROMPTS, temps=15):
        """Llegeix fins que la sortida acaba en un prompt (o coincideix amb `fins`) i s’atura."""
        darrer = inici = time.time()
        while time.time() - inici < temps:
            if select.select([self.fd], [], [], .05)[0]:
                try:
                    self.text += os.read(self.fd, 4096)
                except OSError:
                    return
                darrer = time.time()
            if re.search(fins, self.text.decode(errors='replace')[-400:]) and time.time() - darrer > quiet:
                return

    def envia(self, text):
        os.write(self.fd, text.encode())

    def nou(self):
        """El que ha sortit des de l’última vegada."""
        text, self.text = self.text, b''
        return text.decode(errors='replace').replace('\r\n', '\n').replace('\r', '')


def main():
    sessions, actual, sortida = {}, None, []

    def bolca():
        if actual and (text := sessions[actual].nou()):
            sortida.append(f'### @{actual}\n{text}')

    for linia in Path(sys.argv[1]).read_text(encoding='utf-8').splitlines():
        if not linia or linia.startswith('#'):
            continue
        tipus, text = linia[0], linia[1:].strip()
        if tipus == '@':
            bolca()
            actual = text
            if text not in sessions:
                sessions[text] = Bash(text)
                sessions[text].nou()        # el prompt inicial no és part de la captura
                sessions[text].text = f'{prompt(text)} '.encode()
            continue
        b = sessions[actual] if actual else None
        if tipus == '>':
            b.envia(text + '\r')
            b.llegeix()
        elif tipus == '&':
            b.envia(text + '\r')
            b.llegeix(fins=r'[\s\S]', quiet=1.2, temps=4)
        elif tipus == '=':
            b.envia(text.encode().decode('unicode_escape'))
            b.llegeix(quiet=.8)
        elif tipus == '?':
            b.llegeix(fins=text, temps=120, quiet=.5)
        elif tipus == '$':
            subprocess.run(text, shell=True, cwd=RECURSOS, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            time.sleep(1)
    bolca()
    sys.stdout.write(''.join(sortida))
    for b in sessions.values():
        try:
            b.envia('exit\r')
        except OSError:     # una bash que el guió ja ha tancat (la lliçó 22 reinicia el laptop)
            pass


def prompt(maquina):
    if maquina == 'ordinador':
        return '$'
    return 'ermessenda@laptop:~$' if maquina == 'laptop' else f'root@{maquina}:~#'


if __name__ == '__main__':
    main()
