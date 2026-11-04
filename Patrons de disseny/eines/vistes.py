"""Vistes de la sèrie de Patrons de disseny: a l’esquerra, l’editor; a la dreta, «Què passa».

A dalt, una barra que ocupa tota l’amplada, amb un tram per pas: el tram del pas actual s’omple
a mesura que avança i, al costat de la lliçó, es llegeix en quin pas som.

Estat (claus de `e`):

    fitxer: {nom, linies: [{id, text, nova, esborra, inici, cps}], marca: [números des d’1]}
    consola: {ordre, inici, sortida: [text], visibles}   la franja d’execució, sota l’editor
    escena: {caixes: {id: {...}}, fletxes: [...], actiu: [id]}
    viatges: [{de, a, text, des_de, ok, color}]          missatges que es mouen ara mateix

Una caixa és {pos: [x, y], text, sub, camps: [text], tipus, ample}: `pos` és el centre, en
percentatge del panell; `tipus` és objecte, funcio, dades, extern, error, nota o grup (un grup
porta `mida: [w, h]`, en percentatge, i es dibuixa darrere). Una fletxa és {de, a, text,
discontinua, trencada, color, desplaca}. Les caixes mantenen l’identificador: si canvien de `pos`,
llisquen soles, i les fletxes les segueixen.
"""
from functools import lru_cache
import re
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from motor.animacio import clamp, obj, sortida  # noqa: E402
from motor import apren  # noqa: E402

M = 64
EDITOR = (M, 106, 900, 822)
ESCENA = (988, 106, 868, 822)
AREA = (1012, 166, 820, 744)             # la part de l’escena on van les caixes
FRANJA = 944
CODI, LINIA_H = 24, 37
CAP_EDITOR, CONSOLA_H, CONSOLA_LINIES = 74, 196, 4
LINIES_MAX = (EDITOR[3] - CAP_EDITOR - 16) // LINIA_H
LINIES_AMB_CONSOLA = (EDITOR[3] - CAP_EDITOR - CONSOLA_H - 16) // LINIA_H
CARACTERS_MAX = 54                       # el que hi cap a l’amplada de l’editor
LLENGUES = {'pseudo': 'Pseudocodi', 'c': 'C', 'cpp': 'C++', 'java': 'Java', 'py': 'Python', 'js': 'JavaScript',
            'go': 'Go', 'rs': 'Rust', 'hs': 'Haskell', 'm': 'Objective-C', 'erl': 'Erlang'}
ESTILS = {'objecte': ('accent', 'panell_alt'), 'funcio': ('en_marxa', 'en_marxa_suau'), 'dades': ('destacat', 'destacat_suau'),
          'extern': ('secundari', 'panell_alt'), 'error': ('error', 'error_suau')}
CLAUS = set('''abstract as async await bool break case catch char class const continue data def default defer deriving
do double elif else end enum export extends false final fn for from func function fun go if impl implements import
in instanceof int interface let long loop match module mut new nil None null package private protected pub public
receive return self send spawn static string String struct super switch then this throw trait True true try type
typedef use val var void where while with yield void'''.split())
COMENTARI = {'py': r'#.*$', 'pseudo': r'//.*$', 'c': r'//.*$', 'cpp': r'//.*$', 'java': r'//.*$', 'js': r'//.*$',
             'go': r'//.*$', 'rs': r'//.*$', 'm': r'//.*$', 'hs': r'--.*$', 'erl': r'%.*$'}


@lru_cache(maxsize=4096)
def trossos(text, llengua):
    """Parteix una línia de codi en (inici, final, classe) per acolorir-la."""
    comentari = re.search(COMENTARI.get(llengua, r'//.*$'), text)
    fi = comentari.start() if comentari else len(text)
    res = []
    for m in re.finditer(r'(?P<cadena>@?"(?:[^"\\]|\\.)*"?|\'(?:[^\'\\]|\\.)*\'?)|(?P<numero>\b\d[\d.]*\b)|(?P<paraula>[A-Za-z_]\w*)', text[:fi]):
        if m['cadena']:
            res.append((m.start(), m.end(), 'cadena'))
        elif m['numero']:
            res.append((m.start(), m.end(), 'numero'))
        elif m['paraula'] in CLAUS:
            res.append((m.start(), m.end(), 'clau'))
        elif m['paraula'][0].isupper():
            res.append((m.start(), m.end(), 'tipus'))
        elif text[m.end():m.end() + 1] == '(':
            res.append((m.start(), m.end(), 'crida'))
    if comentari:
        res.append((fi, len(text), 'comentari'))
    return res


def tipus(pintor):
    tema = pintor.tema
    colors = {'cadena': 'en_marxa', 'numero': 'avis', 'clau': 'destacat', 'tipus': 'accent', 'crida': 'info', 'comentari': 'secundari'}

    def codi(im, o, t):
        """Una línia de codi acolorida, que s’escriu lletra a lletra si porta `inici`."""
        font, text = tema.font(o.get('mida', CODI), codi=True), o['text']
        n = len(text) if 'inici' not in o or not text else int(clamp((t - o['inici']) * o.get('cps', 90) / len(text)) * len(text))
        d, x, y = ImageDraw.Draw(im), o['x'], o['y']
        ample = font.getlength('M')
        base = pintor.color(o.get('color', 'text'))
        d.text((x, y), text[:n], font=font, fill=base)
        for ini, fi, classe in trossos(text, o.get('llengua', 'pseudo')):
            if ini < n:
                d.text((x + ini * ample, y), text[ini:min(fi, n)], font=font, fill=pintor.color(colors[classe]))

    def viatge(im, o, t):
        """Un missatge que recorre el camí de x1, y1 a x2, y2 i s’esvaeix en arribar."""
        p = (t - o['des_de']) / o.get('durada', 1.1)
        if p < 0 or p > 1.5:
            return
        ok = o.get('ok', True)
        q = sortida(clamp(p)) * (1 if ok else .62)
        x, y = o['x1'] + (o['x2'] - o['x1']) * q, o['y1'] + (o['y2'] - o['y1']) * q
        font = tema.font(22, 'mitja', codi=True)
        w = font.getlength(o['text']) + 36
        opac = 1 if p <= 1 else 1 - (p - 1) / .5
        fons, lletra = o.get('color', 'accent'), 'sobre_accent'
        capa = im.copy()
        pintor.rect(capa, {'x': x - w / 2, 'y': y - 22, 'w': w, 'h': 44, 'radi': 22, 'fons': fons}, t)
        ImageDraw.Draw(capa).text((x, y), o['text'], font=font, fill=pintor.color(lletra), anchor='mm')
        if not ok and p > .7:
            pintor.marca(capa, {'x': x + w / 2 + 26, 'y': y, 'mida': 15, 'ok': False, 'color': 'error', 'gruix': 6}, t)
        im.paste(capa if opac >= 1 else Image.blend(im, capa, opac))

    return {'codi': codi, 'viatge': viatge}


def geometria(tema, id, c):
    """Rectangle de píxels d’una caixa, a partir del centre en percentatge."""
    ax, ay, aw, ah = AREA
    cx, cy = ax + aw * c['pos'][0] / 100, ay + ah * c['pos'][1] / 100
    if c.get('tipus') == 'grup':
        w, h = aw * c['mida'][0] / 100, ah * c['mida'][1] / 100
    else:
        titol, sub = tema.font(26, 'negreta'), tema.font(20)
        camps = tema.font(21, codi=True)
        w = max([titol.getlength(str(c.get('text', ''))) + 44, sub.getlength(str(c.get('sub', ''))) + 36,
                 c.get('ample', 150)] + [camps.getlength(str(k)) + 44 for k in c.get('camps', [])])
        h = 66 + (28 if c.get('sub') else 0) + 34 * len(c.get('camps', []))
        if c.get('tipus') == 'nota':
            h = 44
    return cx - w / 2, cy - h / 2, w, h


def vora(r, cap):
    """Punt on la recta des del centre de `r` cap a `cap` surt del rectangle."""
    x, y, w, h = r
    cx, cy = x + w / 2, y + h / 2
    dx, dy = cap[0] - cx, cap[1] - cy
    s = min(w / 2 / abs(dx) if dx else 9e9, h / 2 / abs(dy) if dy else 9e9)
    return cx + dx * s, cy + dy * s


def tram(rects, de, a, desplaca=0):
    """Els dos extrems d’una fletxa entre caixes, amb un petit marge."""
    r0, r1 = rects[de], rects[a]
    c0, c1 = (r0[0] + r0[2] / 2, r0[1] + r0[3] / 2), (r1[0] + r1[2] / 2, r1[1] + r1[3] / 2)
    llarg = max(((c1[0] - c0[0]) ** 2 + (c1[1] - c0[1]) ** 2) ** .5, 1)
    ux, uy = (c1[0] - c0[0]) / llarg, (c1[1] - c0[1]) / llarg
    px, py = -uy * desplaca, ux * desplaca
    p0 = vora(r0, (c1[0], c1[1]))
    p1 = vora(r1, (c0[0], c0[1]))
    return p0[0] + ux * 8 + px, p0[1] + uy * 8 + py, p1[0] - ux * 8 + px, p1[1] - uy * 8 + py


def comprova_escena(tema, caixes):
    """Atura el vídeo si una caixa surt del panell o en trepitja una altra."""
    ax, ay, aw, ah = AREA
    rects = {i: geometria(tema, i, c) for i, c in caixes.items()}
    for i, (x, y, w, h) in rects.items():
        if x < ax - 1 or y < ay - 1 or x + w > ax + aw + 1 or y + h > ay + ah + 1:
            raise ValueError(f'La caixa «{i}» surt del panell: mou-la o fes-la més petita.')
    solides = [i for i, c in caixes.items() if c.get('tipus') != 'grup']
    for k, i in enumerate(solides):
        for j in solides[k + 1:]:
            a, b = rects[i], rects[j]
            if a[0] < b[0] + b[2] and b[0] < a[0] + a[2] and a[1] < b[1] + b[3] and b[1] < a[1] + a[3]:
                raise ValueError(f'Les caixes «{i}» i «{j}» es trepitgen.')
    return rects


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

    barra_superior(o, e, tema, text, rect)
    editor(o, e, tema, text, rect)
    escena(o, e, tema, text, rect)

    # Pantalla de pas i resum: tot surt i, amb la pantalla neta, apareix el contingut centrat.
    if e.get('targeta') or e.get('resum') or e.get('apren'):
        o[:] = [x for x in o if x['id'].startswith(('subtitol', 'serie', 'llico', 'progres'))]
        estil = dict(corba='rebot', durada=.9, retard=.55, entra={'escala': .92, 'dy': 50})
    if e.get('targeta'):
        t = e['targeta']
        etiqueta = f'PAS {t["n"]} DE {t["total"]}'
        amplada = tema.font(26, 'negreta').getlength(etiqueta) + 56
        rect('pas:pill', W / 2 - amplada / 2, 300, amplada, 56, 'accent', radi=28, **estil)
        text('pas:etiqueta', W / 2, 328, etiqueta, 26, 'sobre_accent', pes='negreta', ancora='mm', z=1, **estil)
        cabut(tema, t['titol'], 84, 'negreta', W - 200, 'El títol del pas')
        cabut(tema, t['objectiu'], 36, 'regular', W - 200, 'L’objectiu del pas')
        text('pas:titol', W / 2, 452, t['titol'], 84, pes='negreta', ancora='mm', **{**estil, 'retard': .7})
        text('pas:objectiu', W / 2, 566, t['objectiu'], 36, 'secundari', ancora='mm', **{**estil, 'retard': .85})
    if e.get('apren'):
        apren.dibuixa(e['apren'], tema, text, rect, estil)
    if e.get('resum'):
        r = e['resum']
        amplada = tema.font(26, 'negreta').getlength('EN RESUM') + 56
        rect('resum:pill', W / 2 - amplada / 2, 170, amplada, 56, 'accent', radi=28, **estil)
        text('resum:etiqueta', W / 2, 198, 'EN RESUM', 26, 'sobre_accent', pes='negreta', ancora='mm', z=1, **estil)
        mida = 38
        ample = max(tema.font(mida, 'mitja').getlength(i) for i in r['idees']) + 70
        if ample > W - 160:
            raise ValueError('Una idea del resum és massa llarga.')
        x0 = (W - ample) / 2
        for i, idea in enumerate(r['idees'][:r.get('visibles', 3)]):
            y = 320 + i * 96
            rect(f'resum:{i}', x0 - 6, y - 26, 52, 52, 'en_marxa', radi=26, **{**estil, 'retard': .6})
            o.append(obj(f'resum:{i}:marca', 'marca', x=x0 + 20, y=y, mida=11, ok=True, color=c['terminal_fons'],
                         gruix=4, z=1, **{**estil, 'retard': .6}))
            text(f'resum:{i}:text', x0 + 70, y, idea, mida, pes='mitja', ancora='lm', **{**estil, 'retard': .6})
        if r.get('practica') and r.get('visibles', 3) > len(r['idees']):
            cabut(tema, r['practica'], 28, 'regular', W - 600, 'La pràctica')
            rect('resum:practica', 260, 650, W - 520, 120, 'accent_suau', radi=20, vora='accent', gruix=1, **{**estil, 'retard': .3})
            text('resum:practica:titol', 300, 686, 'PRACTICA', 20, 'accent', pes='negreta', ancora='lm', z=1, **{**estil, 'retard': .3})
            text('resum:practica:text', 300, 728, r['practica'], 28, ancora='lm', z=1, **{**estil, 'retard': .3})

    rect('subtitol:franja', 0, FRANJA, W, H - FRANJA, 'fons', radi=0, fix=True, z=59)
    if e.get('subtitol'):
        linies, fs = [e['subtitol']], tema.font(31)
        if fs.getlength(e['subtitol']) > W - 160:
            paraules = e['subtitol'].split()
            tall = min(range(1, len(paraules)), key=lambda k: abs(fs.getlength(' '.join(paraules[:k]))
                                                                  - fs.getlength(' '.join(paraules[k:]))))
            linies = [' '.join(paraules[:tall]), ' '.join(paraules[tall:])]
            if max(fs.getlength(l) for l in linies) > W - 100:
                raise ValueError(f'Frase massa llarga per als subtítols: {e["subtitol"]}')
        for k, linia in enumerate(linies):
            y = 1006 + (k - (len(linies) - 1) / 2) * 42
            text(f'subtitol:{e["subtitol"]}:{k}', W / 2, y, linia, 31, ancora='mm', fix=True, z=60,
                 entra={'dy': 8}, durada=.3)
    return o


def cabut(tema, contingut, mida, pes, ample, que):
    if tema.font(mida, pes).getlength(contingut) > ample:
        raise ValueError(f'{que} és massa llarg: {contingut}')


def barra_superior(o, e, tema, text, rect):
    """Sèrie i lliçó a l’esquerra, pas a la dreta i, a sota, la barra amb un tram per pas."""
    W = tema.mida[0]
    numero, titol = e['llico']
    text('serie', M, 38, 'Patrons:', 23, 'accent', pes='negreta', ancora='lm')
    text('llico', M + tema.font(23, 'negreta').getlength('Patrons: '), 38, f'Lliçó {numero}  ·  {titol}', 23,
         pes='mitja', ancora='lm')
    n, total = e.get('pas', (0, 0))
    if not total:
        return
    nom = e.get('nom_pas')
    text(f'progres:text:{n}', W - M, 38, (f'Pas {n} de {total}  ·  {nom}' if nom else 'Punt de partida'), 21, 'secundari',
         pes='mitja', ancora='rm')
    sep = 10
    tros = (W - 2 * M - sep * (total - 1)) / total
    for k in range(total):
        actual = k + 1 == n
        o.append(obj(f'progres:{k}', 'barra', x=M + k * (tros + sep), y=66, w=tros, h=12, inici=-1, final=0,
                     fons=tema.colors['accent_suau' if actual else 'vora'], color=tema.colors['accent'], fix=True, z=2, durada=.4))


def editor(o, e, tema, text, rect):
    x, y, w, h = EDITOR
    rect('editor', x, y, w, h, 'terminal_fons', vora='vora', gruix=1, radi=18)
    rect('editor:cap', x + 1, y + 1, w - 2, 54, 'terminal_capcalera', radi=17)
    f = e.get('fitxer')
    if not f:
        text('editor:buit', x + w / 2, y + h / 2, 'Encara no hi ha codi', 26, 'secundari', ancora='mm')
        return
    nom, llengua = f['nom'], f['nom'].rsplit('.', 1)[-1]
    etiqueta = LLENGUES[llengua]
    ample = tema.font(20, 'negreta').getlength(etiqueta) + 32
    rect(f'editor:llengua:{etiqueta}', x + 22, y + 11, ample, 34, 'accent', radi=17, z=1, entra={'dy': 0, 'escala': .8})
    text(f'editor:llengua:{etiqueta}:t', x + 22 + ample / 2, y + 28, etiqueta, 20, 'sobre_accent', pes='negreta', ancora='mm', z=2,
         entra={'dy': 0, 'escala': .8})
    text(f'editor:nom:{nom}', x + 22 + ample + 18, y + 28, nom, 21, 'secundari', codi=True, ancora='lm', z=1)
    linies, marca = f['linies'], f.get('marca') or []
    cabuda = LINIES_AMB_CONSOLA if e.get('consola') else LINIES_MAX
    primera = 0
    if len(linies) > cabuda:
        # La finestra segueix les línies marcades o, si no n’hi ha, l’última que hem escrit.
        objectiu = marca or [i + 1 for i, l in enumerate(linies) if l.get('nova')] or [1]
        primera = min(max(0, min(objectiu) - 2), len(linies) - cabuda)
    y0 = y + CAP_EDITOR
    for i, l in enumerate(linies):
        ly = y0 + (i - primera) * LINIA_H
        if not primera <= i < primera + cabuda:
            continue
        lid = f'{nom}:{l["id"]}'
        marcada = i + 1 in marca
        if l.get('esborra'):
            rect(f'{lid}:fons', x + 14, ly - 5, w - 28, LINIA_H - 1, 'error_suau', radi=6, z=1, entra={'dy': 0})
        elif marcada:
            rect(f'{lid}:fons', x + 14, ly - 5, w - 28, LINIA_H - 1, 'accent_suau', radi=6, z=1, vora='accent', gruix=1, entra={'dy': 0, 'escala': .98})
        elif l.get('nova') and l.get('ressalta', True):
            rect(f'{lid}:fons', x + 14, ly - 5, w - 28, LINIA_H - 1, 'en_marxa_suau', radi=6, z=1, entra={'dy': 0})
        text(f'{lid}:n', x + 62, ly + 2, str(i + 1), 18, 'secundari', codi=True, ancora='ra', z=2, entra={'dy': 0})
        propietats = {k: l[k] for k in ('inici', 'cps') if k in l}
        o.append(obj(f'{lid}:t', 'codi', x=x + 80, y=ly, text=l['text'], llengua=llengua, mida=CODI, color=c_text(tema), z=2,
                     entra={'dy': 0}, durada=.45, corba='suau', **propietats))
    c = e.get('consola')
    if c:
        cy = y + h - CONSOLA_H
        rect('consola', x + 14, cy, w - 28, CONSOLA_H - 14, 'consola', radi=12, z=3, vora='vora', gruix=1, entra={'dy': 20})
        o.append(obj('consola:ordre', 'ordre', x=x + 34, y=cy + 16, text=c['ordre'], inici=c['inici'], cps=c.get('cps', 45), mida=20,
                     color=tema.colors['text'], prompt=tema.colors['accent'], cursor=False, z=4, entra={'dy': 0}, simbol='$'))
        sortides = c.get('sortida', [])[-CONSOLA_LINIES:]
        for i, linia in enumerate(sortides):
            text(f'consola:{c["n"]}:{i}', x + 34, cy + 52 + i * 31, linia, 21, 'en_marxa', codi=True, z=4, entra={'dy': 8})


def c_text(tema):
    return tema.colors['text']


def escena(o, e, tema, text, rect):
    c = tema.colors
    x, y, w, h = ESCENA
    rect('diagrama', x, y, w, h, vora='vora', gruix=1, radi=18)
    text('diagrama:titol', x + 30, y + 32, 'QUÈ PASSA', 18, 'secundari', pes='negreta', ancora='lm')
    s = e.get('escena') or {}
    caixes = s.get('caixes') or {}
    rects = comprova_escena(tema, caixes)
    actiu = s.get('actiu') or []
    for id, cx in caixes.items():
        rx, ry, rw, rh = rects[id]
        t = cx.get('tipus', 'objecte')
        if t == 'grup':
            rect(f'c:{id}', rx, ry, rw, rh, cx.get('fons', 'panell_alt'), radi=16, vora=cx.get('color', 'vora'), gruix=1, z=-1, durada=.8, corba='suau')
            text(f'c:{id}:t', rx + 20, ry + 24, cx.get('text', ''), 19, cx.get('color', 'secundari'), pes='negreta', ancora='lm', z=0, durada=.8, corba='suau')
            continue
        if t == 'nota':
            text(f'c:{id}:t', rx + rw / 2, ry + rh / 2, cx['text'], 23, cx.get('color', 'secundari'), pes='mitja', ancora='mm', z=3, durada=.8, corba='suau')
            continue
        color, fons = ESTILS[t]
        encesa = id in actiu
        rect(f'c:{id}', rx, ry, rw, rh, fons if not encesa else color, radi=rh / 2 if t == 'funcio' and not cx.get('camps') else 14,
             vora=color, gruix=3 if encesa else 2, z=2, durada=.8 if not encesa else .35, corba='suau')
        lletra = 'sobre_accent' if encesa else 'text'
        tx, cy = rx + rw / 2, ry + 33
        moviment = dict(durada=.8 if not encesa else .35, corba='suau')
        text(f'c:{id}:t', tx, cy, str(cx.get('text', '')), 26, lletra, pes='negreta', ancora='mm', z=3, **moviment)
        if cx.get('sub'):
            cy += 30
            text(f'c:{id}:s', tx, cy, str(cx['sub']), 20, lletra if encesa else 'secundari', ancora='mm', z=3, **moviment)
        for k, camp in enumerate(cx.get('camps', [])):
            text(f'c:{id}:c{k}', tx, cy + 36 + k * 34, str(camp), 21, lletra if encesa else color, codi=True, ancora='mm', z=3, **moviment)
    for f in s.get('fletxes') or []:
        x1, y1, x2, y2 = tram(rects, f['de'], f['a'], f.get('desplaca', 0))
        id = f'f:{f["de"]}>{f["a"]}'
        color = f.get('color', 'error' if f.get('trencada') else 'secundari')
        o.append(obj(id, 'linia', x1=x1, y1=y1, x2=x2, y2=y2, color=c.get(color, color), gruix=3, fletxa=True, z=1,
                     discontinua=f.get('discontinua', False), durada=.8, corba='suau'))
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        if f.get('trencada'):
            o.append(obj(f'{id}:x', 'marca', x=mx, y=my, mida=15, ok=False, color=c['error'], gruix=6, z=5, durada=.5, corba='rebot'))
        if f.get('text'):
            ample = tema.font(20, codi=True).getlength(f['text']) + 20
            rect(f'{id}:f', mx - ample / 2, my - 17, ample, 34, 'panell', radi=8, z=4, durada=.8, corba='suau')
            text(f'{id}:t', mx, my, f['text'], 20, 'text', codi=True, ancora='mm', z=5, durada=.8, corba='suau')
    for i, v in enumerate(e.get('viatges') or []):
        x1, y1, x2, y2 = tram(rects, v['de'], v['a'], v.get('desplaca', 0))
        o.append(obj(f'v:{v["n"]}', 'viatge', x1=x1, y1=y1, x2=x2, y2=y2, text=v.get('text', ''), des_de=v['des_de'], durada=v.get('durada', 1.1),
                     ok=v.get('ok', True), color=c.get(v.get('color', 'accent'), v.get('color', 'accent')), z=8, entra={'opacitat': 1, 'dy': 0, 'escala': 1}))
