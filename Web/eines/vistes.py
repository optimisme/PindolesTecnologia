"""Vistes de la sèrie de Web: el navegador a l’esquerra i l’editor a la dreta.

Com a Docker i Terminal, només hi ha dues zones: a l’esquerra, el **navegador**, amb la
pestanya, la barra d’adreces i la captura real de la pàgina (captura.py); a la dreta,
l’**editor**, amb una pestanya per fitxer, els números de línia i el codi acolorit, que
s’escriu lletra a lletra. A dalt, la línia amb la lliçó i el progrés; a baix, els subtítols.
Hi ha dues pantalles més, que ho buiden tot: la **pantalla de pas** i el **resum** final.

`objectes(estat, tema)` converteix l’estat de la lliçó en objectes de motor/animacio.py.

Estat (claus de `estat`):

    fitxers: {index.html: [{id, text, inici, cps}, ...]}   les línies de cada fitxer
    actiu: index.html                 el fitxer obert a l’editor
    modificat: true                   el fitxer té canvis sense desar (● a la pestanya)
    pagina: {imatge, titol, id}       la captura que mostra el navegador
    nota: {part, text}                subratllat i bafarada en un tros del codi
    ressalta: [3, 4]                  línies ressaltades a l’editor (comencen per 1)
    destaca: {lloc: pestanya, nota}   marca una part del navegador (la pestanya, la pàgina)
    pagina: {..., mobil, punt, clic_t, icona}   en un telèfon; on s’ha fet clic; icona de la pestanya
    servidor: true                    les pàgines arriben d’un servidor local, no d’un fitxer
    adreca: http://localhost:8000/    el que diu la barra d’adreces (per defecte, HelloWeb/<pàgina>)
    nota_adreca: {part, text}         subratllat i bafarada en un tros de l’adreça
    esquema: {caixes, fletxes, ...}   Què passa: un esquema en lloc de la pàgina (vegeu `esquema`)
    explorador: true                  l’explorador de fitxers a l’esquerra de l’editor
    nous: [about.html]                fitxers acabats de crear, en ambre a l’explorador
    obert: [index.html]               les pestanyes de l’editor (per defecte, tots els fitxers)
    terminal: [{id, tipus: ordre | sortida, text, inici}]   una terminal a sota de l’editor
    nota: {part, text, terminal: true}  la nota pot anar a l’ordre de la terminal
    pagina: {..., caixes, avis, passa, caixa, nova_pestanya}   el que torna captura.py, dibuixat a sobre
    pestanya_anterior: My page        la pestanya que queda quan un enllaç n’obre una de nova
    inspector: {linia, estil, fitxer} les eines del navegador obertes (lliçó 5)
    consola: true                     la pestanya Console, amb `pagina.consola` (lliçó 56)
                                      (amb `pagina.eines`, les eines són la captura de DevTools)
    validacio: {missatges: [...]}     els resultats del validador en lloc de la pàgina (lliçó 6)
    errors: [7, 8]                    línies de l’editor marcades en vermell
    recursos: [images/mountain.jpg]   fitxers que no són text, només a l’explorador
    camera: {x, y, zoom}              apropament a un punt
"""
import re
import sys
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from motor.animacio import clamp, obj  # noqa: E402

M = 64
NAVEGADOR = (M, 96, 920, 830)            # x, y, amplada, alçada
EDITOR = (1016, 96, 840, 830)
CAP_NAV = 96                             # pestanya i barra d’adreces
PAGINA = (NAVEGADOR[0] + 1, NAVEGADOR[1] + CAP_NAV, NAVEGADOR[2] - 2, NAVEGADOR[3] - CAP_NAV - 16)
EINES = 360  # l’alçada de les eines del navegador, a sota de la pàgina (240 píxels CSS a escala 1,5)
CAP_ED, CODI, LINIA_H, GUTTER = 52, 22, 40, 72
EXPL, TERMINAL_H = 230, 250              # explorador de fitxers i terminal, quan hi són
FRANJA = 944
ADRECA = 'HelloWeb/'
PROJECTE_ADRECA = '/HelloWeb/'

# Colors del codi, per tipus de tros (vegeu `trossos`).
COLORS_CODI = {'etiqueta': 'codi_etiqueta', 'atribut': 'codi_atribut', 'valor': 'codi_valor',
               'comentari': 'codi_comentari', 'puntuacio': 'codi_puntuacio', 'text': 'text',
               'selector': 'codi_etiqueta', 'propietat': 'codi_atribut'}
HTML = re.compile(r'(?P<comentari><!--.*?(?:-->|$))|(?P<etiqueta></?[!\w-]+)|(?P<tanca>/?>)'
                  r'|(?P<valor>"[^"]*"?)|(?P<atribut>[\w-]+(?==))|(?P<igual>=)')
JS = re.compile(r'(?P<comentari>//.*$)|(?P<valor>"[^"]*"?|\'[^\']*\'?|`[^`]*`?|\b\d+\b)'
                r'|(?P<etiqueta>\b(?:const|let|function|if|else|for|of|return|new)\b)'
                r'|(?P<propietat>(?<=\.)[A-Za-z_]\w*)|(?P<puntuacio>[{}()\[\];.,=])')
CSS = re.compile(r'(?P<comentari>/\*.*?(?:\*/|$))|(?P<propietat>[\w-]+(?=\s*:))|(?P<puntuacio>[{}:;])')


def trossos(text, llenguatge, dins_etiqueta=False):
    """Parteix una línia de codi en trossos [text, tipus] per acolorir-la."""
    if llenguatge == 'html':
        sortida, pos = [], 0
        for m in HTML.finditer(text):
            if m.start() > pos:
                sortida.append([text[pos:m.start()], 'text'])
            tipus = m.lastgroup
            sortida.append([m.group(), {'tanca': 'etiqueta', 'igual': 'puntuacio'}.get(tipus, tipus)])
            pos = m.end()
        if pos < len(text):
            sortida.append([text[pos:], 'text'])
        return sortida
    if llenguatge == 'css':
        sortida, pos, valor = [], 0, False
        for m in CSS.finditer(text):
            if m.start() > pos:
                tros = text[pos:m.start()]
                sortida.append([tros, 'valor' if valor else ('selector' if '{' in text[m.start():] else 'text')])
            sortida.append([m.group(), m.lastgroup])
            valor = m.group() == ':' or (valor and m.group() not in ';}')
            pos = m.end()
        if pos < len(text):
            sortida.append([text[pos:], 'valor' if valor else 'selector'])
        return sortida
    if llenguatge == 'js':
        sortida, pos = [], 0
        for m in JS.finditer(text):
            if m.start() > pos:
                sortida.append([text[pos:m.start()], 'text'])
            sortida.append([m.group(), m.lastgroup])
            pos = m.end()
        if pos < len(text):
            sortida.append([text[pos:], 'text'])
        return sortida
    return [[text, 'text']]


def llenguatge(nom):
    return {'.html': 'html', '.svg': 'html', '.css': 'css', '.js': 'js'}.get(Path(nom).suffix, 'text')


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
    text('serie', M, 52, 'Web:', 22, 'accent', pes='negreta', ancora='lm')
    text('llico', M + tema.font(22, 'negreta').getlength('Web: '), 52, f'Lliçó {numero}  ·  {titol}', 22,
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

    navegador(o, e, tema, text, rect)
    editor(o, e, tema, text, rect)

    # Pantalla de pas i resum: tot el que hi havia surt i apareix el contingut centrat.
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
            o.append(obj(f'resum:{i}:marca', 'marca', x=x0 + 20, y=y, mida=11, ok=True, color=c['fons'],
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

    cam = e.get('camera') or {}
    o.append(obj('_camera', 'camera', cx=cam.get('x', W / 2), cy=cam.get('y', H / 2), zoom=cam.get('zoom', 1),
                 durada=1.4, corba='suau'))
    return o


def navegador(o, e, tema, text, rect):
    """Una finestra de navegador: pestanya amb el títol, barra d’adreces i la pàgina."""
    c = tema.colors
    x, y, w, h = NAVEGADOR
    rect('nav', x, y, w, h, 'panell', vora='vora', gruix=1, radi=18)
    rect('nav:cap', x + 1, y + 1, w - 2, CAP_NAV - 2, 'terminal_capcalera', radi=17)
    for i, color in enumerate(('error', 'avis', 'en_marxa')):
        o.append(obj(f'nav:boto{i}', 'punt', x=x + 30 + i * 24, y=y + 24, r=7, color=c[color] + '99'))
    pagina = e.get('pagina') or {}
    titol = pagina.get('titol') or e.get('actiu', 'index.html')
    # La pestanya, amb la icona i el títol de la pàgina; sense <title>, hi surt el fitxer.
    tx, tw = x + 112, 300
    if pagina.get('nova_pestanya') and e.get('pestanya_anterior'):
        # target="_blank": la pestanya d’abans es queda, i la nova s’obre al costat.
        anterior = e['pestanya_anterior']
        text(f'nav:anterior:{anterior}', tx + 18, y + 27, anterior, 20, 'secundari', pes='mitja', ancora='lm', z=1,
             entra={'dy': 0})
        tx, tw = tx + 230, 280
    rect('nav:pestanya', tx, y + 8, tw, 38, 'fons', radi=10)
    ix = tx + 18
    if pagina.get('icona'):
        o.append(obj(f'nav:icona:{pagina["icona"]}', 'icona', x=tx + 14, y=y + 17, w=20, h=20,
                     cami=pagina['icona'], z=1, entra={'escala': .5, 'dy': 0}, corba='rebot'))
        ix += 30
    font = tema.font(20, 'mitja')
    curt = titol
    while font.getlength(curt) > tx + tw - ix - 20:
        curt = curt[:-2] + '…'
    text(f'nav:pestanya:{titol}', ix, y + 27, curt, 20, 'text', pes='mitja', ancora='lm', z=1, entra={'dy': 0})
    # Barra d’adreces, amb una nota opcional sobre un tros de l’adreça.
    ax, ay = x + 44, y + 70
    adreca = e.get('adreca') or ADRECA + pagina.get('obre', 'index.html')
    rect('nav:adreca', x + 20, y + 52, w - 40, 36, 'fons', radi=18)
    text(f'nav:adreca:{adreca}', ax, ay, adreca, 18, 'secundari', ancora='lm', z=1, entra={'dy': 0}, durada=.3)
    px, py, pw, ph = PAGINA
    if e.get('validacio') is not None:
        validador(o, e['validacio'], tema, text, rect)
    elif e.get('esquema'):
        # Què passa: un esquema ocupa el lloc de la pàgina.
        esquema(o, e['esquema'], tema, text, rect)
    elif pagina.get('costat'):
        # Escriptori i telèfon de costat (disseny responsiu).
        rect('nav:pagina', px, py, pw, ph, 'fons', radi=0)
        # El telèfon a la dreta, i l’escriptori, reduït a l’espai que queda.
        t = pagina['costat']
        mw, mh = t['mida']
        s2 = min(1, (ph - 80) / mh)
        mw, mh = mw * s2, mh * s2
        fx, fy = px + pw - mw - 30, py + (ph - mh) / 2
        s = (fx - 12 - 32 - (px + 24 + 8)) / pw
        dw, dh = pw * s, ph * s
        dx, dy = px + 24 + 8, py + (ph - dh) / 2
        rect('nav:escriptori', dx - 8, dy - 8, dw + 16, dh + 16, 'terminal_capcalera', vora='vora', gruix=2, radi=12)
        o.append(obj(f'pagina:{pagina["id"]}', 'imatge', x=dx, y=dy, w=dw, h=dh, cami=str(pagina['imatge']),
                     redueix=True, z=1, durada=pagina.get('durada', .35), entra={'dy': 0}, surt={'opacitat': 0}))
        rect('nav:telefon', fx - 12, fy - 12, mw + 24, mh + 24, 'terminal_capcalera', vora='vora', gruix=2, radi=30)
        o.append(obj(f'pagina:{t["id"]}', 'imatge', x=fx, y=fy, w=mw, h=mh, cami=t['imatge'], redueix=True, z=1,
                     durada=.35, entra={'dy': 0}, surt={'opacitat': 0}))
    elif pagina.get('mobil'):
        # Un telèfon al mig, amb la pàgina tal com la veu.
        mw, mh = pagina['mida']
        fx, fy = px + (pw - mw) / 2, py + (ph - mh) / 2
        rect('nav:pagina', px, py, pw, ph, 'fons', radi=0)
        rect('nav:telefon', fx - 14, fy - 14, mw + 28, mh + 28, 'terminal_capcalera', vora='vora', gruix=2, radi=36)
        o.append(obj(f'pagina:{pagina["id"]}', 'imatge', x=fx, y=fy, w=mw, h=mh, cami=str(pagina['imatge']), z=1,
                     durada=.35, entra={'dy': 0}, surt={'opacitat': 0}))
    else:
        # La pàgina: fons blanc (com el navegador) i, a sobre, la captura de Chrome.
        rect('nav:pagina', px, py, pw, ph, '#FFFFFF', radi=0)
        # Amb les eines obertes, la pàgina és més baixa i les eines (la captura de DevTools) van a sota.
        alt = ph - EINES if pagina.get('eines') else ph
        if pagina.get('imatge'):
            o.append(obj(f'pagina:{pagina["id"]}', 'imatge', x=px, y=py, w=pw, h=alt, cami=str(pagina['imatge']),
                         z=1, durada=pagina.get('durada', .35), entra={'dy': 0}, surt={'opacitat': 0}))
        if pagina.get('eines'):
            o.append(obj(f'eines:{pagina["id"]}', 'imatge', x=px, y=py + alt, w=pw, h=EINES, cami=pagina['eines'],
                         z=1, durada=pagina.get('durada', .35), entra={'dy': 0}, surt={'opacitat': 0}))
        sobre_pagina(o, e, pagina, tema, text, rect)
        if pagina.get('punt') and pagina.get('clic_t') is not None:
            # On hem fet clic: un punt que s’expandeix.
            cx, cy = pagina['punt']
            o.append(obj(f'clic:{pagina["id"]}', 'punt', x=px + cx, y=py + cy, r=10, color=c['accent'] + 'CC', z=4,
                         pols_des_de=pagina['clic_t'], entra={'escala': .3, 'dy': 0}))
    d = e.get('destaca')
    if d:
        # Marca una part del navegador amb una nota.
        if d['lloc'] == 'pestanya':
            bx, by, bw, bh = tx - 6, y + 2, tw + 12, 50
        else:
            bx, by, bw, bh = px + 6, py + 6, pw - 12, ph - 12
        o.append(obj(f'destaca:{d["lloc"]}', 'contorn', x=bx, y=by, w=bw, h=bh, color=c['avis'], gruix=3, radi=12,
                     z=3, entra={'dy': 0, 'escala': .95}))
        if d.get('nota'):
            # A la dreta de la pestanya (no tapa l’adreça) o a dalt a la dreta de la pàgina.
            nw = tema.font(22, 'mitja').getlength(d['nota']) + 36
            nx, ny = (bx + bw + 14, by + 2) if d['lloc'] == 'pestanya' else (bx + bw - nw - 12, by + 12)
            rect('destaca:nota', nx, ny, nw, 46, 'avis', radi=12, z=4, durada=.45, corba='suau',
                 entra={'dx': -12, 'dy': 0})
            text(f'destaca:nota:{d["nota"]}', nx + 18, ny + 23, d['nota'], 22, 'fons', pes='mitja',
                 ancora='lm', z=5, durada=.45, corba='suau', entra={'dx': -12, 'dy': 0})
    n = e.get('nota_adreca')
    if n and n['part'] in adreca:
        fa = tema.font(18)
        inici = ax + fa.getlength(adreca[:adreca.find(n['part'])])
        ample = fa.getlength(n['part'])
        bafarada(o, tema, text, rect, f'adreca:{n["part"]}', inici, ample, ay + 14, n['text'], x + 24, x + w - 24, z=6)


def sobre_pagina(o, e, pagina, tema, text, rect):
    """El que el navegador dibuixa damunt de la pàgina: seccions marcades, la bombolla de
    validació, l’adreça d’un enllaç i les eines del navegador."""
    c = tema.colors
    px, py, pw, ph = PAGINA
    for k, m in enumerate(pagina.get('caixes') or []):
        # Una vora i el nom de l’etiqueta, a cada element marcat (lliçó 8).
        bx, by, bw, bh = m['caixa']
        color = ('destacat', 'en_marxa', 'avis', 'accent', 'codi_etiqueta')[k % 5]
        o.append(obj(f'marca:{m["selector"]}', 'contorn', x=px + bx, y=py + by, w=bw, h=bh, color=c[color], gruix=3,
                     radi=4, z=3, retard=k * .15, entra={'escala': .97, 'dy': 0}))
        ample = tema.font(17, 'negreta', codi=True).getlength(m['selector']) + 16
        rect(f'marca:{m["selector"]}:fons', px + bx + bw - ample - 4, py + by + 4, ample, 26, color, radi=6, z=4,
             retard=k * .15)
        text(f'marca:{m["selector"]}:text', px + bx + bw - ample / 2 - 4, py + by + 17, m['selector'], 17, 'fons',
             pes='negreta', codi=True, ancora='mm', z=5, retard=k * .15)
    avis = pagina.get('avis')
    if avis:
        # La bombolla de Chrome quan un camp no és vàlid: el text és el que diu Chrome.
        linies = [avis['text']] + ([avis['titol']] if avis.get('titol') else [])
        font = tema.font(19)
        bw = max(font.getlength(l) for l in linies) + 76
        bx, by = px + avis['x'], py + avis['y'] + 14
        bh = 22 + 28 * len(linies)
        rect('avis:fons', bx, by, bw, bh, '#FFFFFF', vora='#C9CDD3', gruix=1, radi=6, z=5, corba='rebot',
             entra={'escala': .9, 'dy': -6})
        rect('avis:punta', bx + 22, by - 7, 16, 16, '#FFFFFF', radi=2, z=5, corba='rebot', entra={'escala': .9, 'dy': -6})
        rect('avis:icona', bx + 14, by + 13, 26, 26, '#F29900', radi=4, z=6, corba='rebot', entra={'escala': .9, 'dy': -6})
        text('avis:icona:text', bx + 27, by + 26, '!', 20, '#FFFFFF', pes='negreta', ancora='mm', z=7, corba='rebot',
             entra={'escala': .9, 'dy': -6})
        for k, linia in enumerate(linies):
            text(f'avis:text:{k}:{linia}', bx + 52, by + 26 + k * 28, linia, 19, '#202124' if k == 0 else '#5F6368',
                 ancora='lm', z=7, corba='rebot', entra={'escala': .9, 'dy': -6})
    passa = pagina.get('passa')
    if passa and passa.get('href'):
        # Com Chrome, a baix a l’esquerra, on porta l’enllaç que té el ratolí a sobre.
        href = passa['href']
        if href.startswith('file://'):
            href = href.split(PROJECTE_ADRECA, 1)[-1] if PROJECTE_ADRECA in href else href
        bw = tema.font(18).getlength(href) + 28
        rect('estat:fons', px, py + ph - 34, bw, 34, '#F1F3F4', vora='#DADCE0', gruix=1, radi=4, z=5,
             entra={'dy': 8})
        text(f'estat:text:{href}', px + 14, py + ph - 17, href, 18, '#202124', ancora='lm', z=6, entra={'dy': 8})
    if passa:
        bx, by, bw2, bh = passa['caixa']
        o.append(obj('passa:punter', 'punter', x=px + bx + bw2 * .6, y=py + by + bh * .55, z=6,
                     entra={'dy': 10, 'opacitat': 0}))
    if pagina.get('eines'):
        # Les eines de debò ja hi són, a la captura.
        return
    insp = e.get('inspector')
    if insp and pagina.get('caixa'):
        inspector(o, e, pagina['caixa'], tema, text, rect)
    if e.get('arbre') and pagina.get('arbre'):
        arbre(o, pagina['arbre'], tema, text, rect)
    if pagina.get('pausa'):
        fonts(o, e, pagina['pausa'], tema, text, rect)
    elif e.get('consola'):
        consola(o, pagina.get('consola') or [], tema, text, rect)


def fonts(o, e, pausa, tema, text, rect):
    """El panell Sources, aturat: el codi amb la línia on s’ha aturat (en blau) i, al costat,
    Scope, les variables de cada àmbit tal com les veu el depurador."""
    px, py, pw, ph = PAGINA
    alt = 330
    y0 = py + ph - alt
    entra = {'dy': 40}
    rect('fonts:panell', px, y0, pw, alt, '#FFFFFF', radi=0, z=5, entra=entra)
    rect('fonts:vora', px, y0, pw, 2, '#DADCE0', radi=0, z=6, entra=entra)
    meitat = px + pw * .6
    rect('fonts:separa', meitat, y0, 2, alt, '#DADCE0', radi=0, z=6, entra=entra)
    text('fonts:titol', px + 18, y0 + 24, 'Sources', 18, '#1A73E8', pes='mitja', ancora='lm', z=7, entra=entra)
    text(f'fonts:fitxer:{pausa["fitxer"]}', px + 120, y0 + 24, pausa['fitxer'], 17, '#5F6368', codi=True,
         ancora='lm', z=7, entra=entra)
    text('fonts:scope', meitat + 18, y0 + 24, 'Scope', 18, '#1A73E8', pes='mitja', ancora='lm', z=7, entra=entra)
    linies = [l['text'] for l in e.get('fitxers', {}).get(pausa['fitxer'], [])]
    n, visibles = pausa['linia'], 11
    primera = max(0, min(n - 1 - visibles // 2, len(linies) - visibles))
    font = tema.font(16, codi=True)
    for k, linia in enumerate(linies[primera:primera + visibles]):
        num, ly = primera + k + 1, y0 + 56 + k * 24
        if num == n:
            rect('fonts:aturada', px + 2, ly - 3, meitat - px - 4, 24, '#D2E3FC', radi=0, z=6, entra={'dy': 0})
            if pausa.get('punt'):
                # El punt d’aturada: l’etiqueta blava del número de línia.
                rect('fonts:punt', px + 6, ly - 1, 38, 20, '#4285F4', radi=3, z=7, entra={'dy': 0})
        curt = linia
        while font.getlength(curt) > meitat - px - 80:
            curt = curt[:-2] + '…'
        text(f'fonts:n{num}', px + 40, ly + 9, str(num), 15, '#FFFFFF' if num == n and pausa.get('punt')
             else '#9AA0A6', codi=True, ancora='rm', z=8, entra=entra)
        text(f'fonts:l{num}:{linia}', px + 58, ly + 9, curt, 16, '#202124', codi=True, ancora='lm', z=8,
             entra=entra)
    files = []
    for ambit in pausa['ambits']:
        files.append((ambit['nom'], None, None))
        files += [(f'{nom}: ', valor, tipus) for nom, valor, tipus in ambit['variables']]
    colors = {'number': '#1A1AA6', 'string': '#C41A16', 'boolean': '#1A1AA6'}
    for k, (nom, valor, tipus) in enumerate(files[:11]):
        ly = y0 + 64 + k * 24
        if valor is None:
            text(f'fonts:a{k}:{nom}', meitat + 18, ly, nom, 16, '#202124', pes='negreta', ancora='lm', z=7,
                 entra=entra)
            continue
        text(f'fonts:v{k}:{nom}', meitat + 36, ly, nom, 16, '#881391', codi=True, ancora='lm', z=7, entra=entra)
        text(f'fonts:w{k}:{nom}{valor}', meitat + 36 + font.getlength(nom), ly, valor, 16,
             colors.get(tipus, '#202124'), codi=True, ancora='lm', z=7, entra=entra)


def inspector(o, e, info, tema, text, rect):
    """Les eines del navegador, simplificades: l’element ressaltat a la pàgina i, a sota, el panell
    Elements (el codi) i el panell Computed (alguns estils calculats de debò per Chrome)."""
    c = tema.colors
    px, py, pw, ph = PAGINA
    bx, by, bw, bh = info['caixa']
    estils = info['estils']
    # Ressaltat com el de Chrome: el marge en taronja, la vora en groc, el farciment en verd i el
    # contingut en blau. La caixa de Chrome és la de la vora.
    mt, mr, mb, ml = costats(estils['margin'])
    vt, vr, vb, vl = costats(estils.get('border', '0px'))
    ft, fr, fb, fl = costats(estils.get('padding', '0px'))
    def anell(nom, fora, dins, color):
        # Una franja al voltant, sense tapar el que hi ha a dins (com a Chrome).
        (x0, y0, x1, y1), (i0, j0, i1, j1) = fora, dins
        for k, (rx, ry, rw, rh) in enumerate(((x0, y0, x1 - x0, j0 - y0), (x0, j1, x1 - x0, y1 - j1),
                                              (x0, j0, i0 - x0, j1 - j0), (i1, j0, x1 - i1, j1 - j0))):
            if rw > 0 and rh > 0:
                rect(f'insp:{nom}{k}', px + rx, py + ry, rw, rh, color, radi=0, z=4, entra={'dy': 0})

    vora = (bx, by, bx + bw, by + bh)
    farciment = (bx + vl, by + vt, bx + bw - vr, by + bh - vb)
    contingut = (farciment[0] + fl, farciment[1] + ft, farciment[2] - fr, farciment[3] - fb)
    anell('marge', (bx - ml, by - mt, bx + bw + mr, by + bh + mb), vora, '#F6B26B90')
    anell('vora', vora, farciment, '#FFE599B0')
    anell('farciment', farciment, contingut, '#93C47D90')
    rect('insp:caixa', px + contingut[0], py + contingut[1], contingut[2] - contingut[0],
         contingut[3] - contingut[1], '#6FA8DC80', radi=0, z=4, entra={'dy': 0})
    etiqueta = f"{estils['etiqueta']}  {estils['amplada']:g} × {estils['alcada']:g}"
    tw = tema.font(19, 'mitja').getlength(etiqueta) + 28
    ty = py + by + bh + mb + 10
    rect('insp:etiqueta', px + bx, ty, tw, 36, '#FFFFFF', vora='#DADCE0', gruix=1, radi=4, z=5, entra={'dy': 6})
    text(f'insp:etiqueta:{etiqueta}', px + bx + 14, ty + 18, etiqueta, 19, '#881391', pes='mitja', ancora='lm', z=6,
         entra={'dy': 6})
    # El panell, a la part de baix de la pàgina.
    alt = 300
    y0 = py + ph - alt
    rect('insp:panell', px, y0, pw, alt, '#FFFFFF', radi=0, z=5, entra={'dy': 40})
    rect('insp:panell:vora', px, y0, pw, 2, '#DADCE0', radi=0, z=6, entra={'dy': 40})
    meitat = px + pw * .52
    rect('insp:separa', meitat, y0, 2, alt, '#DADCE0', radi=0, z=6, entra={'dy': 40})
    for nom, xx in (('Elements', px + 18), ('Computed', meitat + 18)):
        text(f'insp:{nom}', xx, y0 + 24, nom, 18, '#1A73E8', pes='mitja', ancora='lm', z=7, entra={'dy': 40})
    linies = [l['text'] for l in e.get('fitxers', {}).get(e['inspector'].get('fitxer', 'index.html'), [])]
    triada = e['inspector'].get('linia')
    font = tema.font(16, codi=True)
    for k, linia in enumerate(linies[:11]):
        ly = y0 + 56 + k * 22
        if k + 1 == triada:
            rect('insp:triada', px + 6, ly - 4, meitat - px - 12, 22, '#CFE8FC', radi=0, z=6, entra={'dy': 0})
        curt = linia
        while font.getlength(curt) > meitat - px - 30:
            curt = curt[:-2] + '…'
        text(f'insp:l{k}:{linia}', px + 18, ly, curt, 16, '#881280', codi=True, z=7, entra={'dy': 40})
    files = []
    if e['inspector'].get('estil'):
        files.append((e['inspector']['estil'], True))
    if estils.get('propietats'):
        files += [(f'{k}: {v};', False) for k, v in estils['propietats'].items()]
    else:
        files += [(f'{k}: {estils[k]};', False) for k in ('display', 'font-size', 'font-weight', 'margin', 'color')]
    for k, (fila, nova) in enumerate(files):
        ly = y0 + 56 + k * 30
        if nova:
            rect('insp:nova', meitat + 8, ly - 5, pw - (meitat - px) - 16, 28, '#FFF4E5', radi=4, z=6,
                 entra={'escala': .9, 'dy': 0})
        text(f'insp:e:{fila}', meitat + 18, ly, fila, 17, '#C80000' if nova else '#202124', codi=True, z=7,
             entra={'dy': 40})


def costats(valor):
    """Un `margin` o `padding` calculat ('8px 16px') en píxels de pantalla: dalt, dreta, baix, esquerra."""
    v = [float(x.removesuffix('px')) * 1.5 for x in valor.split()]
    return {1: v * 4, 2: v * 2, 3: v + v[1:2], 4: v}[len(v)]


def arbre(o, text_arbre, tema, text, rect):
    """L’arbre d’accessibilitat de Chrome: el que llegeix un lector de pantalla (rol i nom)."""
    px, py, pw, ph = PAGINA
    linies = text_arbre.split('\n')[:12]
    alt = 70 + 26 * len(linies)
    y0 = py + ph - alt
    rect('arbre:panell', px, y0, pw, alt, '#FFFFFF', radi=0, z=5, entra={'dy': 40})
    rect('arbre:vora', px, y0, pw, 2, '#DADCE0', radi=0, z=6, entra={'dy': 40})
    text('arbre:titol', px + 18, y0 + 26, 'Accessibility tree', 18, '#1A73E8', pes='mitja', ancora='lm', z=7,
         entra={'dy': 40})
    for k, linia in enumerate(linies):
        text(f'arbre:l{k}:{linia}', px + 18, y0 + 56 + k * 26, linia, 17, '#202124', codi=True, z=7,
             entra={'dy': 40})


def consola(o, missatges, tema, text, rect):
    """La pestanya Console de les eines del navegador: els console.log, els errors (en vermell),
    els avisos (en groc) i el que s’hi escriu (>) amb el resultat (<)."""
    px, py, pw, ph = PAGINA
    missatges = missatges[-8:]
    alt = 100 + 34 * len(missatges)
    y0 = py + ph - alt
    rect('consola:panell', px, y0, pw, alt, '#FFFFFF', radi=0, z=5, entra={'dy': 40})
    rect('consola:vora', px, y0, pw, 2, '#DADCE0', radi=0, z=6, entra={'dy': 40})
    text('consola:titol', px + 18, y0 + 26, 'Console', 18, '#1A73E8', pes='mitja', ancora='lm', z=7, entra={'dy': 40})
    rect('consola:titol:ratlla', px + 12, y0 + 46, 82, 3, '#1A73E8', radi=0, z=7, entra={'dy': 40})
    colors = {'error': ('#FCEBEB', '#D93025'), 'warning': ('#FEF7E0', '#7A5300')}
    font = tema.font(17, codi=True)
    for k, m in enumerate(missatges):
        ly = y0 + 52 + k * 34
        fons, color = colors.get(m['tipus'], ('#FFFFFF', '#202124'))
        rect(f'consola:f{k}:{m["text"]}', px, ly, pw, 34, fons, radi=0, z=6, entra={'dy': 40})
        rect(f'consola:s{k}:{m["text"]}', px, ly + 33, pw, 1, '#ECEDEF', radi=0, z=7, entra={'dy': 40})
        marca = {'entrada': '>', 'resultat': '<', 'error': '×'}.get(m['tipus'], '')
        if marca:
            text(f'consola:m{k}:{m["text"]}', px + 18, ly + 17, marca, 17,
                 '#1A73E8' if marca == '>' else color if marca == '×' else '#80868B', codi=True, ancora='lm', z=7,
                 entra={'dy': 40})
        curt = m['text'].split('\n')[0]
        lloc = m.get('lloc')
        if lloc:
            # D’on surt el missatge, a la dreta i subratllat, com un enllaç al codi.
            lw = tema.font(15, codi=True).getlength(lloc)
            text(f'consola:lloc{k}:{lloc}:{m["text"]}', px + pw - 16, ly + 17, lloc, 15, '#5F6368', codi=True,
                 ancora='rm', z=7, entra={'dy': 40})
            rect(f'consola:llocs{k}:{lloc}:{m["text"]}', px + pw - 16 - lw, ly + 25, lw, 1, '#9AA0A6', radi=0, z=7,
                 entra={'dy': 40})
        while font.getlength(curt) > pw - 60 - (tema.font(15, codi=True).getlength(lloc) + 24 if lloc else 0):
            curt = curt[:-2] + '…'
        text(f'consola:t{k}:{m["text"]}', px + 42, ly + 17, curt, 17,
             '#5F6368' if m['tipus'] == 'resultat' else color, codi=True, ancora='lm', z=7, entra={'dy': 40})
    ly = y0 + 52 + len(missatges) * 34
    text('consola:indicador', px + 18, ly + 17, '>', 17, '#1A73E8', codi=True, ancora='lm', z=7, entra={'dy': 40})


def validador(o, v, tema, text, rect):
    """Els resultats del validador del W3C, en lloc de la pàgina."""
    c = tema.colors
    px, py, pw, ph = PAGINA
    rect('nav:pagina', px, py, pw, ph, '#FFFFFF', radi=0)
    text('val:titol', px + 32, py + 40, 'Nu Html Checker', 30, '#202124', pes='negreta', ancora='lm', z=1)
    missatges = v.get('missatges', [])
    if not missatges:
        rect('val:ok', px + 32, py + 90, pw - 64, 80, '#E6F4EA', radi=8, z=1, corba='rebot', entra={'escala': .95})
        text('val:ok:text', px + 56, py + 130, 'Document checking completed. No errors or warnings to show.', 21,
             '#137333', pes='mitja', ancora='lm', z=2, corba='rebot', entra={'escala': .95})
        return
    font = tema.font(20)
    yy = py + 90
    for k, m in enumerate(missatges[:v.get('visibles', 99)]):
        # Els missatges llargs es parteixen en línies.
        paraules, linies, ara = m['text'].split(), [], ''
        for p in paraules:
            if font.getlength(f'{ara} {p}'.strip()) > pw - 220:
                linies.append(ara)
                ara = p
            else:
                ara = f'{ara} {p}'.strip()
        linies.append(ara)
        alt = 30 + 28 * len(linies)
        error = m['tipus'] == 'error'
        rect(f'val:{k}', px + 32, yy, pw - 64, alt, '#FCE8E6' if error else '#FEF7E0', radi=8, z=1, entra={'dy': 12})
        rect(f'val:{k}:pill', px + 48, yy + 15, 84, 30, '#C5221F' if error else '#E37400', radi=15, z=2,
             entra={'dy': 12})
        text(f'val:{k}:tipus', px + 90, yy + 30, 'Error' if error else 'Info', 17, '#FFFFFF', pes='negreta',
             ancora='mm', z=3, entra={'dy': 12})
        for n, linia in enumerate(linies):
            text(f'val:{k}:text:{n}', px + 150, yy + 30 + n * 28, linia, 20, '#202124', ancora='lm', z=2,
                 entra={'dy': 12})
        if m.get('linia'):
            text(f'val:{k}:linia', px + pw - 52, yy + 30, f'line {m["linia"]}', 17, '#5F6368', ancora='rm', z=2,
                 entra={'dy': 12})
        yy += alt + 14


def bafarada(o, tema, text, rect, id, inici, ample, y, nota, minx, maxx, avall=True, z=3):
    """Subratllat sota un tros de text i bafarada amb la punta cap a ell (a sota o a sobre)."""
    rect(f'nota:sub:{id}', inici, y, ample, 4, 'accent', radi=2, z=z, entra={'dy': 0, 'escala': .4})
    bw = tema.font(24, 'mitja').getlength(nota) + 40
    bx = max(minx, min(inici, maxx - bw))
    by = y + 20 if avall else y - 104
    rect('nota', bx, by, bw, 54, 'accent', radi=14, z=z, durada=.45, corba='suau', entra={'dy': 14})
    px = min(max(inici + ample / 2, bx + 22), bx + bw - 22)
    rect('nota:punta', px - 9, by - 8 if avall else by + 44, 18, 18, 'accent', radi=3, z=z, durada=.45,
         corba='suau', entra={'dy': 14})
    text(f'nota:text:{nota}', bx + 20, by + 27, nota, 24, 'sobre_accent', pes='mitja', ancora='lm', z=z + 1,
         durada=.45, corba='suau', entra={'dy': 14})


def esquema(o, s, tema, text, rect):
    """Què passa: caixes i fletxes sobre el lloc de la pàgina, en coordenades de 0 a 1.

        esquema: {caixes: [{id: nav, text: Navegador, sub: Chrome, x: .25, y: .5, color: accent}],
                  fletxes: [{de: nav, a: srv, text: petició, flux: true, costat: dalt}],
                  visibles: 3, actiu: srv}
    Les caixes i després les fletxes entren per ordre fins a `visibles`.
    """
    c = tema.colors
    px, py, pw, ph = PAGINA
    rect('nav:pagina', px, py, pw, ph, 'panell', radi=0)
    text('esquema:titol', px + 32, py + 34, 'QUÈ PASSA', 18, 'secundari', pes='negreta', ancora='lm', z=1)
    visibles = s.get('visibles', 99)
    llocs, k = {}, 0
    for caixa in s.get('caixes', []):
        if k >= visibles:
            break
        k += 1
        cw, ch = caixa.get('w', 250), caixa.get('h', 120 if caixa.get('sub') else 84)
        cx, cy = px + caixa['x'] * pw, py + caixa['y'] * ph
        llocs[caixa['id']] = (cx, cy, cw, ch)
        actiu = s.get('actiu') == caixa['id']
        color = caixa.get('color', 'accent')
        rect(f'esquema:{caixa["id"]}', cx - cw / 2, cy - ch / 2, cw, ch, 'fons', vora=color if actiu else 'vora',
             gruix=3 if actiu else 2, radi=16, z=1, corba='rebot', entra={'escala': .85, 'dy': 0})
        dy = -16 if caixa.get('sub') else 0
        text(f'esquema:{caixa["id"]}:text', cx, cy + dy, caixa['text'], 30, color, pes='negreta', ancora='mm', z=2,
             corba='rebot', entra={'escala': .85, 'dy': 0})
        if caixa.get('sub'):
            text(f'esquema:{caixa["id"]}:sub', cx, cy + 26, caixa['sub'], 21, 'secundari', ancora='mm', z=2,
                 codi=caixa.get('codi', False), corba='rebot', entra={'escala': .85, 'dy': 0})
    for f in s.get('fletxes', []):
        if k >= visibles or f['de'] not in llocs or f['a'] not in llocs:
            break
        k += 1
        (ax, ay, aw, ah), (bx, by, bw, bh) = llocs[f['de']], llocs[f['a']]
        desplaca = {'dalt': -24, 'baix': 24}.get(f.get('costat'), 0)
        if abs(bx - ax) > abs(by - ay):
            s1 = 1 if bx > ax else -1
            x1, y1, x2, y2 = ax + s1 * aw / 2 + s1 * 14, ay + desplaca, bx - s1 * bw / 2 - s1 * 14, by + desplaca
        else:
            s1 = 1 if by > ay else -1
            x1, y1, x2, y2 = ax + desplaca, ay + s1 * ah / 2 + s1 * 14, bx + desplaca, by - s1 * bh / 2 - s1 * 14
        id = f'esquema:{f["de"]}>{f["a"]}'
        color = c[f.get('color', 'accent')]
        if f.get('flux'):
            o.append(obj(f'{id}:flux', 'flux', x1=x1, y1=y1, x2=x2, y2=y2, color=color, guia=c['vora'], z=1,
                         paquets=2, periode=1.4, continu=True, des_de=f.get('des_de', 0)))
        o.append(obj(id, 'linia', x1=x1, y1=y1, x2=x2, y2=y2, color=color, gruix=3, fletxa=True, z=1,
                     entra={'dy': 0, 'opacitat': 0}))
        if f.get('text'):
            ty = (y1 + y2) / 2 + (-30 if f.get('costat') != 'baix' else 30)
            text(f'{id}:text', (x1 + x2) / 2, ty, f['text'], 22, f.get('color', 'accent'), pes='mitja', ancora='mm',
                 codi=f.get('codi', False), z=2)


def explorador(o, e, tema, text, rect, x, y, h):
    """Explorador de fitxers: la carpeta HelloWeb i el que hi ha a dins, amb el fitxer obert ressaltat."""
    rect('expl', x, y, EXPL - 8, h, 'terminal_capcalera', radi=10)
    text('expl:titol', x + 16, y + 24, 'HELLOWEB', 16, 'secundari', pes='negreta', ancora='lm', z=1)
    noms = sorted(list(e.get('fitxers', {})) + list(e.get('recursos') or []), key=lambda n: (n.count('/'), n))
    carpetes = sorted({n.rsplit('/', 1)[0] for n in noms if '/' in n})
    files = [(n, 0, False) for n in noms if '/' not in n]
    for carpeta in carpetes:
        files.append((carpeta, 0, True))
        files += [(n, 1, False) for n in noms if n.rsplit('/', 1)[0] == carpeta]
    nous = set(e.get('nous') or [])
    for i, (nom, nivell, es_carpeta) in enumerate(files):
        fy = y + 60 + i * 38
        if nom == e.get('actiu'):
            rect(f'expl:actiu', x + 6, fy - 16, EXPL - 20, 34, 'accent_suau', radi=6, z=1)
        etiqueta = ('▾ ' if es_carpeta else '') + nom.rsplit('/', 1)[-1] + ('/' if es_carpeta else '')
        color = 'avis' if nom in nous else ('text' if es_carpeta or nom == e.get('actiu') else 'secundari')
        text(f'expl:{nom}', x + 18 + nivell * 22, fy, etiqueta, 18, color, pes='mitja' if es_carpeta else 'regular',
             ancora='lm', z=2)


def editor(o, e, tema, text, rect):
    """L’editor: pestanyes dels fitxers, explorador, números de línia, codi acolorit i terminal."""
    c = tema.colors
    x, y, w, h = EDITOR
    rect('ed', x, y, w, h, 'terminal_fons', vora='vora', gruix=1, radi=18)
    rect('ed:cap', x + 1, y + 1, w - 2, CAP_ED, 'terminal_capcalera', radi=17)
    fitxers, actiu = e.get('fitxers', {}), e.get('actiu')
    tx = x + 20
    for nom in [n for n in fitxers if n in e.get('obert', fitxers)][-5:]:
        curt = nom.rsplit('/', 1)[-1]
        marca = ' ●' if nom == actiu and e.get('modificat') else ''
        ample = tema.font(19, 'mitja').getlength(curt + ' ●') + 36
        if nom == actiu:
            rect(f'ed:pestanya:{nom}', tx, y + 8, ample, CAP_ED - 8, 'terminal_fons', radi=10)
            rect(f'ed:pestanya:{nom}:accent', tx + 14, y + CAP_ED - 4, ample - 28, 3, 'accent', radi=1, z=1)
        text(f'ed:pestanya:{nom}:text', tx + 18, y + 30, curt + marca, 19, 'text' if nom == actiu else 'secundari',
             pes='mitja', ancora='lm', z=1, entra={'dy': 0}, durada=.2)
        tx += ample + 6
    # Zones: explorador a l’esquerra (opcional) i terminal a sota (opcional).
    terminal_ = e.get('terminal')
    alt = h - CAP_ED - (TERMINAL_H if terminal_ is not None else 0)
    x0 = x
    if e.get('explorador'):
        explorador(o, e, tema, text, rect, x + 10, y + CAP_ED + 10, alt - 20)
        x0 = x + EXPL
    if terminal_ is not None:
        terminal(o, e, tema, text, rect, terminal_, (x + 10, y + CAP_ED + alt, w - 20, TERMINAL_H - 10))
    linies = fitxers.get(actiu, []) if actiu else []
    maxim = (alt - 40) // LINIA_H
    # Si el fitxer no hi cap, l’editor es desplaça fins a la línia on passa alguna cosa: la que
    # té el cursor o la nota, les ressaltades o, si no, l’última que s’ha escrit.
    focus = None
    if e.get('nota') and not e['nota'].get('terminal'):
        focus = max((k for k, l in enumerate(linies) if e['nota']['part'] in l['text']),
                    key=lambda k: linies[k].get('inici', -1), default=None)
    marcades = [n - 1 for n in list(e.get('ressalta') or []) + list(e.get('errors') or [])]
    if focus is None and marcades:
        focus = max(marcades)
    if focus is None:
        focus = max(range(len(linies)), key=lambda k: (linies[k].get('cursor', False),
                                                       linies[k].get('inici') or -1), default=0)
    primera = max(0, min(len(linies) - maxim, focus - maxim + 4))
    # Si una línia no hi cap, tot el fitxer es redueix una mica (fins a 18 píxels).
    mida = CODI
    while mida > 18 and max((tema.font(mida, codi=True).getlength(l['text']) for l in linies), default=0) \
            > x + w - x0 - GUTTER - 24:
        mida -= 1
    font = tema.font(mida, codi=True)
    llengua = llenguatge(actiu or '')
    y0 = y + CAP_ED + 30
    amb_nota = None
    if e.get('nota') and not e['nota'].get('terminal'):
        part = e['nota']['part']
        candidates = [l for l in linies[primera:] if part in l['text']]
        # Si hi ha més d’una línia amb la part, la que s’acaba d’escriure.
        amb_nota = max(candidates, key=lambda l: l.get('inici', -1), default=None)
    ressalta = set(e.get('ressalta') or [])
    if actiu and not linies:
        # Un fitxer buit: la línia 1, amb el cursor.
        text('buit:num', x0 + GUTTER - 20, y0 + CODI / 2 + 2, '1', 18, 'codi_comentari', ancora='rm', codi=True)
        o.append(obj('buit', 'codi', x=x0 + GUTTER, y=y0, trossos=[['', c['text']]], mida=CODI, cursor=True, z=1))
    for i, l in enumerate(linies[primera:primera + maxim]):
        n = primera + i + 1
        ly = y0 + i * LINIA_H
        text(f'{l["id"]}:num', x0 + GUTTER - 20, ly + CODI / 2 + 2, str(n), 18, 'codi_comentari', ancora='rm',
             codi=True, entra={'dy': 0})
        if n in (e.get('errors') or []):
            rect(f'error:{l["id"]}', x0 + GUTTER - 4, ly - 8, x + w - x0 - GUTTER - 16, LINIA_H - 2, 'error_suau',
                 radi=6, z=0, entra={'dy': 0})
        if n in ressalta:
            rect(f'ressalta:{l["id"]}', x0 + GUTTER - 4, ly - 8, x + w - x0 - GUTTER - 16, LINIA_H - 2, 'accent_suau',
                 radi=6, z=0, entra={'dy': 0})
        parts = [[t, c[COLORS_CODI[k]]] for t, k in trossos(l['text'], llengua)]
        o.append(obj(l['id'], 'codi', x=x0 + GUTTER, y=ly + (CODI - mida) / 2, trossos=parts, inici=l.get('inici'),
                     cps=l.get('cps', 18), mida=mida, cursor=l.get('cursor', False), z=1, entra={'dy': 0},
                     **({'durada': 0} if l.get('instant') else {})))
        if l is amb_nota:
            part = e['nota']['part']
            inici = x0 + GUTTER + font.getlength(l['text'][:l['text'].find(part)])
            bafarada(o, tema, text, rect, f'{l["id"]}:{part}', inici, font.getlength(part), ly + 32,
                     e['nota']['text'], x + 24, x + w - 24, avall=ly + 150 < y + CAP_ED + alt)


def terminal(o, e, tema, text, rect, linies, caixa):
    """Una terminal a sota de l’editor, com la dels editors de codi."""
    c = tema.colors
    x, y, w, h = caixa
    rect('term', x, y, w, h, 'fons', vora='vora', gruix=1, radi=10, entra={'dy': 30})
    text('term:titol', x + 18, y + 22, 'TERMINAL', 15, 'secundari', pes='negreta', ancora='lm', z=1, entra={'dy': 30})
    visibles = linies[-((h - 50) // 36):]
    font = tema.font(20, codi=True)
    for i, l in enumerate(visibles):
        ly = y + 48 + i * 36
        if l['tipus'] == 'ordre':
            o.append(obj(l['id'], 'ordre', x=x + 18, y=ly, text=l['text'], inici=l.get('inici'), cps=l.get('cps', 16),
                         mida=20, color=c['text'], prompt=c['accent'], simbol=l.get('simbol', 'HelloWeb $'), z=1,
                         cursor=l is visibles[-1], entra={'dy': 0}))
            n = e.get('nota')
            if n and n.get('terminal') and n['part'] in l['text']:
                inici = x + 18 + font.getlength(l.get('simbol', 'HelloWeb $') + ' '
                                                + l['text'][:l['text'].find(n['part'])])
                bafarada(o, tema, text, rect, f'term:{n["part"]}', inici, font.getlength(n['part']), ly + 28,
                         n['text'], x + 10, x + w - 10, avall=False)
        else:
            # Com que la terminal és estreta, una línia de registre massa llarga es talla.
            curt, petita = l['text'], tema.font(18, codi=True)
            while petita.getlength(curt) > w - 36:
                curt = curt[:-2] + '…'
            text(l['id'], x + 18, ly + 1, curt, 18, 'secundari', codi=True, z=1, entra={'dy': 8})


@lru_cache(maxsize=64)
def _imatge(cami, w, h, redueix=False):
    im = Image.open(cami).convert('RGB')
    if redueix:
        return im.resize((w, h), Image.LANCZOS)
    return im.crop((0, 0, min(w, im.width), min(h, im.height)))


@lru_cache(maxsize=16)
def _icona(cami, w, h):
    return Image.open(cami).convert('RGBA').resize((w, h), Image.LANCZOS)


def tipus(pintor):
    """Tipus que la sèrie afegeix al Pintor: `imatge` (la captura), `codi` (una línia) i `contorn`."""

    def imatge(im, o, t):
        im.paste(_imatge(o['cami'], round(o['w']), round(o['h']), o.get('redueix', False)),
                 (round(o['x']), round(o['y'])))

    def icona(im, o, t):
        petita = _icona(o['cami'], round(o['w']), round(o['h']))
        im.paste(petita, (round(o['x']), round(o['y'])), petita)

    def codi(im, o, t):
        """Una línia de codi acolorida que s’escriu lletra a lletra. El sagnat surt de cop."""
        font = pintor.font({**o, 'codi': True})
        d = ImageDraw.Draw(im)
        total = ''.join(tros for tros, _ in o['trossos'])
        sagnat = len(total) - len(total.lstrip(' '))
        escrit = len(total) - sagnat
        n = len(total) if o.get('inici') is None or not escrit else sagnat + int(
            clamp((t - o['inici']) * o.get('cps', 18) / escrit) * escrit)
        x, resten = o['x'], n
        for tros, color in o['trossos']:
            if resten <= 0:
                break
            visible = tros[:resten]
            d.text((x, o['y']), visible, font=font, fill=pintor.color(color))
            x += font.getlength(visible)
            resten -= len(visible)
        if (o.get('cursor') and int(t * 2) % 2 == 0) or (o.get('inici') is not None and n < len(total)
                                                         and t >= o['inici']):
            d.rectangle((x + 1, o['y'] - 3, x + 3, o['y'] + o['mida'] + 5), fill=pintor.color('accent'))

    def punter(im, o, t):
        """La fletxa del ratolí, blanca amb vora negra."""
        x, y, m = o['x'], o['y'], 1.6
        punts = [(0, 0), (0, 17), (4.5, 13), (7.5, 20), (10, 19), (7, 12.5), (12.5, 12.5)]
        d = ImageDraw.Draw(im)
        d.polygon([(x + a * m, y + b * m) for a, b in punts], fill='#FFFFFF', outline='#000000', width=2)

    def contorn(im, o, t):
        """Només la vora d’un rectangle arrodonit, suavitzada, per marcar alguna cosa sense tapar-la."""
        e, w, h = 3, round(o['w']), round(o['h'])
        mascara = Image.new('L', ((w + 8) * e, (h + 8) * e), 0)
        ImageDraw.Draw(mascara).rounded_rectangle((4 * e, 4 * e, (w + 4) * e, (h + 4) * e), o.get('radi', 12) * e,
                                                  outline=255, width=round(o.get('gruix', 3) * e))
        capa = Image.new('RGBA', (w + 8, h + 8), pintor.color(o['color']))
        capa.putalpha(mascara.resize((w + 8, h + 8), Image.LANCZOS))
        im.paste(capa, (round(o['x']) - 4, round(o['y']) - 4), capa)

    return {'imatge': imatge, 'icona': icona, 'codi': codi, 'contorn': contorn, 'punter': punter}
