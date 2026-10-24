"""Capçalera de la sèrie de Terminal: sintonia original i targeta amb seqüència d’arrencada.

La sintonia és diferent de les de Git i Docker: La menor, 120 pulsacions, un arpegi de
sintetitzador suau sobre un pad greu, cops de tecla durant l’arrencada i un acord final
amb un «bip» de terminal. Tot es genera aquí, sense samples.

La targeta és l’únic lloc de la sèrie amb els dos tocs de pantalla de fòsfor: ratlles
d’escaneig i tres línies d’arrencada («[  OK  ] …») que apareixen com si s’escrivissin.
Després entren el nom de la sèrie, el número, el títol (que s’escriu amb un cursor de
bloc) i el subtítol. Els tipus `escaneig` i `tecleja` són a vistes.py.
"""
from array import array
import math
import random
import sys
import wave

DURADA, SR = 4.5, 48000
CORXERA = 60 / 120 / 2
ARRENCADA = ('Carregant la shell', 'Muntant /home/ermessenda', 'Preparant la lliçó')


def _hz(midi):
    return 440 * 2 ** ((midi - 69) / 12)


def genera_sintonia(cami):
    esquerra, dreta = [0.0] * int(SR * DURADA), [0.0] * int(SR * DURADA)
    rng = random.Random(7)

    def afegeix(inici, durada, so, guany, pan=0):
        primer = round(inici * SR)
        for i in range(min(round(durada * SR), len(esquerra) - primer)):
            mostra = so(i / SR) * guany
            esquerra[primer + i] += mostra * math.sqrt((1 - pan) / 2)
            dreta[primer + i] += mostra * math.sqrt((1 + pan) / 2)

    def sintetitzador(midi, caiguda=6):
        f = _hz(midi)
        # Dues ones de serra suavitzades i una mica desafinades: so càlid de sintetitzador.
        def so(t):
            serra = sum(math.sin(2 * math.pi * k * f * d * t) / k for k in range(1, 6) for d in (1, 1.004)) / 2
            return serra * min(1, t / .006) * math.exp(-t * caiguda)
        return so

    def pad(midi):
        f = _hz(midi)
        return lambda t: (math.sin(2 * math.pi * f * t) + .3 * math.sin(2 * math.pi * 2 * f * t)) \
            * min(1, t / .6)

    # Cops de tecla mentre apareixen les línies d’arrencada.
    for inici in (.12, .2, .26, .35, .47, .55, .62, .7, .82, .9, .97, 1.06):
        afegeix(inici, .04, lambda t: (rng.random() * 2 - 1) * math.exp(-t * 160), .09, rng.uniform(-.3, .3))
    # Pad greu de La menor que s’obre durant la targeta.
    for nota, guany in ((45, .1), (52, .06), (57, .05)):
        afegeix(1.1, DURADA - 1.1, pad(nota), guany)
    # Arpegi a semicorxeres: La menor, Fa, Do, Sol.
    acords = [(69, 72, 76), (65, 69, 72), (67, 72, 76), (67, 71, 74)]
    for compas, acord in enumerate(acords):
        for k in range(4):
            inici = 1.25 + (compas * 4 + k) * CORXERA / 2
            nota = acord[k % 3] + (12 if k == 3 else 0)
            afegeix(inici, .3, sintetitzador(nota, 9), .05, -.3 + .2 * k)
    # Bombo suau a cada temps des que entra la targeta.
    for k in range(5):
        afegeix(1.25 + k * 2 * CORXERA, .25,
                lambda t: math.sin(2 * math.pi * (45 * t + 1.4 * (1 - math.exp(-t * 28)))) * math.exp(-t * 18), .28)
    # Acord final i el bip de la terminal.
    final = 1.25 + 8 * CORXERA
    for nota, guany in ((57, .07), (64, .05), (69, .05), (72, .04), (76, .04)):
        afegeix(final, DURADA - final, sintetitzador(nota, 1.6), guany)
    afegeix(final + .02, .18, lambda t: math.sin(2 * math.pi * 1760 * t) * min(1, t / .004) * math.exp(-t * 14), .07)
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
    fix = [obj('intro:fons', 'rect', x=0, y=0, w=W, h=H, radi=0, fons=c['terminal_fons'], z=80, entra={'dy': 0},
               surt={'opacitat': 0}, durada=.6),
           obj('intro:escaneig', 'escaneig', z=95, entra={'dy': 0}, surt={'opacitat': 0}, durada=.6)]
    arrencada = []
    linies = ARRENCADA[:-1] + (f'{ARRENCADA[-1]} {numero:02}',)
    for i, linia in enumerate(linies):
        estil = dict(z=81, entra={'dx': -12, 'dy': 0}, durada=.18)
        arrencada.append([obj(f'intro:ok{i}', 'text', x=160, y=130 + i * 48, text='[  OK  ]', mida=26, codi=True,
                              color=c['accent'], **estil),
                          obj(f'intro:arr{i}', 'text', x=160 + tema.font(26, codi=True).getlength('[  OK  ]  '),
                              y=130 + i * 48, text=linia, mida=26, codi=True, color=c['secundari'], **estil)])
    # Els títols llargs es redueixen fins que hi caben.
    mida = 132
    while mida > 60 and tema.font(mida, 'negreta').getlength(titol) > W - 160 - 200:
        mida -= 2
    pill = etiqueta or f'LLIÇÓ {numero:02}'
    ample = tema.font(24, 'negreta').getlength(pill) + 48
    textos = [
        obj('intro:serie', 'text', x=160, y=402, text='PÍNDOLES DE TERMINAL', mida=30, codi=True, pes='negreta',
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
    claus = [(0, fix, {'durada': 0})]
    for i in range(len(arrencada)):
        claus.append((.12 + i * .34, fix + sum(arrencada[:i + 1], []), {'escalonat': .08}))
    claus.append((1.3, fix + sum(arrencada, []) + textos, {'escalonat': .12, 'escalonat_max': .5}))
    if sortida is not None:
        claus.append((sortida, [], {'durada': .6}))
    return claus
