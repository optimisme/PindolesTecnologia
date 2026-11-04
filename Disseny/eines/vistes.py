"""Vistes de la sèrie de Disseny: la pantalla és la protagonista.

Com a Terminal, només hi ha dues zones: a l’esquerra, **Què passa**, el principi en acció
(aquí, la mesura del contrast); a la dreta, la **pantalla**, un mòbil amb HelloRecipes o
una captura real. A dalt, la línia amb la lliçó i el progrés; a baix, els subtítols. Hi ha
tres pantalles més, que buiden tot el que hi ha: «Què aprendràs», la pantalla de pas i el
resum final.

`objectes(estat, tema)` converteix l’estat de la lliçó en objectes de motor/animacio.py.
Cada element té un identificador estable, de manera que la capa d’animació fa entrar,
canviar i sortir les coses sense descriure-ho a mà. Un color que canvia s’hi fon.

Estat (claus de `estat`):

    pantalla: {aparell: mobil, vista: recipe-list,
               elements: {titol: {text, color, fons, mida, pes}, preferit: {icona: cor, ...},
                          boto: {text, color, fons, mida, pes}, ...}}
                                      la targeta d’una recepta; els canvis es fusionen
    marca: {element: detall, resultat: passa | no_passa}   (o `elements: [...]`)
                                      un requadre damunt de l’element, amb ✓ o ✕
    mesura: {text: "#1F1B16", fons: "#FFFFFF", ratio: "17,1:1"}
                                      dues mostres, el text sobre el fons i la ràtio
    escala: {valor: 17.1, minims: [{valor: 4.5, nom: text normal}, ...]}
                                      la regla de l’1:1 al 21:1 (logarítmica), amb els mínims
    informe: [{element: Títol, text: "#1F1B16", fons: "#FFFFFF", ratio: "17,1:1", minim: "4,5:1"}, ...]
                                      la taula final: cada element, la seva ràtio i el mínim, amb ✓
    captura: {fitxer: nom.png, font: ...}   una captura real a la pantalla, de `NN-nom/captures/`;
                                      si encara no hi és, un requadre «Captura pendent»
"""
import math
import sys
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from motor.animacio import obj  # noqa: E402
from motor import apren  # noqa: E402

M = 64
DIAGRAMA = (M, 96, 760, 830)             # x, y, amplada, alçada: Què passa a l’esquerra
PANTALLA = (856, 96, 1000, 830)          # la pantalla a la dreta, amb tota l’alçada
MOBIL = (1146, 116, 420, 790)            # el mòbil, centrat dins de la pantalla
ESCALA = 1.4                             # punts del mòbil → píxels del vídeo
FRANJA = 944


def caixes():
    """Rectangle de cada element de la targeta de la recepta (x, y, amplada, alçada)."""
    x, y, w, _ = MOBIL
    cx, cw = x + 30, w - 60
    return {
        'targeta': (cx, y + 140, cw, 560),
        'foto': (cx, y + 140, cw, 250),
        'titol': (cx + 24, y + 414, cw - 110, 48),
        'preferit': (cx + cw - 76, y + 410, 56, 56),
        'detall': (cx + 24, y + 470, cw - 48, 36),
        'boto': (cx + 24, y + 560, cw - 48, 84),
    }


def posicio_escala(valor, x0, ample):
    return x0 + ample * math.log(max(valor, 1)) / math.log(21)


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

    # Línia superior: sèrie, lliçó i progrés (sense panell).
    numero, titol = e['llico']
    text('serie', M, 52, 'Disseny:', 22, 'accent', pes='negreta', ancora='lm')
    text('llico', M + tema.font(22, 'negreta').getlength('Disseny: '), 52, f'Lliçó {numero}  ·  {titol}', 22,
         pes='mitja', ancora='lm')
    n, total = e.get('pas', (0, 0))
    if total:
        ample = 320
        x = W - M - ample
        text('pas:text', x - 22, 52, f'Pas {n} de {total}' if n else 'Punt de partida', 20, 'secundari',
             pes='mitja', ancora='rm')
        inici, final = e.get('progres', (0, 1))
        o.append(obj('progres', 'barra', x=x, y=48, w=ample, h=8, inici=inici, final=final,
                     fons=c['vora'], color=c['accent']))

    pantalla(o, e, tema, text, rect)
    esquema(o, e, tema, text, rect)

    # Pantalla de pas, «Què aprendràs» i resum: tot el que hi havia surt i, amb la pantalla
    # neta, apareix el contingut centrat. Quan s’acaba, l’esquema i la pantalla tornen a entrar.
    if e.get('targeta') or e.get('resum') or e.get('apren'):
        o[:] = [x for x in o if x['id'].startswith('subtitol')]
        estil = dict(corba='rebot', durada=.9, retard=.55, entra={'escala': .92, 'dy': 50})
    if e.get('targeta'):
        t = e['targeta']
        etiqueta = f'PAS {t["n"]} DE {t["total"]}'
        amplada = tema.font(26, 'negreta').getlength(etiqueta) + 56
        rect('pas:pill', W / 2 - amplada / 2, 300, amplada, 56, 'accent', radi=28, **estil)
        text('pas:etiqueta', W / 2, 328, etiqueta, 26, 'sobre_accent', pes='negreta', ancora='mm', z=1, **estil)
        text('pas:titol', W / 2, 452, t['titol'], 84, pes='negreta', ancora='mm', **{**estil, 'retard': .7})
        mida = 36
        while mida > 26 and tema.font(mida).getlength(t['objectiu']) > W - 200:
            mida -= 2
        text('pas:objectiu', W / 2, 566, t['objectiu'], mida, 'secundari', ancora='mm', **{**estil, 'retard': .85})
    if e.get('apren'):
        apren.dibuixa(e['apren'], tema, text, rect, estil)
    if e.get('resum'):
        r = e['resum']
        amplada = tema.font(26, 'negreta').getlength('EN RESUM') + 56
        rect('resum:pill', W / 2 - amplada / 2, 170, amplada, 56, 'accent', radi=28, **estil)
        text('resum:etiqueta', W / 2, 198, 'EN RESUM', 26, 'sobre_accent', pes='negreta', ancora='mm', z=1, **estil)
        mida = 40
        while mida > 28 and max(tema.font(mida, 'mitja').getlength(i) for i in r['idees']) + 70 > W - 160:
            mida -= 2
        ample = max(tema.font(mida, 'mitja').getlength(idea) for idea in r['idees']) + 70
        x0 = (W - ample) / 2
        for i, idea in enumerate(r['idees'][:r.get('visibles', 3)]):
            y = 320 + i * 96
            pas = {**estil, 'retard': .6 + i * .1}
            rect(f'resum:{i}', x0 - 6, y - 26, 52, 52, 'en_marxa', radi=26, **pas)
            o.append(obj(f'resum:{i}:marca', 'marca', x=x0 + 20, y=y, mida=11, ok=True, color=c['sobre_accent'],
                         gruix=4, z=1, **pas))
            text(f'resum:{i}:text', x0 + 70, y, idea, mida, pes='mitja', ancora='lm', **pas)
        if r.get('practica') and r.get('visibles', 3) > len(r['idees']):
            pas = {**estil, 'retard': .3}
            rect('resum:practica', 260, 650, W - 520, 120, 'accent_suau', radi=20, vora='accent', gruix=1, **pas)
            text('resum:practica:titol', 300, 686, 'PRACTICA', 20, 'accent', pes='negreta', ancora='lm', z=1, **pas)
            text('resum:practica:text', 300, 728, r['practica'], 28, ancora='lm', z=1, **pas)

    # Franja dels subtítols.
    rect('subtitol:franja', 0, FRANJA, W, H - FRANJA, 'fons', radi=0, fix=True, z=59)
    if e.get('subtitol'):
        linies, fs = [e['subtitol']], tema.font(31)
        if fs.getlength(e['subtitol']) > W - 160:
            paraules = e['subtitol'].split()
            tall = min(range(1, len(paraules)), key=lambda k: abs(fs.getlength(' '.join(paraules[:k]))
                                                                  - fs.getlength(' '.join(paraules[k:]))))
            linies = [' '.join(paraules[:tall]), ' '.join(paraules[tall:])]
        for k, linia in enumerate(linies):
            y = 1006 + (k - (len(linies) - 1) / 2) * 42
            text(f'subtitol:{e["subtitol"]}:{k}', W / 2, y, linia, 31, ancora='mm', fix=True, z=60,
                 entra={'dy': 8}, durada=.3)
    o.append(obj('_camera', 'camera', cx=W / 2, cy=H / 2, zoom=1, durada=1.4, corba='suau'))
    return o


def pantalla(o, e, tema, text, rect):
    """La zona de la dreta: el mòbil amb la targeta de HelloRecipes, o una captura real."""
    c = tema.colors
    x, y, w, h = PANTALLA
    rect('pantalla', x, y, w, h, 'fons', vora='vora', gruix=1, radi=18)
    text('pantalla:titol', x + 32, y + 30, 'PANTALLA', 18, 'secundari', pes='negreta', ancora='lm')
    if e.get('captura'):
        cap = e['captura']
        estil = dict(corba='rebot', durada=.7, entra={'escala': .94, 'dy': 30})
        o.append(obj(f'captura:{cap["fitxer"]}', 'imatge', x=x + 60, y=y + 80, w=w - 120, h=h - 170,
                     cami=str(cap.get('cami', '')), fitxer=cap['fitxer'], z=5, **estil))
        if cap.get('font'):
            text(f'captura:{cap["fitxer"]}:font', x + w / 2, y + h - 50, cap['font'], 20, 'secundari',
                 ancora='mm', z=5, **estil)
        return
    p = e.get('pantalla')
    if not p:
        return
    mx, my, mw, mh = MOBIL
    rect('mobil', mx, my, mw, mh, '#FFFFFF', vora='#2B2622', gruix=10, radi=56, ombra=True)
    rect('mobil:illa', mx + mw / 2 - 60, my + 22, 120, 34, '#2B2622', radi=17)
    text('mobil:hora', mx + 56, my + 40, '9:41', 22, '#1F1B16', pes='negreta', ancora='lm')
    text('mobil:app', mx + 36, my + 104, 'HelloRecipes', 34, '#1F1B16', pes='negreta', ancora='lm')
    k = caixes()
    cx, cy, cw, ch = k['targeta']
    rect('recepta', cx, cy, cw, ch, '#FFFFFF', vora='#ECE7E1', gruix=1, radi=24, ombra=True)
    fx, fy, fw, fh = k['foto']
    rect('recepta:foto', fx, fy, fw, fh, '#F6E3CF', radi=24)
    rect('recepta:foto:base', fx, fy + fh - 24, fw, 24, '#F6E3CF', radi=0)
    o.append(obj('recepta:plat', 'punt', x=fx + fw / 2, y=fy + fh / 2, r=86, color='#FFFFFF'))
    o.append(obj('recepta:truita', 'punt', x=fx + fw / 2, y=fy + fh / 2, r=62, color='#F2C14E'))
    els = p.get('elements', {})
    for nom, el in els.items():
        ex, ey, ew, eh = k[nom]
        mida = el.get('mida', 16) * ESCALA
        if el.get('icona') == 'cor':
            o.append(obj(f'el:{nom}', 'cor', x=ex + ew / 2, y=ey + eh / 2, mida=mida, color=el['color']))
        elif nom == 'boto':
            rect('el:boto:fons', ex, ey, ew, eh, el['fons'], radi=eh / 2)
            text('el:boto', ex + ew / 2, ey + eh / 2, el['text'], mida, el['color'], pes=el.get('pes', 'regular'),
                 ancora='mm', z=1)
        else:
            text(f'el:{nom}', ex, ey + eh / 2, el['text'], mida, el['color'], pes=el.get('pes', 'regular'),
                 ancora='lm', z=1)
    marca = e.get('marca')
    if marca:
        ok = marca.get('resultat') == 'passa'
        color = c['en_marxa'] if ok else c['error']
        for nom in marca.get('elements') or [marca['element']]:
            ex, ey, ew, eh = k[nom]
            estil = dict(corba='rebot', durada=.5, entra={'escala': 1.15, 'dy': 0})
            o.append(obj(f'marca:{nom}:{ok}', 'contorn', x=ex - 10, y=ey - 8, w=ew + 20, h=eh + 16, color=color,
                         gruix=3, radi=14, z=3, **estil))
            rect(f'marca:{nom}:{ok}:fons', ex + ew - 6, ey - 24, 36, 36, color, radi=18, z=4, **estil)
            o.append(obj(f'marca:{nom}:{ok}:signe', 'marca', x=ex + ew + 12, y=ey - 6, mida=8, ok=ok,
                         color=c['sobre_accent'], gruix=3.5, z=5, **estil))


def esquema(o, e, tema, text, rect):
    """Què passa: el text sobre el seu fons, les dues mostres, la ràtio i la regla dels mínims."""
    c = tema.colors
    x, y, w, h = DIAGRAMA
    rect('diagrama', x, y, w, h, vora='vora', gruix=1, radi=18)
    text('diagrama:titol', x + 32, y + 30, 'QUÈ PASSA', 18, 'secundari', pes='negreta', ancora='lm')
    m = e.get('mesura')
    marca = e.get('marca') or {}
    if m:
        estil = dict(corba='rebot', durada=.6, entra={'escala': .96, 'dy': 20})
        rect('mesura:mostra', x + 60, y + 80, w - 120, 210, m['fons'], vora='vora', gruix=1, radi=20, **estil)
        text('mesura:aa', x + w / 2, y + 185, 'Aa', 110, m['text'], pes='negreta', ancora='mm', z=1, **estil)
        for i, (nom, valor) in enumerate((('Text', m['text']), ('Fons', m['fons']))):
            sx = x + 60 + i * 330
            rect(f'mesura:mostra{i}', sx, y + 320, 56, 56, valor, vora='vora', gruix=1, radi=12, **estil)
            text(f'mesura:nom{i}', sx + 76, y + 334, nom, 20, 'secundari', pes='mitja', ancora='lm', **estil)
            text(f'mesura:hex{i}', sx + 76, y + 362, valor.upper(), 24, codi=True, ancora='lm', **estil)
        if 'resultat' in marca:
            color = 'en_marxa' if marca['resultat'] == 'passa' else 'error'
        else:
            color = 'text'
        ratio = m['ratio'].replace(':', ' : ')
        text('mesura:ratio', x + w / 2, y + 480, ratio, 96, color, pes='negreta', ancora='mm', durada=.5)
        text('mesura:ratio:nom', x + w / 2, y + 550, 'ràtio de contrast', 22, 'secundari', ancora='mm', **estil)
    for i, fila in enumerate(e.get('informe') or []):
        fy = y + 110 + i * 150
        estil = dict(corba='rebot', durada=.6, retard=i * .12, entra={'dy': 30})
        rect(f'informe:{i}', x + 40, fy, w - 80, 124, 'fons', radi=18, **estil)
        rect(f'informe:{i}:mostra', x + 64, fy + 22, 80, 80, fila['fons'], vora='vora', gruix=1, radi=14, z=1, **estil)
        text(f'informe:{i}:aa', x + 104, fy + 62, 'Aa', 36, fila['text'], pes='negreta', ancora='mm', z=2, **estil)
        text(f'informe:{i}:nom', x + 172, fy + 46, fila['element'], 28, pes='negreta', ancora='lm', z=1, **estil)
        text(f'informe:{i}:minim', x + 172, fy + 84, f'mínim {fila["minim"]}', 20, 'secundari', ancora='lm', z=1,
             **estil)
        text(f'informe:{i}:ratio', x + w - 120, fy + 62, fila['ratio'].replace(':', ' : '), 40, 'en_marxa',
             pes='negreta', ancora='rm', z=1, **estil)
        rect(f'informe:{i}:ok', x + w - 102, fy + 44, 36, 36, 'en_marxa', radi=18, z=1, **estil)
        o.append(obj(f'informe:{i}:signe', 'marca', x=x + w - 84, y=fy + 62, mida=8, ok=True,
                     color=c['sobre_accent'], gruix=3.5, z=2, **estil))
    s = e.get('escala')
    if s:
        x0, ample, ey = x + 80, w - 160, y + 690
        estil = dict(corba='suau', durada=.6, entra={'dy': 20})
        rect('escala:linia', x0, ey - 4, ample, 8, 'vora', radi=4, **estil)
        for v in (1, 21):
            text(f'escala:{v}', posicio_escala(v, x0, ample), ey + 36, f'{v}:1', 18, 'secundari', ancora='mm',
                 **estil)
        for k, minim in enumerate(s.get('minims') or []):
            mx = posicio_escala(minim['valor'], x0, ample)
            rect(f'escala:minim:{minim["valor"]}', mx - 2, ey - 26, 4, 52, 'text', radi=2, **estil)
            etiqueta = f'{minim["valor"]:g}:1'.replace('.', ',')
            dalt = k % 2 == 0
            text(f'escala:minim:{minim["valor"]}:valor', mx, ey + (-44 if dalt else 44), etiqueta, 20, pes='negreta',
                 ancora='mm', **estil)
            text(f'escala:minim:{minim["valor"]}:nom', mx, ey + (-70 if dalt else 70), minim['nom'], 18, 'secundari',
                 ancora='mm', **estil)
        px = posicio_escala(s['valor'], x0, ample)
        color = c['accent']
        if 'resultat' in marca:
            color = c['en_marxa'] if marca['resultat'] == 'passa' else c['error']
        o.append(obj('escala:punter', 'punt', x=px, y=ey, r=14, color=color, z=2, corba='suau', durada=.9))


def _cor(im, x, y, mida, color):
    """Un cor ple, dibuixat a escala triple i reduït perquè les vores quedin suaus."""
    e, r = 3, mida / 2
    capa = Image.new('L', (round(mida * 1.2 * e), round(mida * 1.2 * e)), 0)
    d = ImageDraw.Draw(capa)
    ox, oy = mida * .1 * e, mida * .15 * e
    rr = r * .52 * e
    d.ellipse((ox, oy, ox + 2 * rr, oy + 2 * rr), fill=255)
    d.ellipse((ox + mida * e - 2 * rr, oy, ox + mida * e, oy + 2 * rr), fill=255)
    d.polygon([(ox + mida * .02 * e, oy + rr * 1.25), (ox + mida * .98 * e, oy + rr * 1.25),
               (ox + mida * e / 2, oy + mida * .92 * e)], fill=255)
    capa = capa.resize((round(mida * 1.2), round(mida * 1.2)), Image.LANCZOS)
    pinta = Image.new('RGBA', capa.size, color)
    pinta.putalpha(capa)
    im.paste(pinta, (round(x - mida * .6), round(y - mida * .55)), pinta)


@lru_cache(maxsize=8)
def _imatge(cami, w, h):
    im = Image.open(cami).convert('RGBA')
    im.thumbnail((w, h), Image.LANCZOS)
    return im


def tipus(pintor):
    """Tipus que la sèrie afegeix al Pintor: `cor` (la icona de preferit), `imatge` (captures)
    i `contorn` (la marca damunt d’un element)."""

    def cor(im, o, t):
        _cor(im, o['x'], o['y'], o['mida'] * o.get('escala', 1), pintor.color(o['color']))

    def imatge(im, o, t):
        cami = Path(o['cami']) / o['fitxer'] if o.get('cami') else None
        if cami and cami.exists():
            foto = _imatge(str(cami), round(o['w']), round(o['h']))
            im.paste(foto, (round(o['x'] + (o['w'] - foto.width) / 2), round(o['y'] + (o['h'] - foto.height) / 2)), foto)
            return
        pintor.rect(im, {**o, 'fons': 'panell', 'vora': 'vora', 'gruix': 2, 'radi': 20}, t)
        d = ImageDraw.Draw(im)
        cx, cy = o['x'] + o['w'] / 2, o['y'] + o['h'] / 2
        d.text((cx, cy - 24), 'Captura pendent', font=pintor.tema.font(34, 'negreta'),
               fill=pintor.color('secundari'), anchor='mm')
        d.text((cx, cy + 26), o['fitxer'], font=pintor.tema.font(24, codi=True), fill=pintor.color('secundari'),
               anchor='mm')

    def contorn(im, o, t):
        """Només la vora d’un rectangle arrodonit: el que hi ha a sota es continua veient."""
        e, g = 3, o.get('gruix', 3)
        escala = o.get('escala', 1)
        w, h = o['w'] * escala, o['h'] * escala
        x, y = o['x'] + (o['w'] - w) / 2, o['y'] + (o['h'] - h) / 2
        mascara = Image.new('L', (round((w + 2 * g) * e), round((h + 2 * g) * e)), 0)
        ImageDraw.Draw(mascara).rounded_rectangle((g * e, g * e, (w + g) * e, (h + g) * e), radius=o.get('radi', 12) * e,
                                                  outline=255, width=round(g * e))
        mascara = mascara.resize((round(w + 2 * g), round(h + 2 * g)), Image.LANCZOS)
        capa = Image.new('RGBA', mascara.size, pintor.color(o['color']))
        capa.putalpha(mascara)
        im.paste(capa, (round(x - g), round(y - g)), capa)

    return {'cor': cor, 'imatge': imatge, 'contorn': contorn}
