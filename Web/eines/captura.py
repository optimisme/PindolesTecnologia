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
Chrome endevina. Vegeu `pagina` per a la resta del que es pot fer abans de capturar.
`valida` passa un fitxer pel validador del W3C.
"""
import base64
from datetime import datetime
import functools
import hashlib
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
import mimetypes
from pathlib import Path
import re
import shutil
import socket
import subprocess
import tempfile
import threading
import time
import urllib.request
from urllib.parse import unquote

PROJECTE = 'HelloWeb'
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
MOBIL = {'mida': (375, 600), 'escala': 1.1}
EINES = 240  # l’alçada, en píxels CSS, de les eines del navegador, a sota de la pàgina
RELLOTGE = datetime(2026, 10, 25, 10, 0, 0)  # l’hora de la pàgina quan es controla el rellotge (`temps`)


class Captures:
    def __init__(self, build, escala=1.5):
        self.carpeta, self.escala = Path(build)/'web', escala
        self.carpeta.mkdir(parents=True, exist_ok=True)
        self._navegador = self._pw = None

    def _obre(self):
        """Engega el Chrome de l’ordinador (no cal descarregar cap navegador) i s’hi connecta.

        L’engeguem nosaltres, i no Playwright, perquè a macOS l’idioma de Chrome surt del sistema i
        només `-AppleLanguages` el canvia: així els missatges del navegador són en anglès, com
        les pàgines d’exemple, sigui quin sigui l’idioma de l’ordinador.
        """
        if self._navegador is None:
            from playwright.sync_api import sync_playwright
            with socket.socket() as lliure:
                lliure.bind(('127.0.0.1', 0))
                port = lliure.getsockname()[1]
            self._perfil = tempfile.mkdtemp(prefix='web-chrome-')
            self._port = port
            self._chrome = subprocess.Popen(
                [CHROME, '-AppleLanguages', '(en-US)', '--headless=new', f'--remote-debugging-port={port}',
                 f'--user-data-dir={self._perfil}', '--no-first-run', '--lang=en-US', '--hide-scrollbars'],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            for _ in range(100):
                try:
                    urllib.request.urlopen(f'http://127.0.0.1:{port}/json/version')
                    break
                except OSError:
                    time.sleep(.1)
            self._pw = sync_playwright().start()
            self._navegador = self._pw.chromium.connect_over_cdp(f'http://127.0.0.1:{port}')
        return self._navegador

    def pagina(self, fitxers, mida, obre='index.html', mobil=False, servidor=False, recursos=None, **fer):
        """Captura la pàgina `obre`. `fer` diu què es fa abans de capturar-la, en aquest ordre:

            estil: 'h1 { color: tomato }'   CSS afegit des de les eines del navegador (lliçó 5)
            omple: [[selector, text], ...]  s’escriu en camps de formulari
            focus: selector                 el focus en un element, abans de prémer tecles
            prem: [Tab, Tab]                tecles, com qui navega amb el teclat (el focus es veu)
            selecciona: selector            el text de l’element queda seleccionat (::selection)
            passa: selector                 el ratolí a sobre d’un element (enllaç: `estat`)
            apreta: selector                el botó del ratolí apretat, sense deixar-lo anar (:active)
            clic: selector                  un clic (`punt`); si obre una pestanya, es captura aquesta;
                                            amb una llista, un clic a cada element, per ordre
            temps: 3000                     passen aquests mil·lisegons (setTimeout, setInterval), amb
                                            un rellotge que només avança quan es diu
            recarrega: true                 es torna a carregar la pàgina (localStorage es queda)
            atura: true | 'script.js:6'     el depurador s’atura a `debugger` (o en aquesta línia) durant
                                            el clic; la captura és la pàgina aturada (`pausa`)
            avalua: [expressió, ...]        s’escriu a la consola i se’n veu el resultat
            inspecciona: selector           les eines del navegador de debò (`eines`), amb l’element
                                            triat al panell Elements i ressaltat a la pàgina; aleshores
                                            `estil` va a element.style, i `lateral: Computed` canvia la
                                            pestanya de la dreta
            consola: true                   les eines de debò, al panell Console, on s’escriu `avalua`
            marca: [selector, ...]          les caixes de diversos elements (`caixes`)
            arbre: selector                 l’arbre d’accessibilitat, el que llegeix un lector de pantalla:
                                            a les eines, amb l’element triat i la pestanya Accessibility
            fosc: true                      el sistema en mode fosc (prefers-color-scheme)
            desplaça: 300                   la pàgina baixa aquests píxels abans de capturar
            fotogrames: true                les transicions que s’han engegat (o una volta de les
                                            animacions de Lottie que es reprodueixen), fotograma a fotograma
                                            (`fotogrames`: una captura cada 1/30 de segon)

        Sempre torna `consola`: els console.log, els errors i el que s’hi ha avaluat, amb el
        fitxer i la línia d’on surten (`lloc`).

        `recursos` són fitxers que no són text (imatges), {camí al projecte: camí al disc}.
        """
        escala = MOBIL['escala'] if mobil else self.escala
        mida = MOBIL['mida'] if mobil else mida
        # Les eines, com a Chrome, van a sota, i la pàgina es fa més baixa.
        eines = not mobil and bool(fer.get('inspecciona') or fer.get('consola') or fer.get('arbre'))
        if eines:
            mida = (mida[0], mida[1] - EINES)
        recursos = recursos or {}
        empremtes = {nom: hashlib.sha1(Path(origen).read_bytes()).hexdigest() for nom, origen in recursos.items()}
        clau = json.dumps({'fitxers': fitxers, 'mida': mida, 'obre': obre, 'escala': escala, 'mobil': mobil,
                           'servidor': servidor, 'recursos': empremtes, 'fer': fer, 'versio': 8,
                           **({'eines': 2} if eines else {})}, sort_keys=True)
        empremta = hashlib.sha1(clau.encode()).hexdigest()[:12]
        imatge, info = self.carpeta/f'{empremta}.png', self.carpeta/f'{empremta}.json'
        if imatge.exists() and info.exists():
            return {**json.loads(info.read_text(encoding='utf-8')), 'imatge': imatge}
        projecte = self.carpeta/empremta/PROJECTE
        for nom, text in fitxers.items():
            (projecte/nom).parent.mkdir(parents=True, exist_ok=True)
            (projecte/nom).write_text(text, encoding='utf-8')
        for nom, origen in recursos.items():
            (projecte/nom).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(origen, projecte/nom)
        # En anglès, com les pàgines d’exemple: els missatges del navegador també ho són.
        context = self._obre().new_context(viewport={'width': mida[0], 'height': mida[1]}, locale='en-US',
                                           device_scale_factor=escala, is_mobile=mobil, has_touch=mobil,
                                           color_scheme='dark' if fer.get('fosc') else 'light')
        pagina = context.new_page()
        # La consola del navegador: els console.log i els errors que no s’han atrapat.
        consola = []
        def missatge(m):
            lloc = m.location or {}
            if 'favicon.ico' in lloc.get('url', ''):
                # Amb el servidor, el navegador demana una icona que no hi és: no és de la lliçó.
                return
            consola.append({'tipus': m.type, 'text': m.text, 'lloc': f"{Path(unquote(lloc['url'])).name}:"
                            f"{lloc['lineNumber'] + 1}" if lloc.get('url') else None})
        pagina.on('console', missatge)
        def error(err):
            # Com Chrome: «Uncaught TypeError: ...». Alguns errors ja porten «Uncaught» al nom. A la
            # pila, Playwright compta les línies des de zero.
            text = f'{err.name}: {err.message}'
            lloc = re.search(r'([^/\s()]+):(\d+):\d+\)?$', (err.stack or '').split('\n    at ')[1:2][0]
                             if '\n    at ' in (err.stack or '') else '')
            consola.append({'tipus': 'error', 'text': text if text.startswith('Uncaught') else f'Uncaught {text}',
                            'lloc': f'{unquote(lloc[1])}:{int(lloc[2]) + 1}' if lloc else None})
        pagina.on('pageerror', error)
        if fer.get('temps'):
            # Un rellotge que només avança quan es diu: cada captura veu el mateix instant.
            pagina.clock.install(time=RELLOTGE)
            pagina.clock.pause_at(RELLOTGE)
        pausa, scripts = [], {}
        if fer.get('atura') and not eines:
            # El depurador de Chrome, per CDP: on s’atura i quines variables hi ha.
            cdp = context.new_cdp_session(pagina)
            cdp.on('Debugger.scriptParsed', lambda ev: scripts.__setitem__(ev['scriptId'], ev['url']))
            cdp.on('Debugger.paused', lambda ev: pausa.append(ev))
            for ordre in ('Debugger.enable', 'DOM.enable', 'Overlay.enable'):
                cdp.send(ordre)
            # La foto de la pàgina aturada es fa per aquesta sessió, que ha de saber l’escala.
            cdp.send('Emulation.setDeviceMetricsOverride', {'width': mida[0], 'height': mida[1],
                                                            'deviceScaleFactor': escala, 'mobile': mobil})
            if isinstance(fer['atura'], str):
                fitxer, linia = fer['atura'].rsplit(':', 1)
                cdp.send('Debugger.setBreakpointByUrl', {'lineNumber': int(linia) - 1,
                                                         'urlRegex': re.escape(fitxer) + '$'})
        http = None
        if servidor and eines:
            # Les eines mostren l’adreça de la pàgina: sempre la mateixa, la de la lliçó 1. No s’obre
            # cap port; les peticions les respon Playwright, com el servidor (sense dir la codificació).
            arrel = 'http://localhost:8000/'
            def respon(ruta):
                fitxer = projecte/unquote(ruta.request.url.removeprefix(arrel).split('?')[0].split('#')[0])
                if fitxer.is_file():
                    ruta.fulfill(body=fitxer.read_bytes(), headers={'Content-Type': mimetypes.guess_type(
                        fitxer.name)[0] or 'application/octet-stream'})
                else:
                    ruta.fulfill(status=204 if fitxer.name == 'favicon.ico' else 404)
            context.route(arrel + '**', respon)
            pagina.goto(arrel + obre)
        elif servidor:
            gestor = functools.partial(Silenciós, directory=str(projecte))
            http = ThreadingHTTPServer(('localhost', 0), gestor)
            threading.Thread(target=http.serve_forever, daemon=True).start()
            arrel = f'http://localhost:{http.server_port}/'
            pagina.goto(arrel + obre)
        else:
            arrel = projecte.resolve().as_uri() + '/'
            pagina.goto((projecte/obre).resolve().as_uri())
        pagina.wait_for_load_state('load')
        if servidor:
            # fetch() porta dades després de la càrrega: s’espera que la xarxa calli.
            try:
                pagina.wait_for_load_state('networkidle', timeout=5000)
            except Exception:
                pass
        # Les animacions de Lottie carreguen el seu .json després: s’espera que hi siguin.
        pagina.evaluate("""() => typeof lottie === 'undefined' ? null : Promise.race([
            Promise.all(lottie.getRegisteredAnimations().map(a => a.isLoaded ? null
                : new Promise(r => a.addEventListener('DOMLoaded', r)))),
            new Promise(r => setTimeout(r, 5000))])""")

        def caixa(element):
            c = element.bounding_box()
            return [c['x'] * escala, c['y'] * escala, c['width'] * escala, c['height'] * escala]

        dades = {'punt': None, 'nova_pestanya': False}
        # Amb les eines, el depurador és el de debò: s’obren abans del clic, al panell Sources.
        depurador = self._depurador(pagina, fer, escala, mida[0]) if eines and fer.get('atura') else None
        if fer.get('estil') and fer.get('inspecciona'):
            # Com escriure a element.style, a les eines: va a l’atribut style de l’element.
            pagina.locator(fer['inspecciona']).first.evaluate('(e, css) => { e.style.cssText += css; }',
                                                              fer['estil'])
        elif fer.get('estil'):
            pagina.add_style_tag(content=fer['estil'])
        for selector, text in fer.get('omple') or []:
            pagina.locator(selector).first.fill(text)
        if fer.get('focus'):
            pagina.locator(fer['focus']).first.focus()
        for tecla in fer.get('prem') or []:
            pagina.keyboard.press(tecla)
        if fer.get('selecciona'):
            pagina.locator(fer['selecciona']).first.select_text()
        if fer.get('passa'):
            element = pagina.locator(fer['passa']).first
            element.hover()
            dades['passa'] = {'caixa': caixa(element), 'href': element.evaluate('e => e.href || null')}
        if fer.get('apreta'):
            element = pagina.locator(fer['apreta']).first
            x, y, w, h = caixa(element)
            dades['punt'] = (x + w / 2, y + h / 2)
            pagina.mouse.move((x + w / 2) / escala, (y + h / 2) / escala)
            pagina.mouse.down()
        clics = fer.get('clic') or []
        for selector in [clics] if isinstance(clics, str) else clics:
            element = pagina.locator(selector).first
            x, y, w, h = caixa(element)
            dades['punt'] = (x + w / 2, y + h / 2)
            # Un formulari amb errors no s’envia: Chrome posa el focus al primer camp erroni i en
            # mostra el missatge. La bombolla de Chrome no surt sempre a la captura, i a vegades
            # a mitges; per això no es prem el botó, es posa el focus i la bombolla es dibuixa.
            avis = element.evaluate("""b => {
                if (!b.form || b.form.checkValidity()) return null;
                const e = b.form.querySelector(':invalid');
                e.focus();
                const c = e.getBoundingClientRect();
                return {text: e.validationMessage, titol: e.title || null, x: c.left, y: c.bottom, w: c.width};
            }""")
            if avis:
                dades['avis'] = {**avis, 'x': avis['x'] * escala, 'y': avis['y'] * escala, 'w': avis['w'] * escala}
            elif depurador:
                # Un clic de debò esperaria que acabés el codi, i el codi queda aturat.
                element.evaluate('e => setTimeout(() => e.click())')
                if self._aturat(depurador[1]):
                    # La pàgina aturada, amb el missatge que hi posen les eines, i les eines.
                    cdp = context.new_cdp_session(pagina)
                    cdp.send('Emulation.setDeviceMetricsOverride', {'width': mida[0], 'height': mida[1],
                                                                    'deviceScaleFactor': escala, 'mobile': False})
                    pagina.wait_for_timeout(300)
                    imatge.write_bytes(base64.b64decode(cdp.send('Page.captureScreenshot',
                                                                 {'format': 'png'})['data']))
                    dades['eines'] = self._foto_pausa(depurador[1], empremta)
                    dades['pausa'] = {'consola': len(consola)}
                    depurador[1].evaluate("""async () => {
                        const SDK = await import('/devtools/core/sdk/sdk.js');
                        const objectiu = SDK.TargetManager.TargetManager.instance().primaryPageTarget();
                        objectiu.model(SDK.DebuggerModel.DebuggerModel).resume();
                    }""")
                    pagina.wait_for_timeout(200)
                break
            elif fer.get('atura'):
                # Un clic de debò esperaria que acabés el codi, i el codi queda aturat.
                element.evaluate('e => setTimeout(() => e.click())')
                for _ in range(60):
                    if pausa:
                        break
                    pagina.wait_for_timeout(50)
                if pausa:
                    cdp.send('Overlay.setPausedInDebuggerMessage', {'message': 'Paused in debugger'})
                    pagina.wait_for_timeout(100)
                    imatge.write_bytes(base64.b64decode(cdp.send('Page.captureScreenshot',
                                                                 {'format': 'png'})['data']))
                    dades['pausa'] = self._pausa(cdp, pausa[0], scripts)
                    dades['pausa'].update(consola=len(consola), punt=isinstance(fer['atura'], str))
                    cdp.send('Debugger.setSkipAllPauses', {'skip': True})
                    cdp.send('Debugger.resume')
                    pagina.wait_for_timeout(100)
                break
            else:
                abans = len(context.pages)
                element.click()
                pagina.wait_for_timeout(150)
                if len(context.pages) > abans:
                    # target="_blank": el navegador obre una pestanya nova, i és la que es veu.
                    pagina = context.pages[-1]
                    dades['nova_pestanya'] = True
                pagina.wait_for_load_state('load')
        if fer.get('temps'):
            pagina.clock.run_for(fer['temps'])
        if fer.get('recarrega'):
            pagina.reload()
            pagina.wait_for_load_state('load')
        for expressio in [] if eines else fer.get('avalua') or []:
            # Com escriure a la consola: una avaluació global veu les variables dels scripts.
            resultat = pagina.evaluate("""x => {
                try {
                    const r = (0, eval)(x);
                    if (typeof r === 'string') return {text: `'${r}'`};
                    if (Array.isArray(r)) return {text: `(${r.length}) ${JSON.stringify(r).replace(/,/g, ', ')}`};
                    if (r instanceof Element) return {text: r.outerHTML.replace(/\\s+/g, ' ')};
                    if (r instanceof NodeList) {
                        const noms = [...r].map(n => n.tagName.toLowerCase());
                        return {text: `NodeList(${r.length}) [${noms.join(', ')}]`};
                    }
                    return {text: String(r)};
                } catch (e) { return {text: `Uncaught ${e.name}: ${e.message}`, error: true}; }
            }""", expressio)
            consola.append({'tipus': 'entrada', 'text': expressio})
            consola.append({'tipus': 'error' if resultat.get('error') else 'resultat', 'text': resultat['text']})
        lottie = fer.get('fotogrames') and pagina.evaluate("""() => {
            // Les animacions de Lottie que s’estan reproduint: quants fotogrames de vídeo fa una volta.
            if (typeof lottie === 'undefined') return 0;
            const totes = lottie.getRegisteredAnimations().filter(a => !a.isPaused);
            return Math.max(0, ...totes.map(a => a.totalFrames / a.frameRate / a.playSpeed * 30));
        }""")
        if lottie:
            # Lottie es mou amb el seu rellotge: s’atura i es porta a cada instant amb goToAndStop.
            n = min(90, round(lottie)) + 1
            dades['fotogrames'] = []
            for k in range(n):
                pagina.evaluate(f"""() => new Promise(r => {{
                    for (const a of lottie.getRegisteredAnimations()) {{
                        if (a.isPaused && !a.capturant) continue;
                        a.capturant = true;
                        a.goToAndStop(Math.min({k} / 30 * a.frameRate * a.playSpeed, a.totalFrames - 1), true);
                    }}
                    requestAnimationFrame(() => requestAnimationFrame(r));
                }})""")
                cami = self.carpeta/f'{empremta}-{k:02d}.png'
                pagina.screenshot(path=str(cami))
                dades['fotogrames'].append(str(cami))
        elif fer.get('fotogrames'):
            # Les transicions es posen en pausa i es mouen a mà: així cada captura és un instant
            # exacte, encara que fer-la trigui més que un fotograma.
            final = pagina.evaluate("""() => {
                const totes = document.getAnimations();
                totes.forEach(a => { a.pause(); a.currentTime = 0; });
                // Una animació que es repeteix sempre es mostra una vegada.
                return Math.max(0, ...totes.map(a => {
                    const t = a.effect.getComputedTiming();
                    return isFinite(t.endTime) ? t.endTime : t.delay + t.duration;
                }));
            }""")
            n = min(90, round(final / 1000 * 30)) + 1 if final else 0
            dades['fotogrames'] = []
            for k in range(n):
                pagina.evaluate(f"""() => new Promise(r => {{
                    document.getAnimations().forEach(a => {{ a.currentTime = {final * k / max(1, n - 1)}; }});
                    requestAnimationFrame(() => requestAnimationFrame(r));
                }})""")
                cami = self.carpeta/f'{empremta}-{k:02d}.png'
                pagina.screenshot(path=str(cami))
                dades['fotogrames'].append(str(cami))
        if fer.get('inspecciona') and not eines:
            element = pagina.locator(fer['inspecciona']).first
            dades['caixa'] = {'caixa': caixa(element), 'estils': element.evaluate("""(e, propietats) => {
                const s = getComputedStyle(e), r = e.getBoundingClientRect();
                const valors = {};
                for (const p of propietats) valors[p] = s.getPropertyValue(p);
                return {etiqueta: e.tagName.toLowerCase(), amplada: Math.round(r.width * 100) / 100,
                        alcada: Math.round(r.height * 100) / 100, 'font-size': s.fontSize,
                        'font-weight': s.fontWeight, margin: s.margin, color: s.color, display: s.display,
                        padding: s.padding, border: s.borderWidth, propietats: valors};
            }""", fer.get('propietats') or [])}
        if fer.get('marca'):
            dades['caixes'] = [{'selector': sel, 'caixa': caixa(pagina.locator(sel).first)} for sel in fer['marca']]
        if fer.get('desplaça'):
            pagina.evaluate(f"window.scrollTo(0, {int(fer['desplaça'])})")
        # Les fonts web (Google Fonts, @font-face) arriben després de la càrrega.
        pagina.evaluate('document.fonts.ready.then(() => true)')
        if pagina.evaluate("!!document.querySelector('iframe, video, audio')"):
            # Un mapa incrustat o un vídeo carreguen coses després: s’espera que la xarxa calli,
            # que els vídeos tinguin imatge (sense la roda de càrrega) i que surtin els subtítols.
            try:
                pagina.wait_for_load_state('networkidle', timeout=10000)
            except Exception:
                pass
            pagina.evaluate("""() => Promise.all([...document.querySelectorAll('video, audio')].map(v =>
                new Promise(r => {
                    const llest = () => {
                        if (!v.textTracks.length) return r();
                        v.addEventListener('seeked', () => r(), {once: true});
                        v.currentTime = .1;
                    };
                    v.readyState >= 2 ? llest() : v.addEventListener('loadeddata', llest, {once: true});
                    setTimeout(r, 5000);
                })))""")
            pagina.wait_for_timeout(600)
        if fer.get('arbre') and not eines:
            dades['arbre'] = pagina.locator(fer['arbre']).first.aria_snapshot()
        url = pagina.url
        consulta = ''
        if '?' in url.split('#')[0]:
            url, consulta = url.split('?', 1)
            consulta = '?' + consulta.split('#')[0]
        ara = url.split('#')[0].removeprefix(arrel)
        ara = unquote(ara)
        # Com Chrome: sense <title>, la pestanya mostra el nom del fitxer.
        titol = pagina.title() or Path(ara).name
        icona = pagina.evaluate("document.querySelector('link[rel~=icon]')?.href || null")
        # Dos fotogrames abans de la foto: la primera captura després d’obrir Chrome a vegades
        # surt a mig pintar (repetida en mosaic).
        if fer.get('temps'):
            # Amb el rellotge aturat, requestAnimationFrame tampoc avança: s’espera de debò.
            pagina.wait_for_timeout(100)
        else:
            pagina.evaluate('new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))')
        if depurador:
            depurador[0].close()
        if eines and not dades.get('eines'):
            dades['eines'] = self._eines(pagina, fer, escala, mida[0], empremta)
        if dades.get('pausa'):
            # La foto és la de la pàgina aturada, i la consola, la d’aquell moment.
            del consola[dades['pausa'].pop('consola'):]
        elif eines and fer.get('inspecciona'):
            # L’element triat, ressaltat per Chrome com quan les eines el tenen triat: amb
            # l’etiqueta de la mida, els estils i l’accessibilitat. El ressaltat és d’aquesta
            # connexió, i la foto també s’hi fa.
            cdp = context.new_cdp_session(pagina)
            cdp.send('Emulation.setDeviceMetricsOverride', {'width': mida[0], 'height': mida[1],
                                                            'deviceScaleFactor': escala, 'mobile': False})
            for ordre in ('DOM.enable', 'Overlay.enable'):
                cdp.send(ordre)
            document = cdp.send('DOM.getDocument')['root']['nodeId']
            node = cdp.send('DOM.querySelector', {'nodeId': document, 'selector': fer['inspecciona']})['nodeId']
            cdp.send('Overlay.highlightNode', {'nodeId': node, 'highlightConfig': RESSALTAT})
            pagina.wait_for_timeout(150)
            imatge.write_bytes(base64.b64decode(cdp.send('Page.captureScreenshot', {'format': 'png'})['data']))
        else:
            pagina.screenshot(path=str(imatge))
        dades.update({'titol': titol, 'obre': ara + consulta + ('#' + pagina.url.split('#')[1] if '#' in pagina.url
                                                                 else ''), 'icona': None,
                      'mida': [round(mida[0] * escala), round(mida[1] * escala)]})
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
        dades['consola'] = consola
        info.write_text(json.dumps(dades, ensure_ascii=False), encoding='utf-8')
        return {**dades, 'imatge': imatge}

    def _eines(self, pagina, fer, escala, amplada, empremta):
        """Les eines del navegador de debò: la interfície de DevTools que porta Chrome, connectada a
        la pàgina i oberta en una altra pestanya, de la mida del panell de sota. Torna la captura."""
        context, eines = self._obre_eines(pagina, escala, amplada)
        panell = 'elements' if fer.get('inspecciona') or fer.get('arbre') else 'console'
        lateral = fer.get('lateral') or ('Accessibility' if fer.get('arbre') else None)
        eines.evaluate("""async ({panell, selector}) => {
            const Common = await import('/devtools/core/common/common.js');
            const SDK = await import('/devtools/core/sdk/sdk.js');
            const UI = await import('/devtools/ui/legacy/legacy.js');
            const objectius = SDK.TargetManager.TargetManager.instance();
            await UI.ViewManager.ViewManager.instance().showView(panell);
            if (selector) {
                const dom = objectius.primaryPageTarget().model(SDK.DOMModel.DOMModel);
                const doc = await dom.requestDocument();
                await Common.Revealer.reveal(dom.nodeForId(await dom.querySelector(doc.id, selector)));
            }
        }""", {'panell': panell, 'selector': fer.get('inspecciona') or fer.get('arbre')})
        eines.wait_for_timeout(500)
        if lateral:
            # Per la vista, i no per la pestanya: amb el panell estret, algunes queden amagades a ».
            eines.evaluate("""async vista => {
                const UI = await import('/devtools/ui/legacy/legacy.js');
                await UI.ViewManager.ViewManager.instance().showView(vista);
            }""", LATERALS[lateral])
            eines.wait_for_timeout(300)
            # La pestanya, des de dalt (Computed comença amb la caixa de l’element).
            eines.evaluate("""() => {
                const puja = arrel => arrel.querySelectorAll('*').forEach(e => {
                    if (e.shadowRoot) puja(e.shadowRoot);
                    if (e.scrollTop) e.scrollTop = 0;
                });
                puja(document);
            }""")
        if fer.get('arbre'):
            # A l’esquerra, l’arbre d’accessibilitat en lloc de l’HTML, amb l’element triat.
            eines.evaluate("""async () => {
                const El = await import('/devtools/panels/elements/elements.js');
                El.ElementsPanel.ElementsPanel.instance().toggleAccessibilityTree();
            }""")
            # L’arbre arriba a poc a poc, i el panell no avisa quan és complet.
            eines.wait_for_timeout(3000)
        if panell == 'console':
            indicador = eines.locator('#console-prompt .cm-content').first
            for expressio in fer.get('avalua') or []:
                indicador.click()
                indicador.press_sequentially(expressio)
                eines.keyboard.press('Enter')
                # Un element de la pàgina, com a resultat, es pinta una mica després.
                eines.wait_for_timeout(800)
            # Sense el cursor a la foto.
            indicador.evaluate('e => e.blur()')
        eines.mouse.move(0, 0)
        eines.wait_for_timeout(400)
        cami = self.carpeta/f'{empremta}-eines.png'
        eines.screenshot(path=str(cami))
        context.close()
        return str(cami)

    def _obre_eines(self, pagina, escala, amplada):
        """Obre DevTools en una pestanya a part, connectat a la pàgina, i espera que la trobi."""
        objectiu = pagina.context.new_cdp_session(pagina).send('Target.getTargetInfo')['targetInfo']['targetId']
        context = self._obre().new_context(viewport={'width': amplada, 'height': EINES}, locale='en-US',
                                           device_scale_factor=escala)
        eines = context.new_page()
        eines.goto(f'http://127.0.0.1:{self._port}/devtools/devtools_app.html'
                   f'?ws=127.0.0.1:{self._port}/devtools/page/{objectiu}')
        eines.evaluate("""async () => {
            const Common = await import('/devtools/core/common/common.js');
            const SDK = await import('/devtools/core/sdk/sdk.js');
            const objectius = SDK.TargetManager.TargetManager.instance();
            while (!objectius.primaryPageTarget()) await new Promise(r => setTimeout(r, 100));
            // El panell lateral a la dreta, encara que les eines siguin baixes.
            Common.Settings.Settings.instance().moduleSetting('sidebar-position').set('right');
        }""")
        return context, eines

    def _depurador(self, pagina, fer, escala, amplada):
        """Les eines al panell Sources, abans del clic: amb `atura: 'script.js:7'`, el punt d’aturada
        es posa com qui fa clic al número de la línia."""
        context, eines = self._obre_eines(pagina, escala, amplada)
        punt = fer['atura'].rsplit(':', 1) if isinstance(fer['atura'], str) else None
        eines.evaluate("""async punt => {
            const Common = await import('/devtools/core/common/common.js');
            const UI = await import('/devtools/ui/legacy/legacy.js');
            const Workspace = await import('/devtools/models/workspace/workspace.js');
            const Breakpoints = await import('/devtools/models/breakpoints/breakpoints.js');
            const Sources = await import('/devtools/panels/sources/sources.js');
            await UI.ViewManager.ViewManager.instance().showView('sources');
            // Sense la llista de fitxers: el codi i les variables hi caben millor.
            Sources.SourcesPanel.SourcesPanel.instance().toggleNavigatorSidebar();
            if (!punt) return;
            let fitxer = null;
            for (let k = 0; k < 50 && !fitxer; k++) {
                fitxer = Workspace.Workspace.WorkspaceImpl.instance().uiSourceCodes().find(
                    u => !u.url().startsWith('debugger:') && u.url().endsWith('/' + punt[0]));
                if (!fitxer) await new Promise(r => setTimeout(r, 100));
            }
            const linia = Number(punt[1]) - 1;
            await Common.Revealer.reveal(fitxer.uiLocation(linia, 0));
            await Breakpoints.BreakpointManager.BreakpointManager.instance().setBreakpoint(
                fitxer, linia, 0, '', true, false, Breakpoints.BreakpointManager.BreakpointOrigin.USER_ACTION);
        }""", punt)
        eines.wait_for_timeout(500)
        return context, eines

    @staticmethod
    def _aturat(eines):
        """Espera que el codi s’aturi (fins a 3 segons)."""
        for _ in range(60):
            if eines.evaluate("""async () => {
                const SDK = await import('/devtools/core/sdk/sdk.js');
                const objectiu = SDK.TargetManager.TargetManager.instance().primaryPageTarget();
                return objectiu.model(SDK.DebuggerModel.DebuggerModel).isPaused();
            }"""):
                return True
            eines.wait_for_timeout(50)
        return False

    def _foto_pausa(self, eines, empremta):
        """Les eines aturades: el codi a l’esquerra i, a la dreta, les variables (Scope), amb les
        del script obertes."""
        eines.wait_for_timeout(800)
        eines.get_by_role('treeitem', name='Script').first.click()
        eines.wait_for_timeout(400)
        eines.get_by_text('Scope', exact=True).first.evaluate("e => e.scrollIntoView({block: 'start'})")
        # Sense el contorn del focus que deixa el clic.
        eines.evaluate("""() => {
            let e = document.activeElement;
            while (e && e.shadowRoot && e.shadowRoot.activeElement) e = e.shadowRoot.activeElement;
            e?.blur();
        }""")
        eines.mouse.move(0, 0)
        eines.wait_for_timeout(400)
        cami = self.carpeta/f'{empremta}-eines.png'
        eines.screenshot(path=str(cami))
        return str(cami)

    @staticmethod
    def _pausa(cdp, ev, scripts):
        """On s’ha aturat el depurador i les variables de cada àmbit, com el panell Scope."""
        marc = ev['callFrames'][0]
        url = scripts.get(marc['location']['scriptId']) or marc.get('url') or ''
        ambits = []
        for ambit in marc['scopeChain']:
            if ambit['type'] not in ('local', 'block', 'closure', 'script'):
                continue
            props = cdp.send('Runtime.getProperties', {'objectId': ambit['object']['objectId'],
                                                       'ownProperties': True})['result']
            variables = []
            for v in props:
                valor = v.get('value', {})
                if valor.get('subtype') == 'null':
                    text = 'null'
                elif valor.get('type') == 'string':
                    text = f'"{valor["value"]}"'
                elif 'value' in valor and valor.get('type') != 'object':
                    text = json.dumps(valor['value'])
                else:
                    text = valor.get('description', valor.get('type', 'undefined'))
                variables.append([v['name'], text, valor.get('type')])
            ambits.append({'nom': ambit['type'].capitalize(), 'variables': variables})
        return {'fitxer': Path(unquote(url)).name, 'linia': marc['location']['lineNumber'] + 1, 'ambits': ambits}

    def valida(self, text):
        """Els missatges del validador del W3C (Nu Html Checker, el mateix programa, sense xarxa)."""
        clau = hashlib.sha1(text.encode()).hexdigest()[:12]
        desat = self.carpeta/f'valida-{clau}.json'
        if desat.exists():
            return json.loads(desat.read_text(encoding='utf-8'))
        import vnujar
        fitxer = self.carpeta/f'valida-{clau}.html'
        fitxer.write_text(text, encoding='utf-8')
        jar = Path(vnujar.__file__).parent/'vnu.jar'
        sortida = subprocess.run(['java', '-jar', str(jar), '--format', 'json', str(fitxer)], capture_output=True,
                                 text=True)
        missatges = [{'tipus': m['type'], 'linia': m.get('lastLine'), 'text': m['message']}
                     for m in json.loads(sortida.stderr or sortida.stdout or '{"messages": []}')['messages']]
        desat.write_text(json.dumps(missatges, ensure_ascii=False), encoding='utf-8')
        return missatges

    def tanca(self):
        if self._navegador is not None:
            self._navegador.close()
            self._pw.stop()
            self._chrome.terminate()
            self._chrome.wait()
            shutil.rmtree(self._perfil, ignore_errors=True)
            self._navegador = self._pw = None


# Les pestanyes de la dreta del panell Elements, pel nom que es veu.
LATERALS = {'Styles': 'styles', 'Computed': 'computed', 'Accessibility': 'accessibility.view'}

# Els colors amb què les eines ressalten l’element triat: contingut, farciment, vora i marge.
RESSALTAT = {'showInfo': True, 'showStyles': True, 'showAccessibilityInfo': True, 'colorFormat': 'hex',
             'contentColor': {'r': 111, 'g': 168, 'b': 220, 'a': .66},
             'paddingColor': {'r': 147, 'g': 196, 'b': 125, 'a': .55},
             'borderColor': {'r': 255, 'g': 229, 'b': 153, 'a': .66},
             'marginColor': {'r': 246, 'g': 178, 'b': 107, 'a': .66}}


class Silenciós(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        # El navegador demana una icona que la lliçó no té: sense contingut, i sense error a la consola.
        if self.path == '/favicon.ico' and not Path(self.directory, 'favicon.ico').exists():
            self.send_response(204)
            self.end_headers()
            return
        super().do_GET()
