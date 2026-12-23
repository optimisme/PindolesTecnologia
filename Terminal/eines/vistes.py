"""Vistes de la sèrie de Terminal: la terminal és la protagonista.

Com a Docker, només hi ha dues zones: a l’esquerra, **Què passa**, l’esquema del que fa
cada ordre (a les primeres lliçons, l’arbre de carpetes amb el lloc on som); a la dreta,
la **terminal**, amb tota l’alçada, on s’escriu cada ordre i se n’expliquen les parts
abans d’executar-la. A dalt, la línia amb la lliçó i el progrés; a baix, els subtítols.
La terminal és més ampla que a Docker perquè el prompt mostra la carpeta actual.

Hi ha dues pantalles més, que buiden tot el que hi ha: la **pantalla de pas** i el
**resum** final.

`objectes(estat, tema)` converteix l’estat de la lliçó en objectes de motor/animacio.py.
Cada element té un identificador estable, de manera que la capa d’animació fa entrar,
canviar i sortir les coses sense descriure-ho a mà.

Estat de l’esquema (claus de `estat`):

    arbre: {home: {ermessenda: {HelloTerminal: {docs: [plan.txt]}}}}
                                      carpetes (diccionaris) i fitxers (llistes)
    aqui: /home/ermessenda            on som: la fila es ressalta amb «ets aquí»
    casa: /home/ermessenda            la carpeta personal porta la marca «~»
    salt: {cami: [ruta, ruta, ...]}   fletxes de carpeta en carpeta (en fer cd)
    fantasma: {ruta: ..., nota: ...}  una carpeta que no existeix: on ha buscat l’ordre
    ressalta: [ruta, ...]             rutes ressaltades una darrere l’altra (ruta absoluta)
    esborra: [ruta, ...]              rutes en vermell, amb ✕: les que una ordre esborrarà
    nota_arbre: {ruta, text, color}   pastilla al costat d’una fila
    enllacos: [{de: ruta, a: ruta, tipus: simbolic | trencat | dur}]
                                      fletxes que es queden: de l’enllaç al fitxer on porta
    ocults: true                      mostra els fitxers que comencen amb punt
    arrel: /home/ermessenda/HelloTerminal   l’arbre comença en aquesta carpeta, no a la barra
    diferencies: {titol, files: [[sistema, valor], ...], visibles: N}   (una nota opcional: [sistema, valor, nota])
                                      el mateix en Linux, macOS i WSL, sota l’arbre
    capes: {visibles: 3, actiu: shell, flux: {cami: [terminal, shell, sistema], ok: true},
            nota: ...}                terminal, shell i sistema operatiu (lliçó 0)
    sistemes: {files: [{nom, tecles: [Ctrl, Alt, T], com, shell}], visibles: N, actiu: nom}
                                      com s’obre la terminal a cada sistema (lliçó 1)
    apps: {files: [{nom, desc, prompt, ok, nota}], visibles: N, actiu: nom}
                                      les terminals de Windows: quina és la de WSL (lliçó 1)
    anatomia: {peces: [[head, ordre], ['-n 1', opcio], [/etc/os-release, argument]],
               llegenda: [ordre, argument]}   una ordre partida en peces de colors (lliçó 2)
    tecles: {files: [[[Ctrl, R], cerca a l’historial], ...], visibles: N, actiu: N}
                                      les dreceres de teclat, que creixen com una xuleta (lliçó 5)
    document: {nom: logs/server.log, linies: [...], ressalta: [1, 3], nota: primeres 3, noves: 2}
                                      un fitxer amb les línies numerades: què en llegeix cada ordre
                                      (`marca: [4, 10]` ressalta línies soltes, les que troba grep)
    canals: {ordre: echo, sortida: fitxer, errors: pantalla, fitxer: reports/todo.txt, mode: '>',
             contingut: [...]}        on van la sortida (1) i els errors (2) d’una ordre (lliçó 14)
                                      (`errors: null` amaga la segona, si encara no se n’ha parlat)
    canonada: {etapes: [{ordre: sort logs/visits.log, dades: [...]}, ...], visibles: N, actiu: N,
               final: reports/pages.txt}   les ordres d’una canonada i el que passa per cada una (lliçó 15)
    permisos: {cadena: -rw-r--r--, actiu: usuari, numeros: true, bits: true, nota: ...,
               propietari: root, grup: shadow}
                                      els deu caràcters dels permisos, per grups, i en binari (lliçó 19)
    premuda: [Tab, n]                 la tecla que premem, al costat del cursor (n la fa tornar a entrar)
    destaca: {text: drwx, nota: ...}  ressalta un tros de l’última línia de sortida que el conté
    shell: zsh                        el prompt de zsh («~ %») en lloc del de bash
    prompt: 'PS C:\\Users\\Ermessenda>' un prompt fix (PowerShell)
    camera: {a: fila:/home/ermessenda, zoom: 1.4}   apropament a un element
"""
import sys
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from motor.animacio import clamp, obj  # noqa: E402
from motor import apren  # noqa: E402

M = 64
DIAGRAMA = (M, 96, 760, 830)             # x, y, amplada, alçada: esquema a l’esquerra
TERMINAL = (856, 96, 1000, 830)          # terminal a la dreta, amb tota l’alçada
FILA_Y, FILA_H, SAGNAT = 158, 50, 44     # arbre de carpetes
MAC_Y = 612                              # zona de macOS, quan l’esquerra es divideix
CODI, SORTIDA, LINIA_H, LINIES_MAX = 27, 24, 46, 13
DOC_FILA, DOC_MIDA = 46, 21     # l’alçada de cada línia d’un document, i la lletra
MARGE = 64          # el que no ocupa la sortida, entre els dos costats de la terminal
FRANJA = 944
CASA, CASA_MAC = '/home/ermessenda', '/Users/ermessenda'


def prompt(ruta, shell='bash', casa=CASA):
    """Prompt amb la carpeta actual: bash a Ubuntu «~/HelloTerminal$», zsh a macOS «HelloTerminal %»."""
    if ruta == casa or ruta.startswith(casa + '/'):
        ruta = '~' + ruta[len(casa):]
    if shell == 'zsh':
        return f'{ruta.rsplit("/", 1)[-1] or "/"} %'
    return f'{ruta}$'


def files(arbre, ocults=False, pare='', nivell=1):
    """Files de l’arbre en ordre de lectura: (ruta, nom, nivell, és carpeta).

    Els noms que comencen amb punt només hi són amb `ocults`, com fa `ls -a`."""
    if not pare and arbre:
        yield '/', '/', 0, True
    for nom, fill in (arbre or {}).items():
        ruta = f'{pare}/{nom}'
        if nom.startswith('.') and not ocults:
            continue
        if isinstance(fill, dict):
            yield ruta, nom, nivell, True
            yield from files(fill, ocults, ruta, nivell + 1)
        elif isinstance(fill, list):
            yield ruta, nom, nivell, True
            for fitxer in fill:
                if ocults or not fitxer.startswith('.'):
                    yield f'{ruta}/{fitxer}', fitxer, nivell + 1, False
        else:
            # Un fitxer dins d’una carpeta amb subcarpetes: `.settings: fitxer`.
            yield ruta, nom, nivell, False


def disposicio(e, x0=DIAGRAMA[0] + 44, y0=FILA_Y):
    """Posició de cada fila de l’arbre (la carpeta fantasma hi entra com una fila més)."""
    p, llista = {}, list(files(e.get('arbre'), e.get('ocults')))
    if e.get('arrel') and llista:
        # Només la branca que penja d’`arrel`, que fa d’arrel amb la ruta escurçada.
        a = e['arrel']
        nivell0 = next(f[2] for f in llista if f[0] == a)
        llista = [(r, a.replace(e.get('casa', CASA), '~', 1) if r == a else n, v - nivell0, c)
                  for r, n, v, c in llista if r == a or r.startswith(a + '/')]
    if e.get('fantasma'):
        ruta = e['fantasma']['ruta']
        pare = ruta.rsplit('/', 1)[0]
        # Just després de l’última fila que penja de la carpeta pare.
        i = max(k for k, f in enumerate(llista) if f[0] == pare or f[0].startswith(pare + '/'))
        nivell = next(f[2] for f in llista if f[0] == pare) + 1
        llista.insert(i + 1, (ruta, ruta.rsplit('/', 1)[1], nivell, True))
    for i, (ruta, nom, nivell, carpeta) in enumerate(llista):
        p[f'fila:{ruta}'] = (x0 + nivell * SAGNAT, y0 + i * FILA_H, nom, nivell, carpeta)
    return p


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
    text('serie', M, 52, 'Terminal:', 22, 'accent', pes='negreta', ancora='lm')
    text('llico', M + tema.font(22, 'negreta').getlength('Terminal: '), 52, f'Lliçó {numero}  ·  {titol}', 22,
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

    cx, cy, zoom = W / 2, H / 2, 1
    if e.get('camera'):
        cam = e['camera']
        fila = disposicio(e).get(cam.get('a', ''))
        cx, cy = (fila[0] + 160, fila[1] + FILA_H / 2) if fila else (cam.get('x', cx), cam.get('y', cy))
        zoom = cam.get('zoom', 1.4)
    o.append(obj('_camera', 'camera', cx=cx, cy=cy, zoom=zoom, durada=1.4, corba='suau'))
    return o


def terminal(o, e, tema, text, rect, pastilla):
    c = tema.colors
    x, y, w, h = TERMINAL
    rect('terminal', x, y, w, h, 'terminal_fons', vora='vora', gruix=1, radi=18)
    rect('terminal:cap', x + 1, y + 1, w - 2, 52, 'terminal_capcalera', radi=17)
    for i, color in enumerate(('error', 'avis', 'en_marxa')):
        o.append(obj(f'terminal:boto{i}', 'punt', x=x + 30 + i * 24, y=y + 27, r=7, color=c[color] + '99'))
    text('terminal:titol', x + w / 2, y + 27, 'Terminal', 19, 'secundari', ancora='mm')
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
            lloc = w - MARGE - (tema.font(16).getlength(l['etiqueta']) + 24 if l.get('etiqueta') else 0)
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
                rect(f'destaca:{d["text"]}', ini - 6, ly - 4, ample + 12, SORTIDA + 14,
                     'avis' if l['tipus'] == 'barra' else 'avis_suau', radi=8,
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
    """Què passa: l’arbre de carpetes, on som i on ens porta cada ordre.

    Amb `macos` (un altre arbre, amb `arbre` i opcionalment `nota_arbre`), la zona es divideix:
    a dalt, l’arbre de Linux, i a sota, el de macOS, per comparar-los.
    """
    x, y, w, h = DIAGRAMA
    mac = e.get('macos')
    if mac:
        h = MAC_Y - y - 16
    rect('diagrama', x, y, w, h, vora='vora', gruix=1, radi=18, durada=.7, corba='suau')
    titol = 'LINUX' if mac else 'QUÈ PASSA'
    text(f'diagrama:titol:{titol}', x + 32, y + 30, titol, 18, 'secundari', pes='negreta', ancora='lm')
    for clau, vista in (('capes', capes), ('sistemes', sistemes), ('apps', apps), ('anatomia', anatomia),
                        ('tecles', tecles), ('document', document), ('canals', canals),
                        ('canonada', canonada), ('permisos', permisos)):
        if e.get(clau):
            vista(o, e[clau], tema, text, rect, pastilla)
    if e.get('arbre') or e.get('diferencies'):
        # La targeta de diferències va sota l’arbre, o sola si no n’hi ha.
        arbre(o, e, tema, text, rect, pastilla, (x, y, w, h))
    if mac:
        def amb_prefix(f):
            return lambda id, *a, **k: f('mac:' + id, *a, **k)
        mh = y + DIAGRAMA[3] - MAC_Y
        rect('mac:diagrama', x, MAC_Y, w, mh, vora='vora', gruix=1, radi=18, entra={'dy': 30})
        text('mac:diagrama:titol', x + 32, MAC_Y + 30, 'macOS', 18, 'secundari', pes='negreta', ancora='lm',
             entra={'dy': 30})
        arbre(o, {'casa': CASA_MAC, **mac}, tema, amb_prefix(text), amb_prefix(rect), amb_prefix(pastilla),
              (x, MAC_Y, w, mh), 'mac:')


def arbre(o, e, tema, text, rect, pastilla, caixa, prefix=''):
    """L’arbre de carpetes dins de `caixa` (x, y, amplada, alçada)."""
    c = tema.colors
    x, y, w, h = caixa
    p = disposicio(e, x + 44, y + FILA_Y - DIAGRAMA[1])
    fn, fc = tema.font(24, 'mitja'), tema.font(24, codi=True)
    dreta = x + w - 28
    salt = dict(corba='rebot', entra={'escala': .7, 'dy': 0})

    def fi_nom(ruta, casa=True):
        """On acaba el nom d’una fila (amb la marca «~» de la carpeta personal, si en porta)."""
        fx, fy, nom, nivell, carpeta = p[f'fila:{ruta}']
        fi = fx + 36 + fc.getlength(nom)
        return fi + 12 + fc.getlength('~') if casa and ruta == e.get('casa', CASA) != e.get('arrel') else fi

    # Línies de l’arbre: de cada carpeta baixa una línia fins a l’últim fill.
    claus = list(p)
    for k, clau in enumerate(claus):
        fx, fy, nom, nivell, carpeta = p[clau]
        ruta = clau[5:]
        if nivell:
            o.append(obj(prefix + f'arbre:h:{ruta}', 'linia', x1=fx - SAGNAT + 12, y1=fy + FILA_H / 2, x2=fx - 6,
                         y2=fy + FILA_H / 2, color=c['vora'], gruix=2, z=1))
        prefix = clau.rstrip('/') + '/'
        fills = [p[f] for f in claus[k + 1:] if f.startswith(prefix) and p[f][3] == nivell + 1]
        if fills:
            o.append(obj(prefix + f'arbre:v:{ruta}', 'linia', x1=fx + 12, y1=fy + FILA_H - 8, x2=fx + 12,
                         y2=fills[-1][1] + FILA_H / 2 + 1, color=c['vora'], gruix=2, z=1))

    ressaltades = e.get('ressalta', [])
    for clau in claus:
        fx, fy, nom, nivell, carpeta = p[clau]
        ruta = clau[5:]
        fantasma = e.get('fantasma') and e['fantasma']['ruta'] == ruta
        cy = fy + FILA_H / 2
        if ruta in ressaltades:
            # Ruta absoluta: les carpetes s’encenen una darrere l’altra, des de l’arrel.
            k = ressaltades.index(ruta)
            rect(f'ressalta:{ruta}', fx - 8, fy + 4, fi_nom(ruta) - fx + 22, FILA_H - 8, 'avis_suau', radi=10,
                 vora='avis', gruix=2, z=1, retard=k * .3, entra={'escala': .9, 'dy': 0})
        if ruta in e.get('esborra', []):
            rect(f'esborra:{ruta}', fx - 8, fy + 4, fi_nom(ruta) - fx + 22, FILA_H - 8, 'error_suau', radi=10,
                 vora='error', gruix=2, z=1, entra={'escala': .9, 'dy': 0})
            o.append(obj(prefix + f'esborra:{ruta}:marca', 'marca', x=fi_nom(ruta) + 34, y=cy, mida=9, ok=False,
                         color=c['error'], gruix=4, z=3, corba='rebot', entra={'escala': .7, 'dy': 0}))
        color = 'error' if fantasma else ('accent' if carpeta else 'secundari')
        if carpeta:
            # Carpeta: pestanya i cos.
            rect(f'fila:{ruta}:pestanya', fx, cy - 11, 12, 6, color, radi=2, z=2,
                 **(salt if fantasma else {}))
            rect(f'fila:{ruta}:icona', fx, cy - 7, 24, 18, 'panell' if fantasma else color, radi=3,
                 vora=color if fantasma else None, gruix=2, z=2, **(salt if fantasma else {}))
        else:
            rect(f'fila:{ruta}:icona', fx + 3, cy - 11, 17, 22, 'panell', radi=3, vora=color, gruix=2, z=2)
        text(f'fila:{ruta}:nom', fx + 36, cy, nom, 24, 'error' if fantasma else ('text' if carpeta else 'secundari'),
             codi=True, ancora='lm', z=2, **(salt if fantasma else {}))
        if ruta == e.get('casa', CASA) != e.get('arrel'):  # com a arrel, la fila ja es diu «~»
            text(f'fila:{ruta}:casa', fi_nom(ruta, False) + 12, cy, '~', 24, 'avis', codi=True, pes='negreta',
                 ancora='lm', z=2)
        if fantasma:
            o.append(obj(prefix + f'fantasma:{ruta}:marca', 'marca', x=fi_nom(ruta) + 26, y=cy, mida=9, ok=False,
                         color=c['error'], gruix=4, z=3, **salt))
            if e['fantasma'].get('nota'):
                pastilla(f'fantasma:{ruta}:nota', fi_nom(ruta) + 52, cy - 20, e['fantasma']['nota'], 'error', 19,
                         'terminal_fons', z=4, **salt)

    # On som: la fila es ressalta i porta «ets aquí» a la dreta. Es mou en canviar de carpeta.
    if e.get('aqui') and f'fila:{e["aqui"]}' in p:
        fx, fy, *_ = p[f'fila:{e["aqui"]}']
        rect('aqui', x + 16, fy + 2, w - 32, FILA_H - 4, 'accent_suau', radi=12, vora='accent', gruix=2, z=0,
             durada=.7, corba='suau')
        ample = tema.font(19, 'mitja').getlength('ets aquí') + 32
        pastilla('aqui:pill', dreta - ample, fy + 6, 'ets aquí', 'accent', 19, z=3, durada=.7, corba='suau')
    if e.get('nota_arbre'):
        n = e['nota_arbre']
        fy = p[f'fila:{n["ruta"]}'][1]
        pastilla(f'nota_arbre:{n["text"]}', fi_nom(n['ruta']) + 50, fy + 6, n['text'], n.get('color', 'avis'), 19,
                 'terminal_fons', z=4, corba='rebot', entra={'escala': .7, 'dy': 0})

    # Salts de cd: una fletxa en colze per la dreta de l’arbre, de carpeta en carpeta.
    s = e.get('salt')
    if s:
        cami = s['cami']
        for k, (a, b) in enumerate(zip(cami, cami[1:])):
            ya, yb = p[f'fila:{a}'][1] + FILA_H / 2, p[f'fila:{b}'][1] + FILA_H / 2
            gx = x + w - 200 - k * 26
            for j, (x1, y1, x2, y2) in enumerate(((fi_nom(a) + 14, ya, gx, ya), (gx, ya, gx, yb),
                                                 (gx, yb, fi_nom(b) + 14, yb))):
                o.append(obj(prefix + f'salt:{k}:{j}', 'linia', x1=x1, y1=y1, x2=x2, y2=y2, color=c['avis'], gruix=4,
                             fletxa=j == 2, z=5, durada=.3, retard=k * .6 + j * .18, entra={'dy': 0}))

    # Enllaços: es queden mentre existeixen. El simbòlic, una fletxa discontínua cap al camí on
    # apunta; el trencat, en vermell i amb ✕ si el camí ja no hi és; el dur, una línia contínua
    # entre els dos noms del mateix fitxer.
    for k, l in enumerate(e.get('enllacos', [])):
        de, a, tipus = l['de'], l['a'], l.get('tipus', 'simbolic')
        color = c[{'trencat': 'error', 'dur': 'avis'}.get(tipus, 'accent')]
        ya = p[f'fila:{de}'][1] + FILA_H / 2
        gx = x + w - 70 - k * 26
        estil = dict(color=color, gruix=4 if tipus == 'dur' else 3, discontinua=tipus != 'dur', z=5, durada=.3,
                     entra={'dy': 0})
        if f'fila:{a}' not in p:
            # El camí ja no existeix: la fletxa es queda a mig camí, amb una creu.
            o.append(obj(f'enllac:{de}:0', 'linia', x1=fi_nom(de) + 14, y1=ya, x2=gx, y2=ya, **estil))
            o.append(obj(f'enllac:{de}:marca', 'marca', x=gx + 18, y=ya, mida=9, ok=False, color=c['error'],
                         gruix=4, z=5, corba='rebot', entra={'escala': .7, 'dy': 0}))
            continue
        yb = p[f'fila:{a}'][1] + FILA_H / 2
        for j, (x1, y1, x2, y2) in enumerate(((fi_nom(de) + 14, ya, gx, ya), (gx, ya, gx, yb),
                                             (gx, yb, fi_nom(a) + 14, yb))):
            o.append(obj(f'enllac:{de}:{j}', 'linia', x1=x1, y1=y1, x2=x2, y2=y2,
                         fletxa=j == 2 and tipus != 'dur', retard=j * .18, **estil))

    d = e.get('diferencies')
    if d:
        # El mateix en els tres sistemes, en una targeta sota l’arbre.
        dy = y + FILA_Y - DIAGRAMA[1] + len(p) * FILA_H + 24
        visibles = d['files'][:d.get('visibles', len(d['files']))]
        rect('dif', x + 24, dy, w - 48, 68 + len(d['files']) * 54, 'fons', radi=16, vora='vora', gruix=1, z=1,
             corba='suau', entra={'dy': 20})
        text(f'dif:titol:{d["titol"]}', x + 48, dy + 34, d['titol'], 20, 'secundari', pes='negreta', ancora='lm',
             z=2, entra={'dy': 20})
        for i, (sistema, valor, *nota) in enumerate(visibles):
            fy = dy + 66 + i * 54
            pastilla(f'dif:{i}:sistema', x + 48, fy, sistema, 'accent_suau', 19, 'accent', z=2, **salt)
            text(f'dif:{i}:valor:{valor}', x + 250, fy + 20, valor, 24, codi=True, ancora='lm', z=2,
                 entra={'dx': -12, 'dy': 0})
            if nota:
                # Una tercera columna opcional: l’estat (en marxa, en pausa).
                text(f'dif:{i}:nota:{nota[0]}', x + w - 48, fy + 20, nota[0], 20, 'avis', pes='mitja', ancora='rm',
                     z=2, entra={'dx': 12, 'dy': 0})


CAPES = {'terminal': ('Terminal', 'la finestra on escrivim'),
         'shell': ('Shell', 'bash o zsh: entén les ordres'),
         'sistema': ('Sistema operatiu', 'fitxers, programes i dispositius')}


def capes(o, k, tema, text, rect, pastilla):
    """Les tres peces: la terminal, la shell i el sistema operatiu, i el camí d’una ordre."""
    c = tema.colors
    x, y, w, h = DIAGRAMA
    bx, bw, bh = x + 80, w - 160, 150
    salt = dict(corba='rebot', durada=.8, entra={'escala': .85, 'dy': 30})
    caixes = {}
    for i, (id, (titol, sub)) in enumerate(list(CAPES.items())[:k.get('visibles', 3)]):
        by = y + 90 + i * 240
        caixes[id] = (bx, by, bw, bh)
        actiu = k.get('actiu') == id
        rect(f'capa:{id}', bx, by, bw, bh, 'accent_suau' if actiu else 'fons', radi=18,
             vora='accent' if actiu else 'vora', gruix=3 if actiu else 2, z=1, **salt)
        text(f'capa:{id}:titol', bx + 36, by + 56, titol, 34, 'accent' if actiu else 'text', pes='negreta',
             ancora='lm', z=2, **salt)
        text(f'capa:{id}:sub', bx + 36, by + 102, sub, 24, 'secundari', ancora='lm', z=2, **salt)
    f = k.get('flux')
    if f:
        # L’ordre baixa per l’esquerra; la resposta, si n’hi ha, puja per la dreta.
        cami = [caixes[n] for n in f['cami'] if n in caixes]
        for j, (a, b) in enumerate(zip(cami, cami[1:])):
            ok = f.get('ok', True) or j < len(cami) - 2
            o.append(obj(f'capes:baixa:{j}', 'flux', x1=a[0] + a[2] / 2 - 70, y1=a[1] + a[3] + 8,
                         x2=b[0] + b[2] / 2 - 70, y2=b[1] - 10, des_de=f.get('des_de', 0) + j * .8, ok=ok,
                         atura=.85, periode=1.2, color=c['accent'], guia=c['vora'], z=3, durada=.3))
        if f.get('ok', True) and len(cami) > 1:
            inici = f.get('des_de', 0) + (len(cami) - 1) * .8 + .3
            for j, (a, b) in enumerate(zip(cami[::-1], cami[::-1][1:])):
                o.append(obj(f'capes:puja:{j}', 'flux', x1=a[0] + a[2] / 2 + 70, y1=a[1] - 10,
                             x2=b[0] + b[2] / 2 + 70, y2=b[1] + b[3] + 8, des_de=inici + j * .8, ok=True,
                             periode=1.2, color=c['en_marxa'], guia=c['vora'], z=3, durada=.3))
    if k.get('nota'):
        n = k['nota']
        cx, cy, cw, ch = caixes[n['a']]
        ample = tema.font(20, 'mitja').getlength(n['text']) + 32
        pastilla(f'capes:nota:{n["text"]}', cx + cw - ample - 24, cy - 22, n['text'], n.get('color', 'avis'), 20,
                 'terminal_fons', z=5, corba='rebot', retard=n.get('retard', 0), entra={'escala': .7, 'dy': 10})


def tecla(o, id, x, y, etiqueta, tema, rect, text, premuda=False, **estil):
    """Una tecla del teclat; torna on acaba. Premuda, baixa una mica i s’encén."""
    ample = max(64, tema.font(22, 'mitja').getlength(etiqueta) + 32)
    baixa = 4 if premuda else 0
    rect(id, x, y + baixa, ample, 52, 'terminal_capcalera', radi=10, vora='accent' if premuda else 'secundari',
         gruix=2, z=2, **estil)
    rect(f'{id}:base', x, y + 46, ample, 8, 'vora', radi=4, z=1, **estil)
    text(f'{id}:text', x + ample / 2, y + 26 + baixa, etiqueta, 22, 'accent' if premuda else 'text', pes='mitja',
         ancora='mm', z=3, **estil)
    return x + ample


def sistemes(o, k, tema, text, rect, pastilla):
    """Com s’obre la terminal a cada sistema: una targeta per sistema, amb les tecles i la shell."""
    c = tema.colors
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
        tx = x + 56
        for j, etiqueta in enumerate(s.get('tecles', [])):
            if j:
                text(f'sis:{i}:mes{j}', tx + 16, sy + 112, '+', 26, 'secundari', pes='mitja', ancora='mm', z=2, **salt)
                tx += 32
            tx = tecla(o, f'sis:{i}:tecla{j}', tx, sy + 86, etiqueta, tema, rect, text, **salt)
        if s.get('ordre'):
            rect(f'sis:{i}:ordre', x + 56, sy + 86, tema.font(24, codi=True).getlength(s['ordre']) + 40, 54,
                 'terminal_fons', radi=10, vora='vora', gruix=1, z=2, **salt)
            text(f'sis:{i}:ordre:text', x + 76, sy + 113, s['ordre'], 24, 'accent', codi=True, ancora='lm', z=3,
                 **salt)
        text(f'sis:{i}:com', x + 56, sy + 184, s['com'], 23, 'secundari', ancora='lm', z=2, **salt)


def tecles(o, k, tema, text, rect, pastilla):
    """Les dreceres de teclat de la lliçó, una fila per drecera: com una xuleta que creix."""
    x, y, w, h = DIAGRAMA
    salt = dict(corba='rebot', durada=.8, entra={'escala': .9, 'dy': 30})
    for i, (claus, que) in enumerate(k['files'][:k.get('visibles', len(k['files']))]):
        fy = y + 70 + i * 122
        actiu = k.get('actiu') == i + 1
        rect(f'tec:{i}', x + 24, fy, w - 48, 106, 'accent_suau' if actiu else 'fons', radi=18,
             vora='accent' if actiu else 'vora', gruix=3 if actiu else 1, z=1, **salt)
        tx = x + 52
        for j, etiqueta in enumerate(claus):
            if etiqueta in ('/', '→') and len(claus) > 1:
                # Dues tecles alternatives (/), o l’una després de l’altra (→).
                text(f'tec:{i}:o{j}', tx + 20, fy + 50, etiqueta, 26, 'secundari', pes='mitja', ancora='mm', z=2,
                     **salt)
                tx += 40
                continue
            if j and claus[j - 1] not in (etiqueta, '/', '→'):
                text(f'tec:{i}:mes{j}', tx + 16, fy + 50, '+', 26, 'secundari', pes='mitja', ancora='mm', z=2, **salt)
                tx += 32
            elif j and claus[j - 1] == etiqueta:
                tx += 12
            tx = tecla(o, f'tec:{i}:tecla{j}', tx, fy + 24, etiqueta, tema, rect, text, premuda=actiu, **salt)
        text(f'tec:{i}:que', x + 330, fy + 53, que, 26, 'accent' if actiu else 'text', pes='mitja', ancora='lm', z=2,
             **salt)


def document(o, k, tema, text, rect, pastilla):
    """Un fitxer com una pàgina, amb les línies numerades. `ressalta` [primera, última] marca
    les línies que llegeix l’ordre (head, tail, la finestra de less); `noves`, les que s’hi
    acaben d’afegir (tail -f)."""
    c = tema.colors
    x, y, w, h = DIAGRAMA
    linies = k['linies']
    fila = min(DOC_FILA, (h - 150) / max(len(linies), 1))
    mida = min(DOC_MIDA, fila * .5)
    llarga = max([tema.font(mida, codi=True).getlength(l) for l in linies], default=0)
    if DOC_MIDA > 21 and llarga > w - 156:
        mida = max(21, mida * (w - 156) / llarga)
    dalt = y + 132 + max(0, fila - 46) * .9
    rect('doc', x + 24, y + 60, w - 48, len(linies) * fila + 84 + max(0, fila - 46) * .4, 'fons', radi=16, vora='vora', gruix=1, z=1,
         corba='suau', durada=.6, entra={'dy': 20})
    text(f'doc:nom:{k["nom"]}', x + 52, y + 96, k['nom'], 22, 'accent', codi=True, pes='negreta', ancora='lm', z=2)
    primera, ultima = k.get('ressalta', (0, -1))
    marca = k.get('marca', [])
    noves = len(linies) - k.get('noves', 0)
    for i, linia in enumerate(linies, 1):
        ly = dalt + (i - 1) * fila
        dins = primera <= i <= ultima or i in marca
        nova = i > noves
        if dins:
            rect(f'doc:r:{i}', x + 40, ly - fila / 2 + 3, w - 80, fila - 6, 'accent_suau', radi=8, z=1,
                 entra={'dy': 0, 'escala': .98}, retard=(i - primera if i not in marca else marca.index(i)) * .04)
        text(f'doc:n:{i}', x + 84, ly, str(i), mida, 'secundari', codi=True, ancora='rm', z=2)
        text(f'doc:l:{i}', x + 104, ly, linia, mida, 'en_marxa' if nova else ('text' if dins else 'secundari'),
             codi=True, ancora='lm', z=2, **({'entra': {'dx': -20, 'dy': 0}} if nova else {}))
    if k.get('nota'):
        # A la fila del nom, a la dreta: així no tapa mai cap línia del fitxer.
        ny = y + 96
        ample = tema.font(19, 'mitja').getlength(k['nota']) + 32
        pastilla(f'doc:nota:{k["nota"]}', x + w - 44 - ample, ny - 19, k['nota'], 'avis', 19, 'terminal_fons', z=4,
                 corba='rebot', entra={'escala': .7, 'dy': 0})


CANAL = {'sortida': ('sortida · 1', 'en_marxa'), 'errors': ('errors · 2', 'error')}
DESTI = {'pantalla': 'pantalla', 'fitxer': 'fitxer', 'null': '/dev/null'}


def canals(o, k, tema, text, rect, pastilla):
    """Cada ordre té dues sortides: la normal (1) i la dels errors (2). Per defecte totes dues
    van a la pantalla; `>`, `>>` i `2>` en canvien el destí. A sota, el contingut del fitxer."""
    c = tema.colors
    x, y, w, h = DIAGRAMA
    salt = dict(corba='rebot', durada=.7, entra={'escala': .9, 'dy': 0})
    # L’ordre, a l’esquerra, amb les seves dues sortides a sota del nom.
    rect('can:ordre', x + 32, y + 90, 200, 230, 'fons', radi=18, vora='accent', gruix=2, z=1)
    text('can:ordre:etiqueta', x + 132, y + 118, 'ordre', 20, 'secundari', pes='mitja', ancora='mm', z=2)
    text(f'can:ordre:{k["ordre"]}', x + 132, y + 164, k['ordre'], 34, 'accent', codi=True, pes='negreta',
         ancora='mm', z=2)
    # Destins, a la dreta: pantalla, fitxer i /dev/null, els que facin servir els canals.
    dx, llocs = x + 330, {'pantalla': y + 70, 'fitxer': y + 200, 'null': y + 330}
    usats = {k.get(canal, 'pantalla') for canal in CANAL}
    for desti, dy in llocs.items():
        if desti not in usats:
            continue
        nom = k.get('fitxer', 'fitxer') if desti == 'fitxer' else DESTI[desti]
        rect(f'can:desti:{desti}', dx, dy, x + w - 24 - dx, 104, 'terminal_fons', radi=16, vora='vora', gruix=1,
             z=1, **salt)
        text(f'can:desti:{desti}:{nom}', dx + 28, dy + 52 - (14 if desti == 'fitxer' else 0), nom, 24,
             'text', codi=desti != 'pantalla', pes='mitja', ancora='lm', z=2, **salt)
        if desti == 'fitxer' and k.get('mode'):
            explica = {'>': 'substitueix el contingut', '>>': 'afegeix al final'}[k['mode']]
            text(f'can:mode:{k["mode"]}', dx + 28, dy + 78, f'{k["mode"]}  {explica}', 19, 'avis', codi=False,
                 pes='mitja', ancora='lm', z=2, **salt)
    for i, (canal, (etiqueta, color)) in enumerate(CANAL.items()):
        desti = k.get(canal, 'pantalla')
        if desti is None:
            continue
        y1 = y + 236 + i * 50
        y2 = llocs[desti] + 52 + (i * 12 - 6 if k.get('sortida', 'pantalla') == k.get('errors', 'pantalla') else 0)
        text(f'can:{canal}', x + 214, y1, etiqueta, 19, color, pes='mitja', ancora='rm', z=3)
        o.append(obj(f'can:fletxa:{canal}:{desti}', 'linia', x1=x + 232, y1=y1, x2=dx - 10, y2=y2, color=c[color],
                     gruix=4, fletxa=True, z=2, durada=.5, entra={'dy': 0}))
    if 'contingut' in k:
        # El fitxer, com queda després de l’ordre.
        fy, linies = y + 480, k['contingut']
        rect('can:fitxer', x + 24, fy, w - 48, 90 + max(len(linies), 1) * 44, 'fons', radi=16, vora='vora', gruix=1,
             z=1, corba='suau', durada=.6)
        text(f'can:fitxer:nom:{k.get("fitxer")}', x + 52, fy + 36, k.get('fitxer', ''), 22, 'accent', codi=True,
             pes='negreta', ancora='lm', z=2)
        mida = 22 if all(len(l) <= 44 for l in linies) else 18
        if not linies:
            text('can:fitxer:buit', x + 52, fy + 82, 'buit', 22, 'secundari', pes='mitja', ancora='lm', z=2)
        for i, linia in enumerate(linies):
            text(f'can:fitxer:{i}:{linia}', x + 52, fy + 82 + i * 44, linia, mida, codi=True, ancora='lm', z=2,
                 entra={'dx': -16, 'dy': 0})


def canonada(o, k, tema, text, rect, pastilla):
    """Una canonada: cada ordre en una pastilla i, a sota, les línies que en surten i que
    entren a la següent. Si les dades no hi caben, se’n mostren les primeres i «… N més»."""
    c = tema.colors
    x, y, w, h = DIAGRAMA
    etapes = k['etapes'][:k.get('visibles', len(k['etapes']))]
    n = len(k['etapes']) + (1 if k.get('final') else 0)
    lh = 30
    maxim = int(max(3, min(8, (h - 70 - n * 104) / max(n, 1) / lh)))
    salt = dict(corba='rebot', durada=.6, entra={'escala': .92, 'dy': 16})
    ey = y + 64
    for i, etapa in enumerate(etapes):
        actiu = k.get('actiu') == i + 1
        rect(f'tub:{i}', x + 24, ey, w - 48, 50, 'accent_suau' if actiu else 'fons', radi=12,
             vora='accent' if actiu else 'vora', gruix=2 if actiu else 1, z=2, **salt)
        text(f'tub:{i}:ordre:{etapa["ordre"]}', x + 48, ey + 25, etapa['ordre'], 24, 'accent', codi=True,
             pes='negreta', ancora='lm', z=3, **salt)
        dades = etapa.get('dades', [])
        mostra = dades if len(dades) <= maxim else dades[:maxim - 1] + [f'… {len(dades) - maxim + 1} més']
        dy = ey + 62
        for j, linia in enumerate(mostra):
            resta = linia.startswith('… ') and j == len(mostra) - 1 and len(dades) > maxim
            text(f'tub:{i}:d:{j}:{linia}', x + 64, dy + j * lh + lh / 2, linia, 22,
                 'secundari' if resta else 'text', codi=not resta, ancora='lm', z=2,
                 entra={'dx': -12, 'dy': 0}, retard=.15 + j * .03)
        ey = dy + max(len(mostra), 1) * lh + 8
        ultima = i == len(k['etapes']) - 1
        if ultima and not k.get('final'):
            continue
        # La canonada: el que surt d’aquesta ordre entra a la següent (o, amb `>`, al fitxer).
        if i < len(etapes) - 1 or ultima:
            o.append(obj(f'tub:fletxa:{i}', 'linia', x1=x + 52, y1=ey, x2=x + 52, y2=ey + 30, color=c['avis'],
                         gruix=4, fletxa=True, z=2, durada=.4, entra={'dy': 0}))
            text(f'tub:fletxa:{i}:simbol', x + 72, ey + 15, '>' if ultima else '|', 24, 'avis', codi=True,
                 pes='negreta', ancora='lm', z=2)
        ey += 42
    if k.get('final') and len(etapes) == len(k['etapes']):
        rect('tub:final', x + 24, ey, w - 48, 50, 'terminal_fons', radi=12, vora='avis', gruix=2, z=2, **salt)
        text(f'tub:final:{k["final"]}', x + 48, ey + 25, k['final'], 24, 'avis', codi=True, pes='negreta',
             ancora='lm', z=3, **salt)


GRUPS = (('tipus', 1, 'secundari', 'fitxer o carpeta'), ('usuari', 3, 'accent', 'la propietària'),
         ('grup', 3, 'avis', 'el seu grup'), ('altres', 3, 'destacat', 'tothom més'))
LLETRES = (('r', 'llegir', 4), ('w', 'escriure', 2), ('x', 'executar', 1))


def permisos(o, k, tema, text, rect, pastilla):
    """Els deu caràcters de `ls -l`, per grups: el tipus i què hi pot fer la propietària, el
    seu grup i la resta. Amb `numeros`, el número de cada grup (r = 4, w = 2, x = 1); amb `bits`,
    a més, l’u o el zero de cada lletra i el seu valor: cada grup és un número binari de tres xifres."""
    x, y, w, h = DIAGRAMA
    cadena = k['cadena']
    bits = k.get('bits')
    d = 84 if bits else 0
    caixa, buit = 62, 22
    total = len(cadena) * caixa + (len(GRUPS) - 1) * buit
    cx = x + (w - total) / 2
    salt = dict(corba='rebot', durada=.6, entra={'escala': .8, 'dy': 0})
    pos, actius = 0, k.get('actiu') if isinstance(k.get('actiu'), list) else [k.get('actiu')]
    for g, (nom, mida, color, qui) in enumerate(GRUPS):
        actiu = nom in actius
        gx = cx + pos * caixa + g * buit
        tros = cadena[pos:pos + mida]
        for j, lletra in enumerate(tros):
            bx = gx + j * caixa
            fons = f'{color}_suau' if actiu and color != 'secundari' else 'fons'
            rect(f'perm:{pos + j}', bx + 3, y + 90, caixa - 6, 86, fons, radi=10, vora=color if actiu else 'vora',
                 gruix=2 if actiu else 1, z=2, **salt)
            text(f'perm:{pos + j}:{lletra}', bx + caixa / 2, y + 133, lletra, 46, color if lletra != '-' else 'secundari',
                 codi=True, pes='negreta', ancora='mm', z=3, **salt)
            if bits and mida == 3:
                # La lletra hi és (1) o no hi és (0), i el que val en aquesta posició.
                bit = '0' if lletra == '-' else '1'
                text(f'perm:bit:{pos + j}:{bit}', bx + caixa / 2, y + 206, bit, 32, color if bit == '1' else 'secundari',
                     codi=True, pes='negreta', ancora='mm', z=3, **salt)
                text(f'perm:pes:{pos + j}', bx + caixa / 2, y + 242, f'×{LLETRES[j][2]}', 21, 'secundari', codi=True,
                     ancora='mm', z=2, **salt)
        mig = gx + mida * caixa / 2
        text(f'perm:grup:{nom}', mig, y + 206 + d, nom, 24, color, pes='negreta', ancora='mm', z=2)
        if mida == 3:
            # Amb `propietari` i `grup`, el nom de qui és (root, shadow) en lloc de la descripció.
            qui = {'usuari': k.get('propietari'), 'grup': k.get('grup')}.get(nom) or qui
            text(f'perm:qui:{nom}:{qui}', mig, y + 238 + d, qui, 19, 'secundari', codi=qui != GRUPS[g][3],
                 ancora='mm', z=2)
            if k.get('numeros'):
                valors = [v for (l, _, v), lletra in zip(LLETRES, tros) if lletra == l]
                text(f'perm:num:{nom}:{sum(valors)}', mig, y + 304 + d, str(sum(valors)), 52, color, codi=True,
                     pes='negreta', ancora='mm', z=3, **salt)
                if bits:
                    suma = ' + '.join(str(v if lletra == l else 0) for (l, _, v), lletra in zip(LLETRES, tros))
                else:
                    suma = ' + '.join(map(str, valors)) or '0'
                text(f'perm:suma:{nom}:{suma}', mig, y + 348 + d, suma, 20, 'secundari', codi=True, ancora='mm', z=2)
        else:
            text('perm:qui:tipus', mig, y + 238 + d, '- o d', 19, 'secundari', codi=True, ancora='mm', z=2)
        pos += mida
    # Llegenda: què vol dir cada lletra (i quant val, amb els números).
    ly = y + (410 if k.get('numeros') else 310) + d
    rect('perm:llegenda', x + 24, ly, w - 48, 64 + len(LLETRES) * 64, 'fons', radi=16, vora='vora', gruix=1, z=1)
    for i, (lletra, que, valor) in enumerate(LLETRES):
        fy = ly + 28 + i * 64
        pastilla(f'perm:ll:{lletra}', x + 52, fy + 4, lletra, 'accent_suau', 26, 'accent', z=2)
        text(f'perm:ll:{lletra}:que', x + 124, fy + 26, que, 28, ancora='lm', z=2)
        if k.get('numeros'):
            text(f'perm:ll:{lletra}:valor', x + w - 60, fy + 26, str(valor), 30, 'accent', codi=True, pes='negreta',
                 ancora='rm', z=2, **salt)
    text('perm:ll:-', x + 52, ly + 28 + len(LLETRES) * 64 + 8, '-  vol dir que no hi ha aquest permís', 22,
         'secundari', ancora='lm', z=2)
    if k.get('nota'):
        ample = tema.font(20, 'mitja').getlength(k['nota']) + 32
        pastilla(f'perm:nota:{k["nota"]}', x + (w - ample) / 2, ly + 64 + len(LLETRES) * 64 + 40, k['nota'], 'avis',
                 20, 'terminal_fons', z=3, corba='rebot', entra={'escala': .7, 'dy': 0})


def apps(o, k, tema, text, rect, pastilla):
    """Les terminals de Windows: cadascuna amb el seu prompt, i si hi funcionen les ordres de Linux."""
    c = tema.colors
    x, y, w, h = DIAGRAMA
    salt = dict(corba='rebot', durada=.8, entra={'escala': .9, 'dy': 30})
    for i, a in enumerate(k['files'][:k.get('visibles', len(k['files']))]):
        ay = y + 70 + i * 248
        actiu = k.get('actiu') == a['nom']
        color = 'en_marxa' if a['ok'] else 'error'
        rect(f'app:{i}', x + 24, ay, w - 48, 224, 'accent_suau' if actiu else 'fons', radi=18,
             vora='accent' if actiu else 'vora', gruix=3 if actiu else 1, z=1, **salt)
        text(f'app:{i}:nom', x + 56, ay + 44, a['nom'], 30, 'accent' if actiu else 'text', pes='negreta',
             ancora='lm', z=2, **salt)
        text(f'app:{i}:desc', x + 56, ay + 84, a['desc'], 22, 'secundari', ancora='lm', z=2, **salt)
        # El prompt, com es veu a la finestra: és la manera de reconèixer cada terminal.
        rect(f'app:{i}:prompt', x + 56, ay + 112, w - 112, 54, 'terminal_fons', radi=10, vora='vora', gruix=1, z=2,
             **salt)
        text(f'app:{i}:prompt:text', x + 76, ay + 139, a['prompt'], 24, 'accent', codi=True, ancora='lm', z=3,
             **salt)
        o.append(obj(f'app:{i}:cercle', 'punt', x=x + 70, y=ay + 194, r=13, color=c[color], z=3, **salt))
        o.append(obj(f'app:{i}:marca', 'marca', x=x + 70, y=ay + 194, mida=6, ok=a['ok'], color=c['terminal_fons'],
                     gruix=3, z=4, **salt))
        text(f'app:{i}:nota', x + 96, ay + 194, a['nota'], 22, color, pes='mitja', ancora='lm', z=3, **salt)


PECES = {'ordre': ('accent', 'accent_suau', 'ordre', 'què fem'),
         'opcio': ('avis', 'avis_suau', 'opció', 'com ho fem: comença amb guionet'),
         'argument': ('destacat', 'destacat_suau', 'argument', 'amb què ho fem')}


def anatomia(o, k, tema, text, rect, pastilla):
    """Una ordre partida en peces: ordre, opcions i arguments, cadascuna del seu color."""
    x, y, w, h = DIAGRAMA
    fc = tema.font(36, codi=True)
    salt = dict(corba='rebot', durada=.7, entra={'escala': .7, 'dy': 20})
    px, py = x + 48, y + 120
    for i, (peca, tipus) in enumerate(k.get('peces', [])):
        color, fons, nom, _ = PECES[tipus]
        ample = fc.getlength(peca) + 40
        if px + ample > x + w - 40:
            px, py = x + 48, py + 150
        estil = {**salt, 'retard': i * .15}
        rect(f'peca:{i}:{peca}', px, py, ample, 68, fons, radi=14, vora=color, gruix=2, z=2, **estil)
        text(f'peca:{i}:{peca}:text', px + 20, py + 34, peca, 36, color, codi=True, ancora='lm', z=3, **estil)
        text(f'peca:{i}:{peca}:nom', px + ample / 2, py + 96, nom, 22, color, pes='mitja', ancora='mm', z=3,
             **estil)
        px += ample + 20
    llegenda = k.get('llegenda', [])
    if llegenda:
        # Una fila per cada tipus de peça, en l’ordre en què la lliçó els presenta.
        ly = y + 400
        rect('llegenda', x + 24, ly - 20, w - 48, len(llegenda) * 76 + 24, 'fons', radi=16, vora='vora', gruix=1,
             z=1, corba='suau', durada=.6, entra={'dy': 20})
        for i, tipus in enumerate(llegenda):
            color, fons, nom, desc = PECES[tipus]
            fy = ly + i * 76
            pastilla(f'llegenda:{tipus}', x + 52, fy + 8, nom, color, 20, 'terminal_fons', z=2, **salt)
            text(f'llegenda:{tipus}:desc', x + 210, fy + 28, desc, 23, 'secundari', ancora='lm', z=2,
                 entra={'dx': -12, 'dy': 0})


# Tipus d’objecte propis de la sèrie -------------------------------------------------------

@lru_cache(maxsize=4)
def _ratlles(w, h):
    """Ratlles d’escaneig: una línia fosca cada quatre píxels i les vores enfosquides."""
    capa = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    for yy in range(0, h, 4):
        d.line((0, yy, w, yy), fill=(0, 0, 0, 70))
    for k in range(60):
        d.rectangle((k, k, w - 1 - k, h - 1 - k), outline=(0, 0, 0, round(90 * (1 - k / 60) ** 2)))
    return capa


def tipus(pintor):
    """Tipus que la sèrie afegeix al Pintor: `escaneig` i `tecleja` (capçalera)."""

    def escaneig(im, o, t):
        capa = _ratlles(*im.size)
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

    return {'escaneig': escaneig, 'tecleja': tecleja}
