"""Vistes de la sèrie d’SSH: dues màquines, el que viatja entre elles i on escrivim.

Com a Docker i Terminal, només hi ha dues zones: a l’esquerra, **Què passa**, amb una targeta
per màquina (`laptop`, `server`) i el camí entre elles, per on viatgen els missatges; a la
dreta, la **terminal**, on s’escriu cada ordre i se n’expliquen les parts abans d’executar-la.
A dalt, la línia amb la lliçó i el progrés; a baix, els subtítols. També hi ha la **pantalla de
pas** i el **resum** final, que buiden tot el que hi ha.

Cada màquina té el seu color (`laptop`, `server`, `bastion` al tema), el mateix a la seva
targeta, a la barra de la terminal, a la vora i al prompt. La barra diu «LOCAL» o «REMOT».
`ssh` no obre cap finestra: la mateixa terminal canvia de color quan entrem al servidor, i
cada línia es queda amb una franja del color de la màquina on es va escriure.

Estat (claus de `estat`):

    maquina: server                  on escrivim ara (per defecte, laptop)
    maquines:                        les targetes de l’esquema, en ordre d’esquerra a dreta
      laptop: {fitxers: [...]}
      server: {servei: 'sshd :22', fitxers: [...]}
                                     cada fitxer: {nom, tipus: privada | publica | fitxer,
                                     nota, linia (contingut, en petit), estat: ok | error | nou}
    connexio: tub                    el camí entre les màquines: `tub` (canal xifrat, amb cadenat)
    missatges: [{de: laptop, a: server, text: clau pública, ok: false, retard: 0, fitxer: true}]
                                     punts amb etiqueta que viatgen una vegada; amb `ok: false`
                                     s’aturen abans d’arribar amb una ✕; amb `fitxer`, és la
                                     còpia d’un fitxer (la clau pública), no un missatge
    notes: [{text, color}]           pastilles a sota de les màquines
    destaca: {text, nota}            ressalta un tros de l’última sortida que el conté
    premuda: [Retorn, n]             la tecla que premem, al costat del cursor
    camera: {x, y, zoom}             apropament
    altra: {maquina, terminal, …}    la segona terminal, a sota (l’acció `sessio: 2` la crea i hi
                                     canvia, `sessio: 1` torna a la de dalt, `sessio: 0` la tanca)
    divisio: .56                     quina part de l’alçada fa la terminal de dalt
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from motor.animacio import clamp, obj, sortida, suau  # noqa: E402
from motor import apren  # noqa: E402

M = 64
DIAGRAMA = (M, 96, 760, 830)             # x, y, amplada, alçada: esquema a l’esquerra
TERMINAL = (856, 96, 1000, 830)          # terminal a la dreta, amb tota l’alçada
CODI, SORTIDA, LINIA_H, LINIES_MAX = 26, 22, 42, 17
FRANJA = 944
USUARI = 'ermessenda'
ROLS = {'laptop': 'des d’on treballem', 'server': 'el servidor', 'bastion': 'la porta d’entrada',
        'ordinador': 'el teu, de veritat'}
# On escrivim: la barra de la terminal ho diu amb una etiqueta i un text.
LLOCS = {'laptop': 'LOCAL', 'ordinador': 'ORDINADOR'}
TARGETA_H, TARGETA_Y, SEPARACIO = 236, 160, 200   # targetes una sota l’altra, i el camí entre elles
TRES_H, TRES_SEPARACIO = 184, 46                   # amb tres màquines (el bastió), més juntes i les notes a sota
CAMI_X = DIAGRAMA[0] + 150                         # el camí baixa per l’esquerra; les etiquetes, a la dreta


def prompt(e):
    """Prompt de bash a Ubuntu, amb l’usuari i la màquina: «ermessenda@laptop:~$»."""
    return e.get('prompt') or f'{USUARI}@{e.get("maquina", "laptop")}:{e.get("carpeta", "~")}$'


def caixes(e):
    """Posició de la targeta de cada màquina: la primera a dalt i la següent a sota."""
    x, y, w, h = DIAGRAMA
    noms = list(e.get('maquines') or {})
    th, sep = (TRES_H, TRES_SEPARACIO) if len(noms) > 2 else (TARGETA_H, SEPARACIO)
    return {nom: (x + 32, TARGETA_Y + i * (th + sep), w - 64, th) for i, nom in enumerate(noms)}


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

    # Línia superior: sèrie, lliçó i progrés (sense panell).
    numero, titol = e['llico']
    text('serie', M, 52, 'SSH:', 22, 'accent', pes='negreta', ancora='lm')
    text('llico', M + tema.font(22, 'negreta').getlength('SSH: '), 52, f'Lliçó {numero}  ·  {titol}', 22,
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

    terminal(o, e, tema, text, rect, pastilla)
    esquema(o, e, tema, text, rect, pastilla)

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
        text('pas:objectiu', W / 2, 566, t['objectiu'], 36, 'secundari', ancora='mm', **{**estil, 'retard': .85})
    if e.get('apren'):
        apren.dibuixa(e['apren'], tema, text, rect, estil)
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
            o.append(obj(f'resum:{i}:marca', 'marca', x=x0 + 20, y=y, mida=11, ok=True, color=c['terminal_fons'],
                         gruix=4, z=1, **{**estil, 'retard': .6 + i * .1}))
            text(f'resum:{i}:text', x0 + 70, y, idea, mida, pes='mitja', ancora='lm',
                 **{**estil, 'retard': .6 + i * .1})
        if r.get('practica') and r.get('visibles', 3) > len(r['idees']):
            rect('resum:practica', 260, 650, W - 520, 120, 'accent_suau', radi=20, vora='accent', gruix=1,
                 **{**estil, 'retard': .3})
            text('resum:practica:titol', 300, 686, 'PRACTICA', 20, 'accent', pes='negreta', ancora='lm', z=1,
                 **{**estil, 'retard': .3})
            text('resum:practica:text', 300, 728, r['practica'], 28, ancora='lm', z=1, **{**estil, 'retard': .3})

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


def terminal(o, e, tema, text, rect, pastilla):
    """La terminal, o dues, una sobre l’altra, quan la lliçó en necessita dues alhora (`altra`):
    la sessió 1 sempre a dalt i la 2 a sota. La que no fem servir queda apagada."""
    x, y, w, h = TERMINAL
    if 'altra' not in e:
        caixa(o, e, tema, text, rect, 'terminal', TERMINAL, True)
        return
    dalt = round(h * e.get('divisio', .56))
    regions = {1: (x, y, w, dalt), 2: (x, y + dalt + 16, w, h - dalt - 16)}
    activa = e.get('sessio', 1)
    altra = 2 if activa == 1 else 1
    caixa(o, e, tema, text, rect, 'terminal' if activa == 1 else 'terminal2', regions[activa], True)
    caixa(o, e['altra'], tema, text, rect, 'terminal' if altra == 1 else 'terminal2', regions[altra], False)


def caixa(o, e, tema, text, rect, id, regio, activa):
    """Una terminal: la barra diu on escrivim (LOCAL o REMOT) i porta el color de la màquina."""
    c = tema.colors
    x, y, w, h = regio
    maquina = e.get('maquina', 'laptop')
    rect(id, x, y, w, h, 'terminal_fons', vora=maquina if activa else 'vora', gruix=2, radi=18)
    rect(f'{id}:cap', x + 2, y + 2, w - 4, 52, 'terminal_capcalera', radi=16)
    rect(f'{id}:cap:linia', x + 2, y + 52, w - 4, 3, maquina, radi=0)
    for i, boto in enumerate(('error', 'avis', 'en_marxa')):
        o.append(obj(f'{id}:boto{i}', 'punt', x=x + 30 + i * 24, y=y + 28, r=7, color=c[boto] + '99'))
    lloc = LLOCS.get(maquina, 'REMOT')
    ample = max(112, tema.font(18, 'negreta').getlength(lloc) + 36)
    rect(f'{id}:lloc', x + 112, y + 12, ample, 32, maquina, radi=16)
    text(f'{id}:lloc:text', x + 112 + ample / 2, y + 28, lloc, 18, 'terminal_fons', pes='negreta', ancora='mm',
         z=1)
    qui = 'el teu ordinador, fora del laboratori' if maquina == 'ordinador' else f'{USUARI}@{maquina}'
    text(f'{id}:qui', x + 128 + ample, y + 28, qui, 20, maquina, codi=maquina != 'ordinador', ancora='lm')
    if not activa:
        # La terminal que no fem servir queda apagada, però s’hi llegeix el que hi ha.
        rect(f'{id}:apagada', x, y, w, h, c['terminal_fons'] + '73', radi=18, z=5)

    linies = e.get('terminal', [])[-max(1, (h - 96) // LINIA_H):]
    # La línia on entra el fantasma: l’última ordre que conté el tros després del qual va.
    ghost = None
    if e.get('fantasma'):
        ghost = next((m for m in reversed(linies) if m['tipus'] == 'ordre'
                      and m['text'].startswith(e['fantasma']['despres'])), None)
    amb_nota = None
    for m in reversed(linies if e.get('nota') else []):
        if m['tipus'] != 'ordre':
            break
        if e['nota']['part'] in m['text'] or e['nota']['part'] == m['simbol'] or (
                m is ghost and e['nota']['part'] == e['fantasma']['text']):
            amb_nota = m
            break
    for i, l in enumerate(linies):
        ly = y + 76 + i * LINIA_H
        de = l.get('maquina', 'laptop')
        # Franja del color de la màquina on es va escriure cada línia.
        rect(f'{l["id"]}:franja', x + 12, ly - 6, 4, LINIA_H, de, radi=0, z=1, entra={'dy': 0})
        mida = SORTIDA if l.get('resposta') else CODI
        if l['tipus'] == 'ordre':
            while mida > 19 and tema.font(mida, codi=True).getlength(f"{l['simbol']} {l['text']}") > w - 64:
                mida -= 1
            f = e.get('fantasma')
            if f and l is ghost:
                fantasma(o, l, f, x + 32, ly, mida, de, tema, text, rect)
            else:
                o.append(obj(l['id'], 'ordre', x=x + 32, y=ly, text=l['text'], inici=l['inici'], cps=l['cps'],
                             mida=mida, color=c['text'], prompt=c['secundari' if l.get('resposta') else de],
                             cursor=l is linies[-1] or l.get('cursor', False), z=1, simbol=l['simbol'],
                             entra={'dy': 0}, **({'durada': 0} if l.get('instant') else {})))
        else:
            color = {'error': 'error', 'ok': 'en_marxa', 'text': 'text'}.get(l['tipus'], 'secundari')
            contingut, fs = l['text'], tema.font(SORTIDA, codi=True)
            lloc = w - 64 - (tema.font(16).getlength(l['etiqueta']) + 24 if l.get('etiqueta') else 0)
            if fs.getlength(contingut) > lloc:
                while fs.getlength(contingut + '…') > lloc:
                    contingut = contingut[:-1]
                contingut += '…'
            text(l['id'], x + 32, ly + 2, contingut, SORTIDA, color, codi=True, z=1, entra={'dy': 10})
            if l.get('etiqueta'):
                text(f'{l["id"]}:etiqueta', x + w - 28, ly + 12, l['etiqueta'], 16, 'secundari', ancora='rm', z=1)
            d = e.get('destaca')
            if d and d['text'] in l['text'] and l is [m for m in linies if m['tipus'] != 'ordre'
                                                       and d['text'] in m['text']][-1]:
                ini = x + 32 + fs.getlength(l['text'][:l['text'].find(d['text'])])
                ample = fs.getlength(d['text'])
                rect(f'destaca:{d["text"]}', ini - 6, ly - 4, ample + 12, SORTIDA + 14, 'avis_suau', radi=8,
                     vora='avis', gruix=2, z=0, entra={'dy': 0, 'escala': .9})
                if d.get('nota'):
                    bw = tema.font(22, 'mitja').getlength(d['nota']) + 36
                    bx = max(x + 24, min(ini, x + w - 24 - bw))
                    rect('destaca:nota', bx, ly + 38, bw, 46, 'avis', radi=12, z=3, durada=.45, corba='suau',
                         entra={'dy': 12})
                    text(f'destaca:nota:{d["nota"]}', bx + 18, ly + 61, d['nota'], 22, 'terminal_fons', pes='mitja',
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
            if l is ghost and part == e['fantasma']['text']:
                inici = x + 32 + font.getlength(l['simbol'] + ' ') + font.getlength(e['fantasma']['despres'] + ' ')
            elif part in l['text']:
                inici = x + 32 + font.getlength(l['simbol'] + ' ') + font.getlength(l['text'][:l['text'].find(part)])
            else:
                inici = x + 32
            ample = font.getlength(part)
            rect(f'nota:sub:{part}', inici, ly + 36, ample, 5, 'accent', radi=2, z=3, entra={'dy': 0, 'escala': .4})
            fn = tema.font(24, 'mitja')
            bw = fn.getlength(nota) + 40
            bx = max(x + 24, min(inici, x + w - 24 - bw))
            rect('nota', bx, ly + 58, bw, 54, 'accent', radi=14, z=3, durada=.45, corba='suau', entra={'dy': 14})
            px = min(max(inici + ample / 2, bx + 22), bx + bw - 22)
            rect('nota:punta', px - 9, ly + 50, 18, 18, 'accent', radi=3, z=3, durada=.45, corba='suau',
                 entra={'dy': 14})
            text(f'nota:text:{nota}', bx + 20, ly + 85, nota, 24, 'sobre_accent', pes='mitja', ancora='lm', z=4,
                 durada=.45, corba='suau', entra={'dy': 14})


def fantasma(o, l, f, x, y, mida, maquina, tema, text, rect):
    """Una opció que no escrivim però que hi podria anar (`-p 2222`): la resta de l’ordre es
    desplaça per fer-li lloc, i hi apareix en turquesa, transparent i amb una vora discontínua.
    Quan el fantasma se’n va, l’ordre torna a ser la de sempre."""
    c = tema.colors
    font = tema.font(mida, codi=True)
    davant = f['despres'] + ' '
    resta = l['text'][len(davant):]
    forat = font.getlength(f['text'] + ' ')
    x0 = x + font.getlength(l['simbol'] + ' ')
    gx = x0 + font.getlength(davant)
    o.append(obj(l['id'], 'ordre', x=x, y=y, text=davant.rstrip(), mida=mida, color=c['text'], prompt=c[maquina],
                 cursor=False, z=1, simbol=l['simbol'], entra={'dy': 0}))
    # La resta llisca cap a la dreta. En tancar (`tancant`), el fantasma s’esvaeix i la resta torna
    # al seu lloc; després, l’ordre sencera la substitueix just a sobre.
    tancant = f.get('tancant')
    o.append(obj(f'{l["id"]}:resta', 'text', x=gx if tancant else gx + forat, y=y, text=resta, mida=mida, codi=True,
                 color=c['text'], z=1, durada=.6, corba='suau', entra={'dx': -forat, 'dy': 0, 'opacitat': 1},
                 surt={'opacitat': 0}))
    if tancant:
        return
    ample = font.getlength(f['text'])
    estil = dict(durada=.6, retard=.35, corba='suau', entra={'escala': .7, 'dy': 0, 'opacitat': 0})
    text(f'fantasma:{f["text"]}', gx, y, f['text'], mida, 'accent', codi=True, z=2, opacitat=.75, **estil)
    for k, (x1, y1, x2, y2) in enumerate(((gx - 6, y - 6, gx + ample + 6, y - 6),
                                          (gx - 6, y + mida + 8, gx + ample + 6, y + mida + 8),
                                          (gx - 6, y - 6, gx - 6, y + mida + 8),
                                          (gx + ample + 6, y - 6, gx + ample + 6, y + mida + 8))):
        o.append(obj(f'fantasma:vora{k}', 'linia', x1=x1, y1=y1, x2=x2, y2=y2, color=c['accent'], gruix=2,
                     discontinua=True, z=2, **estil))


def esquema(o, e, tema, text, rect, pastilla):
    """Què passa: les màquines, els seus fitxers i el que viatja entre elles."""
    c = tema.colors
    x, y, w, h = DIAGRAMA
    rect('diagrama', x, y, w, h, vora='vora', gruix=1, radi=18, durada=.7, corba='suau')
    text('diagrama:titol', x + 32, y + 30, 'QUÈ PASSA', 18, 'secundari', pes='negreta', ancora='lm')
    maquines = e.get('maquines') or {}
    pos = caixes(e)
    salt = dict(corba='rebot', durada=.8, entra={'escala': .85, 'dy': 30})
    noms = list(maquines)

    # El camí entre màquines veïnes: discontinu, o un tub amb cadenat quan la connexió és xifrada.
    for a, b in zip(noms, noms[1:]):
        y1, y2 = pos[a][1] + pos[a][3], pos[b][1]
        if e.get('connexio') == 'tub':
            rect(f'tub:{a}:{b}', CAMI_X - 22, y1 - 4, 44, y2 - y1 + 8, 'accent_suau', vora='accent', gruix=2,
                 radi=22, z=1, corba='rebot', entra={'escala': .6, 'dy': 0})
            o.append(obj(f'tub:{a}:{b}:cadenat', 'cadenat', x=CAMI_X - 70, y=(y1 + y2) / 2, mida=30,
                         color=c['accent'], z=3, corba='rebot', entra={'escala': .3, 'dy': 0}))
        else:
            o.append(obj(f'cami:{a}:{b}', 'linia', x1=CAMI_X, y1=y1 + 8, x2=CAMI_X, y2=y2 - 8, color=c['vora'],
                         gruix=3, discontinua=True, z=1))

    if e.get('docker') and pos:
        # El laboratori: les màquines són contenidors de Docker, al teu ordinador.
        ultima = list(pos.values())[-1]
        fx, fy = x + 16, TARGETA_Y - 22
        fh = ultima[1] + ultima[3] + 52 - fy
        rect('docker', fx, fy, w - 32, fh, 'panell', vora='ordinador', gruix=2, radi=22, z=0, **salt)
        text('docker:titol', fx + w - 56, fy + fh - 22, 'Docker, al teu ordinador', 18, 'ordinador', pes='mitja',
             ancora='rm', z=1, **salt)
    for nom, m in maquines.items():
        bx, by, bw, bh = pos[nom]
        activa = nom == e.get('maquina', 'laptop')
        rect(f'maq:{nom}', bx, by, bw, bh, f'{nom}_suau' if activa else 'fons', vora=nom if activa else 'vora',
             gruix=3 if activa else 2, radi=18, z=1, **salt)
        o.append(obj(f'maq:{nom}:punt', 'punt', x=bx + 32, y=by + 38, r=9, color=c[nom], z=2, **salt))
        text(f'maq:{nom}:nom', bx + 52, by + 38, nom, 28, nom, codi=True, pes='negreta', ancora='lm', z=2, **salt)
        fn = tema.font(28, 'negreta', codi=True)
        text(f'maq:{nom}:rol', bx + 52 + fn.getlength(nom) + 20, by + 40, ROLS.get(nom, ''), 20, 'secundari',
             ancora='lm', z=2, **salt)
        if activa:
            pastilla(f'maq:{nom}:aqui', bx + bw - 120, by - 18, 'ets aquí', nom, 18, 'terminal_fons', z=4,
                     corba='rebot', entra={'escala': .6, 'dy': 0})
        # Els fitxers, en dues columnes; el servei (sshd), al principi.
        elements = ([{'servei': m['servei']}] if m.get('servei') else []) + list(m.get('fitxers', []))
        cw = (bw - 48) / 2
        dalt, fila = (70, 58) if len(maquines) > 2 else (84, 72)
        for k, f in enumerate(elements):
            fx, fy = bx + 20 + (k % 2) * (cw + 8), by + dalt + (k // 2) * fila
            if 'servei' in f:
                rect(f'maq:{nom}:servei', fx, fy + 2, cw - 8, 44, 'terminal_fons', radi=10, z=2, **salt)
                o.append(obj(f'maq:{nom}:servei:punt', 'punt', x=fx + 22, y=fy + 24, r=6, color=c['en_marxa'],
                             z=3, **salt))
                text(f'maq:{nom}:servei:text', fx + 40, fy + 24, f['servei'], 21, 'text', codi=True, ancora='lm',
                     z=3, **salt)
            else:
                fitxer(o, f'maq:{nom}:f:{f["nom"]}', fx + 4, fy, cw - 16, f, nom, tema, text, rect)

    # Missatges: punts amb etiqueta que van d’una màquina a l’altra pel camí.
    for k, msg in enumerate(e.get('missatges') or []):
        a, b = pos.get(msg['de']), pos.get(msg['a'])
        if not a or not b:
            continue
        avall = a[1] < b[1]
        y1 = a[1] + (a[3] + 10 if avall else -10)
        y2 = b[1] + (-10 if avall else b[3] + 10)
        o.append(obj(f'missatge:{k}:{msg["text"]}:{msg.get("des_de", 0)}', 'viatge', x=CAMI_X, y1=y1, y2=y2,
                     des_de=msg.get('des_de', 0) + msg.get('retard', 0), text=msg['text'],
                     color=c[msg.get('color', msg['de'])], text_color=c['terminal_fons'], ok=msg.get('ok', True),
                     error=c['error'], fitxer=msg.get('fitxer', False), queda=msg.get('queda', False),
                     periode=msg.get('durada', 1.6), z=6, entra={'dy': 0}, durada=0))

    # Notes: al costat del camí, entre les dues màquines.
    llista = list(pos.values())
    dalt = llista[0][1] + llista[0][3] if llista else TARGETA_Y + TARGETA_H
    sep = llista[1][1] - dalt if len(llista) > 1 else SEPARACIO
    for k, nota in enumerate(e.get('notes') or []):
        ny = dalt + sep / 2 - 23 + k * 60
        if len(llista) > 2:
            ny = llista[-1][1] + llista[-1][3] + 14 + k * 56
        fn = tema.font(22, 'mitja')
        ample = fn.getlength(nota['text']) + 40
        color = nota.get('color', 'avis')
        rect(f'nota:{nota["text"]}', x + w - 32 - ample, ny, ample, 46, f'{color}_suau' if f'{color}_suau' in c
             else 'panell', vora=color, gruix=2, radi=23, z=2, corba='rebot', entra={'escala': .8, 'dy': 10})
        text(f'nota:{nota["text"]}:text', x + w - 32 - ample / 2, ny + 23, nota['text'], 22, color, pes='mitja', ancora='mm',
             z=3, corba='rebot', entra={'escala': .8, 'dy': 10})


def fitxer(o, id, x, y, w, f, maquina, tema, text, rect):
    """Una fila de fitxer dins d’una targeta: icona, nom, nota i, si en porta, el contingut."""
    c = tema.colors
    salt = dict(corba='rebot', durada=.7, entra={'escala': .8, 'dy': 0})
    estat = f.get('estat')
    h = 58 + (26 if f.get("linia") else 0)
    if estat in ('nou', 'ok', 'error'):
        fons = {'nou': 'accent_suau', 'ok': 'accent_suau', 'error': 'error_suau'}[estat]
        vora = {'nou': 'accent', 'ok': 'en_marxa', 'error': 'error'}[estat]
        rect(f'{id}:ressalta', x - 6, y - 4, w + 12, h + 2, fons, vora=vora, gruix=2, radi=10, z=2,
             **salt)
    cy = y + 16
    tipus = f.get('tipus', 'fitxer')
    if tipus == 'privada':
        o.append(obj(f'{id}:icona', 'cadenat', x=x + 12, y=cy - 1, mida=20, color=c[maquina], z=3, **salt))
    else:
        color = c[maquina] if tipus == 'publica' else c['secundari']
        rect(f'{id}:icona', x + 3, cy - 12, 18, 24, 'panell', vora=color, gruix=2, radi=3, z=3, **salt)
    text(f'{id}:nom', x + 34, cy, f['nom'], 21, 'text', codi=True, ancora='lm', z=3, **salt)
    if f.get('nota'):
        text(f'{id}:nota:{f["nota"]}', x + 34, cy + 25, f['nota'], 17, f.get('color', 'secundari'), ancora='lm',
             z=3, **salt)
    if f.get('linia'):
        contingut, fc = f['linia'], tema.font(14, codi=True)
        while fc.getlength(contingut) > w - 20:
            contingut = contingut[:-2] + '…' if contingut.endswith('…') else contingut[:-1] + '…'
        rect(f'{id}:linia:fons', x + 2, cy + 38, w - 4, 26, 'terminal_fons', radi=6, z=3, **salt)
        text(f'{id}:linia', x + 10, cy + 51, contingut, 14, 'text', codi=True, ancora='lm', z=4, **salt)
    if estat in ('ok', 'error'):
        o.append(obj(f'{id}:marca:{estat}', 'marca', x=x + w - 16, y=cy, mida=9, ok=estat == 'ok',
                     color=c['en_marxa' if estat == 'ok' else 'error'], gruix=4, z=4, corba='rebot',
                     entra={'escala': .5, 'dy': 0}))


def _cadenat(d, x, y, s, color, gruix):
    """Cadenat: l’arc a dalt i el cos a sota, centrat a (x, y), de mida s."""
    d.arc((x - s * .32, y - s * .62, x + s * .32, y + s * .02), 180, 360, fill=color, width=gruix)
    d.line((x - s * .32, y - s * .3, x - s * .32, y - s * .05), fill=color, width=gruix)
    d.line((x + s * .32, y - s * .3, x + s * .32, y - s * .05), fill=color, width=gruix)
    d.rounded_rectangle((x - s * .5, y - s * .08, x + s * .5, y + s * .58), radius=s * .12, fill=color)


def tipus(pintor):
    """Tipus propis de la sèrie: `viatge` (un missatge entre màquines), `cadenat` i `tecleja`."""

    def cadenat(im, o, t):
        s = o.get('mida', 24) * o.get('escala', 1)
        e = 4
        capa = Image.new('RGBA', (round(s * 2 * e), round(s * 2 * e)), (0, 0, 0, 0))
        _cadenat(ImageDraw.Draw(capa), s * e, s * e, s * e, pintor.color(o.get('color', 'accent')),
                 max(1, round(s * .14 * e)))
        capa = capa.resize((round(s * 2), round(s * 2)), Image.LANCZOS)
        im.paste(capa, (round(o['x'] - s), round(o['y'] - s)), capa)

    def viatge(im, o, t):
        """Un missatge que fa el camí una vegada; amb `ok: false` s’atura abans d’arribar amb ✕."""
        local, periode = t - o['des_de'], o.get('periode', 1.6)
        if local < 0:
            return
        p = clamp(local / periode)
        ok = o.get('ok', True)
        limit = 1 if ok else .72
        if ok and p >= 1 and not o.get('queda') and local > periode + .5:
            return
        q = suau(p) * limit
        x, y = o['x'], o['y1'] + (o['y2'] - o['y1']) * q
        font = pintor.tema.font(18, 'mitja')
        ample = font.getlength(o['text']) + (54 if o.get('fitxer') else 30)
        aparicio = min(1, local / .25)
        alfa = aparicio if ok or local < periode + .9 else 1
        capa = Image.new('RGBA', im.size, (0, 0, 0, 0))
        pintor.punt(capa, {'x': x, 'y': y, 'r': 10, 'color': o['color']}, t)
        # L’etiqueta va a la dreta del punt i el segueix.
        bx = x + 26
        pintor.rect(capa, {'x': bx, 'y': y - 18, 'w': ample, 'h': 36, 'radi': 18, 'fons': o['color']}, t)
        d = ImageDraw.Draw(capa)
        tx = bx + 15
        if o.get('fitxer'):
            # La còpia d’un fitxer: una icona de full dins de l’etiqueta.
            d.rounded_rectangle((tx, y - 12, tx + 16, y + 11), radius=3, outline=o['text_color'], width=2)
            tx += 24
        d.text((tx, y), o['text'], font=font, fill=o['text_color'], anchor='lm')
        if not ok and local > periode * .72:
            pintor.marca(capa, {'x': x, 'y': y + 34, 'mida': 12, 'ok': False, 'color': o['error'], 'gruix': 5}, t)
        if alfa < 1:
            capa.putalpha(capa.getchannel('A').point(lambda v: round(v * alfa)))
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

    return {'viatge': viatge, 'cadenat': cadenat, 'tecleja': tecleja}
