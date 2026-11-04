"""Vistes de la sèrie d’SQL: les taules a l’esquerra i el client del motor a la dreta.

Com a Terminal, només hi ha dues zones: a l’esquerra, **Què passa**, la base de dades amb
les seves taules dibuixades com a graelles; a la dreta, la **terminal**, amb tota l’alçada,
on s’escriu cada ordre (a bash o al client: `sqlite>`, `mysql>`, `library=#`) i se
n’expliquen les parts abans d’executar-la. A dalt, la línia amb la lliçó i el progrés; a
baix, els subtítols. Hi ha dues pantalles més, que buiden tot el que hi ha: la **pantalla
de pas** i el **resum** final.

`objectes(estat, tema)` converteix l’estat de la lliçó en objectes de motor/animacio.py.
Cada element té un identificador estable, de manera que la capa d’animació fa entrar,
canviar i sortir les coses sense descriure-ho a mà.

Estat de l’esquema (claus de `estat`):

    base: {nom: library.db, compte: 2}   el fitxer de la base de dades, amb quantes taules té
                                      (`compte`, si no es dibuixen totes; `etiqueta`, un altre text)
    taules: [{nom: books,
              columnes: [[id, INTEGER PRIMARY KEY], [title, TEXT]],
              visibles: 2,            columnes que ja hi són (les altres encara no)
              actiu: title,           la columna de la qual parlem, ressaltada
              files: [[1, Mirall trencat], ...],   (None és NULL)
              noves: 2,               les últimes files, acabades d’inserir
              filtre: [3, 4],         els id de les files que compleixen el WHERE; les altres s’apaguen
              tria: [title],          les columnes del SELECT; les altres s’apaguen
              extra: {nom: age, valors: [...]}   una columna calculada, a la dreta
              compacta: true,         files més baixes, perquè hi càpiguen dues taules llargues
              pla: true,              encara no existeix: la taula que descriu l’ordre
              esborra: true,          en vermell, amb ✕: la que l’ordre esborrarà
              nota: {text: creada, color: en_marxa}}]
                                      les taules, una sota l’altra, com graelles
    fitxer: {nom: library.sql, linies: [...], ressalta: [5, 9], des_de: 1, nota: ...}
                                      un fitxer d’SQL amb les línies numerades
    motors: {titol, files: [[SQLite, INTEGER PRIMARY KEY], [MySQL, ...], [PostgreSQL, ...]],
             visibles: N, actiu: MySQL}
                                      la mateixa idea escrita a cada motor, sota les taules
    sistemes: {files: [{nom, ordre, com, shell}], visibles: N, actiu: nom}
                                      com s’instal·la a cada sistema, com a Terminal (lliçó 1)
    parelles: {esquerra: {nom: loans, columnes: [id, book_id], files: [[1, 1], ...]},
               dreta: {nom: books, columnes: [id, title], files: [...]},
               enllacos: [[1, 1], [2, 5], ...],   (primer valor de la fila de cada costat)
               mode: join | left, filtre: [3, 4]}
                                      les dues taules d’un JOIN una al costat de l’altra, amb una
                                      línia entre les files que s’uneixen; amb `join`, les que no
                                      tenen parella s’apaguen, i amb `left`, les de l’esquerra es
                                      queden amb NULL. `filtre`: les de l’esquerra que passen el WHERE
    conjunts: {titol: UNION, esquerra: loans, dreta: year > 2000, a: [1, 2], ab: [5, 7], b: [6, 8],
               ple: [1, 1, 1], nota: ...}
                                      dos cercles amb els valors de cada llista; `ple` diu quines
                                      zones (només l’esquerra, les dues, només la dreta) són al resultat
    destaca: {text: (x1...>, nota: ...}   ressalta un tros de l’última línia que el conté
    prompt: sqlite>                   el prompt del client en lloc del de bash
    camera: {x: 440, y: 400, zoom: 1.4}   apropament a un punt
"""
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageColor, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from motor.animacio import clamp, obj  # noqa: E402
from motor import apren  # noqa: E402

M = 64
DIAGRAMA = (M, 96, 760, 830)             # x, y, amplada, alçada: esquema a l’esquerra
TERMINAL = (856, 96, 1000, 830)          # terminal a la dreta, amb tota l’alçada
CODI, SORTIDA, LINIA_H, LINIES_MAX = 27, 24, 46, 13
FRANJA = 944
CASA = '/home/ermessenda'
MIDES = (56, 84, 46)                     # graella d’una taula: nom, columnes i files
COMPACTA = (48, 64, 34)                  # la mateixa, més baixa, quan n’hi ha dues de llargues


def prompt(ruta, shell='bash', casa=CASA):
    """Prompt de bash amb la carpeta actual: «~/HelloSQL$»."""
    if ruta == casa or ruta.startswith(casa + '/'):
        ruta = '~' + ruta[len(casa):]
    if shell == 'zsh':
        return f'{ruta.rsplit("/", 1)[-1] or "/"} %'
    return f'{ruta}$'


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
    text('serie', M, 52, 'SQL:', 22, 'accent', pes='negreta', ancora='lm')
    text('llico', M + tema.font(22, 'negreta').getlength('SQL: '), 52, f'Lliçó {numero}  ·  {titol}', 22,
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
            o.append(obj(f'resum:{i}:marca', 'marca', x=x0 + 20, y=y, mida=11, ok=True, color=c['sobre_accent'],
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

    cam = e.get('camera') or {}
    o.append(obj('_camera', 'camera', cx=cam.get('x', W / 2), cy=cam.get('y', H / 2), zoom=cam.get('zoom', 1),
                 durada=1.4, corba='suau'))
    return o


def terminal(o, e, tema, text, rect, pastilla):
    c = tema.colors
    x, y, w, h = TERMINAL
    rect('terminal', x, y, w, h, 'terminal_fons', vora='vora', gruix=1, radi=18, ombra=True)
    rect('terminal:cap', x + 1, y + 1, w - 2, 52, 'terminal_capcalera', radi=17)
    for i, color in enumerate(('error', 'avis', 'en_marxa')):
        o.append(obj(f'terminal:boto{i}', 'punt', x=x + 30 + i * 24, y=y + 27, r=7, color=c[color] + '99'))
    text('terminal:titol', x + w / 2, y + 27, 'Terminal', 19, 'secundari', ancora='mm')
    linies = e.get('terminal', [])[-LINIES_MAX:]
    # La nota d’una part va a la línia de l’ordre actual que la conté (les ordres de diverses
    # línies són línies d’ordre seguides).
    amb_nota = None
    for m in reversed(linies if e.get('nota') else []):
        if m['tipus'] != 'ordre':
            break
        if e['nota']['part'] in m['text'] or e['nota']['part'] == m['simbol']:
            amb_nota = m
            break

    def completa(m):
        return f"{m['simbol']} {m['text']}" if m['tipus'] == 'ordre' else m['text']
    # `destaca` va a l’última línia que conté el tros.
    destacada = next((m for m in reversed(linies) if e.get('destaca') and e['destaca']['text'] in completa(m)), None)
    for i, l in enumerate(linies):
        ly = y + 84 + i * LINIA_H
        mida = CODI
        if l['tipus'] == 'ordre':
            # Les ordres llargues es redueixen una mica perquè hi càpiguen senceres.
            while mida > 19 and tema.font(mida, codi=True).getlength(f"{l['simbol']} {l['text']}") > w - 64:
                mida -= 1
            o.append(obj(l['id'], 'ordre', x=x + 32, y=ly, text=l['text'], inici=l['inici'], cps=l['cps'],
                         mida=mida, color=c['text'], prompt=c['secundari' if l.get('continua') else 'accent'],
                         cursor=l is linies[-1], z=1, simbol=l['simbol'], entra={'dy': 0},
                         **({'durada': 0} if l.get('instant') else {})))
        else:
            color = {'error': 'error', 'ok': 'en_marxa', 'text': 'text'}.get(l['tipus'], 'secundari')
            contingut, mida = l['text'], SORTIDA
            lloc = w - 64 - (tema.font(16).getlength(l['etiqueta']) + 24 if l.get('etiqueta') else 0)
            # Les línies que han de quedar alineades (l’ordre i la fletxa d’un error) es redueixen
            # totes igual: `ajusta` diu quants caràcters té la més llarga del grup.
            while l.get('ajusta') and mida > 16 and tema.font(mida, codi=True).getlength('x' * l['ajusta']) > lloc:
                mida -= 1
            fs = tema.font(mida, codi=True)
            if fs.getlength(contingut) > lloc:
                while fs.getlength(contingut + '…') > lloc:
                    contingut = contingut[:-1]
                contingut += '…'
            text(l['id'], x + 32, ly + 2, contingut, mida, color, codi=True, z=1, entra={'dy': 10})
            if l.get('etiqueta'):
                text(f'{l["id"]}:etiqueta', x + w - 28, ly + 12, l['etiqueta'], 16, 'secundari', ancora='rm', z=1)
        d = e.get('destaca')
        if d and l is destacada:
            # Ressalta un tros d’una línia (també el prompt), amb una nota a sota si en porta.
            complet = completa(l)
            fs = tema.font(mida if l['tipus'] == 'ordre' else SORTIDA, codi=True)
            ini = x + 32 + fs.getlength(complet[:complet.find(d['text'])])
            ample = fs.getlength(d['text'])
            rect(f'destaca:{d["text"]}', ini - 6, ly - 4, ample + 12, fs.size + 14, 'avis_suau', radi=8,
                 vora='avis', gruix=2, z=0, entra={'dy': 0, 'escala': .9})
            if d.get('nota'):
                bw = tema.font(22, 'mitja').getlength(d['nota']) + 36
                bx = max(x + 24, min(ini, x + w - 24 - bw))
                rect('destaca:nota', bx, ly + 42, bw, 46, 'avis', radi=12, z=3, durada=.45, corba='suau',
                     entra={'dy': 12})
                text(f'destaca:nota:{d["nota"]}', bx + 18, ly + 65, d['nota'], 22, 'sobre_accent', pes='mitja',
                     ancora='lm', z=4, durada=.45, corba='suau', entra={'dy': 12})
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
            fi = x + 32 + font.getlength(f"{l['simbol']} {l['text']}")
            if l is not linies[-1] and fi + 40 + bw <= x + w - 16:
                # Una línia del mig d’una ordre: la bafarada va a la dreta, per no tapar la següent.
                bx, by = fi + 40, ly - 13
                rect('nota', bx, by, bw, 54, 'accent', radi=14, z=3, durada=.45, corba='suau', entra={'dx': -14, 'dy': 0})
                rect('nota:punta', bx - 8, by + 18, 18, 18, 'accent', radi=3, z=3, durada=.45, corba='suau',
                     entra={'dx': -14, 'dy': 0})
                text(f'nota:text:{nota}', bx + 20, by + 27, nota, 24, 'sobre_accent', pes='mitja', ancora='lm', z=4,
                     durada=.45, corba='suau', entra={'dx': -14, 'dy': 0})
                continue
            bx = max(x + 24, min(inici, x + w - 24 - bw))
            rect('nota', bx, ly + 60, bw, 54, 'accent', radi=14, z=3, durada=.45, corba='suau', entra={'dy': 14})
            # Punta de la bafarada, cap a la part que explica.
            px = min(max(inici + ample / 2, bx + 22), bx + bw - 22)
            rect('nota:punta', px - 9, ly + 52, 18, 18, 'accent', radi=3, z=3, durada=.45, corba='suau',
                 entra={'dy': 14})
            text(f'nota:text:{nota}', bx + 20, ly + 87, nota, 24, 'sobre_accent', pes='mitja', ancora='lm', z=4,
                 durada=.45, corba='suau', entra={'dy': 14})


def esquema(o, e, tema, text, rect, pastilla):
    """Què passa: la base de dades i les seves taules, i, a sota, la targeta de motors."""
    x, y, w, h = DIAGRAMA
    rect('diagrama', x, y, w, h, vora='vora', gruix=1, radi=18, ombra=True, durada=.7, corba='suau')
    text('diagrama:titol', x + 32, y + 30, 'QUÈ PASSA', 18, 'secundari', pes='negreta', ancora='lm')
    if e.get('sistemes'):
        sistemes(o, e['sistemes'], tema, text, rect, pastilla)
    ty = y + 60
    if e.get('base'):
        ty = base(o, e, tema, text, rect, pastilla, ty)
    for taula_ in e.get('taules') or []:
        ty = taula(o, taula_, tema, text, rect, pastilla, ty) + 22
    if e.get('parelles'):
        ty = parelles(o, e['parelles'], tema, text, rect, pastilla, ty) + 22
    if e.get('conjunts'):
        conjunts(o, e['conjunts'], tema, text, rect, pastilla, ty)
    if e.get('fitxer'):
        fitxer(o, e['fitxer'], tema, text, rect, pastilla, ty)
    if e.get('motors'):
        motors(o, e['motors'], tema, text, rect, pastilla)


def fitxer(o, k, tema, text, rect, pastilla, ty):
    """Un fitxer de text (library.sql) amb les línies numerades. `ressalta` [primera, última]
    marca les que expliquem; `des_de` és la primera que es veu, si el fitxer no hi cap sencer."""
    x, y, w, h = DIAGRAMA
    linies = k['linies']
    lh = 34
    cap = int((y + h - 24 - ty - 84) // lh)
    inici = k.get('des_de', 1)
    vistes_ = linies[inici - 1:inici - 1 + cap]
    rect('fitxer', x + 24, ty, w - 48, len(vistes_) * lh + 80, 'terminal_fons', radi=16, vora='vora', gruix=1, z=1,
         corba='suau', durada=.6, entra={'dy': 20})
    text(f'fitxer:nom:{k["nom"]}', x + 52, ty + 34, k['nom'], 22, 'accent', codi=True, pes='negreta', ancora='lm', z=2)
    if k.get('nota'):
        ample = tema.font(19, 'mitja').getlength(k['nota']) + 32
        pastilla(f'fitxer:nota:{k["nota"]}', x + w - 44 - ample, ty + 15, k['nota'], 'avis', 19, 'sobre_accent', z=4,
                 corba='rebot', entra={'escala': .7, 'dy': 0})
    primera, ultima = k.get('ressalta', (0, -1))
    for j, linia in enumerate(vistes_):
        n = inici + j
        ly = ty + 76 + j * lh
        dins = primera <= n <= ultima
        if dins:
            rect(f'fitxer:r:{n}', x + 40, ly - lh / 2 + 2, w - 80, lh - 4, 'accent_suau', radi=8, z=1,
                 entra={'dy': 0, 'escala': .98}, retard=(n - primera) * .03)
        text(f'fitxer:n:{n}', x + 80, ly, str(n), 17, 'secundari', codi=True, ancora='rm', z=2, durada=.6, corba='suau')
        mida = 18
        while mida > 13 and tema.font(mida, codi=True).getlength(linia) > w - 150:
            mida -= 1
        comentari = linia.lstrip().startswith('--')
        text(f'fitxer:l:{n}', x + 98, ly, linia, mida, 'secundari' if comentari else ('text' if dins or primera == 0
             else 'secundari'), codi=True, ancora='lm', z=2, durada=.6, corba='suau')


def base(o, e, tema, text, rect, pastilla, ty):
    """El fitxer de la base de dades: un cilindre, el nom i quantes taules té. Torna on acaba."""
    x, y, w, h = DIAGRAMA
    b = e['base']
    rect('base', x + 24, ty, w - 48, 80, 'fons', radi=16, vora='vora', gruix=1, z=1)
    # Cilindre: tres discos apilats.
    for k in range(3):
        rect(f'base:disc{k}', x + 52, ty + 20 + k * 14, 36, 14, 'accent', radi=7, vora='panell', gruix=2, z=2)
    text(f'base:nom:{b["nom"]}', x + 108, ty + 40, b['nom'], 26, 'text', codi=True, pes='negreta', ancora='lm', z=2)
    # `compte` diu quantes taules té si no les dibuixem totes.
    n = b.get('compte', len([t for t in e.get('taules') or [] if not t.get('pla')]))
    taules = n > 0
    compte = {0: 'cap taula', 1: '1 taula'}.get(n, f'{n} taules')
    compte = b.get('etiqueta', compte)
    ample = tema.font(19, 'mitja').getlength(compte) + 32
    pastilla(f'base:compte:{compte}', x + w - 48 - ample, ty + 20, compte, 'accent_suau' if taules else 'vora', 19,
             'accent' if taules else 'secundari', z=2, corba='rebot', entra={'escala': .7, 'dy': 0})
    return ty + 104


def taula(o, t, tema, text, rect, pastilla, ty):
    """Una taula com una graella: el nom, les columnes amb el seu tipus i les files. Torna on acaba.

    Cada fila es reconeix pel seu primer valor (l’`id`): si l’ordre canvia (`ORDER BY`), les
    files es mouen al seu lloc nou en lloc de canviar de text."""
    c = tema.colors
    x, y, w, h = DIAGRAMA
    tx, tw = x + 24, w - 48
    CAP_H, COL_H, FILA_H = COMPACTA if t.get('compacta') else MIDES
    nom = t['nom']
    columnes = t['columnes'][:t.get('visibles', len(t['columnes']))]
    files = t.get('files', [])
    extra = t.get('extra')
    filtre, tria = t.get('filtre'), t.get('tria')
    noves = len(files) - t.get('noves', 0)
    alt = CAP_H + COL_H + max(len(files), 1) * FILA_H
    pla, esborra = t.get('pla'), t.get('esborra')
    color = 'error' if esborra else ('avis' if pla else 'accent')
    salt = dict(corba='rebot', durada=.7, entra={'escala': .94, 'dy': 24})
    rect(f'taula:{nom}', tx, ty, tw, alt, 'error_suau' if esborra else ('avis_suau' if pla else 'panell'), radi=16,
         vora=color if (pla or esborra) else 'vora', gruix=2, z=1, **salt)
    rect(f'taula:{nom}:cap', tx + 2, ty + 2, tw - 4, CAP_H - 2, 'fons' if not (pla or esborra) else
         ('error_suau' if esborra else 'avis_suau'), radi=14, z=2, **salt)
    # Icona de graella i el nom de la taula.
    for k in range(2):
        for j in range(2):
            rect(f'taula:{nom}:ico{k}{j}', tx + 28 + j * 13, ty + CAP_H / 2 - 12 + k * 13, 11, 11, color, radi=2, z=3, **salt)
    text(f'taula:{nom}:nom', tx + 72, ty + CAP_H / 2 + 1, nom, 26, color, codi=True, pes='negreta', ancora='lm', z=3,
         **salt)
    if pla:
        ample = tema.font(19, 'mitja').getlength('encara no existeix') + 32
        pastilla(f'taula:{nom}:pla', tx + tw - 24 - ample, ty + CAP_H / 2 - 19, 'encara no existeix', 'avis', 19, 'sobre_accent',
                 z=4, **salt)
    if esborra:
        o.append(obj(f'taula:{nom}:marca', 'marca', x=tx + tw - 44, y=ty + CAP_H / 2, mida=11, ok=False,
                     color=c['error'], gruix=4, z=4, corba='rebot', entra={'escala': .7, 'dy': 0}))
    if t.get('nota') and not pla:
        n = t['nota']
        ample = tema.font(19, 'mitja').getlength(n['text']) + 32
        pastilla(f'taula:{nom}:nota:{n["text"]}', tx + tw - 24 - ample, ty + CAP_H / 2 - 19, n['text'], n.get('color', 'en_marxa'),
                 19, 'sobre_accent', z=4, corba='rebot', entra={'escala': .7, 'dy': 0})
    # Columnes (i la calculada, si n’hi ha): l’amplada de cada una, segons el que hi ha d’escriure.
    cy = ty + CAP_H
    o.append(obj(f'taula:{nom}:l:cap', 'linia', x1=tx, y1=cy, x2=tx + tw, y2=cy, color=c['vora'], gruix=2, z=2))
    tots = [(col, tipus_) for col, tipus_, *_ in t['columnes']]
    if extra:
        tots.append((extra['nom'], extra.get('tipus', 'calculada')))
    mida_valor = 18 if t.get('compacta') else 21
    fv = tema.font(mida_valor, codi=True)
    pesos = []
    for i, (col, tipus_) in enumerate(tots):
        valors = [extra['valors'][k] if extra and i == len(t['columnes']) else fila[i]
                  for k, fila in enumerate(files)]
        pesos.append(max([tema.font(24, 'mitja', True).getlength(col), tema.font(14, codi=True).getlength(tipus_)]
                         + [fv.getlength(valor_text(v)) for v in valors]) + 36)
    escala = tw / sum(pesos)
    posicions, cx = [], tx
    for p in pesos:
        posicions.append((cx, p * escala))
        cx += p * escala
    if filtre is not None:
        # Les files que compleixen la condició, ressaltades; les altres s’apaguen.
        for k, fila in enumerate(files):
            if fila[0] in filtre:
                rect(f'taula:{nom}:fila:{fila[0]}', tx + 8, cy + COL_H + k * FILA_H + 4, tw - 16, FILA_H - 8,
                     'accent_suau', radi=10, z=2, entra={'escala': .96, 'dy': 0})
    for i, (col, tipus_) in enumerate(tots):
        es_extra = extra and i == len(t['columnes'])
        if i >= len(columnes) and not es_extra:
            continue
        cx, cw = posicions[i]
        actiu = t.get('actiu') == col
        apagada = tria is not None and col not in tria
        if es_extra:
            rect(f'taula:{nom}:extra:{col}', cx + 4, cy + 4, cw - 8, COL_H + len(files) * FILA_H - 8, 'avis_suau',
                 radi=10, vora='avis', gruix=2, z=2, corba='rebot', entra={'escala': .9, 'dy': 0})
        elif actiu:
            rect(f'taula:{nom}:col:{col}:actiu', cx + 4, cy + 4, cw - 8, (COL_H + len(files) * FILA_H) - 8,
                 'accent_suau', radi=10, vora='accent', gruix=2, z=2, entra={'escala': .96, 'dy': 0})
        entra = dict(corba='rebot', durada=.6, entra={'escala': .8, 'dy': 10})
        tcol = 'avis' if es_extra else ('accent' if actiu else ('aturat' if apagada else 'text'))
        text(f'taula:{nom}:col:{col}', cx + 18, cy + COL_H * .38, col, 24, tcol, codi=True, pes='mitja', ancora='lm', z=3,
             **entra)
        mida = 17
        while mida > 12 and tema.font(mida, codi=True).getlength(tipus_) > cw - 24:
            mida -= 1
        text(f'taula:{nom}:col:{col}:tipus:{tipus_}', cx + 18, cy + COL_H * .74, tipus_, mida,
             'avis' if es_extra else 'secundari', codi=True, ancora='lm', z=3, **entra)
        if i and not es_extra:
            # Sense files, la línia només separa les columnes: a sota hi ha «cap fila».
            o.append(obj(f'taula:{nom}:l:col{i}', 'linia', x1=cx, y1=cy + 12,
                         x2=cx, y2=ty + alt - 12 if files else cy + COL_H - 8, color=c['vora'], gruix=2, z=2))
    fy = cy + COL_H
    o.append(obj(f'taula:{nom}:l:files', 'linia', x1=tx + 12, y1=fy, x2=tx + tw - 12, y2=fy, color=c['vora'], gruix=1,
                 z=2))
    if not files:
        text(f'taula:{nom}:buida', tx + 18, fy + FILA_H / 2, 'cap fila', 20, 'secundari', pes='mitja',
             ancora='lm', z=3)
    for k, fila in enumerate(files):
        clau = fila[0]
        nova = k >= noves
        fora = filtre is not None and clau not in filtre
        valors = list(fila) + ([extra['valors'][k]] if extra else [])
        for i, valor in enumerate(valors):
            cx, cw = posicions[i]
            es_extra = extra and i == len(fila)
            apagada = tria is not None and not es_extra and tots[i][0] not in tria
            if valor is None:
                tc = 'aturat'
            elif fora or apagada:
                tc = 'aturat'
            else:
                tc = 'avis' if es_extra else ('en_marxa' if nova else 'text')
            contingut, mida = valor_text(valor), mida_valor
            while mida > 14 and tema.font(mida, codi=True).getlength(contingut) > cw - 24:
                mida -= 1
            text(f'taula:{nom}:f:{clau}:{i}', cx + 18, fy + k * FILA_H + FILA_H / 2, contingut, mida, tc, codi=True,
                 ancora='lm', z=3, durada=.8, corba='suau',
                 entra={'dx': -12, 'dy': 0} if not es_extra else {'dx': 0, 'dy': 0, 'escala': .8},
                 retard=(k - noves) * .12 if nova else (k * .04 if es_extra else 0))
    return ty + alt


def parelles(o, k, tema, text, rect, pastilla, ty):
    """Un JOIN: les dues taules una al costat de l’altra i una línia entre les files que
    compleixen l’ON. Torna on acaba."""
    c = tema.colors
    x, y, w, h = DIAGRAMA
    esq, dre = k['esquerra'], k['dreta']
    mode, filtre = k.get('mode', 'join'), k.get('filtre')
    CAP_H, COL_H, FILA_H = 56, 38, 50
    mida = 19
    fv = tema.font(mida, codi=True)
    salt = dict(corba='rebot', durada=.7, entra={'escala': .94, 'dy': 24})

    def amplada(t):
        cols = []
        for i, col in enumerate(t['columnes']):
            cols.append(max([tema.font(17, 'mitja', True).getlength(col)]
                            + [fv.getlength(valor_text(f[i])) for f in t['files']]) + 32)
        return cols, max(sum(cols), tema.font(24, 'negreta', True).getlength(t['nom']) + 60)

    (ce, we), (cd, wd) = amplada(esq), amplada(dre)
    # L’espai de les línies, entre les dues taules; el que sobra eixampla l’última columna de cada una.
    buit = min(w - 48 - we - wd, 170)
    sobra = w - 48 - we - wd - buit
    for cols, ample in ((ce, we), (cd, wd)):
        cols[-1] += sobra * ample / (we + wd)
    we, wd = sum(ce), sum(cd)
    xe, xd = x + 24, x + 24 + we + buit
    unides_e = {a for a, b in k['enllacos']}
    unides_d = {b for a, b in k['enllacos']}

    def dins(clau):
        """La fila de l’esquerra és al resultat."""
        return (mode == 'left' or clau in unides_e) and (filtre is None or clau in filtre)

    files_y = {}
    for costat, t, tx, tw, cols in (('e', esq, xe, we, ce), ('d', dre, xd, wd, cd)):
        nom = f'parelles:{costat}:{t["nom"]}'
        alt = CAP_H + COL_H + len(t['files']) * FILA_H + 8
        rect(nom, tx, ty, tw, alt, radi=16, vora='vora', gruix=2, z=1, **salt)
        text(f'{nom}:nom', tx + 20, ty + CAP_H / 2 + 2, t['nom'], 24, 'accent', codi=True, pes='negreta',
             ancora='lm', z=3, **salt)
        cy, cx = ty + CAP_H, tx
        o.append(obj(f'{nom}:l:cap', 'linia', x1=tx, y1=cy, x2=tx + tw, y2=cy, color=c['vora'], gruix=2, z=2))
        for col, cw in zip(t['columnes'], cols):
            text(f'{nom}:col:{col}', cx + 16, cy + COL_H / 2, col, 17, 'secundari', codi=True, pes='mitja',
                 ancora='lm', z=3, **salt)
            cx += cw
        for j, fila in enumerate(t['files']):
            clau = fila[0]
            fy = cy + COL_H + j * FILA_H + FILA_H / 2
            files_y[costat, clau] = fy
            viva = dins(clau) if costat == 'e' else (clau in unides_d and any(
                b == clau and dins(a) for a, b in k['enllacos']))
            if viva:
                rect(f'{nom}:fila:{clau}', tx + 6, fy - FILA_H / 2 + 4, tw - 12, FILA_H - 8, 'accent_suau', radi=10,
                     z=2, entra={'escala': .96, 'dy': 0})
            cx = tx
            for i, (valor, cw) in enumerate(zip(fila, cols)):
                text(f'{nom}:f:{clau}:{i}', cx + 16, fy, valor_text(valor), mida, 'text' if viva else 'aturat',
                     codi=True, ancora='lm', z=3, durada=.6, corba='suau')
                cx += cw
    # Les línies de l’ON, de la vora d’una taula a la de l’altra.
    for n, (a, b) in enumerate(k['enllacos']):
        y1, y2 = files_y['e', a], files_y['d', b]
        color = c['accent'] if dins(a) else c['vora']
        entra = dict(entra={'dy': 0}, retard=.15 + n * .08, durada=.5)
        o.append(obj(f'parelles:enllac:{a}:{b}', 'linia', x1=xe + we, y1=y1, x2=xd, y2=y2, color=color, gruix=3, z=4,
                     **entra))
        for px, py, id_ in ((xe + we, y1, 'a'), (xd, y2, 'b')):
            o.append(obj(f'parelles:enllac:{a}:{b}:{id_}', 'punt', x=px, y=py, r=6, color=color, z=5, **entra))
    if mode == 'left':
        # Les files de l’esquerra sense parella es queden, amb NULL a les columnes de la dreta.
        for clau in [f[0] for f in esq['files'] if f[0] not in unides_e]:
            fy = files_y['e', clau]
            viva = dins(clau)
            color = 'avis' if viva else 'aturat'
            # A tocar de la taula, lluny d’on es creuen les línies.
            px = xe + we + 18
            o.append(obj(f'parelles:null:{clau}:l', 'linia', x1=xe + we, y1=fy, x2=px, y2=fy, color=c[color], gruix=2,
                         discontinua=True, z=4, entra={'dy': 0}, retard=.4))
            pastilla(f'parelles:null:{clau}', px, fy - 18.5, 'NULL', 'avis_suau' if viva else 'fons', 17, color, z=6,
                     corba='rebot', entra={'escala': .7, 'dy': 0}, retard=.4)
    return ty + CAP_H + COL_H + max(len(esq['files']), len(dre['files'])) * FILA_H + 8


def conjunts(o, k, tema, text, rect, pastilla, ty):
    """Dues llistes com dos cercles: els valors de cada zona, i ressaltades les que són al resultat."""
    c = tema.colors
    x, y, w, h = DIAGRAMA
    alt = y + h - 24 - ty
    salt = dict(corba='rebot', durada=.7, entra={'escala': .94, 'dy': 30})
    rect('conjunts', x + 24, ty, w - 48, alt, 'fons', radi=18, vora='vora', gruix=1, z=1, **salt)
    titol = k.get('titol', '')
    ample = tema.font(24, 'negreta', True).getlength(titol) + 40
    rect('conjunts:titol', x + 52, ty + 28, ample, 48, 'accent', radi=24, z=2, durada=.5)
    text(f'conjunts:titol:{titol}', x + 52 + ample / 2, ty + 52, titol, 24, 'sobre_accent', codi=True, pes='negreta',
         ancora='mm', z=3, entra={'escala': .8, 'dy': 0}, durada=.5)
    r, sep = 165, 190
    cx, cy = x + w / 2, ty + alt / 2 + 40
    ple = k.get('ple', [0, 0, 0])
    o.append(obj('conjunts:venn', 'venn', x=cx, y=cy, r=r, sep=sep, ple=list(ple), fons=c['accent_suau'],
                 vora=c['accent'], z=2, **salt))
    for costat, dx, nom in (('e', -sep / 2, k['esquerra']), ('d', sep / 2, k['dreta'])):
        text(f'conjunts:{costat}:{nom}', cx + dx, cy - r - 30, nom, 22, 'text', codi=True, pes='mitja', ancora='mm',
             z=3, **salt)
    # Els valors de cada zona, en columna: només l’esquerra, les dues i només la dreta.
    for zona, zx, valors in ((0, cx - sep / 2 - r * .45, k.get('a', [])), (1, cx, k.get('ab', [])),
                             (2, cx + sep / 2 + r * .45, k.get('b', []))):
        for i, valor in enumerate(valors):
            vy = cy + (i - (len(valors) - 1) / 2) * 52
            text(f'conjunts:v:{valor}', zx, vy, str(valor), 34, 'accent' if ple[zona] > .5 else 'aturat', codi=True,
                 pes='negreta', ancora='mm', z=3, **salt)
    if k.get('nota'):
        text(f'conjunts:nota:{k["nota"]}', cx, ty + alt - 40, k['nota'], 22, 'secundari', ancora='mm', z=3,
             entra={'dy': 10}, durada=.5)


def valor_text(valor):
    """Com es veu un valor a la graella: NULL es veu com a NULL."""
    return 'NULL' if valor is None else str(valor)


def motors(o, k, tema, text, rect, pastilla):
    """La mateixa idea a cada motor: una fila per motor, a la part de baix de Què passa."""
    x, y, w, h = DIAGRAMA
    files = k['files']
    fila = 84
    alt = 64 + len(files) * fila
    my = y + h - 24 - alt
    salt = dict(corba='rebot', durada=.7, entra={'escala': .94, 'dy': 30})
    rect('motors', x + 24, my, w - 48, alt, 'fons', radi=18, vora='vora', gruix=1, z=1, **salt)
    text(f'motors:titol:{k.get("titol", "")}', x + 52, my + 34, k.get('titol', 'A CADA MOTOR'), 18, 'secundari',
         pes='negreta', ancora='lm', z=2, **salt)
    for i, (motor, codi, *nota) in enumerate(files[:k.get('visibles', len(files))]):
        fy = my + 60 + i * fila
        actiu = k.get('actiu') == motor
        rect(f'motors:{i}', x + 40, fy, w - 80, fila - 12, 'accent_suau' if actiu else 'panell', radi=14,
             vora='accent' if actiu else 'vora', gruix=2 if actiu else 1, z=2, **salt)
        text(f'motors:{i}:nom', x + 64, fy + (fila - 12) / 2, motor, 22, 'accent' if actiu else 'text', pes='negreta',
             ancora='lm', z=3, **salt)
        mida = 21
        while mida > 15 and tema.font(mida, codi=True).getlength(codi) > w - 80 - 210 - 24:
            mida -= 1
        text(f'motors:{i}:codi:{codi}', x + 222, fy + (fila - 12) / 2, codi, mida, 'accent' if actiu else 'text',
             codi=True, ancora='lm', z=3, **salt)


def sistemes(o, k, tema, text, rect, pastilla):
    """Com s’instal·la a cada sistema: una targeta per sistema, amb l’ordre i la shell."""
    x, y, w, h = DIAGRAMA
    salt = dict(corba='rebot', durada=.8, entra={'escala': .9, 'dy': 30})
    for i, s in enumerate(k['files'][:k.get('visibles', len(k['files']))]):
        sy = y + 70 + i * 248
        actiu = k.get('actiu') == s['nom']
        rect(f'sis:{i}', x + 24, sy, w - 48, 224, 'accent_suau' if actiu else 'fons', radi=18,
             vora='accent' if actiu else 'vora', gruix=3 if actiu else 1, z=1, **salt)
        text(f'sis:{i}:nom', x + 56, sy + 44, s['nom'], 30, 'accent' if actiu else 'text', pes='negreta',
             ancora='lm', z=2, **salt)
        ample = tema.font(19, 'mitja').getlength(s['shell']) + 32
        pastilla(f'sis:{i}:shell', x + w - 56 - ample, sy + 24, s['shell'], 'accent' if actiu else 'vora', 19,
                 'sobre_accent' if actiu else 'secundari', z=2, **salt)
        if s.get('ordre'):
            rect(f'sis:{i}:ordre', x + 56, sy + 86, tema.font(24, codi=True).getlength(s['ordre']) + 40, 54,
                 'terminal_fons', radi=10, vora='vora', gruix=1, z=2, **salt)
            text(f'sis:{i}:ordre:text', x + 76, sy + 113, s['ordre'], 24, 'accent', codi=True, ancora='lm', z=3,
                 **salt)
        text(f'sis:{i}:com', x + 56, sy + 184, s['com'], 23, 'secundari', ancora='lm', z=2, **salt)


def tipus(pintor):
    """Tipus que la sèrie afegeix al Pintor: `fitxa` i `tecleja` (capçalera)."""

    def fitxa(im, o, t):
        """Una fitxa de biblioteca: ratlles horitzontals i el marge vermell de l’esquerra."""
        d = ImageDraw.Draw(im)
        W, H = im.size
        for yy in range(o.get('y0', 150), H, o.get('pas', 64)):
            d.line((0, yy, W, yy), fill=pintor.color(o.get('ratlla', 'vora')), width=2)
        d.line((o.get('marge', 110), 0, o.get('marge', 110), H), fill=pintor.color(o.get('marge_color', 'error')),
               width=3)

    def tecleja(im, o, t):
        """Text que s’escriu lletra a lletra, amb un cursor de bloc que parpelleja al final."""
        font = pintor.font(o)
        text = o['text']
        n = int(clamp((t - o['inici']) * o.get('cps', 16) / len(text)) * len(text))
        d = ImageDraw.Draw(im)
        d.text((o['x'], o['y']), text[:n], font=font, fill=pintor.color(o.get('color', 'text')))
        if o.get('amb_cursor', True) and (n < len(text) or int(t * 1.6) % 2 == 0):
            mida = o['mida']
            cx = o['x'] + font.getlength(text[:n]) + mida * .12
            d.rectangle((cx, o['y'] + mida * .18, cx + mida * .48, o['y'] + mida * 1.02),
                        fill=pintor.color(o.get('cursor', 'accent')))

    def venn(im, o, t):
        """Dos cercles que es tallen. `ple` diu com d’omplerta és cada zona, de 0 a 1: només
        l’esquerra, les dues i només la dreta."""
        e = 3
        escala = o.get('escala', 1)
        r, sep = o['r'] * escala, o['sep'] * escala
        w, h = round(2 * r + sep + 12), round(2 * r + 12)
        mida = (w * e, h * e)
        cercles = []
        for dx in (-sep / 2, sep / 2):
            m = Image.new('L', mida, 0)
            cx, cy = (w / 2 + dx) * e, h / 2 * e
            ImageDraw.Draw(m).ellipse((cx - r * e, cy - r * e, cx + r * e, cy + r * e), fill=255)
            cercles.append(m)
        a, b = cercles
        zones = (ImageChops.subtract(a, b), ImageChops.multiply(a, b), ImageChops.subtract(b, a))
        # Cada capa és d’un sol color, i només en canvia l’opacitat: així una zona mig plena no
        # s’enfosqueix.
        opac = Image.new('L', mida, 0)
        for zona, p in zip(zones, o['ple']):
            if p > .01:
                opac = ImageChops.add(opac, zona.point(lambda v: round(v * clamp(p))))
        vora = Image.new('L', mida, 0)
        d = ImageDraw.Draw(vora)
        for dx in (-sep / 2, sep / 2):
            cx, cy = (w / 2 + dx) * e, h / 2 * e
            d.ellipse((cx - r * e, cy - r * e, cx + r * e, cy + r * e), outline=255, width=3 * e)
        capa = Image.new('RGBA', mida, ImageColor.getcolor(pintor.color(o['fons']), 'RGBA'))
        capa.putalpha(opac)
        traç = Image.new('RGBA', mida, ImageColor.getcolor(pintor.color(o['vora']), 'RGBA'))
        traç.putalpha(vora)
        capa = Image.alpha_composite(capa, traç).resize((w, h), Image.LANCZOS)
        im.paste(capa, (round(o['x'] - w / 2), round(o['y'] - h / 2)), capa)

    return {'fitxa': fitxa, 'tecleja': tecleja, 'venn': venn}
