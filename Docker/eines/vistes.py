"""Vistes de la sèrie de Docker: la terminal és la protagonista.

Només hi ha dues zones: a l’esquerra, **Què passa**, l’esquema de com funciona l’exemple
(l’ordinador, la imatge, Docker, el contenidor i els ports) i del que cada ordre hi canvia;
a la dreta, la **terminal**, amb tota l’alçada, on s’escriu cada ordre i se n’expliquen les
parts abans d’executar-la. A dalt, una línia discreta amb la lliçó i
el progrés dels passos; a baix, la franja dels subtítols.

`objectes(estat, tema)` converteix l’estat de la lliçó en objectes de motor/animacio.py.
Cada element té un identificador estable, de manera que la capa d’animació fa entrar,
canviar i sortir les coses sense descriure-ho a mà.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from motor.animacio import obj  # noqa: E402

M = 64
DIAGRAMA = (M, 96, 860, 830)             # x, y, amplada, alçada: esquema a l’esquerra
TERMINAL = (956, 96, 900, 830)           # terminal a la dreta, amb tota l’alçada
ORDINADOR = (96, 150, 796, 750)
IMATGE = (576, 176, 284, 52)
CURL = (136, 262, 150, 56)
RESPOSTA = (310, 262, 300, 56)
DOCKER = (380, 400, 480, 470)
CONTENIDOR = (440, 540, 390, 250)
PORT_CT = (464, 650, 112, 52)
PORT_HOST = (136, 650, 150, 56)
CODI, SORTIDA, LINIA_H, LINIES_MAX = 27, 23, 46, 13
FRANJA = 944


def objectes(e, tema):
    c = tema.colors
    W, H = tema.mida
    o = []

    def text(id, x, y, contingut, mida=22, color='text', **extra):
        o.append(obj(id, 'text', x=x, y=y, text=contingut, mida=mida, color=c.get(color, color), **extra))

    def rect(id, x, y, w, h, fons='panell', **extra):
        if extra.get('vora'):
            extra['vora'] = c.get(extra['vora'], extra['vora'])
        o.append(obj(id, 'rect', x=x, y=y, w=w, h=h, fons=c.get(fons, fons), **extra))

    # Línia superior: sèrie, lliçó i passos (sense panell).
    numero, titol = e['llico']
    text('serie', M, 52, 'Docker:', 22, 'accent', pes='negreta', ancora='lm')
    text('llico', M + tema.font(22, 'negreta').getlength('Docker: '), 52, f'Lliçó {numero}  ·  {titol}', 22,
         pes='mitja', ancora='lm')
    n, total = e.get('pas', (0, 0))
    if total:
        # Una sola barra que avança contínuament al llarg de la lliçó.
        ample = 320
        x = W - M - ample
        text('pas:text', x - 22, 52, f'Pas {n} de {total}' if n else 'Punt de partida', 20, 'secundari',
             pes='mitja', ancora='rm')
        inici, final = e.get('progres', (0, 1))
        o.append(obj('progres', 'barra', x=x, y=47, w=ample, h=10, inici=inici, final=final,
                     fons=c['vora'], color=c['accent']))

    # Terminal.
    x, y, w, h = TERMINAL
    rect('terminal', x, y, w, h, 'terminal_fons', vora='vora', gruix=1, ombra=True, radi=18)
    rect('terminal:cap', x + 1, y + 1, w - 2, 52, 'terminal_capcalera', radi=17)
    for i in range(3):
        o.append(obj(f'terminal:boto{i}', 'punt', x=x + 30 + i * 24, y=y + 27, r=7, color=c['vora']))
    text('terminal:titol', x + w / 2, y + 27, 'Terminal  ·  HelloDocker', 19, 'secundari', ancora='mm')
    font = tema.font(CODI, codi=True)
    linies = e.get('terminal', [])[-LINIES_MAX:]
    for i, l in enumerate(linies):
        ly = y + 84 + i * LINIA_H
        if l['tipus'] == 'ordre':
            o.append(obj(l['id'], 'ordre', x=x + 32, y=ly, text=l['text'], inici=l['inici'], cps=l['cps'],
                         mida=CODI, color=c['text'], prompt=c['accent'], cursor=l is linies[-1], z=1,
                         entra={'dy': 0}))
        else:
            color = {'error': 'error', 'ok': 'en_marxa'}.get(l['tipus'], 'secundari')
            text(l['id'], x + 32, ly, l['text'], SORTIDA, color, codi=True, z=1, entra={'dy': 10})
        if l is linies[-1] and e.get('nota'):
            # Explicació d’una part de l’ordre: subratllat i bafarada a sota.
            part, nota = e['nota']['part'], e['nota']['text']
            inici = x + 32 + font.getlength('$ ') + font.getlength(l['text'][:l['text'].find(part)])
            ample = font.getlength(part)
            rect(f'nota:sub:{part}', inici, ly + 38, ample, 5, 'accent', radi=2, z=3, entra={'dy': 0, 'escala': .4})
            fn = tema.font(24, 'mitja')
            bw = fn.getlength(nota) + 40
            bx = max(x + 24, min(inici, x + w - 24 - bw))
            rect('nota', bx, ly + 60, bw, 54, 'accent', radi=14, z=3, durada=.45, corba='suau', entra={'dy': 14})
            text(f'nota:text:{nota}', bx + 20, ly + 87, nota, 24, '#FFFFFF', pes='mitja', ancora='lm', z=4,
                 durada=.45, corba='suau', entra={'dy': 14})

    # Què passa: com funciona l’exemple. L’ordinador conté la imatge, el client (curl), el
    # port 8080 i Docker; dins de Docker hi viu el contenidor amb el seu port 80.
    x, y, w, h = DIAGRAMA
    rect('diagrama', x, y, w, h, vora='vora', gruix=1, ombra=True, radi=18)
    text('diagrama:titol', x + 32, y + 30, 'QUÈ PASSA', 18, 'secundari', pes='negreta', ancora='lm')
    ox, oy, ow, oh = ORDINADOR
    rect('ordinador', ox, oy, ow, oh, 'fons', radi=18, vora='vora', gruix=2)
    text('ordinador:text', ox + 28, oy + 52, 'El teu ordinador', 24, pes='negreta', ancora='lm', z=1)
    ix, iy, iw, ih = IMATGE
    rect('imatge', ix, iy, iw, ih, 'panell', radi=12, vora='vora', gruix=2, z=1)
    for k in range(3):
        rect(f'imatge:capa{k}', ix + 18 + k * 2, iy + 14 + k * 9, 26 - k * 4, 6, 'secundari', radi=3, z=2)
    text('imatge:text', ix + 58, iy + ih / 2, 'imatge nginx:1.27', 21, codi=True, ancora='lm', z=2)
    dx, dy, dw, dh = DOCKER
    rect('docker', dx, dy, dw, dh, 'accent_suau', radi=18, z=1)
    text('docker:text', dx + 24, dy + 34, 'Docker', 22, 'accent', pes='negreta', ancora='lm', z=2)
    ct = e.get('contenidor')
    if not ct:
        text('docker:buit', dx + dw / 2, dy + dh / 2 + 10, 'cap contenidor', 22, 'secundari', ancora='mm', z=2)
    else:
        cx, cy, cw, chh = CONTENIDOR
        estil = dict(corba='rebot', durada=.8, grup='contenidor', entra={'escala': .55, 'dy': 0},
                     surt={'escala': .85, 'opacitat': 0})
        o.append(obj('ct:origen', 'linia', x1=ix + iw / 2, y1=iy + ih + 8, x2=cx + cw / 2 + 40, y2=cy - 10,
                     color=c['secundari'], gruix=3, discontinua=True, fletxa=True, z=2, durada=.6))
        marxa = ct['estat'] == 'marxa'
        rect('ct', cx, cy, cw, chh, 'panell', vora='en_marxa' if marxa else 'vora', gruix=3, radi=20, ombra=True,
             z=3, **estil)
        text('ct:nom', cx + 24, cy + 36, f'contenidor {ct["nom"]}', 23, pes='negreta', ancora='lm', z=4, **estil)
        text('ct:imatge', cx + 24, cy + 70, 'servidor web nginx', 20, 'secundari', ancora='lm', z=4, **estil)
        px, py, pw, ph = PORT_CT
        rect('ct:port', px, py, pw, ph, 'accent_suau', radi=12, vora='accent', gruix=2, z=4, **estil)
        text('ct:port:text', px + pw / 2, py + ph / 2, ':80', 24, 'accent', codi=True, pes='negreta', ancora='mm',
             z=5, **estil)
        text('ct:port:nota', px + pw + 16, py + ph / 2, 'nginx escolta aquí', 19, 'secundari', ancora='lm', z=4,
             **estil)
        punt = obj('ct:estat:punt', 'punt', x=cx + 34, y=cy + chh - 32, r=8,
                   color=c['en_marxa' if marxa else 'aturat'], z=4, **estil)
        if ct.get('pols') is not None:
            punt['pols_des_de'] = ct['pols']
        o.append(punt)
        text('ct:estat', cx + 54, cy + chh - 32, {'marxa': 'en marxa', 'aturat': 'aturat'}.get(ct['estat'], 'creat'), 21,
             'en_marxa' if marxa else 'secundari', pes='mitja', ancora='lm', z=4, **estil)
    if ct and e.get('nota_ct'):
        cx, cy, cw, chh = CONTENIDOR
        fn = tema.font(20, 'mitja')
        nw = fn.getlength(e['nota_ct']) + 36
        rect('ct:nota', cx + cw - nw, cy - 50, nw, 40, 'avis', radi=20, z=6, corba='rebot', entra={'escala': .7, 'dy': 10})
        text('ct:nota:text', cx + cw - nw / 2, cy - 30, e['nota_ct'], 20, '#FFFFFF', pes='mitja', ancora='mm', z=7,
             corba='rebot', entra={'escala': .7, 'dy': 10})
    if e.get('port_host'):
        px, py, pw, ph = PORT_HOST
        rect('host:port', px, py, pw, ph, 'panell', radi=12, vora='accent', gruix=2, z=2, corba='rebot',
             entra={'escala': .6, 'dy': 0})
        text('host:port:text', px + pw / 2, py + ph / 2, ':8080', 24, 'accent', codi=True, pes='negreta',
             ancora='mm', z=3, corba='rebot', entra={'escala': .6, 'dy': 0})
        text('host:port:nota', px, py + ph + 28, 'port de', 19, 'secundari', ancora='lm', z=2)
        text('host:port:nota2', px, py + ph + 54, 'l’ordinador', 19, 'secundari', ancora='lm', z=2)
    if ct and ct.get('publicat'):
        hx, hy, hw, hh = PORT_HOST
        px, py, pw, ph = PORT_CT
        o.append(obj('enllac', 'linia', x1=hx + hw + 6, y1=hy + hh / 2, x2=px - 10, y2=py + ph / 2,
                     color=c['accent'], gruix=4, fletxa=True, z=6, durada=.6))
        rect('enllac:fons', hx + hw + 8, hy - 44, tema.font(22, 'negreta', True).getlength('-p 8080:80') + 20, 40,
             'panell', radi=10, vora='accent', gruix=2, z=6)
        text('enllac:text', hx + hw + 18, hy - 24, '-p 8080:80', 22, 'accent', codi=True, pes='negreta',
             ancora='lm', z=7)
    if e.get('curl'):
        cx, cy, cw, chh = CURL
        rect('curl', cx, cy, cw, chh, 'panell', radi=14, vora='vora', gruix=2, z=2, corba='rebot',
             entra={'escala': .6, 'dy': 0})
        text('curl:text', cx + cw / 2, cy + chh / 2, 'curl', 24, codi=True, pes='negreta', ancora='mm', z=3,
             corba='rebot', entra={'escala': .6, 'dy': 0})
    f = e.get('flux')
    if f:
        cx, cy, cw, chh = CURL
        hx, hy, hw, hh = PORT_HOST
        o.append(obj('flux:1', 'flux', x1=cx + cw / 2, y1=cy + chh + 8, x2=hx + hw / 2, y2=hy - 8, des_de=f['des_de'],
                     ok=f['ok'], atura=.9, periode=1.4, color=c['en_marxa' if f['ok'] else 'accent'],
                     guia=c['vora'], z=6, durada=.3))
        if f['ok']:
            px, py, pw, ph = PORT_CT
            o.append(obj('flux:2', 'flux', x1=hx + hw + 6, y1=hy + hh / 2 + 16, x2=px - 10, y2=py + ph / 2 + 16,
                         des_de=f['des_de'] + .8, ok=True, periode=1.4, color=c['en_marxa'], guia='#00000000',
                         z=6, durada=.3))
        else:
            text('flux:nota', hx + hw / 2 + 18, hy - 128, 'ningú escolta', 21, 'error', pes='mitja', ancora='lm', z=6)
            text('flux:nota2', hx + hw / 2 + 18, hy - 100, 'al 8080', 21, 'error', pes='mitja', ancora='lm', z=6)
    if e.get('resposta'):
        rx, ry, rw, rh = RESPOSTA
        rect('resposta', rx, ry, rw, rh, 'en_marxa', radi=14, z=4, corba='rebot', entra={'dx': -30, 'dy': 0})
        o.append(obj('resposta:marca', 'marca', x=rx + 30, y=ry + rh / 2, mida=9, ok=True, color='#FFFFFF',
                     gruix=3, z=5, entra={'dx': -30, 'dy': 0}))
        text('resposta:text', rx + 52, ry + rh / 2, 'Welcome to nginx!', 22, '#FFFFFF', pes='mitja', ancora='lm',
             z=5, entra={'dx': -30, 'dy': 0})

    # Franja dels subtítols: tapa el que hi entri quan la càmera s’apropa.
    rect('subtitol:franja', 0, FRANJA, W, H - FRANJA, 'fons', radi=0, fix=True, z=59)
    if e.get('subtitol'):
        text(f'subtitol:{e["subtitol"]}', W / 2, 1006, e['subtitol'], 31, ancora='mm', fix=True, z=60,
             entra={'dy': 8}, durada=.3)

    # Pantalla de pas: tot el que hi havia surt i, amb la pantalla neta, apareixen el número
    # del pas, el títol i el text. Quan s’acaba, l’esquema i la terminal tornen a entrar.
    if e.get('targeta'):
        t = e['targeta']
        o[:] = [x for x in o if x['id'].startswith('subtitol')]
        estil = dict(corba='rebot', durada=.9, retard=.55, entra={'escala': .92, 'dy': 50})
        etiqueta = f'PAS {t["n"]} DE {t["total"]}'
        amplada = tema.font(26, 'negreta').getlength(etiqueta) + 56
        rect('pas:pill', W / 2 - amplada / 2, 300, amplada, 56, 'accent', radi=28, **estil)
        text('pas:etiqueta', W / 2, 328, etiqueta, 26, '#FFFFFF', pes='negreta', ancora='mm', z=1, **estil)
        text('pas:titol', W / 2, 452, t['titol'], 84, pes='negreta', ancora='mm', **{**estil, 'retard': .7})
        text('pas:objectiu', W / 2, 566, t['objectiu'], 36, 'secundari', ancora='mm', **{**estil, 'retard': .85})

    camera = e.get('camera') or (W / 2, H / 2, 1)
    o.append(obj('_camera', 'camera', cx=camera[0], cy=camera[1], zoom=camera[2], durada=1.4, corba='suau'))
    return o
