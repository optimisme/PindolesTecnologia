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
    nota_arbre: {ruta, text, color}   pastilla al costat d’una fila
    ocults: true                      mostra els fitxers que comencen amb punt
    diferencies: {titol, files: [[sistema, valor], ...], visibles: N}
                                      el mateix en Linux, macOS i WSL, sota l’arbre
    capes: {visibles: 3, actiu: shell, flux: {cami: [terminal, shell, sistema], ok: true},
            nota: ...}                terminal, shell i sistema operatiu (lliçó 0)
    sistemes: {files: [{nom, tecles: [Ctrl, Alt, T], com, shell}], visibles: N, actiu: nom}
                                      com s’obre la terminal a cada sistema (lliçó 1)
    apps: {files: [{nom, desc, prompt, ok, nota}], visibles: N, actiu: nom}
                                      les terminals de Windows: quina és la de WSL (lliçó 1)
    anatomia: {peces: [[head, ordre], ['-n 1', opcio], [/etc/os-release, argument]],
               llegenda: [ordre, argument]}   una ordre partida en peces de colors (lliçó 2)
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

M = 64
DIAGRAMA = (M, 96, 760, 830)             # x, y, amplada, alçada: esquema a l’esquerra
TERMINAL = (856, 96, 1000, 830)          # terminal a la dreta, amb tota l’alçada
FILA_Y, FILA_H, SAGNAT = 158, 50, 44     # arbre de carpetes
MAC_Y = 612                              # zona de macOS, quan l’esquerra es divideix
CODI, SORTIDA, LINIA_H, LINIES_MAX = 27, 24, 46, 13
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
    if not pare:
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
    if e.get('targeta') or e.get('resum'):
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
        mida = CODI
        if l['tipus'] == 'ordre':
            # Les ordres llargues es redueixen una mica perquè hi càpiguen senceres.
            while mida > 21 and tema.font(mida, codi=True).getlength(f"{l['simbol']} {l['text']}") > w - 64:
                mida -= 1
            o.append(obj(l['id'], 'ordre', x=x + 32, y=ly, text=l['text'], inici=l['inici'], cps=l['cps'],
                         mida=mida, color=c['text'], prompt=c['accent'], cursor=l is linies[-1], z=1,
                         simbol=l['simbol'], entra={'dy': 0}))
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
    for clau, vista in (('capes', capes), ('sistemes', sistemes), ('apps', apps), ('anatomia', anatomia)):
        if e.get(clau):
            vista(o, e[clau], tema, text, rect, pastilla)
    if e.get('arbre'):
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
        return fi + 12 + fc.getlength('~') if casa and ruta == e.get('casa', CASA) else fi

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
        if ruta == e.get('casa', CASA):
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

    d = e.get('diferencies')
    if d:
        # El mateix en els tres sistemes, en una targeta sota l’arbre.
        dy = y + FILA_Y - DIAGRAMA[1] + len(p) * FILA_H + 24
        visibles = d['files'][:d.get('visibles', len(d['files']))]
        rect('dif', x + 24, dy, w - 48, 68 + len(d['files']) * 54, 'fons', radi=16, vora='vora', gruix=1, z=1,
             corba='suau', entra={'dy': 20})
        text(f'dif:titol:{d["titol"]}', x + 48, dy + 34, d['titol'], 20, 'secundari', pes='negreta', ancora='lm',
             z=2, entra={'dy': 20})
        for i, (sistema, valor) in enumerate(visibles):
            fy = dy + 66 + i * 54
            pastilla(f'dif:{i}:sistema', x + 48, fy, sistema, 'accent_suau', 19, 'accent', z=2, **salt)
            text(f'dif:{i}:valor', x + 250, fy + 20, valor, 24, codi=True, ancora='lm', z=2, entra={'dx': -12, 'dy': 0})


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


def tecla(o, id, x, y, etiqueta, tema, rect, text, **estil):
    """Una tecla del teclat; torna on acaba."""
    ample = max(64, tema.font(22, 'mitja').getlength(etiqueta) + 32)
    rect(id, x, y, ample, 52, 'terminal_capcalera', radi=10, vora='secundari', gruix=2, z=2, **estil)
    rect(f'{id}:base', x, y + 46, ample, 8, 'vora', radi=4, z=1, **estil)
    text(f'{id}:text', x + ample / 2, y + 26, etiqueta, 22, pes='mitja', ancora='mm', z=3, **estil)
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
