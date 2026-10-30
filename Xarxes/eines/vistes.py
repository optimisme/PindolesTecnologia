"""Vistes de la sèrie de Xarxes: el mapa de la xarxa, els paquets que hi viatgen i on escrivim.

Com a SSH, hi ha dues zones: a l’esquerra, **La xarxa**, un mapa del laboratori amb les xarxes
com a zones de color (`home`, `internet`), les màquines a dins, les seves interfícies amb
l’adreça i els enllaços; a la dreta, la **terminal**, que es parteix en dues quan la lliçó fa
servir dues màquines alhora. A dalt, la lliçó i una barra de progrés per passos; a baix, els
subtítols. També hi ha la **pantalla de pas** i el **resum** final, que buiden tot el que hi ha.

Cada màquina té el seu color (`laptop`, `router`, `dns`, `server` al tema), el mateix a la seva
targeta, a la barra de la terminal, a la vora i al prompt. Cada xarxa té el seu (`home`,
`internet`), el mateix a la zona del mapa i a les pastilles de les interfícies.

Estat (claus de `estat`):

    maquina: server                  on escrivim ara (per defecte, laptop)
    xarxes: [home, internet]         les zones que es veuen
    maquines: {laptop: {}, router: {nota: …, estat: ok | error}, ...}
                                     les targetes que es veuen; el lloc és fix (LLOCS)
    maquines: {server: {ports: [{port: 80, nom: nginx, estat: nou | tancat}]}}
                                     els ports que escolten, damunt de la targeta
    paquets: [{cami: [laptop, router, server], text: ping, cap: '192.168.10.10 → 203.0.113.80',
               cap2: '203.0.113.2 → 203.0.113.80', ok: false, atura: .2, retard: 0, color: laptop}]
                                     paquets que fan el camí una vegada, salt a salt, i s’aturen
                                     un moment a cada màquina; amb `ok: false` s’aturen a la
                                     fracció `atura` del camí amb una ✕; amb `cap2`, el router
                                     (NAT) reescriu les adreces quan hi passa
    taula: {maquina: server, files: [[desti, per on], ...], destaca: 0, nova: 0}
                                     la taula de rutes d’una màquina, a sota del mapa
    notes: [{text, color}]           pastilles a la part de baix d’internet
    comu: {home: '192.168.10.'}      ressalta la part comuna de les adreces d’una xarxa
    destaca: {text, nota}            ressalta un tros de l’última sortida que el conté
    premuda: [Retorn, n]             la tecla que premem, al costat del cursor
    camera: {x, y, zoom}             apropament
    altra: {maquina, terminal, …}    la segona terminal, a sota (l’acció `sessio: 2` la crea)
    prompt: ''                       el que escrivim va a un programa (nc), sense prompt; null el torna
    divisio: .5                      quina part de l’alçada fa la terminal de dalt
    quadre: {titol, formula, columnes: [...], files: [[...], ...], visibles: [2, 1], destaca: 1}
                                     una taula a tota la pantalla (les màscares i els seus càlculs);
                                     `visibles` diu quines files s’hi veuen, i `destaca` quina es ressalta
    editor: {nom: compose.yaml, carpeta: network-lab, linies: [...], ressalta: [3, 5], nota: …}
                                     un editor de text al lloc de la terminal; si el fitxer no hi
                                     cap, es desplaça fins a les línies ressaltades
"""
import math
import re
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from motor.animacio import clamp, obj, suau  # noqa: E402

M = 64
DIAGRAMA = (M, 96, 760, 830)             # x, y, amplada, alçada: el mapa a l’esquerra
TERMINAL = (856, 96, 1000, 830)          # terminal a la dreta, amb tota l’alçada
CODI, SORTIDA, SORTIDA_MIN, LINIA_H = 25, 21, 16, 40
FRANJA = 944

# El laboratori: on és cada màquina, què és, i les seves interfícies.
ROLS = {'laptop': 'l’ordinador', 'router': 'uneix les dues xarxes', 'dns': 'servidor de noms',
        'server': 'servidor web'}
LLOCS = {'laptop': (294, 196, 300, 100), 'router': (234, 336, 420, 100),
         'dns': (112, 572, 290, 100), 'server': (486, 572, 290, 100)}
INTERFICIES = {'laptop': [('eth0', '192.168.10.10', 'home')],
               'router': [('eth0', '192.168.10.1', 'home'), ('eth1', '203.0.113.2', 'internet')],
               'dns': [('eth0', '203.0.113.53', 'internet')],
               'server': [('eth0', '203.0.113.80', 'internet')]}
XARXES = {'home': ((96, 150, 696, 226), '192.168.10.0/24', 'dalt'),
          'internet': ((96, 400, 696, 370), '203.0.113.0/24', 'baix')}
# On s’enganxa cada màquina a cada xarxa, i a quina alçada passa el «cable» de la xarxa.
ENGANXA = {('laptop', 'home'): (444, 296), ('router', 'home'): (444, 336),
           ('router', 'internet'): (444, 436), ('dns', 'internet'): (257, 572),
           ('server', 'internet'): (631, 572)}
BUS = {'home': 316, 'internet': 520}
TAULA = (96, 790, 696, 124)


def usuari(maquina):
    return 'ermessenda' if maquina == 'laptop' else 'root'


def prompt(e):
    """Prompt de bash a Ubuntu: «ermessenda@laptop:~$» al laptop, «root@server:~#» a la resta.
    Amb `prompt: ''`, el que escrivim va a un programa que espera text (nc), sense prompt."""
    if e.get('prompt') is not None:
        return e['prompt']
    maquina = e.get('maquina', 'laptop')
    if maquina == 'ordinador':
        return '$'
    return f'{usuari(maquina)}@{maquina}:{e.get("carpeta", "~")}{"$" if maquina == "laptop" else "#"}'


def cami(maquines):
    """Punts del camí d’un paquet que passa per aquestes màquines, i on s’atura: al mig de cada
    màquina per on passa (el router), entre l’entrada per una xarxa i la sortida per l’altra."""
    punts, aturades = [], []
    for a, b in zip(maquines, maquines[1:]):
        xarxa = next(x for x in XARXES if (a, x) in ENGANXA and (b, x) in ENGANXA)
        pa, pb = ENGANXA[a, xarxa], ENGANXA[b, xarxa]
        if punts:
            bx, by, bw, bh = LLOCS[a]
            aturades.append((pa[0], by + bh / 2))
            punts.append(aturades[-1])
        punts += [pa, (pa[0], BUS[xarxa]), (pb[0], BUS[xarxa]), pb]
    # Treu els punts repetits i els del mig d’un tram recte (però no les aturades).
    nets = []
    for p in punts:
        if nets and p == nets[-1]:
            continue
        if len(nets) >= 2 and nets[-1] not in aturades:
            a, b = nets[-2], nets[-1]
            if (b[0] - a[0]) * (p[1] - a[1]) == (b[1] - a[1]) * (p[0] - a[0]):
                nets.pop()
        nets.append(p)
    return nets, [nets.index(a) for a in aturades]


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

    def pastilla(id, x, y, contingut, fons='accent', mida=20, color='sobre_accent', **extra):
        """Etiqueta curta arrodonida; x és la vora esquerra."""
        ample = tema.font(mida, 'mitja').getlength(contingut) + 32
        rect(id, x, y, ample, mida + 20, fons, radi=(mida + 20) / 2, **extra)
        text(f'{id}:text', x + ample / 2, y + (mida + 20) / 2, contingut, mida, color, pes='mitja', ancora='mm',
             **{**extra, 'z': extra.get('z', 0) + 1})
        return ample

    # Línia superior: sèrie, lliçó i progrés per passos (sense panell).
    numero, titol = e['llico']
    text('serie', M, 52, 'Xarxes:', 22, 'accent', pes='negreta', ancora='lm')
    text('llico', M + tema.font(22, 'negreta').getlength('Xarxes: '), 52, f'Lliçó {numero}  ·  {titol}', 22,
         pes='mitja', ancora='lm')
    progres(o, e, tema, text, rect)

    terminal(o, e, tema, text, rect)
    mapa(o, e, tema, text, rect, pastilla)

    if e.get('targeta') or e.get('resum') or e.get('quadre'):
        o[:] = [x for x in o if x['id'].startswith(('subtitol', 'serie', 'llico', 'progres'))]
        estil = dict(corba='rebot', durada=.9, retard=.55, entra={'escala': .92, 'dy': 50})
    if e.get('targeta'):
        t = e['targeta']
        etiqueta = f'PAS {t["n"]} DE {t["total"]}'
        amplada = tema.font(26, 'negreta').getlength(etiqueta) + 56
        rect('pas:pill', W / 2 - amplada / 2, 300, amplada, 56, 'accent', radi=28, **estil)
        text('pas:etiqueta', W / 2, 328, etiqueta, 26, 'sobre_accent', pes='negreta', ancora='mm', z=1, **estil)
        text('pas:titol', W / 2, 452, t['titol'], 84, pes='negreta', ancora='mm', **{**estil, 'retard': .7})
        text('pas:objectiu', W / 2, 566, t['objectiu'], 36, 'secundari', ancora='mm', **{**estil, 'retard': .85})
    if e.get('resum'):
        r = e['resum']
        amplada = tema.font(26, 'negreta').getlength('EN RESUM') + 56
        rect('resum:pill', W / 2 - amplada / 2, 170, amplada, 56, 'accent', radi=28, **estil)
        text('resum:etiqueta', W / 2, 198, 'EN RESUM', 26, 'sobre_accent', pes='negreta', ancora='mm', z=1, **estil)
        mida = 40
        ample = max(tema.font(mida, 'mitja').getlength(idea) for idea in r['idees']) + 70
        x0 = (W - ample) / 2
        for i, idea in enumerate(r['idees'][:r.get('visibles', 3)]):
            y = 320 + i * 96
            rect(f'resum:{i}', x0 - 6, y - 26, 52, 52, 'en_marxa', radi=26, **{**estil, 'retard': .6 + i * .1})
            o.append(obj(f'resum:{i}:marca', 'marca', x=x0 + 20, y=y, mida=11, ok=True, color=c['panell'],
                         gruix=4, z=1, **{**estil, 'retard': .6 + i * .1}))
            text(f'resum:{i}:text', x0 + 70, y, idea, mida, pes='mitja', ancora='lm',
                 **{**estil, 'retard': .6 + i * .1})
        if r.get('practica') and r.get('visibles', 3) > len(r['idees']):
            rect('resum:practica', 260, 650, W - 520, 120, 'accent_suau', radi=20, vora='accent', gruix=2,
                 **{**estil, 'retard': .3})
            text('resum:practica:titol', 300, 686, 'PRACTICA', 20, 'accent', pes='negreta', ancora='lm', z=1,
                 **{**estil, 'retard': .3})
            text('resum:practica:text', 300, 728, r['practica'], 28, ancora='lm', z=1, **{**estil, 'retard': .3})

    if e.get('quadre'):
        quadre(o, e['quadre'], tema, text, rect, estil)

    # Franja dels subtítols: tapa el que hi entri quan la càmera s’apropa.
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

    cx, cy, zoom = W / 2, H / 2, 1
    if e.get('camera'):
        cam = e['camera']
        cx, cy, zoom = cam.get('x', cx), cam.get('y', cy), cam.get('zoom', 1.4)
    o.append(obj('_camera', 'camera', cx=cx, cy=cy, zoom=zoom, durada=1.4, corba='suau'))
    return o


def progres(o, e, tema, text, rect):
    """Barra per passos: un tros per pas. Els fets s’omplen; el que fem ara té la vora encesa."""
    W = tema.mida[0]
    n, total = e.get('pas', (0, 0))
    if not total:
        return
    ample, sep, y = 360, 8, 47
    x0 = W - M - ample
    text('progres:text', x0 - 22, 52, f'Pas {n} de {total}' if n else 'Punt de partida', 20, 'secundari',
         pes='mitja', ancora='rm')
    tros = (ample - sep * (total - 1)) / total
    for k in range(total):
        x = x0 + k * (tros + sep)
        actual = k + 1 == n and e.get('fets', 0) < n
        rect(f'progres:{k}', x, y, tros, 10, 'accent_suau' if actual else 'vora', radi=5,
             **({'vora': 'accent', 'gruix': 2} if actual else {}), durada=.5)
        ple = tros if k < e.get('fets', 0) else 0
        rect(f'progres:{k}:ple', x, y, max(ple, 1), 10, 'accent', radi=5, z=1, durada=.8, corba='suau',
             opacitat=1 if ple else 0)


def terminal(o, e, tema, text, rect):
    """La terminal, o dues, una sobre l’altra, quan la lliçó en necessita dues alhora (`altra`):
    la sessió 1 sempre a dalt i la 2 a sota. La que no fem servir queda apagada."""
    x, y, w, h = TERMINAL
    if e.get('editor'):
        editor(o, e['editor'], tema, text, rect)
        return
    if 'altra' not in e:
        caixa(o, e, tema, text, rect, 'terminal', TERMINAL, True)
        return
    dalt = round(h * e.get('divisio', .5))
    regions = {1: (x, y, w, dalt), 2: (x, y + dalt + 16, w, h - dalt - 16)}
    activa = e.get('sessio', 1)
    altra = 2 if activa == 1 else 1
    caixa(o, e, tema, text, rect, 'terminal' if activa == 1 else 'terminal2', regions[activa], True)
    caixa(o, e['altra'], tema, text, rect, 'terminal' if altra == 1 else 'terminal2', regions[altra], False)


def mida_sortida(tema, contingut, lloc):
    """La sortida es fa una mica més petita si no hi cap (una línia de tcpdump), fins a SORTIDA_MIN."""
    mida = SORTIDA
    while mida > SORTIDA_MIN and tema.font(mida, codi=True).getlength(contingut) > lloc:
        mida -= 1
    return mida


def quadre(o, q, tema, text, rect, estil):
    """Una taula a tota la pantalla, amb un títol i una fórmula a dalt. Les files surten a mesura
    que la lliçó les explica, i la que s’explica ara es ressalta."""
    W = tema.mida[0]
    text('quadre:titol', W / 2, 180, q['titol'], 48, pes='negreta', ancora='mm', **estil)
    if q.get('formula'):
        fw = tema.font(34, 'mitja').getlength(q['formula']) + 64
        rect('quadre:formula', W / 2 - fw / 2, 232, fw, 64, 'accent_suau', vora='accent', gruix=2, radi=32,
             **{**estil, 'retard': .65})
        text('quadre:formula:text', W / 2, 264, q['formula'], 34, 'accent', pes='mitja', ancora='mm', z=1,
             **{**estil, 'retard': .65})
    amples = q.get('amples') or [1] * len(q['columnes'])
    x0, total = 90, W - 180
    xs = [x0 + total * sum(amples[:k]) / sum(amples) for k in range(len(amples))]
    rect('quadre:cap', x0, 340, total, 60, 'terminal_capcalera', radi=14, **{**estil, 'retard': .7})
    for k, col in enumerate(q['columnes']):
        text(f'quadre:cap:{k}', xs[k] + 24, 370, col, 24, 'secundari', pes='negreta', ancora='lm', z=1,
             **{**estil, 'retard': .7})
    visibles = q.get('visibles', range(len(q['files'])))
    for i, fila in enumerate(q['files']):
        if i not in visibles:
            continue
        y = 420 + i * 92
        aparicio = dict(corba='rebot', durada=.6, entra={'dy': 24, 'escala': .97})
        if q.get('destaca') == i:
            rect(f'quadre:destaca:{i}', x0, y, total, 80, 'avis_suau', vora='avis', gruix=2, radi=14, z=0,
                 durada=.45, corba='suau', entra={'escala': .98, 'dy': 0})
        else:
            rect(f'quadre:fila:{i}', x0, y, total, 80, 'panell', vora='vora', gruix=1, radi=14, z=0, **aparicio)
        for k, cel in enumerate(fila):
            principal = k == 0
            text(f'quadre:{i}:{k}', xs[k] + 24, y + 40, str(cel), 34 if principal else 29,
                 'accent' if principal else 'text', codi=k in (0, 1), pes='negreta' if principal else 'mitja',
                 ancora='lm', z=1, **aparicio)


def editor(o, ed, tema, text, rect):
    """Un editor de text amb el fitxer obert: la pestanya amb el nom, els números de línia i el codi."""
    c = tema.colors
    x, y, w, h = TERMINAL
    nom, linies = ed['nom'], [str(l) for l in ed.get('linies', [])]
    rect('editor', x, y, w, h, 'terminal_fons', vora='vora', gruix=2, radi=18)
    rect('editor:cap', x + 2, y + 2, w - 4, 52, 'terminal_capcalera', radi=16)
    for i, boto in enumerate(('error', 'avis', 'en_marxa')):
        o.append(obj(f'editor:boto{i}', 'punt', x=x + 30 + i * 24, y=y + 28, r=7, color=c[boto] + 'AA'))
    ample = tema.font(19, 'negreta', codi=True).getlength(nom) + 40
    rect(f'editor:pestanya:{nom}', x + 112, y + 10, ample, 44, 'terminal_fons', radi=10, z=1)
    rect(f'editor:pestanya:{nom}:accent', x + 126, y + 50, ample - 28, 3, 'accent', radi=1, z=2)
    text(f'editor:pestanya:{nom}:text', x + 132, y + 31, nom, 19, 'text', codi=True, pes='negreta', ancora='lm', z=2)
    qui = 'editor de text' + (f" · carpeta {ed['carpeta']}" if ed.get('carpeta') else '')
    text('editor:qui', x + 128 + ample, y + 28, qui, 19, 'secundari', ancora='lm')
    # La mida baixa una mica si alguna línia no hi cap d’ample.
    gutter, lh = 64, 34
    mida = 21
    while mida > 16 and max((tema.font(mida, codi=True).getlength(l) for l in linies), default=0) > w - gutter - 48:
        mida -= 1
    maxim = int((h - 90) // lh)
    ressalta = ed.get('ressalta') or []
    if ressalta:
        a, b = ressalta[0], ressalta[-1]
        primera = max(0, min(len(linies) - maxim, a - 4))
    else:
        primera = 0
    marca = {'yaml': r'^(\s*-?\s*[\w<.-]+:)', 'conf': r'^([\w-]+=?)', 'Dockerfile': r'^([A-Z]+ )',
             'sh': r'^(\s*(?:if|then|else|fi|exec)\b)'}
    tipus_ = 'Dockerfile' if nom == 'Dockerfile' else nom.rsplit('.', 1)[-1]
    font = tema.font(mida, codi=True)
    for k, l in enumerate(linies[primera:primera + maxim]):
        n = primera + k + 1
        ly = y + 74 + k * lh
        text(f'editor:{nom}:num:{n}', x + gutter - 14, ly + 12, str(n), 17, 'secundari', codi=True, ancora='rm',
             z=1, entra={'dy': 0})
        clau = re.match(marca.get(tipus_, r'(?!)'), l)
        if l.lstrip().startswith('#') and not l.startswith('#!'):
            text(f'editor:{nom}:{n}', x + gutter, ly + 2, l, mida, 'secundari', codi=True, z=1, entra={'dy': 0})
        elif clau:
            text(f'editor:{nom}:{n}:clau', x + gutter, ly + 2, clau[1], mida, 'accent', codi=True, z=1,
                 entra={'dy': 0})
            text(f'editor:{nom}:{n}', x + gutter + font.getlength(clau[1]), ly + 2, l[len(clau[1]):], mida, 'text',
                 codi=True, z=1, entra={'dy': 0})
        else:
            text(f'editor:{nom}:{n}', x + gutter, ly + 2, l, mida, 'text', codi=True, z=1, entra={'dy': 0})
    if ressalta and primera < b and a <= primera + maxim:
        # Les línies que expliquem, ressaltades, i la nota a sota, a la dreta.
        ka, kb = max(a, primera + 1) - primera - 1, min(b, primera + maxim) - primera - 1
        ry = y + 74 + ka * lh - 6
        rect(f'editor:ressalta:{nom}:{a}', x + gutter - 8, ry, w - gutter - 16, (kb - ka + 1) * lh, 'avis_suau',
             vora='avis', gruix=2, radi=8, z=0, entra={'dy': 0, 'escala': .95})
        if ed.get('nota'):
            bw = tema.font(22, 'mitja').getlength(ed['nota']) + 36
            # Sota les línies ressaltades, però més avall si taparia el final d’alguna línia.
            bx = x + w - 24 - bw
            kn = kb + 1
            visibles = linies[primera:primera + maxim]
            while kn < len(visibles) and x + gutter + font.getlength(visibles[kn]) > bx - 12:
                kn += 1
            ny = y + 74 + kn * lh - 4
            ny = ny if ny + 50 < y + h else ry - 52
            rect('editor:nota', x + w - 24 - bw, ny, bw, 46, 'avis', radi=12, z=3, durada=.45, corba='suau',
                 entra={'dy': 12})
            text(f'editor:nota:{ed["nota"]}', x + w - 24 - bw + 18, ny + 23, ed['nota'], 22, 'sobre_avis',
                 pes='mitja', ancora='lm', z=4, durada=.45, corba='suau', entra={'dy': 12})


def caixa(o, e, tema, text, rect, id, regio, activa):
    """Una terminal: la barra porta el nom i el color de la màquina, i les seves adreces."""
    c = tema.colors
    x, y, w, h = regio
    maquina = e.get('maquina', 'laptop')
    rect(id, x, y, w, h, 'terminal_fons', vora=maquina if activa else 'vora', gruix=3 if activa else 2, radi=18)
    rect(f'{id}:cap', x + 2, y + 2, w - 4, 52, 'terminal_capcalera', radi=16)
    rect(f'{id}:cap:linia', x + 2, y + 52, w - 4, 3, maquina, radi=0)
    for i, boto in enumerate(('error', 'avis', 'en_marxa')):
        o.append(obj(f'{id}:boto{i}', 'punt', x=x + 30 + i * 24, y=y + 28, r=7, color=c[boto] + 'AA'))
    ample = max(112, tema.font(18, 'negreta').getlength(maquina) + 36)
    rect(f'{id}:lloc', x + 112, y + 12, ample, 32, maquina, radi=16)
    text(f'{id}:lloc:text', x + 112 + ample / 2, y + 28, maquina, 18, 'sobre_accent', codi=True, pes='negreta',
         ancora='mm', z=1)
    adreces = '  ·  '.join(ip for _, ip, _ in INTERFICIES.get(maquina, []))
    text(f'{id}:qui', x + 128 + ample, y + 28, adreces or 'fora del laboratori', 19, 'secundari', codi=bool(adreces),
         ancora='lm')
    if not activa:
        # La terminal que no fem servir queda apagada, però s’hi llegeix el que hi ha.
        rect(f'{id}:apagada', x, y, w, h, c['fons'] + '59', radi=18, z=5)

    linies = e.get('terminal', [])[-max(1, (h - 90) // LINIA_H):]
    amb_nota = None
    for m in reversed(linies if e.get('nota') else []):
        if m['tipus'] != 'ordre':
            break
        if e['nota']['part'] in m['text'] or e['nota']['part'] == m['simbol']:
            amb_nota = m
            break
    for i, l in enumerate(linies):
        ly = y + 74 + i * LINIA_H
        de = l.get('maquina', 'laptop')
        # Franja del color de la màquina on es va escriure cada línia.
        rect(f'{l["id"]}:franja', x + 12, ly - 6, 4, LINIA_H, de, radi=0, z=1, entra={'dy': 0})
        mida = SORTIDA if l.get('resposta') else CODI
        if l['tipus'] == 'ordre':
            while mida > 19 and tema.font(mida, codi=True).getlength(f"{l['simbol']} {l['text']}") > w - 64:
                mida -= 1
            o.append(obj(l['id'], 'ordre', x=x + 32, y=ly, text=l['text'], inici=l['inici'], cps=l['cps'],
                         mida=mida, color=c['text'], prompt=c['secundari' if l.get('resposta') else de],
                         cursor=l is linies[-1] or l.get('cursor', False), z=1, simbol=l['simbol'],
                         entra={'dy': 0}, **({'durada': 0} if l.get('instant') else {})))
        else:
            color = {'error': 'error', 'ok': 'en_marxa', 'text': 'text'}.get(l['tipus'], 'sortida')
            contingut = l['text']
            lloc = w - 64 - (tema.font(16).getlength(l['etiqueta']) + 24 if l.get('etiqueta') else 0)
            ms = mida_sortida(tema, contingut, lloc)
            fs = tema.font(ms, codi=True)
            if fs.getlength(contingut) > lloc:
                while fs.getlength(contingut + '…') > lloc:
                    contingut = contingut[:-1]
                contingut += '…'
            text(l['id'], x + 32, ly + 3, contingut, ms, color, codi=True, z=1, entra={'dy': 10})
            if l.get('etiqueta'):
                text(f'{l["id"]}:etiqueta', x + w - 28, ly + 12, l['etiqueta'], 16, 'secundari', ancora='rm', z=1)
            d = e.get('destaca')
            if d and d['text'] in l['text'] and l is [m for m in linies if m['tipus'] != 'ordre'
                                                       and d['text'] in m['text']][-1]:
                ini = x + 32 + fs.getlength(l['text'][:l['text'].find(d['text'])])
                ample = fs.getlength(d['text'])
                rect(f'destaca:{d["text"]}', ini - 6, ly - 3, ample + 12, ms + 14, 'avis_suau', radi=8,
                     vora='avis', gruix=2, z=0, entra={'dy': 0, 'escala': .9})
                if d.get('nota'):
                    bw = tema.font(22, 'mitja').getlength(d['nota']) + 36
                    bx = max(x + 24, min(ini, x + w - 24 - bw))
                    ny = ly + 38 if i < len(linies) - 1 or ly + 90 < y + h else ly - 52
                    rect('destaca:nota', bx, ny, bw, 46, 'avis', radi=12, z=3, durada=.45, corba='suau',
                         entra={'dy': 12})
                    text(f'destaca:nota:{d["nota"]}', bx + 18, ny + 23, d['nota'], 22, 'sobre_avis', pes='mitja',
                         ancora='lm', z=4, durada=.45, corba='suau', entra={'dy': 12})
        if e.get('premuda') and l is linies[-1] and l['tipus'] == 'ordre':
            tecla_, n = e['premuda']
            font = tema.font(mida, codi=True)
            tx = x + 32 + font.getlength(f"{l['simbol']} {l['text']}") + 34
            ample = tema.font(20, 'negreta').getlength(tecla_) + 28
            estil = dict(corba='rebot', durada=.45, entra={'escala': .6, 'dy': 0})
            rect(f'premuda:{n}', tx, ly - 4, ample, 40, 'terminal_capcalera', radi=8, vora='accent', gruix=2, z=3,
                 **estil)
            text(f'premuda:{n}:text', tx + ample / 2, ly + 16, tecla_, 20, 'accent', pes='negreta', ancora='mm',
                 z=4, **estil)
        if l is amb_nota:
            # Explicació d’una part de l’ordre: subratllat i bafarada a sota.
            part, nota = e['nota']['part'], e['nota']['text']
            font = tema.font(mida, codi=True)
            if part in l['text']:
                inici = x + 32 + font.getlength(l['simbol'] + ' ') + font.getlength(l['text'][:l['text'].find(part)])
            else:
                inici = x + 32
            ample = font.getlength(part)
            rect(f'nota:sub:{part}', inici, ly + 35, ample, 5, 'accent', radi=2, z=3, entra={'dy': 0, 'escala': .4})
            fn = tema.font(24, 'mitja')
            bw = fn.getlength(nota) + 40
            bx = max(x + 24, min(inici, x + w - 24 - bw))
            rect('nota', bx, ly + 58, bw, 54, 'accent', radi=14, z=3, durada=.45, corba='suau', entra={'dy': 14})
            px = min(max(inici + ample / 2, bx + 22), bx + bw - 22)
            rect('nota:punta', px - 9, ly + 50, 18, 18, 'accent', radi=3, z=3, durada=.45, corba='suau',
                 entra={'dy': 14})
            text(f'nota:text:{nota}', bx + 20, ly + 85, nota, 24, 'sobre_accent', pes='mitja', ancora='lm', z=4,
                 durada=.45, corba='suau', entra={'dy': 14})


def mapa(o, e, tema, text, rect, pastilla):
    """La xarxa: zones, màquines amb les seves interfícies, enllaços, paquets i la taula de rutes."""
    c = tema.colors
    x, y, w, h = DIAGRAMA
    rect('diagrama', x, y, w, h, vora='vora', gruix=1, radi=18, durada=.7, corba='suau')
    text('diagrama:titol', x + 32, y + 30, 'LA XARXA', 18, 'secundari', pes='negreta', ancora='lm')
    maquines = e.get('maquines') or {}
    salt = dict(corba='rebot', durada=.8, entra={'escala': .9, 'dy': 24})

    def comu(id, tx, ty, adreca, mida, xarxa, z):
        # La part de l’adreça que comparteixen totes les màquines de la xarxa, ressaltada.
        prefix = (e.get('comu') or {}).get(xarxa)
        if prefix and adreca.startswith(prefix):
            ample = tema.font(mida, codi=True).getlength(prefix)
            rect(id, tx - 4, ty - mida * .75, ample + 5, mida * 1.5, 'avis_suau', vora='avis', gruix=2, radi=6, z=z,
                 corba='rebot', durada=.5, entra={'escala': .8, 'dy': 0})

    # Les xarxes: una zona de color amb el nom i l’adreça de xarxa.
    for nom in e.get('xarxes') or []:
        (zx, zy, zw, zh), adreca, lloc = XARXES[nom]
        rect(f'xarxa:{nom}', zx, zy, zw, zh, f'{nom}_suau', vora=nom, gruix=2, radi=22, z=0, **salt)
        ty = zy + 24 if lloc == 'dalt' else zy + zh - 24
        fn = tema.font(20, 'negreta', codi=True)
        text(f'xarxa:{nom}:nom', zx + 22, ty, nom, 20, nom, codi=True, pes='negreta', ancora='lm', z=1, **salt)
        text(f'xarxa:{nom}:adreca', zx + 34 + fn.getlength(nom), ty, adreca, 19, nom, codi=True, ancora='lm', z=1,
             **salt)
        comu(f'xarxa:{nom}:comu', zx + 34 + fn.getlength(nom), ty, adreca, 19, nom, 0)

    # Els enllaços: de cada màquina al «cable» de la seva xarxa, i el cable entre elles.
    for xarxa in e.get('xarxes') or []:
        punts = [ENGANXA[m, xarxa] for m in maquines if (m, xarxa) in ENGANXA]
        for m, (px, py) in zip([m for m in maquines if (m, xarxa) in ENGANXA], punts):
            o.append(obj(f'enllac:{xarxa}:{m}', 'linia', x1=px, y1=py, x2=px, y2=BUS[xarxa], color=c[xarxa],
                         gruix=4, z=1))
        xs = [p[0] for p in punts]
        if len(set(xs)) > 1:
            o.append(obj(f'enllac:{xarxa}:bus', 'linia', x1=min(xs), y1=BUS[xarxa], x2=max(xs), y2=BUS[xarxa],
                         color=c[xarxa], gruix=4, z=1))

    for nom, m in maquines.items():
        bx, by, bw, bh = LLOCS[nom]
        activa = nom == e.get('maquina', 'laptop') or (nom == (e.get('altra') or {}).get('maquina'))
        estat = m.get('estat')
        vora = {'ok': 'en_marxa', 'error': 'error'}.get(estat, nom)
        rect(f'maq:{nom}', bx, by, bw, bh, 'panell', vora=vora, gruix=4 if activa or estat else 2, radi=18, z=2,
             ombra=True, **salt)
        o.append(obj(f'maq:{nom}:punt', 'punt', x=bx + 28, y=by + 30, r=9, color=c[nom], z=3, **salt))
        text(f'maq:{nom}:nom', bx + 46, by + 30, nom, 26, nom, codi=True, pes='negreta', ancora='lm', z=3, **salt)
        fn = tema.font(26, 'negreta', codi=True)
        text(f'maq:{nom}:rol', bx + 46 + fn.getlength(nom) + 16, by + 31, m.get('nota', ROLS[nom]), 18,
             'secundari', ancora='lm', z=3, **salt)
        # Les interfícies: una pastilla amb el nom i l’adreça, del color de la seva xarxa.
        ix = bx + 18
        for nom_if, ip, xarxa in INTERFICIES[nom]:
            fi = tema.font(18, codi=True)
            ample = fi.getlength(f'{nom_if} {ip}') + 30
            rect(f'maq:{nom}:if:{nom_if}', ix, by + 54, ample, 32, f'{xarxa}_suau', vora=xarxa, gruix=2, radi=10, z=3,
                 **salt)
            text(f'maq:{nom}:if:{nom_if}:text', ix + 14, by + 70, nom_if, 18, xarxa, codi=True, pes='negreta',
                 ancora='lm', z=4, **salt)
            text(f'maq:{nom}:if:{nom_if}:ip', ix + 14 + fi.getlength(nom_if + ' '), by + 70, ip, 18, 'text',
                 codi=True, ancora='lm', z=4, **salt)
            comu(f'maq:{nom}:if:{nom_if}:comu', ix + 14 + fi.getlength(nom_if + ' '), by + 70, ip, 18, xarxa, 3)
            ix += ample + 12
        # Els ports que escolten: pastilles damunt de la vora de dalt, a la dreta («:80 nginx»).
        px = bx + bw - 34
        for p in reversed(m.get('ports') or []):
            fp = tema.font(17, 'negreta', codi=True)
            etiqueta = f':{p["port"]} {p.get("nom", "")}'.strip()
            ample = fp.getlength(etiqueta) + 26
            px -= ample
            vora_p = {'nou': 'en_marxa', 'tancat': 'error'}.get(p.get('estat'), nom)
            rect(f'maq:{nom}:port:{p["port"]}', px, by - 15, ample, 30, 'panell', vora=vora_p, gruix=2, radi=15,
                 z=4, corba='rebot', durada=.6, entra={'escala': .6, 'dy': 0})
            text(f'maq:{nom}:port:{p["port"]}:text', px + 13, by, etiqueta, 17, vora_p, codi=True, pes='negreta',
                 ancora='lm', z=5, corba='rebot', durada=.6, entra={'escala': .6, 'dy': 0})
            px -= 10
        if estat in ('ok', 'error'):
            # Una insígnia a la cantonada: ✔ (ha anat bé) o ✕ (hi ha un problema).
            color = 'en_marxa' if estat == 'ok' else 'error'
            insignia = dict(corba='rebot', durada=.6, entra={'escala': .4, 'dy': 0})
            rect(f'maq:{nom}:insignia:{estat}', bx + bw - 22, by - 18, 40, 40, color, vora='panell', gruix=3, radi=20,
                 z=5, **insignia)
            o.append(obj(f'maq:{nom}:marca:{estat}', 'marca', x=bx + bw - 2, y=by + 2, mida=8, ok=estat == 'ok',
                         color=c['panell'], gruix=4, z=6, **insignia))

    # Paquets: un punt amb una etiqueta (i les adreces) que salta de màquina en màquina.
    for k, p in enumerate(e.get('paquets') or []):
        punts, parades = cami(p['cami'])
        color = p.get('color', p['cami'][0])
        o.append(obj(f'paquet:{k}:{p["text"]}:{p.get("des_de", 0)}', 'paquet', punts=punts, parades=parades,
                     des_de=p.get('des_de', 0) + p.get('retard', 0), text=p['text'], cap=p.get('cap'),
                     cap2=p.get('cap2'), canvia=p.get('canvia', 0),
                     color=c[color], ok=p.get('ok', True), atura=p.get('atura', .85), queda=p.get('queda', False),
                     velocitat=p.get('velocitat', 420), pausa=.45, limit=x + w - 12, z=8, entra={'dy': 0},
                     durada=0))

    # La taula de rutes d’una màquina, a sota del mapa.
    if e.get('taula'):
        taula(o, e['taula'], tema, text, rect)

    # Notes: a la part de baix de la zona d’internet.
    for k, nota in enumerate(e.get('notes') or []):
        ny = 692 - k * 56
        fn = tema.font(22, 'mitja')
        ample = fn.getlength(nota['text']) + 40
        color = nota.get('color', 'accent')
        rect(f'nota:{nota["text"]}', 444 - ample / 2, ny, ample, 46, f'{color}_suau' if f'{color}_suau' in c
             else 'panell', vora=color, gruix=2, radi=23, z=5, corba='rebot', entra={'escala': .8, 'dy': 10})
        text(f'nota:{nota["text"]}:text', 444, ny + 23, nota['text'], 22, color, pes='mitja', ancora='mm', z=6,
             corba='rebot', entra={'escala': .8, 'dy': 10})


def taula(o, t, tema, text, rect):
    """Taula de rutes: cada fila diu «per anar a aquesta xarxa, envia-ho per aquí»."""
    x, y, w, h = TAULA
    nom = t['maquina']
    estil = dict(corba='suau', durada=.6, entra={'dy': 20})
    rect('taula', x, y, w, h, 'panell', vora=nom, gruix=2, radi=16, z=2, **estil)
    text('taula:titol', x + 22, y + 22, 'TAULA DE RUTES', 16, 'secundari', pes='negreta', ancora='lm', z=3, **estil)
    fn = tema.font(16, 'negreta')
    text(f'taula:maquina:{nom}', x + 34 + fn.getlength('TAULA DE RUTES'), y + 22, nom, 18, nom, codi=True,
         pes='negreta', ancora='lm', z=3, **estil)
    text('taula:cap:desti', x + 22, y + 48, 'per anar a', 15, 'secundari', ancora='lm', z=3, **estil)
    text('taula:cap:via', x + 300, y + 48, 'envia-ho', 15, 'secundari', ancora='lm', z=3, **estil)
    for k, (desti, via) in enumerate(t['files']):
        fy = y + 76 + k * 30
        clau = f'taula:{nom}:{desti}'
        if k == t.get('nova'):
            rect(f'{clau}:nova', x + 10, fy - 14, w - 20, 28, 'en_marxa_suau', vora='en_marxa', gruix=2, radi=8, z=3,
                 corba='rebot', entra={'escala': .9, 'dy': 0})
        if k == t.get('destaca'):
            rect(f'{clau}:destaca', x + 10, fy - 14, w - 20, 28, 'avis_suau', vora='avis', gruix=2, radi=8, z=3,
                 corba='rebot', entra={'escala': .9, 'dy': 0})
        text(f'{clau}:desti', x + 22, fy, desti, 19, 'text', codi=True, ancora='lm', z=4, **estil)
        text(f'{clau}:via', x + 300, fy, via, 19, 'text', codi=True, ancora='lm', z=4, **estil)


def tipus(pintor):
    """Tipus propis de la sèrie: `paquet` (salta de màquina en màquina) i `tecleja`."""

    def paquet(im, o, t):
        """Un paquet que fa el camí una vegada, s’atura un moment a cada màquina del mig i, amb
        `ok: false`, es queda a la fracció `atura` del camí amb una ✕. Amb `cap2` (NAT), el router
        on s’atura per `canvia`-èsima vegada en reescriu les adreces: s’hi espera més, un anell
        groc marca el canvi i l’etiqueta passa de `cap` a `cap2`."""
        local = t - o['des_de']
        if local < 0:
            return
        punts, v, pausa = o['punts'], o.get('velocitat', 420), o.get('pausa', .45)
        trams = [math.dist(a, b) for a, b in zip(punts, punts[1:])]
        total = sum(trams)
        ok = o.get('ok', True)
        fins = total if ok else total * o.get('atura', .85)
        # Recorre el camí: temps de cada tram i les parades a les màquines del mig.
        s, temps, x, y = 0, local, *punts[0]
        arribat, passades, nat = True, 0, None    # nat: fracció de la parada on canvien les adreces
        canvia = o.get('canvia', 0) if o.get('cap2') else None
        for k, llarg in enumerate(trams):
            if s >= fins:
                break
            tros = min(llarg, fins - s)
            durada = tros / v
            if temps < durada:
                q = suau(temps / durada) if k in (0, len(trams) - 1) else temps / durada
                a, b = punts[k], punts[k + 1]
                x, y = a[0] + (b[0] - a[0]) * q * tros / llarg, a[1] + (b[1] - a[1]) * q * tros / llarg
                arribat = False
                break
            temps -= durada
            s += tros
            a, b = punts[k], punts[k + 1]
            x, y = a[0] + (b[0] - a[0]) * tros / llarg, a[1] + (b[1] - a[1]) * tros / llarg
            if k + 1 in o.get('parades', []) and s < fins:
                espera = pausa * 2.6 if passades == canvia else pausa
                if temps < espera:
                    arribat = False
                    if passades == canvia:
                        nat = temps / espera
                    break
                temps -= espera
                passades += 1
        despres = temps if arribat else 0
        if arribat and despres > (2.6 if not ok else .5) and not o.get('queda'):
            return
        alfa = min(1, local / .2)
        if arribat and not o.get('queda'):
            alfa *= 1 - clamp((despres - (2.2 if not ok else .1)) / .4)
        capa = Image.new('RGBA', im.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(capa)
        pintor.punt(capa, {'x': x, 'y': y, 'r': 13, 'color': '#FFFFFF'}, t)
        pintor.punt(capa, {'x': x, 'y': y, 'r': 10, 'color': o['color']}, t)
        if nat is not None:
            # El router reescriu les adreces: un anell groc que creix i s’esvaeix.
            for k in range(2):
                q = clamp(nat * 1.6 - k * .35)
                if 0 < q < 1:
                    r = 16 + 40 * q
                    color = pintor.color('avis')[:7] + f'{round(230 * (1 - q)):02X}'
                    d.ellipse((x - r, y - r, x + r, y + r), outline=color, width=4)
        if o.get('text'):
            font, fc = pintor.tema.font(18, 'negreta'), pintor.tema.font(15, codi=True)
            cap = o.get('cap')
            if canvia is not None and (passades > canvia or (nat is not None and nat > .45)):
                cap = o['cap2']
            ample = max(font.getlength(o['text']), *(fc.getlength(c) for c in (o.get('cap'), o.get('cap2')) if c), 0) + 28
            alt = 54 if cap else 34
            bx = x + 22 if x + 22 + ample < o.get('limit', 1e9) else x - 22 - ample
            pintor.rect(capa, {'x': bx, 'y': y - alt / 2, 'w': ample, 'h': alt, 'radi': 12, 'fons': o['color']}, t)
            if nat is not None and nat > .45:
                # L’etiqueta acabada de reescriure, amb la vora groga i «NAT» a sobre.
                d.rounded_rectangle((bx - 4, y - alt / 2 - 4, bx + ample + 4, y + alt / 2 + 4), radius=15,
                                    outline=pintor.color('avis'), width=4)
                pintor.rect(capa, {'x': bx + 10, 'y': y - alt / 2 - 28, 'w': 52, 'h': 24, 'radi': 8, 'fons': 'avis'}, t)
                d.text((bx + 36, y - alt / 2 - 16), 'NAT', font=pintor.tema.font(15, 'negreta'),
                       fill=pintor.color('sobre_avis'), anchor='mm')
            if cap:
                d.text((bx + 14, y - 13), o['text'], font=font, fill='#FFFFFF', anchor='lm')
                d.text((bx + 14, y + 12), cap, font=fc, fill='#FFFFFFDD', anchor='lm')
            else:
                d.text((bx + 14, y), o['text'], font=font, fill='#FFFFFF', anchor='lm')
        if not ok and arribat:
            pintor.marca(capa, {'x': x, 'y': y, 'mida': 14, 'ok': False, 'color': 'error', 'gruix': 6}, t)
        if alfa < 1:
            capa.putalpha(capa.getchannel('A').point(lambda val: round(val * alfa)))
        im.paste(capa, (0, 0), capa)

    def tecleja(im, o, t):
        """Text que s’escriu lletra a lletra, amb un cursor de bloc que parpelleja al final."""
        font = pintor.font(o)
        text = o['text']
        n = int(clamp((t - o['inici']) * o.get('cps', 16) / len(text)) * len(text))
        d = ImageDraw.Draw(im)
        d.text((o['x'], o['y']), text[:n], font=font, fill=pintor.color(o.get('color', 'text')))
        if n < len(text) or int(t * 1.6) % 2 == 0:
            mida = o['mida']
            cx = o['x'] + font.getlength(text[:n]) + mida * .12
            d.rectangle((cx, o['y'] + mida * .18, cx + mida * .48, o['y'] + mida * 1.02),
                        fill=pintor.color(o.get('cursor', 'accent')))

    return {'paquet': paquet, 'tecleja': tecleja}
