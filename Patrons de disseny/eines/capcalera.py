"""Capçalera de la sèrie de Patrons de disseny: sintonia original i un plànol que es connecta.

La sintonia és pròpia de la sèrie: Re menor, 100 pulsacions, tres notes de marimba que es
repeteixen com un patró i un acord final. Tot es genera aquí, sense samples. A la targeta,
tres caixes es connecten amb fletxes abans del nom de la sèrie, el número, el títol i el subtítol.
"""
from array import array
import math
import wave

DURADA, SR = 4.5, 48000
TEMPS = 60 / 100 / 2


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

    def marimba(midi):
        f = _hz(midi)
        return lambda t: (math.sin(2 * math.pi * f * t) + .35 * math.sin(2 * math.pi * 4 * f * t) * math.exp(-t * 30)) \
            * min(1, t / .003) * math.exp(-t * 5)

    def pad(midi):
        f = _hz(midi)
        return lambda t: (math.sin(2 * math.pi * f * t) + .25 * math.sin(2 * math.pi * 1.5 * f * t)) * min(1, t / .8)

    for nota, guany in ((38, .1), (45, .06), (53, .04)):
        afegeix(.4, DURADA - .4, pad(nota), guany)
    motiu = (62, 65, 69)
    for repeticio, salt in enumerate((0, 0, -2, 3)):
        for k, nota in enumerate(motiu):
            afegeix(.5 + (repeticio * 3 + k) * TEMPS, .9, marimba(nota + salt + 12), .1, -.3 + .3 * k)
    final = .5 + 12 * TEMPS
    for nota, guany in ((50, .09), (57, .07), (62, .07), (65, .06), (69, .05)):
        afegeix(final, DURADA - final, marimba(nota), guany * 1.6)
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
    fix = [obj('intro:fons', 'rect', x=0, y=0, w=W, h=H, radi=0, fons=c['terminal_fons'], z=80, entra={'dy': 0}, durada=.6)]
    plano = []
    for i, (nom, x) in enumerate((('Problema', 160), ('Patró', 520), ('Solució', 880))):
        plano.append([obj(f'intro:c{i}', 'rect', x=x, y=150, w=240, h=92, radi=14, fons=c['panell_alt'], vora=c['accent'], gruix=2, z=81,
                          corba='rebot', entra={'escala': .7, 'dy': 0}),
                      obj(f'intro:t{i}', 'text', x=x + 120, y=196, text=nom, mida=30, pes='negreta', color=c['text'], ancora='mm', z=82,
                          corba='rebot', entra={'escala': .7, 'dy': 0})]
                     + ([obj(f'intro:f{i}', 'linia', x1=x - 112, y1=196, x2=x - 8, y2=196, color=c['accent'], gruix=4, fletxa=True, z=81,
                             entra={'dy': 0})] if i else []))
    mida = 120
    while mida > 60 and tema.font(mida, 'negreta').getlength(titol) > W - 320:
        mida -= 2
    pill = f'LLIÇÓ {numero:02}'
    ample = tema.font(24, 'negreta').getlength(pill) + 48
    textos = [
        obj('intro:serie', 'text', x=160, y=372, text='PÍNDOLES DE PATRONS DE DISSENY', mida=30, codi=True, pes='negreta',
            color=c['accent'], z=81, entra={'dx': 40, 'dy': 0}),
        obj('intro:numero:fons', 'rect', x=160, y=432, w=ample, h=48, radi=24, fons=c['accent'], z=81, corba='rebot', entra={'escala': .5, 'dy': 0}),
        obj('intro:numero', 'text', x=160 + ample / 2, y=456, text=pill, mida=24, pes='negreta', color=c['sobre_accent'], ancora='mm', z=82,
            corba='rebot', entra={'escala': .5, 'dy': 0}),
        obj('intro:titol', 'text', x=156, y=510 + (120 - mida) * .6, text=titol, mida=mida, pes='negreta', color=c['text'], z=81, entra={'dx': 30, 'dy': 0}),
        obj('intro:subtitol', 'text', x=160, y=680, text=subtitol, mida=38, color=c['secundari'], z=81, entra={'dx': 60, 'dy': 0}),
    ]
    claus = [(0, fix, {'durada': 0})]
    for i in range(3):
        claus.append((.15 + i * .36, fix + sum(plano[:i + 1], []), {'escalonat': .05}))
    claus.append((1.4, fix + sum(plano, []) + textos, {'escalonat': .12, 'escalonat_max': .5}))
    return claus
