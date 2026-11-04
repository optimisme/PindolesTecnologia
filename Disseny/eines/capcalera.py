"""Capçalera de la sèrie de Disseny: sintonia original i una paleta que es compon.

La sintonia és pròpia de la sèrie: Fa major, un arpegi de campanetes que
puja sobre un pad càlid i un acord final. Tot es genera aquí, sense samples. A la targeta,
cinc mostres de color cauen una darrere l’altra, com una paleta que es compon, abans del nom
de la sèrie, el número, el títol i el subtítol.
"""
from array import array
import math
import wave

DURADA, SR = 4.5, 48000
PAS = .25                     # entre dues mostres de la paleta (i dues notes)
PALETA = ('accent', 'avis', 'en_marxa', 'destacat', 'text')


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

    def campaneta(midi):
        f = _hz(midi)
        return lambda t: (math.sin(2 * math.pi * f * t) + .3 * math.sin(2 * math.pi * 2.76 * f * t) * math.exp(-t * 12)) \
            * min(1, t / .002) * math.exp(-t * 3.5)

    def pad(midi):
        f = _hz(midi)
        return lambda t: (math.sin(2 * math.pi * f * t) + .2 * math.sin(2 * math.pi * 2 * f * t)) * min(1, t / .9)

    for nota, guany in ((41, .1), (48, .06), (57, .04)):
        afegeix(.3, DURADA - .3, pad(nota), guany)
    # Una nota per cada mostra de la paleta, i després l’acord.
    for k, nota in enumerate((65, 69, 72, 76, 77)):
        afegeix(.15 + k * PAS, 1.2, campaneta(nota + 12), .11, -.4 + .2 * k)
    final = 1.4
    for nota, guany in ((53, .08), (60, .07), (65, .07), (69, .06), (72, .05)):
        afegeix(final, DURADA - final, campaneta(nota + 12), guany * 1.4)
    pic = max(max(abs(v) for v in esquerra), max(abs(v) for v in dreta))
    escala = .7 / max(pic, .001)
    mostres = array('h')
    for i, (l, r) in enumerate(zip(esquerra, dreta)):
        t = i / SR
        fosa = min(1, t / .01) * max(0.0, min(1.0, (DURADA - .02 - t) / .5))
        mostres.extend((round(l * escala * fosa * 32767), round(r * escala * fosa * 32767)))
    with wave.open(str(cami), 'wb') as f:
        f.setparams((2, 2, SR, 0, 'NONE', 'not compressed'))
        f.writeframes(mostres.tobytes())


def targeta(tema, numero, titol, subtitol):
    """Claus de la targeta (temps, objectes, opcions)."""
    from motor.animacio import obj
    W, H = tema.mida
    c = tema.colors
    fix = [obj('intro:fons', 'rect', x=0, y=0, w=W, h=H, radi=0, fons=c['fons'], z=80, entra={'dy': 0}, durada=.6)]
    mostres = [[obj(f'intro:m{i}', 'rect', x=160 + i * 112, y=170, w=88, h=88, radi=20, fons=c[color], z=81,
                    ombra=True, corba='rebot', entra={'escala': .6, 'dy': -60})]
               for i, color in enumerate(PALETA)]
    mida = 132
    while mida > 60 and tema.font(mida, 'negreta').getlength(titol) > W - 160 - 200:
        mida -= 2
    pill = f'LLIÇÓ {numero:02}'
    ample = tema.font(24, 'negreta').getlength(pill) + 48
    textos = [
        obj('intro:serie', 'text', x=160, y=372, text='PÍNDOLES DE DISSENY', mida=30, pes='negreta',
            color=c['accent'], z=81, entra={'dx': 40, 'dy': 0}),
        obj('intro:numero:fons', 'rect', x=160, y=432, w=ample, h=48, radi=24, fons=c['accent'], z=81,
            corba='rebot', entra={'escala': .5, 'dy': 0}),
        obj('intro:numero', 'text', x=160 + ample / 2, y=456, text=pill, mida=24, pes='negreta',
            color=c['sobre_accent'], ancora='mm', z=82, corba='rebot', entra={'escala': .5, 'dy': 0}),
        obj('intro:titol', 'text', x=156, y=510 + (132 - mida) * .6, text=titol, mida=mida, pes='negreta',
            color=c['text'], z=81, entra={'dx': 30, 'dy': 0}),
        obj('intro:subtitol', 'text', x=160, y=690, text=subtitol, mida=38, color=c['secundari'], z=81,
            entra={'dx': 60, 'dy': 0}),
    ]
    claus = [(0, fix, {'durada': 0})]
    for i in range(len(mostres)):
        claus.append((.12 + i * PAS, fix + sum(mostres[:i + 1], []), {'escalonat': .05}))
    claus.append((1.4, fix + sum(mostres, []) + textos, {'escalonat': .12, 'escalonat_max': .5}))
    return claus
