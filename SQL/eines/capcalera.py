"""Capçalera de la sèrie d’SQL: sintonia original i targeta en forma de fitxa de biblioteca.

La sintonia és diferent de les de Git, Docker i Terminal: Re major, 120 pulsacions, un
arpegi de marimba sobre un pad suau i, al final, una campaneta. Tot es genera aquí, sense
samples.

La targeta és una fitxa de biblioteca, com les de l’exemple de la sèrie: ratlles
horitzontals i el marge vermell. A dalt s’escriu la consulta que «busca» la lliçó i,
després, entren el nom de la sèrie, el número, el títol (que s’escriu amb un cursor de
bloc) i el subtítol. Els tipus `fitxa` i `tecleja` són a vistes.py.
"""
from array import array
import math
import sys
import wave

DURADA, SR = 4.5, 48000
CORXERA = 60 / 120 / 2


def _hz(midi):
    return 440 * 2 ** ((midi - 69) / 12)


def genera_sintonia(cami):
    esquerra, dreta = [0.0] * int(SR * DURADA), [0.0] * int(SR * DURADA)

    def afegeix(inici, durada, so, guany, pan=0):
        primer = round(inici * SR)
        for i in range(min(round(durada * SR), len(esquerra) - primer)):
            mostra = so(i / SR) * guany
            esquerra[primer + i] += mostra * math.sqrt((1 - pan) / 2)
            dreta[primer + i] += mostra * math.sqrt((1 + pan) / 2)

    def marimba(midi, caiguda=9):
        f = _hz(midi)
        # Fonamental i el parcial de quatre vegades la freqüència, que s’apaga de seguida: fusta.
        return lambda t: (math.sin(2 * math.pi * f * t) + .35 * math.sin(2 * math.pi * 4 * f * t) * math.exp(-t * 40)) \
            * min(1, t / .003) * math.exp(-t * caiguda)

    def pad(midi):
        f = _hz(midi)
        return lambda t: (math.sin(2 * math.pi * f * t) + .25 * math.sin(2 * math.pi * 2.002 * f * t)) \
            * min(1, t / .8)

    def campaneta(midi):
        f = _hz(midi)
        # Parcials no harmònics d’una campana petita.
        return lambda t: sum(a * math.sin(2 * math.pi * f * r * t) for r, a in ((1, 1), (2.76, .4), (5.4, .2))) \
            * min(1, t / .002) * math.exp(-t * 3.2)

    # Les tecles de la consulta, molt suaus.
    for k in range(10):
        afegeix(.15 + k * .085, .03, lambda t: math.sin(2 * math.pi * 2400 * t) * math.exp(-t * 300), .04,
                -.2 + .04 * k)
    # Pad de Re major que s’obre durant la targeta.
    for nota, guany in ((50, .08), (57, .05), (62, .04)):
        afegeix(1.0, DURADA - 1.0, pad(nota), guany)
    # Arpegi a semicorxeres: Re, La, Si menor, Sol.
    acords = [(74, 78, 81), (73, 76, 81), (74, 78, 83), (71, 74, 79)]
    for compas, acord in enumerate(acords):
        for k in range(4):
            inici = 1.25 + (compas * 4 + k) * CORXERA / 2
            nota = acord[k % 3] + (12 if k == 3 else 0)
            afegeix(inici, .5, marimba(nota), .09, -.3 + .2 * k)
    # Contrabaix pizzicato a cada temps.
    for k, nota in enumerate((38, 38, 45, 47, 43)):
        afegeix(1.25 + k * 2 * CORXERA, .5, marimba(nota, 6), .16)
    # Acord final i la campaneta.
    final = 1.25 + 8 * CORXERA
    for nota, guany in ((50, .06), (62, .05), (66, .04), (69, .04)):
        afegeix(final, DURADA - final, marimba(nota, 1.4), guany)
    afegeix(final + .03, DURADA - final - .03, campaneta(93), .06)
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
    fix = [obj('intro:fons', 'rect', x=0, y=0, w=W, h=H, radi=0, fons=c['panell'], z=80, entra={'dy': 0},
               surt={'opacitat': 0}, durada=.6),
           obj('intro:fitxa', 'fitxa', y0=246, pas=64, marge=110, ratlla=c['vora'], marge_color=c['error'] + '88',
               z=80.5, entra={'dy': 0}, surt={'opacitat': 0}, durada=.6)]
    consulta = f'SELECT title FROM lessons WHERE id = {numero};'
    pregunta = [obj('intro:prompt', 'text', x=160, y=118, text='sqlite>', mida=28, codi=True, color=c['accent'], z=81,
                    entra={'dy': 0}, durada=.2),
                obj('intro:consulta', 'tecleja', x=160 + tema.font(28, codi=True).getlength('sqlite> '), y=118,
                    text=consulta, mida=28, codi=True, color=c['secundari'], cursor=c['accent'], inici=.15,
                    cps=len(consulta) / .95, amb_cursor=False, z=81, entra={'dy': 0})]
    # Els títols llargs es redueixen fins que hi caben.
    mida = 132
    while mida > 60 and tema.font(mida, 'negreta').getlength(titol) > W - 160 - 200:
        mida -= 2
    pill = etiqueta or f'LLIÇÓ {numero:02}'
    ample = tema.font(24, 'negreta').getlength(pill) + 48
    textos = [
        obj('intro:serie', 'text', x=160, y=402, text='PÍNDOLES D’SQL', mida=30, codi=True, pes='negreta',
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
    claus = [(0, fix, {'durada': 0}), (.1, fix + pregunta, {'durada': .2})]
    claus.append((1.3, fix + pregunta + textos, {'escalonat': .12, 'escalonat_max': .5}))
    if sortida is not None:
        claus.append((sortida, [], {'durada': .6}))
    return claus
