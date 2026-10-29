"""Capçalera de la sèrie de Xarxes: sintonia original i targeta amb una petita xarxa.

La sintonia és diferent de les de Docker, Terminal i SSH: Re major, 120 pulsacions, un
«ping» de sonar (una nota sinusoidal amb eco) a cada salt d’un paquet, un baix que camina
i un arpegi de marimba que puja. Dura 4 s i acaba amb un acord obert. Tot es genera aquí,
sense samples.

A la targeta, tres màquines (laptop, router i server) entren una darrere l’altra, unides
per dos enllaços; un paquet salta del laptop al router i del router al server, i a cada
salt sona el ping. Mentrestant entren el nom de la sèrie, el número, el títol (que
s’escriu amb un cursor de bloc) i el subtítol.
"""
from array import array
import math
import sys
import wave

DURADA, SR = 4.0, 48000
TEMPS = 60 / 120
SALTS = (.7, 1.2, 1.7, 2.2)        # quan arriba el paquet a cada màquina (anada i tornada)


def _hz(midi):
    return 440 * 2 ** ((midi - 69) / 12)


def genera_sintonia(cami):
    n = int(SR * DURADA)
    esquerra, dreta = [0.0] * n, [0.0] * n

    def afegeix(inici, durada, so, guany, pan=0):
        primer = round(inici * SR)
        for i in range(min(round(durada * SR), n - primer)):
            mostra = so(i / SR) * guany
            esquerra[primer + i] += mostra * math.sqrt((1 - pan) / 2)
            dreta[primer + i] += mostra * math.sqrt((1 + pan) / 2)

    def ping(midi):
        f = _hz(midi)
        # Sonar: sinusoide pura amb un atac ràpid i una cua llarga.
        return lambda t: math.sin(2 * math.pi * f * t) * min(1, t / .004) * math.exp(-t * 5)

    def marimba(midi):
        f = _hz(midi)
        return lambda t: (math.sin(2 * math.pi * f * t) + .35 * math.sin(2 * math.pi * 4 * f * t)
                          * math.exp(-t * 30)) * min(1, t / .002) * math.exp(-t * 9)

    def baix(midi):
        f = _hz(midi)
        return lambda t: (math.sin(2 * math.pi * f * t) + .3 * math.sin(4 * math.pi * f * t)) \
            * min(1, t / .01) * math.exp(-t * 4)

    # Un ping a cada salt del paquet, d’esquerra a dreta, i el seu eco més fluix.
    for k, t in enumerate(SALTS):
        pan = (-.7, 0, .7, 0)[k]
        nota = (86, 90, 93, 98)[k]
        afegeix(t, .9, ping(nota), .09, pan)
        afegeix(t + .18, .7, ping(nota), .03, -pan)
    # Baix que camina: Re, Fa#, Sol, La.
    for k, arrel in enumerate((38, 42, 43, 45, 38, 42, 43, 45)):
        afegeix(.5 + k * TEMPS / 2, TEMPS / 2 * .95, baix(arrel), .2)
    # Arpegi de marimba que puja a corxeres, alternant els costats.
    arpegi = [62, 66, 69, 74, 66, 69, 74, 78, 67, 71, 74, 79, 69, 73, 76, 81]
    for k, nota in enumerate(arpegi):
        afegeix(.5 + k * TEMPS / 4, .35, marimba(nota), .05, -.5 if k % 2 == 0 else .5)
    # Acord final obert de Re major.
    for nota, guany in ((38, .12), (50, .06), (57, .05), (62, .05), (66, .04), (69, .035), (74, .03)):
        afegeix(2.55, DURADA - 2.55, marimba(nota) if nota > 50 else baix(nota), guany * 1.4)
    afegeix(2.55, 1.2, ping(98), .06)
    pic = max(max(abs(v) for v in esquerra), max(abs(v) for v in dreta))
    escala = .7 / max(pic, .001)
    mostres = array('h')
    for i, (l, r) in enumerate(zip(esquerra, dreta)):
        t = i / SR
        fosa = min(1, t / .01) * max(0.0, min(1.0, (DURADA - .02 - t) / .45))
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
    fix = [obj('intro:fons', 'rect', x=0, y=0, w=W, h=H, radi=0, fons=c['fons'], z=80, entra={'dy': 0},
               surt={'opacitat': 0}, durada=.6)]
    # Tres màquines a dalt, d’esquerra a dreta, i els enllaços entre elles.
    mw, mh, my = 300, 110, 130
    xs = [160, (W - mw) / 2, W - 160 - mw]
    cy = my + mh / 2
    maquines, enllacos = [], []
    for k, (nom, x) in enumerate(zip(('laptop', 'router', 'server'), xs)):
        estil = dict(z=81, corba='rebot', durada=.6, retard=k * .18, entra={'dy': 40, 'escala': .8})
        maquines += [
            obj(f'intro:{nom}', 'rect', x=x, y=my, w=mw, h=mh, radi=20, fons=c[f'{nom}_suau'], vora=c[nom], gruix=3,
                **estil),
            obj(f'intro:{nom}:punt', 'punt', x=x + 40, y=cy, r=10, color=c[nom], **{**estil, 'z': 82}),
            obj(f'intro:{nom}:nom', 'text', x=x + 66, y=cy, text=nom, mida=40, codi=True, pes='negreta',
                color=c[nom], ancora='lm', **{**estil, 'z': 82}),
        ]
    for k in range(2):
        x1, x2 = xs[k] + mw + 12, xs[k + 1] - 12
        enllacos.append(obj(f'intro:enllac{k}', 'linia', x1=x1, y1=cy, x2=x2, y2=cy, color=c['vora_forta'], gruix=4,
                            z=81, entra={'dy': 0}))
    # El paquet: salta laptop → router → server i torna, i a cada arribada sona el ping.
    punts = [(xs[0] + mw / 2, cy), (xs[1] + mw / 2, cy), (xs[2] + mw / 2, cy), (xs[1] + mw / 2, cy),
             (xs[0] + mw / 2, cy)]
    paquet = [obj('intro:paquet', 'paquet', punts=punts, parades=[1, 2, 3], des_de=.2, velocitat=1300, pausa=.12,
                  text='',
                  color=c['accent'], z=83, entra={'dy': 0}, durada=0, queda=False)]
    mida = 132
    while mida > 60 and tema.font(mida, 'negreta').getlength(titol) > W - 160 - 200:
        mida -= 2
    pill = etiqueta or f'LLIÇÓ {numero:02}'
    ample = tema.font(24, 'negreta').getlength(pill) + 48
    textos = [
        obj('intro:serie', 'text', x=160, y=402, text='PÍNDOLES DE XARXES', mida=30, codi=True, pes='negreta',
            color=c['accent'], z=81, entra={'dx': 40, 'dy': 0}),
        obj('intro:numero:fons', 'rect', x=160, y=462, w=ample, h=48, radi=24, fons=c['accent'], z=81,
            corba='rebot', entra={'escala': .5, 'dy': 0}),
        obj('intro:numero', 'text', x=160 + ample / 2, y=486, text=pill, mida=24, pes='negreta',
            color=c['sobre_accent'], ancora='mm', z=82, corba='rebot', entra={'escala': .5, 'dy': 0}),
        obj('intro:titol', 'tecleja', x=156, y=540 + (132 - mida) * .6, text=titol, mida=mida, pes='negreta',
            color=c['text'], cursor=c['accent'], inici=1.5, cps=max(18, len(titol) / .8), z=81,
            entra={'dy': 0}),
        obj('intro:subtitol', 'text', x=160, y=720, text=subtitol, mida=38, color=c['secundari'], z=81,
            entra={'dx': 60, 'dy': 0}),
    ]
    claus = [(0, fix, {'durada': 0}),
             (.05, fix + maquines + enllacos + paquet, {'escalonat': .04}),
             (1.1, fix + maquines + enllacos + paquet + textos, {'escalonat': .12, 'escalonat_max': .5})]
    if sortida is not None:
        claus.append((sortida, [], {'durada': .6}))
    return claus
