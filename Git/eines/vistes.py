"""Vistes de la sèrie de Git: a l’esquerra, el que Git guarda; a la dreta, la terminal.

Com a les altres sèries hi ha dues zones. **Què passa** no es dibuixa a mà: surt de la foto
del repositori real que `captura.py` fa després de cada ordre (claus `repo` i `aqui`).

Estat de l’esquema (claus de `estat`):

    repo: {branca, cap, commits, fitxers}     la foto: vegeu captura.py
    vista: zones | grafic                     zones i historial, o només l’historial
    vista: remot                              el repositori remot a dalt, i el nostre a sota
    moviment: {flux: {de: carpeta, a: stage}} un fitxer que passa d’una zona a l’altra
                                              (a la vista remot: de local a remot, o a l’inrevés)
    ressalta: [main, HEAD]                    apuntadors marcats a l’historial
    document: {nom, linies, noves}            l’editor: `noves`, les línies en verd (números des d’1)
    taula: {titol, cap, files, visibles, actiu}   una taula que creix fila a fila, en lloc de la vista
    pr: {numero, titol, de, a, estat: obert | aprovat | fusionat, commits, comentaris: [[qui, text]],
         boto, visibles}                      una pull request, esquemàtica, en lloc de la vista
    objectes: {commit: [hash, [línies]], arbre: [hash, [línies]], blobs: [[nom, hash]], visibles}
                                              un commit per dins: commit, arbre i blobs

Hi ha dues pantalles més, que buiden tot el que hi ha: la **pantalla de pas** i el **resum**.
`objectes(estat, tema)` converteix l’estat en objectes de motor/animacio.py. Cada commit,
fitxer i apuntador té un identificador estable: quan `main` avança, la seva pastilla llisca
sola fins al commit nou, i quan un fitxer canvia de versió, només canvia l’etiqueta.
"""
import sys
from pathlib import Path

from PIL import ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from motor.animacio import clamp, obj  # noqa: E402
from motor import apren  # noqa: E402

M = 64
DIAGRAMA = (M, 96, 760, 830)             # x, y, amplada, alçada: esquema a l’esquerra
TERMINAL = (856, 96, 1000, 830)          # terminal a la dreta, amb tota l’alçada
CODI, SORTIDA, LINIA_H, LINIES_MAX = 27, 24, 46, 13
FRANJA = 944
CASA = '/home/ermessenda'
ZONES = (('carpeta', 'CARPETA', 'el que veus'), ('stage', 'PREPARACIÓ', 'el proper commit'),
         ('repo', 'REPOSITORI', 'l’últim commit'))
CARRIL = 44                              # historial: amplada de cada carril
COLORS = ('accent', 'en_marxa', 'destacat', 'avis')


def prompt(ruta, repo=None, qui='ermessenda'):
    """Prompt de bash amb la carpeta i la branca, com `__git_ps1`: «~/book-club (main|MERGING)$».
    Amb HEAD separat, el commit; si no és ermessenda, qui escriu: «guifre:~/book-club (main)$»."""
    casa = f'/home/{qui}'
    if ruta == casa or ruta.startswith(casa + '/'):
        ruta = '~' + ruta[len(casa):]
    qui_ = '' if qui == 'ermessenda' else f'{qui}:'
    if not repo:
        return f'{qui_}{ruta}$'
    git = repo.get('branca') or (f'({repo["cap"]}...)' if repo.get('cap') else 'main')
    if repo.get('operacio'):
        git += f'|{repo["operacio"]}'
    return f'{qui_}{ruta} ({git})$'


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
    text('serie', M, 52, 'Git:', 22, 'accent', pes='negreta', ancora='lm')
    text('llico', M + tema.font(22, 'negreta').getlength('Git: '), 52, f'Lliçó {numero}  ·  {titol}', 22,
         pes='mitja', ancora='lm')
    n, total = e.get('pas', (0, 0))
    if total:
        # Una sola barra que avança contínuament al llarg de la lliçó.
        ample = 320
        x = W - M - ample
        text('pas:text', x - 22, 52, f'Pas {n} de {total}' if n else 'Punt de partida', 20, 'secundari',
             pes='mitja', ancora='rm')
        inici, final = e.get('progres', (0, 1))
        o.append(obj('progres', 'barra', x=x, y=48, w=ample, h=8, inici=inici, final=final,
                     fons=c['vora'], color=c['accent']))

    terminal(o, e, tema, text, rect, pastilla)
    esquema(o, e, tema, text, rect, pastilla)

    # Pantalla de pas i resum: tot el que hi havia surt i, amb la pantalla neta, apareix el
    # contingut centrat. Quan s’acaba, l’esquema i la terminal tornen a entrar.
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
        # Els subtítols llargs es parteixen en dues línies equilibrades.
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

    return o




def terminal(o, e, tema, text, rect, pastilla):
    c = tema.colors
    x, y, w, h = TERMINAL
    rect('terminal', x, y, w, h, 'terminal_fons', vora='vora', gruix=1, radi=18)
    rect('terminal:cap', x + 1, y + 1, w - 2, 52, 'terminal_capcalera', radi=17)
    for i, color in enumerate(('error', 'avis', 'en_marxa')):
        o.append(obj(f'terminal:boto{i}', 'punt', x=x + 30 + i * 24, y=y + 27, r=7, color=c[color] + '99'))
    titol = 'Terminal' if e.get('qui', 'ermessenda') == 'ermessenda' else f'Terminal · {e["qui"]}'
    text(f'terminal:titol:{titol}', x + w / 2, y + 27, titol, 19, 'secundari', ancora='mm')
    linies = e.get('terminal', [])[-LINIES_MAX:]
    if e.get('premuda') and (not linies or linies[-1]['tipus'] != 'ordre'):
        # Dins d’un programa a pantalla completa no hi ha cursor: la tecla surt a la capçalera.
        tecla_, n = e['premuda']
        ample = tema.font(20, 'negreta').getlength(tecla_) + 28
        estil = dict(corba='rebot', durada=.45, entra={'escala': .6, 'dy': 0})
        rect(f'premuda:{n}', x + w - 24 - ample, y + 7, ample, 40, 'terminal_fons', radi=8, vora='accent', gruix=2,
             z=3, **estil)
        text(f'premuda:{n}:text', x + w - 24 - ample / 2, y + 27, tecla_, 20, 'accent', pes='negreta', ancora='mm',
             z=4, **estil)
    # La nota d’una part va a la línia de l’ordre actual que la conté.
    amb_nota = None
    for m in reversed(linies if e.get('nota') else []):
        if m['tipus'] != 'ordre':
            break
        if e['nota']['part'] in m['text'] or e['nota']['part'] == m['simbol']:
            amb_nota = m
            break
    for i, l in enumerate(linies):
        ly = y + 84 + i * LINIA_H
        mida = SORTIDA if l.get('resposta') else CODI
        if l['tipus'] == 'ordre':
            # Les ordres llargues es redueixen una mica perquè hi càpiguen senceres.
            while mida > 19 and tema.font(mida, codi=True).getlength(f"{l['simbol']} {l['text']}") > w - 64:
                mida -= 1
            o.append(obj(l['id'], 'ordre', x=x + 32, y=ly, text=l['text'], inici=l['inici'], cps=l['cps'],
                         mida=mida, color=c['text'], prompt=c['secundari' if l.get('resposta') else 'accent'], cursor=l is linies[-1] or l.get('cursor', False), z=1,
                         simbol=l['simbol'], entra={'dy': 0}, **({'durada': 0} if l.get('instant') else {})))
        else:
            if l['tipus'] == 'barra':
                # Barra d’un programa a pantalla completa (títol de nano, estat de less): en negatiu.
                rect(f'{l["id"]}:barra', x + 20, ly - 4, w - 40, LINIA_H - 6, 'secundari', radi=4, z=0, entra={'dy': 0})
            color = {'error': 'error', 'ok': 'en_marxa', 'text': 'text', 'barra': 'terminal_fons'}.get(l['tipus'],
                                                                                                     'secundari')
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
                # Ressalta un tros de la sortida, amb una nota a sota si en porta.
                ini = x + 32 + fs.getlength(l['text'][:l['text'].find(d['text'])])
                ample = fs.getlength(d['text'])
                rect(f'destaca:{d["text"]}', ini - 6, ly - 4, ample + 12, SORTIDA + 14, 'avis_suau', radi=8,
                     vora='avis', gruix=2, z=0, entra={'dy': 0, 'escala': .9})
                if d.get('nota'):
                    bw = tema.font(22, 'mitja').getlength(d['nota']) + 36
                    bx = max(x + 24, min(ini, x + w - 24 - bw))
                    rect('destaca:nota', bx, ly + 42, bw, 46, 'avis', radi=12, z=3, durada=.45, corba='suau',
                         entra={'dy': 12})
                    text(f'destaca:nota:{d["nota"]}', bx + 18, ly + 65, d['nota'], 22, 'terminal_fons', pes='mitja',
                         ancora='lm', z=4, durada=.45, corba='suau', entra={'dy': 12})
        if e.get('premuda') and l is linies[-1] and l['tipus'] == 'ordre':
            # La tecla que acabem de prémer, just després del cursor.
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
                inici = (x + 32 + font.getlength(l['simbol'] + ' ')
                         + font.getlength(l['text'][:l['text'].find(part)]))
            else:
                inici = x + 32          # el prompt
            ample = font.getlength(part)
            rect(f'nota:sub:{part}', inici, ly + 38, ample, 5, 'accent', radi=2, z=3, entra={'dy': 0, 'escala': .4})
            fn = tema.font(24, 'mitja')
            bw = fn.getlength(nota) + 40
            bx = max(x + 24, min(inici, x + w - 24 - bw))
            rect('nota', bx, ly + 60, bw, 54, 'accent', radi=14, z=3, durada=.45, corba='suau', entra={'dy': 14})
            # Punta de la bafarada, cap a la part que explica.
            px = min(max(inici + ample / 2, bx + 22), bx + bw - 22)
            rect('nota:punta', px - 9, ly + 52, 18, 18, 'accent', radi=3, z=3, durada=.45, corba='suau',
                 entra={'dy': 14})
            text(f'nota:text:{nota}', bx + 20, ly + 87, nota, 24, 'sobre_accent', pes='mitja', ancora='lm', z=4,
                 durada=.45, corba='suau', entra={'dy': 14})



def esquema(o, e, tema, text, rect, pastilla):
    """Què passa: les tres zones i l’historial, o només l’historial, o l’editor."""
    x, y, w, h = DIAGRAMA
    rect('diagrama', x, y, w, h, vora='vora', gruix=1, radi=18, durada=.7, corba='suau')
    text('diagrama:titol', x + 32, y + 30, 'QUÈ PASSA', 18, 'secundari', pes='negreta', ancora='lm')
    repo = e.get('repo') or {}
    if e.get('document'):
        document(o, e['document'], tema, text, rect, pastilla)
    elif e.get('taula'):
        taula(o, e['taula'], tema, text, rect)
    elif e.get('pr'):
        peticio(o, e['pr'], tema, text, rect, pastilla)
    elif e.get('objectes'):
        objectes_git(o, e['objectes'], tema, text, rect)
    elif e.get('vista') == 'res':
        pass
    elif e.get('vista') == 'remot':
        remot(o, e, tema, text, rect, pastilla)
    elif e.get('vista') == 'grafic':
        grafic(o, e, tema, text, rect, pastilla, y + 62, y + h - 112, gran=True)
        carpeta(o, repo, tema, text, rect, y + h - 92)
    else:
        zones(o, e, tema, text, rect, pastilla)
        text('historial:titol', x + 32, y + 400, 'HISTORIAL', 18, 'secundari', pes='negreta', ancora='lm')
        grafic(o, e, tema, text, rect, pastilla, y + 428, y + h - 16)
        for i, entrada in enumerate(repo.get('stash') or []):
            ample = tema.font(17, 'mitja').getlength(f'stash@{{{i}}}') + 24
            rect(f'stash:{entrada}', x + w - 24 - (i + 1) * (ample + 8), y + 384, ample, 32, 'destacat_suau', radi=16,
                 vora='destacat', gruix=1)
            text(f'stash:{entrada}:text', x + w - 24 - (i + 1) * (ample + 8) + ample / 2, y + 400, f'stash@{{{i}}}', 17,
                 'destacat', pes='mitja', ancora='mm')


def zones(o, e, tema, text, rect, pastilla):
    """Les tres zones, amb cada fitxer i la seva versió. Una versió que no és la de l’últim
    commit es marca: `git status` no fa res més que comparar aquestes columnes."""
    c = tema.colors
    x0, y0, w, h = DIAGRAMA[0] + 24, DIAGRAMA[1] + 56, DIAGRAMA[2] - 48, 316
    buit = 34
    ample = (w - 2 * buit) / 3
    fitxers = (e.get('repo') or {}).get('fitxers', [])
    centre = {}
    for i, (clau, nom, sub) in enumerate(ZONES):
        x = x0 + i * (ample + buit)
        centre[clau] = x + ample / 2
        rect(f'zona:{clau}', x, y0, ample, h, 'fons', radi=14, vora='vora', gruix=1, z=1)
        text(f'zona:{clau}:nom', x + 18, y0 + 30, nom, 20, pes='negreta', ancora='lm', z=2)
        text(f'zona:{clau}:sub', x + 18, y0 + 58, sub, 17, 'secundari', ancora='lm', z=2)
        fila = 0
        # Amb més de tres fitxers, les files s’apreten perquè hi càpiguen tots.
        presents = sum(1 for f in fitxers if f.get(clau))
        pas = min(62, (h - 104) / max(presents, 1))
        alt = min(52, pas - 6)
        for f in fitxers:
            versio = f.get(clau)
            if not versio:
                continue
            fy = y0 + 92 + fila * pas
            fila += 1
            diferent = versio != f.get('repo')
            conflicte = f.get('conflicte') and clau != 'repo'
            rect(f'fitxer:{clau}:{f["nom"]}', x + 12, fy, ample - 24, alt,
                 'error_suau' if conflicte else 'avis_suau' if diferent else 'panell', radi=10,
                 vora='error' if conflicte else 'avis' if diferent else 'vora', gruix=1, z=2,
                 entra={'dy': 0, 'dx': -24})
            text(f'fitxer:{clau}:{f["nom"]}:nom', x + 24, fy + alt / 2, f['nom'], 20, codi=True, ancora='lm', z=3,
                 entra={'dy': 0, 'dx': -24})
            text(f'fitxer:{clau}:{f["nom"]}:{versio}', x + ample - 24, fy + alt / 2, versio, 20,
                 'avis' if diferent else 'secundari', codi=True, pes='negreta', ancora='rm', z=3,
                 corba='rebot', entra={'escala': .5, 'dy': 0})
    for i in range(2):
        fx = x0 + (i + 1) * ample + i * buit
        o.append(obj(f'zona:fletxa{i}', 'linia', x1=fx + 5, y1=y0 + h / 2, x2=fx + buit - 5, y2=y0 + h / 2,
                     color=c['secundari'], gruix=3, fletxa=True, z=1))
    if e.get('moviment'):
        m = e['moviment']['flux']
        y = y0 + h - 40
        o.append(obj(f'moviment:{m["de"]}:{m["a"]}:{m["des_de"]}', 'flux', x1=centre[m['de']], y1=y,
                     x2=centre[m['a']], y2=y, des_de=m['des_de'], continu=False, periode=1.1, color=c['accent'],
                     guia='vora', z=6))


def carrils(commits, primer):
    """Reparteix els commits (del més nou al més antic) en carrils, com `git log --graph`.
    La branca principal es queda sempre al primer."""
    actius, llista = [primer] if primer else [], []
    for c in commits:
        if c['hash'] in actius:
            l = actius.index(c['hash'])
            actius = [None if k != l and h == c['hash'] else h for k, h in enumerate(actius)]
        else:
            l = actius.index(None) if None in actius else len(actius)
            actius[l:l + 1] = [c['hash']]
        actius[l] = c['pares'][0] if c['pares'] else None
        for pare in c['pares'][1:]:
            if pare not in actius:
                lliure = actius.index(None) if None in actius else len(actius)
                actius[lliure:lliure + 1] = [pare]
        llista.append(l)
    return llista


def grafic(o, e, tema, text, rect, pastilla, y0, y1, gran=False, repo=None, prefix=''):
    """L’historial real: commits, carrils, branques i HEAD. Quan ocupa tot l’esquema, `gran`."""
    radi, mh, mm, mp, alt = (15, 23, 26, 21, 90) if gran else (12, 20, 23, 18, 62)
    x, _, w, _ = DIAGRAMA
    repo = (e.get('repo') or {}) if repo is None else repo
    commits = repo.get('commits') or []
    if not commits:
        text(f'{prefix}historial:buit', x + 44, y0 + 30, 'Encara no hi ha cap commit.', 22, 'secundari', ancora='lm')
        return
    commits = commits[:int((y1 - y0) // (alt * .7))]
    principal = next((c['hash'] for c in commits if 'main' in c['refs']), None)
    llista = carrils(commits, principal)
    fila = min(alt, (y1 - y0) / len(commits))
    pos = {c['hash']: (x + 48 + l * CARRIL, y0 + fila / 2 + i * fila, l)
           for i, (c, l) in enumerate(zip(commits, llista))}
    textx = x + 48 + (max(llista) + 1) * CARRIL
    branques = sorted({r.split('/', 1)[-1] for c in commits for r in c['refs']} - {'main'})
    color_ref = {'main': 'accent', **{b: COLORS[(i + 1) % len(COLORS)] for i, b in enumerate(branques)}}
    for c in commits:
        cx, cy, l = pos[c['hash']]
        for k, pare in enumerate(c['pares']):
            if pare not in pos:
                continue
            px, py, pl = pos[pare]
            color = tema.colors[COLORS[(pl if k else l) % len(COLORS)]]
            # El carril baixa recte i, just abans del pare, s’hi ajunta en diagonal.
            colze = py - fila * .7 if cx != px else py
            for n, tram in enumerate(((cx, cy, cx, colze), (cx, colze, px, py))):
                o.append(obj(f'{prefix}aresta:{c["hash"]}:{pare}:{n}', 'linia', x1=tram[0], y1=tram[1], x2=tram[2],
                             y2=tram[3], color=color, gruix=4, z=1, durada=.6, corba='suau'))
    for c in commits:
        cx, cy, l = pos[c['hash']]
        o.append(obj(f'{prefix}commit:{c["hash"]}', 'punt', x=cx, y=cy, r=radi, color=tema.colors[COLORS[l % len(COLORS)]], z=2,
                     durada=.6, corba='suau'))
        estil = dict(z=2, durada=.6, corba='suau')
        text(f'{prefix}commit:{c["hash"]}:hash', textx, cy, c['hash'], mh, 'secundari', codi=True, ancora='lm', **estil)
        # Les pastilles, des de la dreta: HEAD sempre al costat de la seva branca.
        fx = x + w - 24
        refs = list(reversed(c['refs'])) + [f'tag:{t}' for t in c.get('tags', [])]
        # Si les pastilles no hi caben, fora les remotes que coincideixen amb la branca local.
        lloc = w - 24 - (textx - x) - tema.font(mh, codi=True).getlength(c['hash']) - 20
        if sum(tema.font(mp, 'negreta').getlength(r.removeprefix('tag:')) + 36 for r in refs + ['HEAD']) > lloc:
            refs = [r for r in refs if '/' not in r or r.split('/', 1)[1] not in refs]
        if c['hash'] == repo.get('cap'):
            i = refs.index(repo['branca']) + 1 if repo.get('branca') in refs else 0
            refs.insert(i, 'HEAD')
        for ref in refs:
            nom = ref.removeprefix('tag:')
            ample = tema.font(mp, 'negreta').getlength(nom) + 28
            fx -= ample
            remota, etiqueta = '/' in ref and not ref.startswith('tag:'), ref.startswith('tag:')
            fons, lletra = ('text', 'fons') if ref == 'HEAD' else (color_ref.get(ref, 'accent'), 'sobre_accent')
            if remota or etiqueta:
                # Les branques remotes i les etiquetes no es mouen soles: només amb la vora.
                fons, lletra = 'panell', 'avis' if etiqueta else color_ref.get(ref.split('/', 1)[-1], 'accent')
            if ref in (e.get('ressalta') or ()):
                rect(f'{prefix}ref:{ref}:marca', fx - 6, cy - mp - 10, ample + 12, 2 * mp + 20, 'avis_suau', radi=mp + 10, vora='avis', gruix=2,
                     z=2, corba='rebot', durada=.5, entra={'escala': .7, 'dy': 0})
            vora = {'vora': lletra, 'gruix': 2} if remota or etiqueta else {}
            rect(f'{prefix}ref:{ref}', fx, cy - mp - 3, ample, 2 * mp + 6, fons, radi=mp + 3, z=3, durada=.7,
                 corba='suau', **vora)
            text(f'{prefix}ref:{ref}:text', fx + ample / 2, cy, nom, mp, lletra, pes='negreta', ancora='mm', z=4,
                 durada=.7, corba='suau')
            fx -= 8
        missatge, font = c['missatge'], tema.font(mm)
        mx = textx + tema.font(mh, codi=True).getlength(c['hash']) + 22
        if font.getlength(missatge) > fx - mx - 8:
            while missatge and font.getlength(missatge + '…') > fx - mx - 8:
                missatge = missatge[:-1]
            missatge = missatge + '…' if missatge else ''
        text(f'{prefix}commit:{c["hash"]}:missatge:{missatge}', mx, cy, missatge, mm, ancora='lm', **estil)


def remot(o, e, tema, text, rect, pastilla):
    """Dos repositoris: el remot a dalt, amb la seva adreça, i el nostre a sota."""
    c = tema.colors
    x, y, w, h = DIAGRAMA
    repo = e.get('repo') or {}
    r = repo.get('remot') or {}
    meitat = y + 56 + (h - 72) // 2
    rect('remot:caixa', x + 16, y + 52, w - 32, (h - 72) // 2 - 8, 'fons', radi=14, vora='vora', gruix=1)
    text('remot:titol', x + 36, y + 80, 'ORIGIN', 18, 'accent', pes='negreta', ancora='lm')
    text('remot:adreca', x + w - 36, y + 80, r.get('adreca', 'cap remot'), 18, 'secundari', codi=True, ancora='rm')
    grafic(o, {**e, 'ressalta': None}, tema, text, rect, pastilla, y + 100, meitat - 16, repo={'commits': r.get('commits') or []},
           prefix='remot:')
    text('local:titol', x + 36, meitat + 24, 'EL NOSTRE REPOSITORI', 18, 'secundari', pes='negreta', ancora='lm')
    grafic(o, e, tema, text, rect, pastilla, meitat + 44, y + h - 12)
    if e.get('moviment'):
        m = e['moviment']['flux']
        fx, ya, yb = x + w - 60, meitat + 4, meitat - 80
        ya, yb = (ya, yb) if m['a'] == 'remot' else (yb, ya)
        o.append(obj(f'moviment:{m["de"]}:{m["a"]}:{m["des_de"]}', 'flux', x1=fx, y1=ya, x2=fx, y2=yb, des_de=m['des_de'],
                     continu=False, periode=1.1, color=c['accent'], guia='vora', z=6))


def taula(o, k, tema, text, rect):
    """Una taula que creix fila a fila: la primera columna és codi, i el text llarg es parteix."""
    x, y, w, _ = DIAGRAMA
    x0, ample, cy = x + 32, w - 64, y + 84
    if k.get('titol'):
        text(f'taula:titol:{k["titol"]}', x0, cy, k['titol'], 26, pes='negreta', ancora='lm')
        cy += 54
    columnes = len(k['files'][0])
    primera = ample * (.36 if columnes > 2 else .34)
    resta = (ample - primera) / max(columnes - 1, 1)
    xs = [x0] + [x0 + primera + i * resta for i in range(columnes - 1)]
    if k.get('cap'):
        for i, nom in enumerate(k['cap']):
            text(f'taula:cap:{i}:{nom}', xs[i], cy, nom, 18, 'secundari', pes='negreta', ancora='lm')
        cy += 36
    for i, fila in enumerate(k['files'][:k.get('visibles', len(k['files']))]):
        trossos = [parteix(str(v), tema.font(21), resta - 16) for v in fila[1:]]
        alt = max(66, 32 * max(map(len, trossos), default=1) + 22)
        actiu = i == k.get('actiu')
        rect(f'taula:fila:{i}', x0 - 14, cy, ample + 28, alt - 8, 'accent_suau' if actiu else 'fons', radi=12,
             vora='accent' if actiu else 'vora', gruix=1, z=1, entra={'dy': 14})
        mida = 22
        while mida > 16 and tema.font(mida, codi=True).getlength(str(fila[0])) > primera - 14:
            mida -= 1
        text(f'taula:{i}:0', xs[0], cy + (alt - 8) / 2, str(fila[0]), mida, 'accent', codi=True, pes='mitja', ancora='lm', z=2,
             entra={'dy': 14})
        for j, linies in enumerate(trossos, 1):
            for n, tros in enumerate(linies):
                ly = cy + (alt - 8) / 2 + (n - (len(linies) - 1) / 2) * 30
                text(f'taula:{i}:{j}:{n}', xs[j], ly, tros, 21, ancora='lm', z=2, entra={'dy': 14})
        cy += alt


def parteix(contingut, font, ample):
    linies = ['']
    for paraula in contingut.split():
        prova = f'{linies[-1]} {paraula}'.strip()
        if font.getlength(prova) > ample and linies[-1]:
            linies.append(paraula)
        else:
            linies[-1] = prova
    return linies


def peticio(o, k, tema, text, rect, pastilla):
    """Una pull request: és un esquema del que es veu a GitHub, no una captura."""
    x, y, w, _ = DIAGRAMA
    x0, ample = x + 32, w - 64
    estats = {'obert': ('Oberta', 'en_marxa'), 'aprovat': ('Aprovada', 'en_marxa'), 'fusionat': ('Fusionada', 'destacat')}
    nom, color = estats[k.get('estat', 'obert')]
    text('pr:github', x0, y + 74, 'GITHUB · PULL REQUEST', 18, 'secundari', pes='negreta', ancora='lm')
    ty = y + 116
    for n, tros in enumerate(parteix(f'{k["titol"]} #{k["numero"]}', tema.font(30, 'negreta'), ample)):
        text(f'pr:titol:{n}', x0, ty + n * 40, tros, 30, pes='negreta', ancora='lm')
        ty += 0
    ty += 40 * len(parteix(f'{k["titol"]} #{k["numero"]}', tema.font(30, 'negreta'), ample)) + 6
    pastilla(f'pr:estat:{nom}', x0, ty - 20, nom, color, 20, 'terminal_fons', corba='rebot', entra={'escala': .7, 'dy': 0})
    camins = f'{k["de"]} → {k["a"]}'
    text('pr:camins', x0 + 150, ty, camins, 21, 'secundari', codi=True, ancora='lm')
    ty += 44
    if k.get('commits'):
        text(f'pr:commits:{k["commits"]}', x0, ty, f'{k["commits"]} commit' + ('s' if k['commits'] > 1 else ''), 21,
             ancora='lm')
        ty += 44
    for i, (qui, comentari) in enumerate((k.get('comentaris') or [])[:k.get('visibles', 9)]):
        linies = parteix(comentari, tema.font(21), ample - 40)
        alt = 52 + 30 * len(linies)
        rect(f'pr:comentari:{i}', x0 - 8, ty, ample + 16, alt, 'fons', radi=12, vora='vora', gruix=1, z=1, entra={'dy': 14})
        text(f'pr:comentari:{i}:qui', x0 + 10, ty + 24, qui, 19, 'accent', pes='negreta', ancora='lm', z=2, entra={'dy': 14})
        for n, tros in enumerate(linies):
            text(f'pr:comentari:{i}:{n}', x0 + 10, ty + 56 + n * 30, tros, 21, ancora='lm', z=2, entra={'dy': 14})
        ty += alt + 12
    if k.get('boto'):
        ample_b = tema.font(22, 'negreta').getlength(k['boto']) + 48
        rect(f'pr:boto:{k["boto"]}', x0, ty + 6, ample_b, 54, color, radi=10, corba='rebot', entra={'escala': .8, 'dy': 0})
        text(f'pr:boto:{k["boto"]}:text', x0 + ample_b / 2, ty + 33, k['boto'], 22, 'terminal_fons', pes='negreta', ancora='mm',
             z=1, corba='rebot', entra={'escala': .8, 'dy': 0})


def objectes_git(o, k, tema, text, rect):
    """Un commit per dins: el commit apunta a un arbre, i l’arbre, als blobs."""
    c = tema.colors
    x, y, w, _ = DIAGRAMA
    x0, ample, visibles = x + 32, w - 64, k.get('visibles', 3)

    def caixa(id, cy, nom, hash_, linies, color):
        alt = 74 + 30 * len(linies)
        rect(f'obj:{id}', x0, cy, ample, alt, 'fons', radi=14, vora=color, gruix=2, z=1, entra={'dy': 18})
        text(f'obj:{id}:nom', x0 + 22, cy + 32, nom, 21, color, pes='negreta', ancora='lm', z=2, entra={'dy': 18})
        text(f'obj:{id}:hash', x0 + ample - 22, cy + 32, hash_, 20, 'secundari', codi=True, ancora='rm', z=2, entra={'dy': 18})
        for i, l in enumerate(linies):
            text(f'obj:{id}:{i}', x0 + 22, cy + 72 + i * 30, l, 20, codi=True, ancora='lm', z=2, entra={'dy': 18})
        return cy + alt

    def fletxa(id, y0):
        o.append(obj(f'obj:{id}', 'linia', x1=x + w / 2, y1=y0 + 4, x2=x + w / 2, y2=y0 + 42, color=c['secundari'], gruix=3,
                     fletxa=True, z=1))

    cy = y + 62
    hash_, linies = k['commit']
    cy = caixa('commit', cy, 'commit', hash_, linies, 'accent')
    if visibles > 1:
        fletxa('f1', cy)
        hash_, linies = k['arbre']
        cy = caixa('arbre', cy + 46, 'tree', hash_, linies, 'destacat')
    if visibles > 2:
        fletxa('f2', cy)
        cy += 46
        for i, (nom, hash_) in enumerate(k['blobs']):
            cy = caixa(f'blob{i}', cy, f'blob · {nom}', hash_, [], 'en_marxa') + 10


def carpeta(o, repo, tema, text, rect, y):
    """Sota l’historial, el que hi ha a la carpeta: canviar de branca canvia els fitxers."""
    x, _, w, _ = DIAGRAMA
    rect('carpeta', x + 24, y, w - 48, 76, 'fons', radi=14, vora='vora', gruix=1, z=1)
    text('carpeta:titol', x + 44, y + 38, 'CARPETA', 17, 'secundari', pes='negreta', ancora='lm', z=2)
    fx = x + 150
    for f in repo.get('fitxers', []):
        if f.get('carpeta'):
            ample = tema.font(18, codi=True).getlength(f['nom']) + 28
            rect(f'carpeta:{f["nom"]}', fx, y + 18, ample, 40, 'panell', radi=10, vora='vora', gruix=1, z=2,
                 entra={'dy': 0, 'escala': .8})
            text(f'carpeta:{f["nom"]}:text', fx + 14, y + 38, f['nom'], 18, codi=True, ancora='lm', z=3,
                 entra={'dy': 0, 'escala': .8})
            fx += ample + 10


def document(o, k, tema, text, rect, pastilla):
    """Un fitxer com una pàgina, amb les línies numerades. `ressalta` [primera, última] marca
    les línies que llegeix l’ordre (head, tail, la finestra de less); `noves`, les que s’hi
    acaben d’afegir (tail -f)."""
    c = tema.colors
    x, y, w, h = DIAGRAMA
    linies = k['linies']
    fila = min(46, (h - 150) / max(len(linies), 1))
    mida = min(21, fila * .5)
    rect('doc', x + 24, y + 60, w - 48, len(linies) * fila + 84, 'fons', radi=16, vora='vora', gruix=1, z=1,
         corba='suau', durada=.6, entra={'dy': 20})
    text(f'doc:nom:{k["nom"]}', x + 52, y + 96, k['nom'], 22, 'accent', codi=True, pes='negreta', ancora='lm', z=2)
    primera, ultima = k.get('ressalta', (0, -1))
    marca = k.get('marca', [])
    noves = k.get('noves') or []
    for i, linia in enumerate(linies, 1):
        ly = y + 132 + (i - 1) * fila
        dins = primera <= i <= ultima or i in marca
        nova = i in noves
        if dins:
            rect(f'doc:r:{i}', x + 40, ly - fila / 2 + 3, w - 80, fila - 6, 'accent_suau', radi=8, z=1,
                 entra={'dy': 0, 'escala': .98}, retard=(i - primera if i not in marca else marca.index(i)) * .04)
        text(f'doc:n:{i}', x + 84, ly, str(i), mida, 'secundari', codi=True, ancora='rm', z=2)
        marca_conflicte = linia[:7] in ('<<<<<<<', '=======', '>>>>>>>')
        # Una línia llarga (els comentaris que escriu Git) es talla a la vora de l’editor.
        font = tema.font(mida, codi=True)
        while font.getlength(linia) > w - 150 and len(linia) > 1:
            linia = linia[:-2] + '…'
        text(f'doc:l:{i}', x + 104, ly, linia, mida,
             'error' if marca_conflicte else 'en_marxa' if nova else 'secundari' if linia.startswith('#') else 'text',
             codi=True, ancora='lm', z=2,
             **({'entra': {'dx': -20, 'dy': 0}} if nova else {}))
    if k.get('nota'):
        # A la fila del nom, a la dreta: així no tapa mai cap línia del fitxer.
        ny = y + 96
        ample = tema.font(19, 'mitja').getlength(k['nota']) + 32
        pastilla(f'doc:nota:{k["nota"]}', x + w - 44 - ample, ny - 19, k['nota'], 'avis', 19, 'terminal_fons', z=4,
                 corba='rebot', entra={'escala': .7, 'dy': 0})



def tipus(pintor):
    """Tipus que la sèrie afegeix al Pintor: `tecleja` (capçalera)."""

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

    return {'tecleja': tecleja}
