"""Captures del navegador: el que veu la persona a la zona de l’esquerra.

Cada captura és el resultat real de Chrome (sense finestra, amb Playwright) per a uns
fitxers concrets. Els fitxers s’escriuen a `build/web/<empremta>/HelloWeb/`, es carrega la
pàgina i se’n guarda la imatge, el títol i la icona de la pestanya. Les captures es
reaprofiten mentre els fitxers, la mida i el que es fa a la pàgina no canviïn.

    captures = Captures(carpeta/'build')
    p = captures.pagina({'index.html': '<a href="about.html">About</a>'}, mida=(612, 478), clic='a')
    p['imatge'], p['titol'], p['obre'], p['icona'], p['punt']
    captures.tanca()

Amb `clic` (un selector CSS), es fa clic a l’element abans de capturar; `punt` és on, en
píxels de la imatge, i `obre`, la pàgina on s’ha anat a parar. Amb `mobil`, la pàgina es
carrega com en un telèfon (375 píxels d’amplada, respectant o no el `viewport`). Amb
`servidor`, la pàgina arriba d’un servidor local (com `python3 -m http.server`), que no diu la
codificació: sense `<meta charset>`, els accents surten malament, cosa que amb un fitxer local
Chrome endevina.
"""
import functools
import hashlib
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import threading

PROJECTE = 'HelloWeb'
MOBIL = {'mida': (375, 600), 'escala': 1.1}


class Captures:
    def __init__(self, build, escala=1.5):
        self.carpeta, self.escala = Path(build)/'web', escala
        self.carpeta.mkdir(parents=True, exist_ok=True)
        self._navegador = self._pw = None

    def _obre(self):
        if self._navegador is None:
            from playwright.sync_api import sync_playwright
            self._pw = sync_playwright().start()
            # El Chrome de l’ordinador: no cal descarregar cap navegador.
            self._navegador = self._pw.chromium.launch(channel='chrome')
        return self._navegador

    def pagina(self, fitxers, mida, obre='index.html', clic=None, mobil=False, servidor=False):
        escala = MOBIL['escala'] if mobil else self.escala
        mida = MOBIL['mida'] if mobil else mida
        clau = json.dumps({'fitxers': fitxers, 'mida': mida, 'obre': obre, 'escala': escala, 'clic': clic,
                           'mobil': mobil, 'servidor': servidor, 'versio': 3}, sort_keys=True)
        empremta = hashlib.sha1(clau.encode()).hexdigest()[:12]
        imatge, info = self.carpeta/f'{empremta}.png', self.carpeta/f'{empremta}.json'
        if imatge.exists() and info.exists():
            return {**json.loads(info.read_text(encoding='utf-8')), 'imatge': imatge}
        projecte = self.carpeta/empremta/PROJECTE
        for nom, text in fitxers.items():
            (projecte/nom).parent.mkdir(parents=True, exist_ok=True)
            (projecte/nom).write_text(text, encoding='utf-8')
        context = self._obre().new_context(viewport={'width': mida[0], 'height': mida[1]},
                                           device_scale_factor=escala, is_mobile=mobil, has_touch=mobil)
        pagina = context.new_page()
        http = None
        if servidor:
            gestor = functools.partial(Silenciós, directory=str(projecte))
            http = ThreadingHTTPServer(('localhost', 0), gestor)
            threading.Thread(target=http.serve_forever, daemon=True).start()
            arrel = f'http://localhost:{http.server_port}/'
            pagina.goto(arrel + obre)
        else:
            pagina.goto((projecte/obre).resolve().as_uri())
        pagina.wait_for_load_state('load')
        punt = None
        if clic:
            caixa = pagina.locator(clic).first.bounding_box()
            punt = ((caixa['x'] + caixa['width'] / 2) * escala, (caixa['y'] + caixa['height'] / 2) * escala)
            pagina.locator(clic).first.click()
            pagina.wait_for_load_state('load')
            pagina.wait_for_timeout(100)
        # Com Chrome: sense <title>, la pestanya mostra el nom del fitxer.
        url = pagina.url
        if servidor:
            ara = url.split('#')[0].removeprefix(arrel)
        else:
            ara = Path(url.split('#')[0].removeprefix('file://')).resolve()
            ara = ara.relative_to(projecte.resolve()).as_posix() if ara.is_relative_to(projecte.resolve()) else url
        titol = pagina.title() or Path(ara).name
        icona = pagina.evaluate("document.querySelector('link[rel~=icon]')?.href || null")
        pagina.screenshot(path=str(imatge))
        dades = {'titol': titol, 'obre': ara + ('#' + url.split('#')[1] if '#' in url else ''), 'punt': punt,
                 'icona': None, 'mida': [round(mida[0] * escala), round(mida[1] * escala)]}
        if icona:
            # La icona de la pestanya, a 32 píxels, amb el fons transparent.
            petita = context.new_page()
            petita.set_viewport_size({'width': 32, 'height': 32})
            petita.goto(icona)
            cami = self.carpeta/f'{empremta}-icona.png'
            petita.screenshot(path=str(cami), omit_background=True)
            dades['icona'] = str(cami)
        context.close()
        if http:
            http.shutdown()
            http.server_close()
        info.write_text(json.dumps(dades, ensure_ascii=False), encoding='utf-8')
        return {**dades, 'imatge': imatge}

    def tanca(self):
        if self._navegador is not None:
            self._navegador.close()
            self._pw.stop()
            self._navegador = self._pw = None


class Silenciós(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass
