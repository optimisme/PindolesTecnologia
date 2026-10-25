"""Capçalera de la sèrie de Web: sintonia original i targeta que s’escriu com un fitxer HTML.

La sintonia és diferent de les de Git, Docker i Terminal: Do major, 112 pulsacions, un
arpegi de marimba sobre un pad suau, cops de tecla mentre s’escriu el codi i un acord final
amb una campaneta. Tot es genera aquí, sense samples.

La targeta comença amb tres línies d’HTML acolorides que s’escriuen com a l’editor
(`<!doctype html>`, `<html>`, `<body>`). Després entren «PÍNDOLES DE WEB», el número, el
títol (que s’escriu amb un cursor) i el subtítol. El tipus `tecleja` és en aquest fitxer.
"""
from array import array
import math
import random
import sys
import wave

from motor.animacio import clamp

DURADA, SR = 4.5, 48000
CORXERA = 60 / 112 / 2
CODI = (('<!doctype html>', 'codi_etiqueta'), ('<html>', 'codi_etiqueta'), ('<body>', 'codi_etiqueta'))


def _hz(midi):
    return 440 * 2 ** ((midi - 69) / 12)


def genera_sintonia(cami):
    esquerra, dreta = [0.0] * int(SR * DURADA), [0.0] * int(SR * DURADA)
    rng = random.Random(11)

    def afegeix(inici, durada, so, guany, pan=0):
        primer = round(inici * SR)
        for i in range(min(round(durada * SR), len(esquerra) - primer)):
            mostra = so(i / SR) * guany
            esquerra[primer + i] += mostra * math.sqrt((1 - pan) / 2)
            dreta[primer + i] += mostra * math.sqrt((1 + pan) / 2)

    def marimba(midi, caiguda=7):
        f = _hz(midi)
        # Fonamental i el quart harmònic, que s’apaga de pressa: so de làmina de fusta.
        return lambda t: (math.sin(2 * math.pi * f * t) + .35 * math.sin(2 * math.pi * 4 * f * t) * math.exp(-t * 30)) \
            * min(1, t / .003) * math.exp(-t * caiguda)

    def pad(midi):
        f = _hz(midi)
        return lambda t: (math.sin(2 * math.pi * f * t) + .25 * math.sin(2 * math.pi * 1.5 * f * t)) * min(1, t / .8)

    # Cops de tecla mentre s’escriuen les línies de codi.
    for inici in (.1, .17, .24, .3, .38, .45, .55, .62, .7, .78, .86, .95, 1.02):
        afegeix(inici, .035, lambda t: (rng.random() * 2 - 1) * math.exp(-t * 180), .08, rng.uniform(-.3, .3))
    for nota, guany in ((48, .09), (55, .05), (64, .04)):
        afegeix(1.1, DURADA - 1.1, pad(nota), guany)
    # Arpegi ascendent: Do, La menor, Fa, Sol.
    acords = [(60, 64, 67), (57, 60, 64), (53, 57, 60), (55, 59, 62)]
    for compas, acord in enumerate(acords):
        for k in range(4):
            inici = 1.25 + (compas * 4 + k) * CORXERA / 2
            nota = acord[k % 3] + 12 + (12 if k == 3 else 0)
            afegeix(inici, .5, marimba(nota), .07, -.3 + .2 * k)
    for k in range(4):
        afegeix(1.25 + k * 2 * CORXERA, .22,
                lambda t: math.sin(2 * math.pi * (50 * t + 1.2 * (1 - math.exp(-t * 30)))) * math.exp(-t * 20), .25)
    final = 1.25 + 8 * CORXERA
    for nota, guany in ((60, .07), (64, .05), (67, .05), (72, .05), (79, .03)):
        afegeix(final, DURADA - final, marimba(nota, 1.4), guany)
    afegeix(final + .03, 1.2, lambda t: math.sin(2 * math.pi * 2093 * t) * min(1, t / .002) * math.exp(-t * 5), .04)
    pic = max(max(abs(v) for v in esquerra), max(abs(v) for v in dreta))
    escala = .7 / max(pic, .001)
    mostres = array('h')
    for i, (l, r) in enumerate(zip(esquerra, dreta)):
        t = i / SR
        fosa = min(1, t / .01) * max(0.0, min(1.0, (DURADA - .02 - t) / .5))
        mostres.extend((round(l * escala * fosa * 32767), round(r * escala * fosa * 32767)))
    if sys.byteorder != 'little':
        mostres.byteswap()
    with wave.open(str(cami), 'wb') as f:
        f.setparams((2, 2, SR, 0, 'NONE', 'not compressed'))
        f.writeframes(mostres.tobytes())


def targeta(tema, numero, titol, subtitol):
    """Claus de la targeta: (temps, objectes, opcions)."""
    from motor.animacio import obj
    W, H = tema.mida
    c = tema.colors
    fix = [obj('intro:fons', 'rect', x=0, y=0, w=W, h=H, radi=0, fons=c['terminal_fons'], z=80, entra={'dy': 0},
               surt={'opacitat': 0}, durada=.6)]
    codi, inici = [], .1
    for i, (linia, color) in enumerate(CODI):
        codi.append(obj(f'intro:codi{i}', 'tecleja', x=160, y=120 + i * 48, text=linia, mida=28, codi=True,
                        color=c[color], cursor=c['accent'], inici=inici, cps=34, sense_cursor=True,
                        z=81, entra={'dy': 0}, durada=0))
        inici += len(linia) / 34 + .08
    mida = 132
    while mida > 60 and tema.font(mida, 'negreta').getlength(titol) > W - 160 - 200:
        mida -= 2
    pill = f'LLIÇÓ {numero:02}'
    ample = tema.font(24, 'negreta').getlength(pill) + 48
    textos = [
        obj('intro:serie', 'text', x=160, y=402, text='PÍNDOLES DE WEB', mida=30, codi=True, pes='negreta',
            color=c['accent'], z=81, entra={'dx': 40, 'dy': 0}),
        obj('intro:numero:fons', 'rect', x=160, y=462, w=ample, h=48, radi=24, fons=c['accent'], z=81,
            corba='rebot', entra={'escala': .5, 'dy': 0}),
        obj('intro:numero', 'text', x=160 + ample / 2, y=486, text=pill, mida=24, pes='negreta',
            color=c['sobre_accent'], ancora='mm', z=82, corba='rebot', entra={'escala': .5, 'dy': 0}),
        obj('intro:titol', 'tecleja', x=156, y=540 + (132 - mida) * .6, text=titol, mida=mida, pes='negreta',
            color=c['text'], cursor=c['accent'], inici=1.75, cps=max(18, len(titol) / .8), z=81, entra={'dy': 0}),
        obj('intro:subtitol', 'text', x=160, y=720, text=subtitol, mida=38, color=c['secundari'], z=81,
            entra={'dx': 60, 'dy': 0}),
    ]
    return [(0, fix + codi, {'durada': 0}), (1.3, fix + codi + textos, {'escalonat': .12, 'escalonat_max': .5})]


def tipus(pintor):
    from PIL import ImageDraw

    def tecleja(im, o, t):
        """Text que s’escriu lletra a lletra, amb un cursor fi que parpelleja al final."""
        font = pintor.font(o)
        text = o['text']
        n = int(clamp((t - o['inici']) * o.get('cps', 16) / len(text)) * len(text))
        d = ImageDraw.Draw(im)
        d.text((o['x'], o['y']), text[:n], font=font, fill=pintor.color(o.get('color', 'text')))
        escrivint = 0 < n < len(text)
        if escrivint or (not o.get('sense_cursor') and t >= o['inici'] and int(t * 1.6) % 2 == 0):
            mida = o['mida']
            cx = o['x'] + font.getlength(text[:n]) + mida * .08
            d.rectangle((cx, o['y'] + mida * .1, cx + max(3, mida * .06), o['y'] + mida * 1.1),
                        fill=pintor.color(o.get('cursor', 'accent')))

    return {'tecleja': tecleja}
