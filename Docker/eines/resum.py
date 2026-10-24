#!/usr/bin/env python3
"""Imatges del resum d’introducció a Docker (Summary/assets), amb l’aspecte dels vídeos.

Fa servir el mateix tema, les mateixes vistes i el mateix motor de dibuix que les lliçons,
de manera que el resum i els vídeos s’assemblen. Si canvia l’estil, n’hi ha prou de tornar
a executar aquest script.

    python Docker/eines/resum.py              # escriu les imatges a Summary/assets/
"""
from pathlib import Path
import sys

import yaml

ARREL = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ARREL))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from motor.animacio import Linia, Pintor, obj  # noqa: E402
from motor.tema import Tema  # noqa: E402
import capcalera  # noqa: E402
import vistes  # noqa: E402

DESTI = ARREL/'Summary'/'assets'
T = 100.6                  # instant fix: ordres escrites i cursor apagat
FIXOS = ('serie', 'llico', 'pas:', 'progres', 'subtitol', '_camera')


def escena(objectes):
    return {o['id']: o for o in objectes if not o['id'].startswith(FIXOS)}


def desa(pintor, objectes, caixa, nom, amplada=1600):
    im = pintor.fotograma(escena(objectes), T).crop(caixa)
    if im.width > amplada:
        im = im.resize((amplada, round(im.height * amplada / im.width)))
    im.save(DESTI/nom, optimize=True)
    print(DESTI/nom)


def vista(tema, **estat):
    return vistes.objectes({'llico': (0, 'Resum'), **estat}, tema)


def portada(tema, pintor):
    linia = Linia()
    for t, objectes, opcions in capcalera.targeta(tema, 0, 'Introducció a Docker', 'Què és, ordres essencials i Dockerfile',
                                                  etiqueta='RESUM'):
        linia.clau(t, objectes, **opcions)
    pintor.fotograma(linia.en(3.6), 3.6).resize((1600, 900)).save(DESTI/'portada.png', optimize=True)
    print(DESTI/'portada.png')


def cicle(tema, pintor):
    """Estats d’un contenidor i les ordres que hi porten."""
    c = tema.colors
    o = [obj('fons', 'rect', x=64, y=200, w=1792, h=520, fons=c['panell'], vora=c['vora'], gruix=1, ombra=True, radi=18),
         obj('titol', 'text', x=104, y=250, text='CICLE DE VIDA D’UN CONTENIDOR', mida=20, pes='negreta',
             color=c['secundari'], ancora='lm')]
    estats = [('creat', 'Creat', 'aturat', 230), ('marxa', 'En marxa', 'en_marxa', 760), ('aturat', 'Aturat', 'aturat', 1290)]
    for id, nom, color, x in estats:
        o += [obj(f'{id}', 'rect', x=x, y=380, w=380, h=150, fons=c['fons'], vora=c[color] if id == 'marxa' else c['vora'],
                  gruix=3, radi=22),
              obj(f'{id}:punt', 'punt', x=x + 48, y=455, r=11, color=c[color]),
              obj(f'{id}:text', 'text', x=x + 76, y=455, text=nom, mida=34, pes='negreta',
                  color=c['en_marxa'] if id == 'marxa' else c['text'], ancora='lm')]

    def fletxa(id, x1, y1, x2, y2, etiqueta, ty):
        o.append(obj(id, 'linia', x1=x1, y1=y1, x2=x2, y2=y2, color=c['accent'], gruix=4, fletxa=True))
        o.append(obj(f'{id}:text', 'text', x=(x1 + x2) / 2, y=ty, text=etiqueta, mida=24, pes='negreta', codi=True,
                     color=c['accent'], ancora='mm'))

    fletxa('create', 104, 455, 222, 455, '', 0)
    o.append(obj('create:text2', 'text', x=150, y=410, text='create', mida=22, pes='negreta', codi=True,
                 color=c['accent'], ancora='mm'))
    fletxa('start', 618, 430, 752, 430, 'start', 395)
    fletxa('stop', 1148, 430, 1282, 430, 'stop', 395)
    fletxa('restart', 1282, 490, 1148, 490, 'start', 525)
    fletxa('rm', 1480, 538, 1480, 640, '', 0)
    o += [obj('rm:text', 'text', x=1500, y=590, text='rm', mida=24, pes='negreta', codi=True, color=c['accent'],
              ancora='lm'),
          obj('esborrat', 'text', x=1480, y=672, text='esborrat', mida=24, color=c['secundari'], ancora='mm'),
          obj('run', 'text', x=950, y=640, text='docker run = create + start', mida=26, pes='mitja', codi=True,
              color=c['secundari'], ancora='mm')]
    desa(pintor, o, (48, 184, 1872, 736), 'cicle-de-vida.png')


def dockerfile(tema, pintor):
    """El Dockerfile de l’aplicació web, amb una nota per a cada instrucció."""
    c = tema.colors
    linies = [('FROM python:3.12-slim', 'imatge de partida'),
              ('WORKDIR /app', 'carpeta de treball'),
              ('COPY requirements.txt .', 'primer, les dependències'),
              ('RUN pip install -r requirements.txt', 's’executa en construir'),
              ('COPY helloDocker.py .', 'al final, el codi'),
              ('ENV FLASK_APP=helloDocker', 'variable d’entorn'),
              ('EXPOSE 5000', 'el port de l’aplicació'),
              ('CMD ["flask", "run", "--host", "0.0.0.0"]', 'ordre per defecte')]
    o = [obj('fons', 'rect', x=64, y=120, w=1792, h=110 + len(linies) * 70, fons=c['terminal_fons'], vora=c['vora'],
             gruix=1, ombra=True, radi=18),
         obj('cap', 'rect', x=65, y=121, w=1790, h=52, fons=c['terminal_capcalera'], radi=17),
         obj('cap:text', 'text', x=960, y=147, text='Dockerfile', mida=20, color=c['secundari'], ancora='mm', codi=True)]
    for i in range(3):
        o.append(obj(f'boto{i}', 'punt', x=94 + i * 24, y=147, r=7, color=c['vora']))
    font = tema.font(30, codi=True)
    for i, (codi, nota) in enumerate(linies):
        y = 220 + i * 70
        paraula = codi.split()[0]
        o.append(obj(f'l{i}:clau', 'text', x=104, y=y, text=paraula, mida=30, codi=True, pes='negreta',
                     color=c['accent'], ancora='lm'))
        o.append(obj(f'l{i}:resta', 'text', x=104 + font.getlength(paraula + ' '), y=y, text=codi[len(paraula) + 1:],
                     mida=30, codi=True, color=c['text'], ancora='lm'))
        fn = tema.font(22, 'mitja')
        o.append(obj(f'l{i}:nota', 'rect', x=1180, y=y - 23, w=fn.getlength(nota) + 40, h=46, fons=c['accent_suau'],
                     radi=23))
        o.append(obj(f'l{i}:nota:text', 'text', x=1200, y=y, text=nota, mida=22, pes='mitja', color=c['accent'],
                     ancora='lm'))
    desa(pintor, o, (48, 104, 1872, 130 + 110 + len(linies) * 70), 'dockerfile.png')


def main():
    config = yaml.safe_load((ARREL/'Docker/serie.yaml').read_text(encoding='utf-8'))
    tema = Tema.de_serie(config)
    pintor = Pintor(tema)
    DESTI.mkdir(parents=True, exist_ok=True)
    portada(tema, pintor)
    concepte = vistes.CONCEPTE
    caixa_concepte = (concepte[0] - 16, concepte[1] - 16, concepte[0] + concepte[2] + 16, concepte[1] + concepte[3] + 16)
    desa(pintor, vista(tema, concepte={'nom': 'problema', 'fase': 4}), caixa_concepte, 'el-problema.png')
    desa(pintor, vista(tema, concepte={'nom': 'vm', 'fase': 3}), caixa_concepte, 'contenidors-i-maquines-virtuals.png')
    desa(pintor, vista(tema, concepte={'nom': 'imatge', 'fase': 4}), caixa_concepte, 'imatge-i-contenidor.png')
    cicle(tema, pintor)
    # Ports: l’esquema i la terminal de la lliçó 5, al final.
    terminal = [
        {'id': 'a', 'tipus': 'ordre', 'text': 'docker run -d --name web -p 8080:80 nginx:1.27', 'inici': 0, 'cps': 99},
        {'id': 'b', 'tipus': 'sortida', 'text': '4822a7bc41f997533b55ab0c7d24963d4c686fde2a22210b134a02ffac2b8795'},
        {'id': 'c', 'tipus': 'ordre', 'text': 'docker ps', 'inici': 0, 'cps': 99},
        {'id': 'd', 'tipus': 'sortida', 'text': 'NAMES     IMAGE        STATUS         PORTS'},
        {'id': 'e', 'tipus': 'sortida', 'text': 'web       nginx:1.27   Up 1 second    0.0.0.0:8080->80/tcp'},
        {'id': 'f', 'tipus': 'ordre', 'text': 'curl localhost:8080', 'inici': 0, 'cps': 99},
        {'id': 'g', 'tipus': 'ok', 'text': '<title>Welcome to nginx!</title>'},
        {'id': 'h', 'tipus': 'ordre', 'text': '', 'inici': 0, 'cps': 99}]
    estat = dict(imatges=['nginx:1.27'], clients=[{'id': 'curl', 'text': 'curl'}], ports_host=['8080'],
                 resposta='Welcome to nginx!', terminal=terminal,
                 contenidors=[{'nom': 'web', 'desc': 'servidor web nginx', 'port': '80', 'publicat': '8080',
                               'estat': 'marxa'}])
    desa(pintor, vista(tema, **estat), (48, 80, 1872, 942), 'ports.png')
    dockerfile(tema, pintor)


if __name__ == '__main__':
    main()
