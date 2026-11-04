"""Vistes de la sèrie de Docker: la terminal és la protagonista.

Només hi ha dues zones: a l’esquerra, **Què passa**, l’esquema de com funciona l’exemple
(el registre, l’ordinador, les imatges, els clients, els ports, Docker i els contenidors) i
del que cada ordre hi canvia; a la dreta, la **terminal**, amb tota l’alçada, on s’escriu
cada ordre i se n’expliquen les parts abans d’executar-la. A dalt, una línia discreta amb
la lliçó i el progrés; a baix, la franja dels subtítols.

Hi ha tres pantalles més, que buiden tot el que hi ha: la **pantalla de pas**, el
**resum** final i, a les lliçons sense ordres, un **concepte** dibuixat a tota l’amplada.

`objectes(estat, tema)` converteix l’estat de la lliçó en objectes de motor/animacio.py.
Cada element té un identificador estable, de manera que la capa d’animació fa entrar,
canviar i sortir les coses sense descriure-ho a mà.

Estat de l’esquema (claus de `estat`):

    registre: true                    franja de Docker Hub a dalt
    imatges: [nginx:1.27, ...]        imatges descarregades (a la dreta)
    clients: [{id: curl, text: curl, insignia: ...}]   qui fa peticions (a l’esquerra)
    fitxers: [.env, Dockerfile]       fitxers del projecte, al costat dels clients
    ports_host: ['8080']              ports de l’ordinador
    contenidors: [{nom, desc, estat: creat|marxa|aturat, etiqueta, port, publicat,
                   it, registres: [...], variables: [...], nota, pols, munta: 'dades:/ruta',
                   xarxes: [hellodocker]}]   les xarxes pròpies envolten els seus contenidors;
                                      la xarxa per defecte (bridge) no es dibuixa
    volums: [dades, {nom: ./app, tipus: carpeta}]   fora de Docker, a sota; es queden
                                      quan s’esborra el contenidor que els munta
    destaca: {text: 'FROM python', nota: ...}   ressalta una línia de la terminal
    flux: {cami: [curl, port:8080, ct:web], ok: true, des_de: t, nota: ...}
    resposta: Welcome to nginx!       resposta al costat del primer client
    camera: {a: ct:web, zoom: 1.4}    apropament a un element
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from motor.animacio import obj  # noqa: E402
from motor import apren  # noqa: E402

M = 64
DIAGRAMA = (M, 96, 860, 830)             # x, y, amplada, alçada: esquema a l’esquerra
TERMINAL = (956, 96, 900, 830)           # terminal a la dreta, amb tota l’alçada
CONCEPTE = (M, 96, 1792, 830)            # lliçons sense ordres: tota l’amplada
REGISTRE = (96, 140, 796, 62)
ORDINADOR = (96, 222, 796, 680)
CLIENT_Y, CLIENT_W, CLIENT_H = 300, 150, 56
IMATGE_X, IMATGE_W = 588, 272
PORT_HOST_X, PORT_HOST_Y = 128, 640
DOCKER_Y, DOCKER_H = 430, 446
CT_Y, CT_H = 504, 290
VOL_Y, VOL_H = 818, 64                   # volums i carpetes muntades, sota la zona de Docker
CODI, SORTIDA, LINIA_H, LINIES_MAX = 27, 23, 46, 13
FRANJA = 944
ESTATS = {'creat': ('creat', 'secundari', 'aturat'), 'marxa': ('en marxa', 'en_marxa', 'en_marxa'),
          'aturat': ('aturat', 'secundari', 'aturat')}


def disposicio(e):
    """Posició de cada element de l’esquema, per dibuixar-lo i per apuntar-hi fluxos i càmera."""
    p = {}
    ox, oy, ow, oh = ORDINADOR
    p['registre'] = REGISTRE
    # Clients i fitxers en fila; si no hi caben, continuen a la fila de sota.
    elements = [(c['id'], CLIENT_W) for c in e.get('clients', [])]
    if e.get('resposta') and e.get('clients'):
        elements.append(('resposta', 76 + 10.4 * len(e['resposta'])))          # 21 px proporcional
    elements += [(f'fitxer:{f}', 56 + 10.9 * len(f)) for f in e.get('fitxers', [])]   # 18 px monoespaiat
    x, y, baix = 128, CLIENT_Y, CLIENT_Y
    for id, ample in elements:
        if x > 128 and x + ample > IMATGE_X - 16:
            x, y = 128, y + CLIENT_H + 12
        p[id] = (x, y, ample, CLIENT_H)
        x += ample + 16
        baix = y + CLIENT_H
    for i, im in enumerate(e.get('imatges', [])):
        p[f'imatge:{im}'] = (IMATGE_X, CLIENT_Y + i * 60, IMATGE_W, 50)
    p['imatges'] = (IMATGE_X, CLIENT_Y, IMATGE_W, 50)
    for i, port in enumerate(e.get('ports_host', [])):
        p[f'port:{port}'] = (PORT_HOST_X, PORT_HOST_Y + i * 120, 150, 56)
    dx = 312 if e.get('ports_host') else 128
    # Amb moltes imatges, la zona de Docker baixa perquè no s’hi superposin.
    dy = max(DOCKER_Y, CLIENT_Y + len(e.get('imatges', [])) * 60 + 20, baix + 30)
    # Els volums són fora de Docker, en una fila a sota: la zona de Docker s’escurça.
    volums = [v if isinstance(v, dict) else {'nom': v} for v in e.get('volums', [])]
    p['docker'] = (dx, dy, ox + ow - 32 - dx, (VOL_Y - 18 if volums else DOCKER_Y + DOCKER_H) - dy)
    # Centrats sota la zona de Docker, de manera que un sol volum queda sota el contenidor.
    amples = [76 + max(11.6 * len(v['nom']), 10.6 * max((len(r) + 2 for r in rutes(e, v['nom'])), default=0))
              for v in volums]
    x = dx + (ox + ow - 32 - dx - sum(amples) - 20 * (len(amples) - 1)) / 2
    for v, ample in zip(volums, amples):
        p[f'vol:{v["nom"]}'] = (x, VOL_Y, ample, VOL_H)
        x += ample + 20
    cts = e.get('contenidors', [])
    if cts:
        zx, zy, zw, zh = p['docker']
        w = min(420, (zw - 48 - (len(cts) - 1) * 16) / len(cts))
        h = min(CT_H, zh - 96)
        x0 = zx + (zw - len(cts) * w - (len(cts) - 1) * 16) / 2
        for i, ct in enumerate(cts):
            x = x0 + i * (w + 16)
            p[f'ct:{ct["nom"]}'] = (x, zy + 74, w, h)
            # En contenidors baixos, el port puja perquè no toqui l’estat.
            p[f'ct:{ct["nom"]}:port'] = (x + 22, zy + 74 + min(112, h - 112), 104, 50)
    return p


def rutes(e, volum):
    """Rutes on els contenidors munten un volum (`munta: 'volum:/ruta'`)."""
    return [ct['munta'].split(':', 1)[1] for ct in e.get('contenidors', [])
            if ct.get('munta', '').split(':', 1)[0] == volum]


def centre(caixa):
    x, y, w, h = caixa
    return x + w / 2, y + h / 2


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

    def pastilla(id, x, y, contingut, fons='accent', mida=20, color='#FFFFFF', **extra):
        """Etiqueta curta arrodonida; x és la vora esquerra."""
        ample = tema.font(mida, 'mitja').getlength(contingut) + 36
        rect(id, x, y, ample, mida + 22, fons, radi=(mida + 22) / 2, **extra)
        text(f'{id}:text', x + ample / 2, y + (mida + 22) / 2, contingut, mida, color, pes='mitja', ancora='mm',
             **{**extra, 'z': extra.get('z', 0) + 1})
        return ample

    # Línia superior: sèrie, lliçó i progrés (sense panell).
    numero, titol = e['llico']
    text('serie', M, 52, 'Docker:', 22, 'accent', pes='negreta', ancora='lm')
    text('llico', M + tema.font(22, 'negreta').getlength('Docker: '), 52, f'Lliçó {numero}  ·  {titol}', 22,
         pes='mitja', ancora='lm')
    n, total = e.get('pas', (0, 0))
    if total:
        # Una sola barra que avança contínuament al llarg de la lliçó.
        ample = 320
        x = W - M - ample
        text('pas:text', x - 22, 52, f'Pas {n} de {total}' if n else 'Punt de partida', 20, 'secundari',
             pes='mitja', ancora='rm')
        inici, final = e.get('progres', (0, 1))
        o.append(obj('progres', 'barra', x=x, y=47, w=ample, h=10, inici=inici, final=final,
                     fons=c['vora'], color=c['accent']))

    if e.get('concepte'):
        concepte(o, e['concepte'], tema, text, rect, pastilla)
    else:
        terminal(o, e, tema, text, rect)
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
        text('pas:etiqueta', W / 2, 328, etiqueta, 26, '#FFFFFF', pes='negreta', ancora='mm', z=1, **estil)
        text('pas:titol', W / 2, 452, t['titol'], 84, pes='negreta', ancora='mm', **{**estil, 'retard': .7})
        text('pas:objectiu', W / 2, 566, t['objectiu'], 36, 'secundari', ancora='mm', **{**estil, 'retard': .85})
    if e.get('apren'):
        apren.dibuixa(e['apren'], tema, text, rect, estil)
    if e.get('resum'):
        r = e['resum']
        amplada = tema.font(26, 'negreta').getlength('EN RESUM') + 56
        rect('resum:pill', W / 2 - amplada / 2, 170, amplada, 56, 'accent', radi=28, **estil)
        text('resum:etiqueta', W / 2, 198, 'EN RESUM', 26, '#FFFFFF', pes='negreta', ancora='mm', z=1, **estil)
        mida = 40
        ample = max(tema.font(mida, 'mitja').getlength(idea) for idea in r['idees']) + 70
        x0 = (W - ample) / 2
        for i, idea in enumerate(r['idees'][:r.get('visibles', 3)]):
            y = 320 + i * 96
            rect(f'resum:{i}', x0 - 6, y - 26, 52, 52, 'en_marxa', radi=26, **{**estil, 'retard': .6 + i * .1})
            o.append(obj(f'resum:{i}:marca', 'marca', x=x0 + 20, y=y, mida=11, ok=True, color='#FFFFFF', gruix=4,
                         z=1, **{**estil, 'retard': .6 + i * .1}))
            text(f'resum:{i}:text', x0 + 70, y, idea, mida, pes='mitja', ancora='lm',
                 **{**estil, 'retard': .6 + i * .1})
        if r.get('practica') and r.get('visibles', 3) > len(r['idees']):
            rect('resum:practica', 260, 650, W - 520, 120, 'accent_suau', radi=20, **{**estil, 'retard': .3})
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
        caixa = disposicio(e).get(cam['a']) if 'a' in cam else None
        cx, cy = (centre(caixa) if caixa else (cam.get('x', cx), cam.get('y', cy)))
        zoom = cam.get('zoom', 1.4)
    o.append(obj('_camera', 'camera', cx=cx, cy=cy, zoom=zoom, durada=1.4, corba='suau'))
    return o


def terminal(o, e, tema, text, rect):
    c = tema.colors
    x, y, w, h = TERMINAL
    rect('terminal', x, y, w, h, 'terminal_fons', vora='vora', gruix=1, ombra=True, radi=18)
    rect('terminal:cap', x + 1, y + 1, w - 2, 52, 'terminal_capcalera', radi=17)
    for i in range(3):
        o.append(obj(f'terminal:boto{i}', 'punt', x=x + 30 + i * 24, y=y + 27, r=7, color=c['vora']))
    text('terminal:titol', x + w / 2, y + 27, f'Terminal  ·  {e.get("carpeta", "HelloDocker")}', 19, 'secundari',
         ancora='mm')
    font = tema.font(CODI, codi=True)
    linies = e.get('terminal', [])[-LINIES_MAX:]
    # La nota d’una part va a la línia de l’ordre actual que la conté (una ordre pot ocupar-ne diverses).
    amb_nota = None
    for m in reversed(linies if e.get('nota') else []):
        if m['tipus'] != 'ordre':
            break
        if e['nota']['part'] in m['text']:
            amb_nota = m
            break
    for i, l in enumerate(linies):
        ly = y + 84 + i * LINIA_H
        mida = CODI
        if l['tipus'] == 'ordre':
            # Les ordres llargues es redueixen una mica perquè hi càpiguen senceres.
            while mida > 21 and tema.font(mida, codi=True).getlength(f"{l.get('simbol', '$')} {l['text']}") > w - 64:
                mida -= 1
            o.append(obj(l['id'], 'ordre', x=x + 32, y=ly, text=l['text'], inici=l['inici'], cps=l['cps'],
                         mida=mida, color=c['text'], prompt=c['accent'], cursor=l is linies[-1], z=1,
                         simbol=l.get('simbol', '$'), entra={'dy': 0}))
        else:
            color = {'error': 'error', 'ok': 'en_marxa', 'text': 'text'}.get(l['tipus'], 'secundari')
            # Les línies més amples que la terminal es tallen amb «…».
            contingut, fs = l['text'], tema.font(SORTIDA, codi=True)
            # Si la línia porta etiqueta, se li deixa espai a la dreta.
            lloc = w - 64 - (tema.font(16).getlength(l['etiqueta']) + 24 if l.get('etiqueta') else 0)
            if fs.getlength(contingut) > lloc:
                while fs.getlength(contingut + '…') > lloc:
                    contingut = contingut[:-1]
                contingut += '…'
            text(l['id'], x + 32, ly, contingut, SORTIDA, color, codi=True, z=1, entra={'dy': 10})
            if l.get('etiqueta'):
                text(f'{l["id"]}:etiqueta', x + w - 28, ly + 12, l['etiqueta'], 16, 'secundari', ancora='rm', z=1)
        d = e.get('destaca')
        if d and l['tipus'] != 'ordre' and d['text'] in l['text'] and l is [m for m in linies
                                                                             if d['text'] in m['text']][-1]:
            # Ressalta una línia de la sortida (per exemple, una instrucció del Dockerfile).
            fs = tema.font(SORTIDA, codi=True)
            ini = x + 32 + fs.getlength(l['text'][:l['text'].find(d['text'])])
            ample = fs.getlength(d['text'])
            rect(f'destaca:{d["text"]}', ini - 8, ly - 6, ample + 16, SORTIDA + 14, 'accent_suau', radi=8, z=0,
                 entra={'dy': 0, 'escala': .9})
            if d.get('nota'):
                fn = tema.font(22, 'mitja')
                bw = fn.getlength(d['nota']) + 36
                rect('destaca:nota', min(ini + ample + 24, x + w - 24 - bw), ly - 10, bw, 46, 'accent', radi=14,
                     z=3, durada=.45, corba='suau', entra={'dx': -14, 'dy': 0})
                text(f'destaca:nota:{d["nota"]}', min(ini + ample + 24, x + w - 24 - bw) + 18, ly + 13, d['nota'],
                     22, '#FFFFFF', pes='mitja', ancora='lm', z=4, durada=.45, corba='suau',
                     entra={'dx': -14, 'dy': 0})
        if l is amb_nota:
            # Explicació d’una part de l’ordre: subratllat i bafarada a sota.
            part, nota = e['nota']['part'], e['nota']['text']
            font = tema.font(mida, codi=True)
            inici = (x + 32 + font.getlength(l.get('simbol', '$') + ' ')
                     + font.getlength(l['text'][:l['text'].find(part)]))
            ample = font.getlength(part)
            rect(f'nota:sub:{part}', inici, ly + 38, ample, 5, 'accent', radi=2, z=3, entra={'dy': 0, 'escala': .4})
            fn = tema.font(24, 'mitja')
            bw = fn.getlength(nota) + 40
            bx = max(x + 24, min(inici, x + w - 24 - bw))
            rect('nota', bx, ly + 60, bw, 54, 'accent', radi=14, z=3, durada=.45, corba='suau', entra={'dy': 14})
            text(f'nota:text:{nota}', bx + 20, ly + 87, nota, 24, '#FFFFFF', pes='mitja', ancora='lm', z=4,
                 durada=.45, corba='suau', entra={'dy': 14})


def esquema(o, e, tema, text, rect, pastilla):
    """Què passa: com funciona l’exemple i què hi canvia cada ordre."""
    c = tema.colors
    p = disposicio(e)
    x, y, w, h = DIAGRAMA
    rect('diagrama', x, y, w, h, vora='vora', gruix=1, ombra=True, radi=18)
    text('diagrama:titol', x + 32, y + 26, 'QUÈ PASSA', 18, 'secundari', pes='negreta', ancora='lm')
    if e.get('registre'):
        rx, ry, rw, rh = REGISTRE
        rect('registre', rx, ry, rw, rh, 'accent_suau', radi=16, vora='accent', gruix=2, entra={'dy': -20})
        text('registre:text', rx + 28, ry + rh / 2, 'Docker Hub', 23, 'accent', pes='negreta', ancora='lm', z=1,
             entra={'dy': -20})
        text('registre:sub', rx + 178, ry + rh / 2, 'registre d’imatges a internet', 20, 'secundari', ancora='lm',
             z=1, entra={'dy': -20})
    ox, oy, ow, oh = ORDINADOR
    if not e.get('registre'):
        # Sense registre, l’ordinador ocupa també la franja de dalt.
        oy, oh = REGISTRE[1], oh + oy - REGISTRE[1]
    rect('ordinador', ox, oy, ow, oh, 'fons', radi=18, vora='vora', gruix=2, durada=.8, corba='suau')
    text('ordinador:text', ox + 28, ORDINADOR[1] + 36, e.get('ordinador', 'El teu ordinador'), 24,
         pes='negreta', ancora='lm', z=1)

    entra_salt = dict(corba='rebot', entra={'escala': .6, 'dy': 0})
    for client in e.get('clients', []):
        cx, cy, cw, ch = p[client['id']]
        rect(f'client:{client["id"]}', cx, cy, cw, ch, 'panell', radi=14, vora='vora', gruix=2, z=2, **entra_salt)
        text(f'client:{client["id"]}:text', cx + cw / 2, cy + ch / 2, client['text'], 24,
             codi=client.get('codi', True), pes='negreta', ancora='mm', z=3, **entra_salt)
        if client.get('insignia'):
            pastilla(f'client:{client["id"]}:insignia', cx, cy + ch + 12, client['insignia'], 'accent', 18, z=3,
                     **entra_salt)
    for f in e.get('fitxers', []):
        fx, fy, fw, fh = p[f'fitxer:{f}']
        rect(f'fitxer:{f}', fx, fy, fw, fh, 'panell', radi=12, vora='vora', gruix=2, z=2, **entra_salt)
        rect(f'fitxer:{f}:icona', fx + 14, fy + 16, 18, 24, 'fons', radi=3, vora='secundari', gruix=2, z=3,
             **entra_salt)
        text(f'fitxer:{f}:text', fx + 42, fy + fh / 2, f, 18, codi=True, ancora='lm', z=3, **entra_salt)
    if e.get('resposta') and e.get('clients'):
        rx, cy, rw, ch = p['resposta']
        rect('resposta', rx, cy, rw, ch, 'en_marxa', radi=14, z=4, corba='rebot', entra={'dx': -30, 'dy': 0})
        o.append(obj('resposta:marca', 'marca', x=rx + 28, y=cy + ch / 2, mida=9, ok=True, color='#FFFFFF',
                     gruix=3, z=5, entra={'dx': -30, 'dy': 0}))
        text('resposta:text', rx + 50, cy + ch / 2, e['resposta'], 21, '#FFFFFF', pes='mitja', ancora='lm', z=5,
             entra={'dx': -30, 'dy': 0})

    for im in e.get('imatges', []):
        ix, iy, iw, ih = p[f'imatge:{im}']
        rect(f'imatge:{im}', ix, iy, iw, ih, 'panell', radi=12, vora='vora', gruix=2, z=2, **entra_salt)
        for k in range(3):
            rect(f'imatge:{im}:capa{k}', ix + 18 + k * 2, iy + 13 + k * 9, 26 - k * 4, 6, 'secundari', radi=3, z=3,
                 **entra_salt)
        mida = 21
        while mida > 15 and tema.font(mida, codi=True).getlength(im) > iw - 72:
            mida -= 1
        text(f'imatge:{im}:text', ix + 58, iy + ih / 2, im, mida, codi=True, ancora='lm', z=3, **entra_salt)
    if not e.get('imatges'):
        ix, iy, iw, ih = p['imatges']
        text('imatges:buit', ix + iw - 8, iy + ih / 2, 'cap imatge', 20, 'secundari', ancora='rm', z=2)

    for port in e.get('ports_host', []):
        px, py, pw, ph = p[f'port:{port}']
        rect(f'port:{port}', px, py, pw, ph, 'panell', radi=12, vora='accent', gruix=2, z=2, **entra_salt)
        text(f'port:{port}:text', px + pw / 2, py + ph / 2, f':{port}', 24, 'accent', codi=True, pes='negreta',
             ancora='mm', z=3, **entra_salt)
        if len(e['ports_host']) == 1:
            text(f'port:{port}:nota', px, py + ph + 28, 'port de', 19, 'secundari', ancora='lm', z=2)
            text(f'port:{port}:nota2', px, py + ph + 54, 'l’ordinador', 19, 'secundari', ancora='lm', z=2)

    dx, dy, dw, dh = p['docker']
    rect('docker', dx, dy, dw, dh, 'accent_suau', radi=18, z=1, durada=.8, corba='suau')
    text('docker:text', dx + 24, dy + 34, 'Docker', 22, 'accent', pes='negreta', ancora='lm', z=2, durada=.8,
         corba='suau')
    cts = e.get('contenidors', [])
    if not cts:
        text('docker:buit', dx + dw / 2, dy + dh / 2 + 10, 'cap contenidor', 22, 'secundari', ancora='mm', z=2)
    # Xarxes pròpies: un requadre al voltant dels contenidors que hi són, amb el nom a sota.
    for xarxa in dict.fromkeys(x for ct in cts for x in ct.get('xarxes', []) if x != 'bridge'):
        caixes = [p[f'ct:{ct["nom"]}'] for ct in cts if xarxa in ct.get('xarxes', [])]
        x0, y0 = min(c[0] for c in caixes) - 12, min(c[1] for c in caixes) - 24
        x1, y1 = max(c[0] + c[2] for c in caixes) + 12, max(c[1] + c[3] for c in caixes) + 14
        rect(f'xarxa:{xarxa}', x0, y0, x1 - x0, y1 - y0, 'accent_suau', radi=24, vora='accent', gruix=2, z=2,
             durada=.7, corba='suau', entra={'escala': .96, 'dy': 0})
        ample = tema.font(18, 'mitja').getlength(f'xarxa {xarxa}') + 36
        pastilla(f'xarxa:{xarxa}:nom', x1 - ample - 16, y1 - 20, f'xarxa {xarxa}', 'accent', 18, z=7,
                 durada=.7, corba='suau', entra={'escala': .8, 'dy': 0})
    for ct in cts:
        nom = ct['nom']
        cx, cy, cw, ch = p[f'ct:{nom}']
        estil = dict(corba='rebot', durada=.8, grup=f'ct:{nom}', entra={'escala': .55, 'dy': 0},
                     surt={'escala': .85, 'opacitat': 0})
        etiqueta, color_text, color_punt = ESTATS[ct.get('estat', 'creat')]
        marxa = ct.get('estat') == 'marxa'
        rect(f'ct:{nom}', cx, cy, cw, ch, 'panell', vora='en_marxa' if marxa else 'vora', gruix=3, radi=20,
             ombra=True, z=3, **estil)
        text(f'ct:{nom}:nom', cx + 22, cy + 36, ct.get('titol', f'contenidor {nom}' if cw > 260 else nom),
             23 if cw > 300 else 21, pes='negreta',
             ancora='lm', z=4, **estil)
        if ct.get('desc'):
            text(f'ct:{nom}:desc', cx + 22, cy + 70, ct['desc'], 20, 'secundari', ancora='lm', z=4, **estil)
        if ct.get('port'):
            px, py, pw, ph = p[f'ct:{nom}:port']
            rect(f'ct:{nom}:port', px, py, pw, ph, 'accent_suau', radi=12, vora='accent', gruix=2, z=4, **estil)
            text(f'ct:{nom}:port:text', px + pw / 2, py + ph / 2, f':{ct["port"]}', 24, 'accent', codi=True,
                 pes='negreta', ancora='mm', z=5, **estil)
            if cw > 300:
                text(f'ct:{nom}:port:nota', px + pw + 16, py + ph / 2, 'escolta aquí', 19, 'secundari', ancora='lm',
                     z=4, **estil)
        for k, var in enumerate(ct.get('variables', [])[:3]):
            text(f'ct:{nom}:var:{var}', cx + 22, cy + 120 + k * 30, var, 19, 'accent', codi=True, pes='mitja',
                 ancora='lm', z=4, corba='rebot', entra={'escala': .7, 'dy': 0})
        for k, linia in enumerate(ct.get('registres', [])[-3:]):
            text(f'ct:{nom}:log:{linia}', cx + 22, cy + 120 + k * 30, linia, 18, 'secundari', codi=True,
                 ancora='lm', z=4, entra={'dy': 8})
        punt = obj(f'ct:{nom}:estat:punt', 'punt', x=cx + 32, y=cy + ch - 32, r=8, color=c[color_punt], z=4,
                   **estil)
        if ct.get('pols') is not None:
            punt['pols_des_de'] = ct['pols']
        o.append(punt)
        text(f'ct:{nom}:estat', cx + 52, cy + ch - 32, ct.get('etiqueta', etiqueta), 21, color_text, pes='mitja',
             ancora='lm', z=4, **estil)
        if ct.get('it'):
            # La terminal de la dreta queda connectada al procés del contenidor.
            fy = cy + ch / 2 + 20
            o.append(obj(f'ct:{nom}:it', 'linia', x1=DIAGRAMA[0] + DIAGRAMA[2] - 4, y1=fy, x2=cx + cw + 8, y2=fy,
                         color=c['accent'], gruix=4, fletxa=True, z=6, durada=.6))
            pastilla(f'ct:{nom}:it:nota', cx + cw - 230, cy - 50, ct['it'] if isinstance(ct['it'], str)
                     else 'terminal connectada', 'accent', 19, z=6, corba='rebot', entra={'escala': .7, 'dy': 10})
        if ct.get('nota'):
            ample = tema.font(20, 'mitja').getlength(ct['nota']) + 36
            pastilla(f'ct:{nom}:nota', min(cx + cw - ample, DIAGRAMA[0] + DIAGRAMA[2] - 24 - ample), cy - 50,
                     ct['nota'], 'avis', 20, z=6, corba='rebot', entra={'escala': .7, 'dy': 10})
        if ct.get('publicat'):
            hx, hy, hw, hh = p[f'port:{ct["publicat"]}']
            px, py, pw, ph = p[f'ct:{nom}:port']
            o.append(obj(f'enllac:{nom}', 'linia', x1=hx + hw + 6, y1=hy + hh / 2, x2=px - 10, y2=py + ph / 2,
                         color=c['accent'], gruix=4, fletxa=True, z=6, durada=.6))
            etiqueta_p = f'-p {ct["publicat"]}:{ct["port"]}'
            # Amb un sol port, l’etiqueta va sota la nota «port de l’ordinador»; amb més, just a sota del port.
            ey = hy + hh + (84 if len(e.get('ports_host', [])) == 1 else 10)
            rect(f'enllac:{nom}:fons', hx, ey,
                 tema.font(22, 'negreta', True).getlength(etiqueta_p) + 20, 40, 'panell', radi=10, vora='accent',
                 gruix=2, z=6)
            text(f'enllac:{nom}:text', hx + 10, ey + 20, etiqueta_p, 22, 'accent', codi=True, pes='negreta',
                 ancora='lm', z=7)

    for v in e.get('volums', []):
        v = v if isinstance(v, dict) else {'nom': v}
        nom = v['nom']
        vx, vy, vw, vh = p[f'vol:{nom}']
        rect(f'vol:{nom}', vx, vy, vw, vh, 'panell', radi=14, vora='vora', gruix=2, z=2, **entra_salt)
        if v.get('tipus') == 'carpeta':
            # Carpeta de l’ordinador (bind mount): una carpeta amb pestanya.
            rect(f'vol:{nom}:pestanya', vx + 16, vy + 15, 14, 8, 'accent', radi=3, z=3, **entra_salt)
            rect(f'vol:{nom}:icona', vx + 16, vy + 20, 34, 26, 'accent_suau', radi=5, vora='accent', gruix=2, z=3,
                 **entra_salt)
        else:
            # Volum: un cilindre.
            rect(f'vol:{nom}:icona', vx + 18, vy + 20, 30, 30, 'accent_suau', radi=6, vora='accent', gruix=2, z=3,
                 **entra_salt)
            rect(f'vol:{nom}:tapa', vx + 18, vy + 13, 30, 14, 'panell', radi=7, vora='accent', gruix=2, z=4,
                 **entra_salt)
        llocs = rutes(e, nom)
        text(f'vol:{nom}:text', vx + 62, vy + (21 if llocs else vh / 2), nom, 20, codi=True, pes='negreta',
             ancora='lm', z=3, **entra_salt)
        if llocs:
            text(f'vol:{nom}:ruta:{llocs[0]}', vx + 62, vy + 45, f'→ {llocs[0]}', 17, 'accent', codi=True,
                 ancora='lm', z=3, entra={'dy': 6})
        for ct in e.get('contenidors', []):
            if ct.get('munta', '').split(':', 1)[0] != nom:
                continue
            # Fletxa del volum cap al contenidor que el munta.
            cx, cy, cw, ch = p[f'ct:{ct["nom"]}']
            ax = min(max(vx + vw / 2, cx + 30), cx + cw - 30)
            o.append(obj(f'munta:{ct["nom"]}:{nom}', 'linia', x1=ax if vx < ax < vx + vw else vx + vw / 2,
                         y1=vy - 6, x2=ax, y2=cy + ch + 8,
                         color=c['accent'], gruix=4, fletxa=True, z=6, durada=.6))

    f = e.get('flux')
    if f:
        # Camí de peticions o descàrregues: cada tram comença quan arriba l’anterior.
        punts = []
        for nom in f['cami']:
            caixa = p.get(nom) or p.get(f'ct:{nom}')
            punts.append(caixa)
        for k, (a, b) in enumerate(zip(punts, punts[1:])):
            ok = f['ok'] or k < len(punts) - 2
            ax, ay = centre(a)
            bx, by = centre(b)
            if abs(by - ay) > abs(bx - ax):          # tram vertical: de vora a vora
                ay, by = (a[1] + a[3] + 8, b[1] - 8) if by > ay else (a[1] - 8, b[1] + b[3] + 8)
                bx = ax = ax if abs(bx - ax) < 60 else ax
            else:                                     # tram horitzontal
                ax, bx = (a[0] + a[2] + 6, b[0] - 10) if bx > ax else (a[0] - 6, b[0] + b[2] + 10)
                ay, by = ay + 16, by + 16
            o.append(obj(f'flux:{k}', 'flux', x1=ax, y1=ay, x2=bx, y2=by, des_de=f['des_de'] + k * .8,
                         ok=ok, atura=.9, periode=1.4, color=c['en_marxa' if f['ok'] else 'accent'],
                         guia=c['vora'] if k == 0 else '#00000000', z=6, durada=.3))
        if not f['ok'] and f.get('nota'):
            a = punts[-2]
            nx, ny = centre(a)
            if f['cami'][-2] in [ct['nom'] for ct in cts]:
                # Entre dos contenidors, la nota va damunt del tram, dins de la zona de Docker.
                bx, by = centre(punts[-1])
                text('flux:nota', (nx + bx) / 2, a[1] - 40, f['nota'], 21, 'error', pes='mitja', ancora='mm', z=8)
            else:
                text('flux:nota', nx + 18, a[1] + a[3] + 70, f['nota'], 21, 'error', pes='mitja', ancora='lm', z=6)


def concepte(o, k, tema, text, rect, pastilla):
    """Dibuixos de les lliçons sense ordres, a tota l’amplada, per fases."""
    c = tema.colors
    fase = k.get('fase', 1)
    x, y, w, h = CONCEPTE
    rect('concepte', x, y, w, h, vora='vora', gruix=1, ombra=True, radi=18)
    salt = dict(corba='rebot', durada=.8, entra={'escala': .85, 'dy': 30})

    def caixa(id, bx, by, bw, bh, titol, fons='fons', vora='vora', **extra):
        rect(id, bx, by, bw, bh, fons, radi=18, vora=vora, gruix=2, **{**salt, **extra})
        text(f'{id}:titol', bx + 28, by + 38, titol, 26, pes='negreta', ancora='lm', z=1, **{**salt, **extra})

    def bloc(id, bx, by, bw, bh, etiqueta, fons, color='text', **extra):
        z = extra.pop('z', 2)
        rect(id, bx, by, bw, bh, fons, radi=12, z=z, **{**salt, **extra})
        text(f'{id}:text', bx + bw / 2, by + bh / 2, etiqueta, 22, color, pes='mitja', ancora='mm', z=z + 1,
             **{**salt, **extra})

    def resultat(id, bx, by, ok, etiqueta, **extra):
        color = 'en_marxa' if ok else 'error'
        o.append(obj(f'{id}:cercle', 'punt', x=bx, y=by, r=22, color=c[color], z=3, **{**salt, **extra}))
        o.append(obj(f'{id}:marca', 'marca', x=bx, y=by, mida=10, ok=ok, color='#FFFFFF', gruix=4, z=4,
                     **{**salt, **extra}))
        text(f'{id}:text', bx + 40, by, etiqueta, 26, color, pes='negreta', ancora='lm', z=3, **{**salt, **extra})

    if k.get('ordre'):
        # Les lliçons sense terminal també mostren, a baix, l’ordre que la veu esmenta.
        rect('concepte:ordre', x + 40, y + h - 98, w - 80, 72, 'terminal_fons', radi=14, vora='vora', gruix=1, z=5,
             durada=.5, corba='suau', entra={'dy': 20})
        o.append(obj(f'concepte:ordre:{k["ordre"]}', 'ordre', x=x + 76, y=y + h - 77, text=k['ordre'],
                     inici=k.get('des_de', 0) + .3, cps=16, mida=28, color=c['text'], prompt=c['accent'], z=6,
                     entra={'dy': 0}))
    nom = k['nom']
    if nom == 'problema':
        # Al teu ordinador funciona; en un altre, no. El contenidor s’hi emporta tot.
        for lloc, bx, titol in (('a', 200, 'El teu ordinador'), ('b', 1060, 'Un altre ordinador')):
            if lloc == 'b' and fase < 2:
                continue
            caixa(f'ord:{lloc}', bx, 190, 660, 560, titol)
        app_a = dict(bx=260, by=280)
        dins = fase >= 3
        if dins:
            rect('ct:a', 240, 262, 580, 330, 'accent_suau', radi=18, vora='accent', gruix=3, z=1, **salt)
            pastilla('ct:a:nom', 660, 241, 'contenidor', 'accent', 20, z=4, **salt)
        bloc('app:a', app_a['bx'], app_a['by'] + 10, 540, 64, 'helloDocker.py', 'panell', z=2)
        bloc('dep:a:1', 260, 370, 262, 56, 'Python 3.12', 'accent_suau' if dins else 'panell', 'accent' if dins else 'text')
        bloc('dep:a:2', 538, 370, 262, 56, 'Flask 3.0', 'accent_suau' if dins else 'panell', 'accent' if dins else 'text')
        bloc('dep:a:3', 260, 442, 540, 56, 'llibreries del sistema', 'accent_suau' if dins else 'panell',
             'accent' if dins else 'text')
        resultat('res:a', 300, 680, True, 'Funciona')
        if 2 <= fase < 4:
            bloc('app:b', 1120, 280, 540, 64, 'helloDocker.py', 'panell')
            bloc('dep:b:1', 1120, 360, 262, 56, 'Python 3.9', 'panell', 'error')
            bloc('dep:b:2', 1398, 360, 262, 56, 'sense Flask', 'panell', 'error')
            resultat('res:b', 1160, 680, False, 'No funciona')
        if fase >= 4:
            rect('ct:b', 1100, 262, 580, 330, 'accent_suau', radi=18, vora='accent', gruix=3, z=1,
                 corba='suau', durada=1.0, entra={'dx': -860, 'dy': 0, 'opacitat': 1, 'escala': 1})
            pastilla('ct:b:nom', 1520, 241, 'contenidor', 'accent', 20, z=4, corba='suau', durada=1.0,
                     entra={'dx': -860, 'dy': 0})
            for i, (etiq, bx, by, bw) in enumerate((('helloDocker.py', 1120, 290, 540), ('Python 3.12', 1120, 370, 262),
                                                    ('Flask 3.0', 1398, 370, 262),
                                                    ('llibreries del sistema', 1120, 442, 540))):
                bloc(f'ct:b:{i}', bx, by, bw, 64 if i == 0 else 56, etiq, 'panell' if i == 0 else 'accent_suau',
                     'text' if i == 0 else 'accent', corba='suau', durada=1.0, entra={'dx': -860, 'dy': 0})
            resultat('res:b:ok', 1160, 680, True, 'Ara també funciona')
    elif nom == 'vm':
        # Màquines virtuals: cada una porta un sistema sencer. Contenidors: comparteixen el sistema.
        columnes = (('vm', 200, 'Màquines virtuals'), ('ct', 1060, 'Contenidors'))
        for col, bx, titol in columnes:
            if col == 'ct' and fase < 2:
                continue
            caixa(f'{col}', bx, 150, 660, 640, titol)
            base = [('Maquinari', 'vora', 'text'), ('Sistema operatiu', 'panell', 'text')]
            pisos = base + ([('Hipervisor', 'accent_suau', 'accent')] if col == 'vm'
                            else [('Docker', 'accent', '#FFFFFF')])
            for i, (etiq, fons, color) in enumerate(pisos):
                bloc(f'{col}:pis{i}', bx + 40, 690 - i * 76, 580, 62, etiq, fons, color,
                     retard=i * .15)
            if col == 'vm':
                for j in range(2):
                    bloc(f'vm:so{j}', bx + 40 + j * 296, 462, 284, 62, 'Sistema convidat', 'avis', '#FFFFFF',
                         retard=.5 + j * .1)
                    bloc(f'vm:app{j}', bx + 40 + j * 296, 386, 284, 62, f'Aplicació {"AB"[j]}', 'en_marxa', '#FFFFFF',
                         retard=.7 + j * .1)
            else:
                for j in range(3):
                    bloc(f'ct:app{j}', bx + 40 + j * 197, 462, 186, 62, f'App {"ABC"[j]}', 'en_marxa', '#FFFFFF',
                         retard=.5 + j * .1)
        if fase >= 3:
            pastilla('vm:nota', 240, 250, 'un sistema sencer per a cada una: GB i minuts', 'secundari', 22, z=4,
                     **salt)
            pastilla('ct:nota', 1100, 250, 'comparteixen el sistema: MB i segons', 'en_marxa', 22, z=4, **salt)
    elif nom == 'imatge':
        # Recepta → motlle → el que en surt.
        caixa('recepta', 140, 220, 440, 420, 'Dockerfile')
        text('recepta:sub', 168, 300, 'la recepta', 24, 'accent', pes='mitja', ancora='lm', z=1, **salt)
        for i, linia in enumerate(('FROM python:3.12', 'COPY . /app', 'CMD python app.py')):
            text(f'recepta:l{i}', 168, 372 + i * 52, linia, 23, codi=True, ancora='lm', z=1, **salt)
        if fase >= 2:
            o.append(obj('fletxa:build', 'linia', x1=600, y1=430, x2=720, y2=430, color=c['accent'], gruix=5,
                         fletxa=True, z=2, durada=.6))
            text('fletxa:build:text', 660, 395, 'build', 22, 'accent', codi=True, pes='negreta', ancora='mm', z=2)
            caixa('imatge', 740, 220, 440, 420, 'Imatge')
            text('imatge:sub', 768, 300, 'el motlle', 24, 'accent', pes='mitja', ancora='lm', z=1, **salt)
            for i in range(4):
                rect(f'imatge:capa{i}', 780, 540 - i * 54, 360 - i * 30, 40, 'accent_suau', radi=10, vora='accent',
                     gruix=2, z=2, **{**salt, 'retard': .3 + i * .12})
        if fase >= 3:
            o.append(obj('fletxa:run', 'linia', x1=1200, y1=430, x2=1320, y2=430, color=c['accent'], gruix=5,
                         fletxa=True, z=2, durada=.6))
            text('fletxa:run:text', 1260, 395, 'run', 22, 'accent', codi=True, pes='negreta', ancora='mm', z=2)
            for i in range(3 if fase >= 4 else 1):
                rect(f'ct{i}', 1340, 230 + i * 140, 400, 120, 'panell', radi=18, vora='en_marxa', gruix=3, z=2,
                     **{**salt, 'retard': i * .2})
                text(f'ct{i}:text', 1370, 270 + i * 140, f'contenidor {i + 1}', 24, pes='negreta', ancora='lm', z=3,
                     **{**salt, 'retard': i * .2})
                o.append(obj(f'ct{i}:punt', 'punt', x=1378, y=316 + i * 140, r=8, color=c['en_marxa'], z=3,
                             **{**salt, 'retard': i * .2}))
                text(f'ct{i}:estat', 1398, 316 + i * 140, 'en marxa', 20, 'en_marxa', pes='mitja', ancora='lm', z=3,
                     **{**salt, 'retard': i * .2})
            text('ct:sub', 1340, 680, 'el que en surt', 24, 'accent', pes='mitja', ancora='lm', z=1, **salt)
        if fase >= 4:
            pastilla('imatge:nota', 560, 730, 'una imatge, tants contenidors com en vulguem', 'en_marxa', 24, z=4,
                     **salt)
    elif nom == 'llocs':
        # Tres llocs per a les dades: la capa del contenidor, un volum i una carpeta de l’ordinador.
        llocs = (('capa', 'Capa del contenidor', 'dins del contenidor', 'es crea i s’esborra amb ell', None,
                  False, 'Es perd amb docker rm'),
                 ('volum', 'Volum', 'el gestiona Docker', 'per a dades de l’aplicació', '-v dades:/ruta',
                  True, 'Es conserva'),
                 ('bind', 'Bind mount', 'una carpeta de l’ordinador', 'la veus i l’edites des de fora',
                  '-v "$(pwd)":/app', True, 'Es conserva'))
        for i, (id, titol, l1, l2, opcio, ok, res) in enumerate(llocs[:fase]):
            bx = 150 + i * 560
            caixa(id, bx, 170, 500, 620, titol)
            # Icona: una capa sobre el contenidor, un cilindre o una carpeta.
            if id == 'capa':
                rect(f'{id}:ct', bx + 170, 250, 160, 120, 'panell', radi=16, vora='en_marxa', gruix=3, z=1, **salt)
                rect(f'{id}:icona', bx + 190, 330, 120, 22, 'avis', radi=6, z=2, **salt)
            elif id == 'volum':
                rect(f'{id}:icona', bx + 200, 272, 100, 92, 'accent_suau', radi=14, vora='accent', gruix=3, z=1,
                     **salt)
                rect(f'{id}:tapa', bx + 200, 254, 100, 38, 'panell', radi=19, vora='accent', gruix=3, z=2, **salt)
            else:
                rect(f'{id}:pestanya', bx + 190, 262, 50, 26, 'accent', radi=6, z=1, **salt)
                rect(f'{id}:icona', bx + 190, 276, 120, 88, 'accent_suau', radi=12, vora='accent', gruix=3, z=2,
                     **salt)
            text(f'{id}:l1', bx + 250, 430, l1, 26, pes='mitja', ancora='mm', z=1, **salt)
            text(f'{id}:l2', bx + 250, 472, l2, 22, 'secundari', ancora='mm', z=1, **salt)
            if opcio:
                text(f'{id}:opcio', bx + 250, 540, opcio, 24, 'accent', codi=True, pes='negreta', ancora='mm', z=1,
                     **salt)
            resultat(f'{id}:res', bx + 60, 700, ok, res)
    elif nom == 'decisio':
        # Esquema de decisió: dues preguntes porten als tres llocs.
        def pregunta(id, bx, by, bw, linies):
            rect(id, bx, by, bw, 116, 'panell', radi=18, vora='accent', gruix=3, z=1, **salt)
            for j, linia in enumerate(linies):
                text(f'{id}:{j}', bx + bw / 2, by + 40 + j * 38, linia, 27, pes='mitja', ancora='mm', z=2, **salt)

        def fulla(id, bx, by, titol, sub, fons='accent_suau', color='accent'):
            rect(id, bx, by, 400, 104, fons, radi=18, vora=color, gruix=2, z=1, **salt)
            text(f'{id}:titol', bx + 200, by + 38, titol, 28, color, pes='negreta', ancora='mm', z=2, **salt)
            text(f'{id}:sub', bx + 200, by + 76, sub, 21, 'secundari', codi=sub.startswith('-'), ancora='mm', z=2,
                 **salt)

        def branca(id, x1, y1, x2, y2, etiqueta):
            o.append(obj(id, 'linia', x1=x1, y1=y1, x2=x2, y2=y2, color=c['accent'], gruix=4, fletxa=True, z=2,
                         durada=.6))
            pastilla(f'{id}:text', (x1 + x2) / 2 - 30, (y1 + y2) / 2 - 22, etiqueta, 'accent', 22, z=3, **salt)

        pregunta('q1', 560, 160, 800, ['Les dades s’han de conservar', 'quan esborres el contenidor?'])
        if fase >= 2:
            branca('q1:no', 700, 284, 420, 420, 'no')
            fulla('capa', 220, 430, 'Capa del contenidor', 'es perd amb docker rm', 'panell', 'secundari')
        if fase >= 3:
            branca('q1:si', 1220, 284, 1420, 400, 'sí')
            pregunta('q2', 1040, 410, 760, ['Les has d’editar', 'des de l’ordinador?'])
        if fase >= 4:
            branca('q2:si', 1260, 534, 1140, 650, 'sí')
            fulla('bind', 940, 660, 'Bind mount', '-v "$(pwd)":/app')
            branca('q2:no', 1580, 534, 1640, 650, 'no')
            fulla('volum', 1400, 660, 'Volum', '-v dades:/ruta')
        if fase >= 5:
            for id, cx, cy, exemple, fons in (('capa', 420, 556, 'fitxers temporals', 'secundari'),
                                              ('bind', 1140, 786, 'el codi, mentre el desenvolupem', 'en_marxa'),
                                              ('volum', 1600, 786, 'la base de dades', 'en_marxa')):
                ample = tema.font(21, 'mitja').getlength(exemple) + 36
                pastilla(f'{id}:ex', cx - ample / 2, cy, exemple, fons, 21, z=3, **salt)
    elif nom == 'depurar':
        # Quan alguna cosa falla: tres preguntes en columna; cada «no» porta a les ordres que cal.
        preguntes = (('q1', 'El contenidor està en marxa?', 'logs', 'Per què s’ha aturat',
                      'docker logs  ·  docker inspect', 'lliçons 4 i 7'),
                     ('q2', 'Respon des de l’ordinador?', 'ports', 'Els ports i les adreces',
                      'docker ps  ·  -p  ·  --host 0.0.0.0', 'lliçons 5 i 11'),
                     ('q3', 'Arriba als altres serveis?', 'xarxa', 'La xarxa i els noms',
                      'mateixa xarxa  ·  nom del servei', 'lliçons 21 i 25'))
        for i, (id, pregunta, fulla, titol, ordres, llicons) in enumerate(preguntes):
            if fase < 1 + i * 2:
                break
            y = 126 + i * 190
            rect(id, 150, y, 640, 104, 'panell', radi=18, vora='accent', gruix=3, z=1, **salt)
            text(f'{id}:text', 470, y + 52, pregunta, 30, pes='mitja', ancora='mm', z=2, **salt)
            if i:
                o.append(obj(f'{id}:si', 'linia', x1=470, y1=y - 80, x2=470, y2=y - 8, color=c['en_marxa'],
                             gruix=4, fletxa=True, z=2, durada=.6))
                pastilla(f'{id}:si:text', 490, y - 64, 'sí', 'en_marxa', 22, z=3, **salt)
            if fase >= 2 + i * 2:
                o.append(obj(f'{id}:no', 'linia', x1=800, y1=y + 52, x2=930, y2=y + 52, color=c['accent'],
                             gruix=4, fletxa=True, z=2, durada=.6))
                pastilla(f'{id}:no:text', 830, y + 6, 'no', 'accent', 22, z=3, **salt)
                rect(fulla, 940, y - 8, 820, 120, 'accent_suau', radi=18, vora='accent', gruix=2, z=1, **salt)
                text(f'{fulla}:titol', 970, y + 26, titol, 28, 'accent', pes='negreta', ancora='lm', z=2, **salt)
                text(f'{fulla}:ordres', 970, y + 70, ordres, 24, codi=True, ancora='lm', z=2, **salt)
                text(f'{fulla}:llicons', 1740, y + 26, llicons, 20, 'secundari', ancora='rm', z=2, **salt)
        if fase >= 7:
            yf = 126 + 3 * 190 - 16
            o.append(obj('final:si', 'linia', x1=470, y1=yf - 62, x2=470, y2=yf - 8,
                         color=c['en_marxa'], gruix=4, fletxa=True, z=2, durada=.6))
            pastilla('final:si:text', 490, yf - 54, 'sí', 'en_marxa', 22, z=3, **salt)
            rect('final', 150, yf, 1610, 100, 'en_marxa', radi=18, z=1, **salt)
            text('final:titol', 190, yf + 50, 'Mirem-hi a dins', 30, '#FFFFFF', pes='negreta', ancora='lm',
                 z=2, **salt)
            text('final:ordres', 520, yf + 50, 'docker exec  ·  printenv  ·  ls  ·  cat', 26, '#FFFFFF',
                 codi=True, ancora='lm', z=2, **salt)
            text('final:llicons', 1720, yf + 50, 'lliçons 4 i 26', 20, '#FFFFFF', ancora='rm', z=2,
                 **salt)
