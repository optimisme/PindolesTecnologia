"""Capçalera de la sèrie de Docker: sintonia alegre original i targeta animada amb el títol.

La sintonia és diferent de la de Git: Fa major, 140 pulsacions, marimba sintetitzada,
acords en contratemps, palmes i un acord final brillant. Tot es genera aquí, sense samples.
La targeta es construeix amb objectes de motor/animacio.py: tres contenidors cauen i
s’apilen amb un petit rebot, i després entren el número, el títol i el subtítol.
"""
from array import array
import math
import random
import sys
import wave

DURADA, SR = 4.5, 48000
CORXERA = 60 / 140 / 2


def _hz(midi):
    return 440 * 2 ** ((midi - 69) / 12)


def genera_sintonia(cami):
    esquerra, dreta = [0.0] * int(SR * DURADA), [0.0] * int(SR * DURADA)
    rng = random.Random(5)

    def afegeix(inici, durada, so, guany, pan=0):
        primer = round(inici * SR)
        for i in range(min(round(durada * SR), len(esquerra) - primer)):
            mostra = so(i / SR) * guany
            esquerra[primer + i] += mostra * math.sqrt((1 - pan) / 2)
            dreta[primer + i] += mostra * math.sqrt((1 + pan) / 2)

    def marimba(midi):
        f = _hz(midi)
        return lambda t: (math.sin(2 * math.pi * f * t) + .35 * math.sin(2 * math.pi * 4 * f * t) * math.exp(-t * 40)) \
            * min(1, t / .003) * math.exp(-t * 7)

    def campana(midi):
        f = _hz(midi)
        return lambda t: math.sin(2 * math.pi * f * t + 1.1 * math.exp(-t * 3) * math.sin(2 * math.pi * 3.5 * f * t)) \
            * min(1, t / .004) * math.exp(-t * 2.2)

    # Melodia (corxera, nota). L’última nota és l’acord final.
    melodia = [(0, 72), (1, 77), (2, 81), (3, 84), (4, 81), (6, 84), (7, 86), (8, 84), (9, 82), (10, 81),
               (11, 79), (12, 81), (13, 84), (14, 86), (15, 88)]
    for i, (c, nota) in enumerate(melodia):
        afegeix(c * CORXERA, .5, marimba(nota), .26, .2 if i % 2 else -.2)
    # Acords en contratemps: Fa, Si bemoll, Sol menor, Do.
    acords = [(65, 69, 72), (65, 70, 74), (67, 70, 74), (64, 67, 72)]
    for compas, acord in enumerate(acords):
        for c in (1, 3):
            inici = (compas * 4 + c) * CORXERA
            for nota in acord:
                afegeix(inici, .16, lambda t, f=_hz(nota - 12): math.sin(2 * math.pi * f * t) * math.exp(-t * 22), .07)
    # Baix que salta d’octava a cada temps.
    for compas, arrel in enumerate((41, 46, 43, 48)):
        for temps in range(2):
            nota = arrel + 12 * temps
            afegeix((compas * 4 + temps * 2) * CORXERA, .3,
                    lambda t, f=_hz(nota): math.sin(2 * math.pi * f * t) * min(1, t / .01) * math.exp(-t * 8), .22)
    # Percussió: cops de bombo, palmes al contratemps i un shaker suau.
    for c in (0, 4, 8, 12, 16):
        afegeix(c * CORXERA, .2, lambda t: math.sin(2 * math.pi * (50 * t + 1.2 * (1 - math.exp(-t * 30)))) * math.exp(-t * 22), .3)
    for c in (2, 6, 10, 14):
        for eco in (0, .011, .023):
            afegeix(c * CORXERA + eco, .12, lambda t: (rng.random() * 2 - 1) * math.exp(-t * 45), .07)
    for c in range(16):
        afegeix(c * CORXERA + .02, .05, lambda t: (rng.random() * 2 - 1) * math.exp(-t * 90), .025, .4)
    # Pujada ràpida i acord final de campanes en Fa major.
    for i, nota in enumerate((72, 76, 79, 84, 88, 91)):
        afegeix(15.5 * CORXERA + i * .03, .3, marimba(nota), .08, -.4 + i * .16)
    final = 16 * CORXERA
    for nota, guany in ((53, .2), (65, .14), (69, .12), (72, .12), (77, .1), (89, .06)):
        afegeix(final, DURADA - final, campana(nota), guany)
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


def targeta(tema, numero, titol, subtitol, sortida=None, etiqueta=None):
    """Claus de la targeta (temps, objectes, opcions). `sortida` és quan es dissol.

    `etiqueta` substitueix «LLIÇÓ NN» a la pastilla (per exemple, «RESUM»).
    """
    from motor.animacio import obj
    W, H = tema.mida
    c = tema.colors
    fons = obj('intro:fons', 'rect', x=0, y=0, w=W, h=H, radi=0, fons=c['accent'], z=80, entra={'dy': 0},
               surt={'opacitat': 0}, durada=.6)
    caixes = []
    # Tres contenidors que cauen i s’apilen (blau clar, verd i taronja) amb rebot.
    for i, (color, x, y) in enumerate((('#FFFFFF', 300, 560), ('en_marxa', 520, 560), ('avis', 410, 410))):
        caixes.append(obj(f'intro:caixa{i}', 'rect', x=x, y=y, w=200, h=130, radi=18, fons=c.get(color, color),
                          z=81, corba='rebot', durada=.7, grup=f'caixa{i}', entra={'dy': -420, 'escala': 1, 'opacitat': 1}))
        for j in range(4):
            caixes.append(obj(f'intro:caixa{i}:ratlla{j}', 'rect', x=x + 28 + j * 40, y=y + 28, w=16, h=74, radi=8,
                              fons=c['accent_suau'] if color == '#FFFFFF' else '#FFFFFF44', z=82, corba='rebot', durada=.7,
                              grup=f'caixa{i}', entra={'dy': -420, 'escala': 1, 'opacitat': 1}))
    # Els títols llargs es redueixen fins que hi caben.
    mida = 124
    while mida > 60 and tema.font(mida, 'negreta').getlength(titol) > W - 836 - 96:
        mida -= 2
    textos = [
        obj('intro:serie', 'text', x=840, y=380, text='PÍNDOLES DE DOCKER', mida=30, pes='negreta',
            color='#D6E3FD', z=81, entra={'dx': 40, 'dy': 0}),
        obj('intro:numero:fons', 'rect', x=840, y=436, w=176, h=48, radi=24, fons='#FFFFFF', z=81,
            corba='rebot', entra={'escala': .5, 'dy': 0}),
        obj('intro:numero', 'text', x=928, y=460, text=etiqueta or f'LLIÇÓ {numero:02}', mida=24, pes='negreta',
            color=c['accent'], ancora='mm', z=82, corba='rebot', entra={'escala': .5, 'dy': 0}),
        obj('intro:titol', 'text', x=836, y=510 + (124 - mida) * .6, text=titol, mida=mida, pes='negreta', color='#FFFFFF', z=81,
            corba='rebot', entra={'dx': 60, 'dy': 0}),
        obj('intro:subtitol', 'text', x=840, y=666, text=subtitol, mida=36, color='#E6EEFE', z=81,
            entra={'dx': 60, 'dy': 0}),
    ]
    claus = [(0, [fons], {'durada': 0}),
             (.12, [fons] + caixes, {'escalonat': .3, 'escalonat_max': .6}),
             (1.25, [fons] + caixes + textos, {'escalonat': .14, 'escalonat_max': .6})]
    if sortida is not None:
        claus.append((sortida, [], {'durada': .6}))
    return claus
