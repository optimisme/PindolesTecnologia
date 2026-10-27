"""Capçalera de la sèrie d’SSH: sintonia original i targeta amb dues màquines que es connecten.

La sintonia és diferent de les de Docker i Terminal: Mi menor, 110 pulsacions, un baix
que batega a corxeres, notes curtes que salten d’un costat a l’altre de l’estèreo (com els
missatges entre màquines), un pad i, al final, el clic d’un cadenat i un acord. Tot es
genera aquí, sense samples.

A la targeta, el laptop entra per l’esquerra i el server per la dreta; entre ells viatgen
uns quants punts, el camí es tanca en un tub i un cadenat hi fa clic. Mentrestant entren el
nom de la sèrie, el número, el títol (que s’escriu amb un cursor de bloc) i el subtítol.
"""
from array import array
import math
import random
import sys
import wave

DURADA, SR = 4.5, 48000
CORXERA = 60 / 110 / 2
CLIC = 1.25 + 8 * CORXERA          # quan es tanca el cadenat


def _hz(midi):
    return 440 * 2 ** ((midi - 69) / 12)


def genera_sintonia(cami):
    esquerra, dreta = [0.0] * int(SR * DURADA), [0.0] * int(SR * DURADA)
    rng = random.Random(22)

    def afegeix(inici, durada, so, guany, pan=0):
        primer = round(inici * SR)
        for i in range(min(round(durada * SR), len(esquerra) - primer)):
            mostra = so(i / SR) * guany
            esquerra[primer + i] += mostra * math.sqrt((1 - pan) / 2)
            dreta[primer + i] += mostra * math.sqrt((1 + pan) / 2)

    def pinçat(midi, caiguda=10):
        f = _hz(midi)
        # Una ona triangular amb un harmònic: so curt i net, com una corda pinçada.
        def so(t):
            fase = (f * t) % 1
            tri = 4 * abs(fase - .5) - 1
            return (tri + .3 * math.sin(4 * math.pi * f * t)) * min(1, t / .003) * math.exp(-t * caiguda)
        return so

    def baix(midi):
        f = _hz(midi)
        return lambda t: (math.sin(2 * math.pi * f * t) + .25 * math.sin(4 * math.pi * f * t)) \
            * min(1, t / .01) * math.exp(-t * 7)

    def pad(midi):
        f = _hz(midi)
        return lambda t: (math.sin(2 * math.pi * f * t) + .2 * math.sin(2 * math.pi * 3 * f * t)) * min(1, t / .8)

    # Els punts que viatgen mentre entren les màquines: notes que salten d’esquerra a dreta.
    for k, inici in enumerate((.35, .5, .65, .8, .95, 1.1)):
        afegeix(inici, .2, pinçat((76, 79, 83)[k % 3], 16), .045, -.8 if k % 2 == 0 else .8)
    # Baix a corxeres: Mi, Do, Sol, Re.
    arrels = [40, 36, 43, 38]
    for compas, arrel in enumerate(arrels):
        for k in range(2):
            afegeix(1.25 + (compas * 2 + k) * CORXERA, CORXERA * .95, baix(arrel), .22)
    # Pad de Mi menor que s’obre sota la targeta.
    for nota, guany in ((52, .05), (55, .04), (59, .035)):
        afegeix(1.2, DURADA - 1.2, pad(nota), guany)
    # Melodia a semicorxeres, alternant els costats.
    acords = [(64, 67, 71), (60, 64, 67), (67, 71, 74), (62, 66, 69)]
    for compas, acord in enumerate(acords):
        for k in range(4):
            inici = 1.25 + (compas * 4 + k) * CORXERA / 2
            nota = acord[k % 3] + 12
            afegeix(inici, .25, pinçat(nota, 12), .04, -.6 if k % 2 == 0 else .6)
    # El clic del cadenat: un cop de soroll molt curt i un tic agut.
    afegeix(CLIC, .03, lambda t: (rng.random() * 2 - 1) * math.exp(-t * 300), .25)
    afegeix(CLIC + .01, .06, lambda t: math.sin(2 * math.pi * 2600 * t) * math.exp(-t * 90), .08)
    # Acord final de Mi menor.
    for nota, guany in ((40, .12), (52, .06), (59, .05), (64, .05), (67, .04), (71, .035)):
        afegeix(CLIC + .02, DURADA - CLIC, pinçat(nota, 1.4), guany)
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
    """Claus de la targeta (temps, objectes, opcions). `sortida` és quan es dissol."""
    from motor.animacio import obj
    W, H = tema.mida
    c = tema.colors
    fix = [obj('intro:fons', 'rect', x=0, y=0, w=W, h=H, radi=0, fons=c['terminal_fons'], z=80, entra={'dy': 0},
               surt={'opacitat': 0}, durada=.6)]
    # Les dues màquines, a dalt: el laptop entra per l’esquerra i el server per la dreta.
    mw, mh, my = 300, 120, 120
    lx, sx = 160, W - 160 - mw
    maquines = []
    for nom, x, dx in (('laptop', lx, -260), ('server', sx, 260)):
        estil = dict(z=81, corba='rebot', durada=.7, entra={'dx': dx, 'dy': 0})
        maquines += [
            obj(f'intro:{nom}', 'rect', x=x, y=my, w=mw, h=mh, radi=18, fons=c[f'{nom}_suau'], vora=c[nom], gruix=3,
                **estil),
            obj(f'intro:{nom}:punt', 'punt', x=x + 40, y=my + mh / 2, r=10, color=c[nom], **{**estil, 'z': 82}),
            obj(f'intro:{nom}:nom', 'text', x=x + 66, y=my + mh / 2, text=nom, mida=40, codi=True, pes='negreta',
                color=c[nom], ancora='lm', **{**estil, 'z': 82}),
        ]
    x1, x2, cy = lx + mw + 16, sx - 16, my + mh / 2
    punts = [obj('intro:anada', 'flux', x1=x1, y1=cy - 14, x2=x2, y2=cy - 14, des_de=.55, periode=.9, continu=True,
                 color=c['laptop'], guia=c['vora'], z=82, entra={'dy': 0}),
             obj('intro:tornada', 'flux', x1=x2, y1=cy + 14, x2=x1, y2=cy + 14, des_de=.8, periode=.9, continu=True,
                 color=c['server'], guia=c['vora'], z=82, entra={'dy': 0})]
    tub = [obj('intro:tub', 'rect', x=x1 - 8, y=cy - 26, w=x2 - x1 + 16, h=52, radi=26, fons=c['accent_suau'],
               vora=c['accent'], gruix=3, z=81, corba='rebot', durada=.5, entra={'escala': .5, 'dy': 0}),
           obj('intro:cadenat', 'cadenat', x=(x1 + x2) / 2, y=cy - 4, mida=40, color=c['accent'], z=83,
               corba='rebot', durada=.45, entra={'escala': .2, 'dy': -30})]
    mida = 132
    while mida > 60 and tema.font(mida, 'negreta').getlength(titol) > W - 160 - 200:
        mida -= 2
    pill = etiqueta or f'LLIÇÓ {numero:02}'
    ample = tema.font(24, 'negreta').getlength(pill) + 48
    textos = [
        obj('intro:serie', 'text', x=160, y=402, text='PÍNDOLES D’SSH', mida=30, codi=True, pes='negreta',
            color=c['accent'], z=81, entra={'dx': 40, 'dy': 0}),
        obj('intro:numero:fons', 'rect', x=160, y=462, w=ample, h=48, radi=24, fons=c['accent'], z=81,
            corba='rebot', entra={'escala': .5, 'dy': 0}),
        obj('intro:numero', 'text', x=160 + ample / 2, y=486, text=pill, mida=24, pes='negreta',
            color=c['sobre_accent'], ancora='mm', z=82, corba='rebot', entra={'escala': .5, 'dy': 0}),
        obj('intro:titol', 'tecleja', x=156, y=540 + (132 - mida) * .6, text=titol, mida=mida, pes='negreta',
            color=c['text'], cursor=c['accent'], inici=1.75, cps=max(18, len(titol) / .8), z=81,
            entra={'dy': 0}),
        obj('intro:subtitol', 'text', x=160, y=720, text=subtitol, mida=38, color=c['secundari'], z=81,
            entra={'dx': 60, 'dy': 0}),
    ]
    claus = [(0, fix, {'durada': 0}),
             (.1, fix + maquines, {'escalonat': .05}),
             (.55, fix + maquines + punts, {}),
             (1.3, fix + maquines + punts + textos, {'escalonat': .12, 'escalonat_max': .5}),
             (CLIC - .3, fix + maquines + tub + textos, {'durada': .35})]
    if sortida is not None:
        claus.append((sortida, [], {'durada': .6}))
    return claus
