#!/usr/bin/env python3
"""Produeix un vídeo de la sèrie de Web a partir de `NN-nom/llico.yaml`.

Segueix la guia d’estil de Docker i Terminal: capçalera amb sintonia, frase del punt de
partida, passos amb la seva pantalla, codi que s’escriu, s’explica per parts i després es
desa, i el resum final. Cada moment dura el que dura la frase que el narra. A l’esquerra, el
navegador mostra la captura real de Chrome de cada versió dels fitxers (captura.py).

    python "Desenvolupament Web/eines/llico.py" "Desenvolupament Web/03-estructura-html"          # vídeo sense veu
    python "Desenvolupament Web/eines/llico.py" "Desenvolupament Web/03-estructura-html" --veu    # amb la veu d’Azure
    python "Desenvolupament Web/eines/llico.py" "Desenvolupament Web/03-estructura-html" --fotos  # només el full de contacte

Format de `llico.yaml`:

    titol: ...
    capcalera: [títol, subtítol]
    fitxers: {index.html: ''}       # els fitxers del punt de partida (el primer és l’obert)
    recursos: {images/mountain.jpg: recursos/mountain.jpg}   # fitxers que no són text
    inici_parlat: ...
    passos:
      - titol: ...
        objectiu: ...
        parlat: "Pas u: ..."
        accions:
          - codi: |                 # el fitxer sencer tal com queda; s’escriuen les línies noves
              <h1>Hello!</h1>
            fitxer: index.html      # opcional: per defecte, el fitxer obert
            presenta: ...           # la frase mentre s’escriu
            parts: [[<h1>, obre, Aquesta etiqueta obre un títol.]]   # subratllat i bafarada
            resultat: ...           # en desar, el navegador es torna a carregar
            estat: {destaca: {lloc: pestanya, nota: el title}}       # en desar (opcional)
          - diu: ...
            estat: {ressalta: [6, 7]}
            # amb `estat: {dividit: index.html}` a la lliçó, l’HTML es queda a dalt de l’editor i el
            # CSS o el JS s’escriu a sota; `ressalta_dalt: [12]` ressalta línies de l’HTML, i una part
            # que és un selector (.sale, #best, li) ressalta sola les línies que tria
          - codi: ...
            fitxer: styles.css      # un fitxer nou: surt a l’explorador i en una pestanya
            navegador: {clic: a}    # en desar, es fa clic a l’element (selector CSS)
          - navegador: {clic: a}    # només al navegador; també {mobil: true} o {obre: about.html}
            # omple: [[input, Ada]] escriu en camps; passa: a (el ratolí a sobre); marca: [header, main]
            # (vores amb el nom); inspector: {selector: h1, linia: 7, estil: 'color: tomato;'} (eines,
            # amb `propietats: [padding, border]` per triar què surt a Computed); prem: [Tab] (teclat);
            # apreta: button (:active); selecciona: p; arbre: body (accessibilitat); fosc: true;
            # desplaça: 300 (la pàgina baixa); fotogrames: true (la transició, fotograma a fotograma);
            # costat: true (escriptori i telèfon de costat)
          - valida: true            # passa el fitxer pel validador; amb `codi`, en lloc de desar
            presenta: ...           # abans del clic
            resultat: ...
          - obre: styles.css        # canvia el fitxer obert a l’editor
          - ordre: python3 -m http.server   # a la terminal de sota (cal `estat: {terminal: []}`)
            presenta: ...
            parts: [...]
            sortida: [línia, ...]
            resultat: ...
          - sortida: [línia, ...]   # el que escriu a la terminal un programa que ja és en marxa
            resultat: ...
    resum: [idea, idea, idea]
    practica: ...

Les línies que no canvien (encara que canviï el sagnat) es queden on són; les noves
s’escriuen una darrere l’altra, i les que desapareixen s’esvaeixen. Cada acció nova treu les
marques de l’anterior (`nota`, `ressalta`, `destaca`).
"""
import argparse
import difflib
import hashlib
from pathlib import Path
import subprocess
import sys

import yaml
from PIL import Image

ARREL = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ARREL))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from motor.animacio import Linia, Pintor, renderitza  # noqa: E402
from motor import apren  # noqa: E402
from motor.guions import Language  # noqa: E402
from motor.guions import plain  # noqa: E402
from motor.serie import spoken_number  # noqa: E402
from motor.tema import Tema  # noqa: E402
import capcalera  # noqa: E402
from captura import Captures  # noqa: E402
import vistes  # noqa: E402

CPS = 18          # caràcters per segon en escriure codi
LECTURA = 15      # caràcters per segon estimats quan no hi ha veu
PAUSA = .8        # silenci després de cada frase
MARQUES = ('nota', 'ressalta', 'ressalta_dalt', 'destaca', 'nota_adreca')
MIDA_PAGINA = (round(vistes.PAGINA[2] / 1.5), round(vistes.PAGINA[3] / 1.5))   # en píxels CSS


class Veu:
    """Locució de cada frase amb Azure; torna quant dura i recorda on comença."""

    def __init__(self, config, carpeta, activa):
        veu = config['veu']
        self.idioma, self.carpeta, self.activa, self.clips = Language(config), carpeta, activa, []
        self.config = {'voice': veu['nom'], 'language_rates': veu['velocitats'],
                       'language_switch_pause_ms': veu['pausa_canvi_idioma_ms'],
                       'speech_endpoint': veu.get('endpoint')}

    def diu(self, t, text):
        if not self.activa:
            return len(plain(text)) / LECTURA
        from motor.veu import synthesize
        narracio, segments = self.idioma.segments(text)
        escena = {'id': 'v' + hashlib.sha1(narracio.encode()).hexdigest()[:12], 'narration': narracio,
                  'segments': segments}
        wav, paraules = synthesize(escena, self.config, self.carpeta)
        self.clips.append((t, wav))
        return paraules[-1]['end'] + .1


class Guio:
    """Construeix la línia de temps avançant un rellotge al ritme de la locució."""

    def __init__(self, tema, inicial, veu, captures):
        self.tema, self.e, self.veu, self.captures = tema, inicial, veu, captures
        self.linia, self.t, self.linies, self.recursos = Linia(durada=.7), 0, 0, {}

    def clau(self, opcions=None, estat=None, **canvis):
        for clau, valor in (estat or {}).items():
            if valor is None:
                self.e.pop(clau, None)
            else:
                self.e[clau] = valor
        self.e.update(canvis)
        self.linia.clau(self.t, vistes.objectes(self.e, self.tema), **(opcions or {}))
        # Una línia que ha canviat de sagnat salta de cop només en aquesta clau.
        self.e['fitxers'] = {nom: [{**l, 'instant': False} for l in linies]
                             for nom, linies in self.e['fitxers'].items()}

    def diu(self, text, minim=2.4, **canvis):
        """Una frase de la veu: el moment dura el que dura la frase i una pausa."""
        self.clau(subtitol=plain(text), **canvis)
        self.t += max(minim, self.veu.diu(self.t + .2, text) + .2 + PAUSA)

    def neteja(self):
        for marca in MARQUES:
            self.e.pop(marca, None)

    def text(self, nom):
        return ''.join(l['text'] + '\n' for l in self.e['fitxers'][nom])

    def carrega(self, **fer):
        """El navegador torna a carregar la pàgina amb els fitxers tal com són ara. `fer` és el que
        es fa a la pàgina abans de capturar-la (vegeu captura.py): amb `clic`, primer es veu on es
        fa clic i després on porta."""
        fitxers = {nom: self.text(nom) for nom in self.e['fitxers']}
        fer = {k: v for k, v in fer.items() if v}
        if self.e.get('marca'):
            fer['marca'] = self.e['marca']
        if self.e.get('inspector'):
            fer['inspecciona'] = self.e['inspector']['selector']
            # Les eines de debò: l’estil va a element.style, i `lateral` tria la pestanya de la dreta.
            for clau in ('estil', 'lateral'):
                if self.e['inspector'].get(clau):
                    fer[clau] = self.e['inspector'][clau]
        for clau in ('arbre', 'fosc', 'consola'):
            if self.e.get(clau):
                fer[clau] = self.e[clau]
        p = self.captures.pagina(fitxers, MIDA_PAGINA, obre=self.e.get('obre', 'index.html'),
                                 mobil=self.e.get('mobil', False), servidor=self.e.get('servidor', False),
                                 recursos=self.recursos, **fer)
        if fer.get('clic') or fer.get('apreta'):
            self.e['pagina'] = {**self.e['pagina'], 'punt': p['punt'], 'clic_t': self.t}
            self.clau()
            self.t += .7
        if p.get('nova_pestanya'):
            self.e['pestanya_anterior'] = self.e['pagina'].get('titol')
        self.e['obre'] = p['obre'].split('#')[0].split('?')[0]
        for cami in p.get('fotogrames') or []:
            # Una transició: cada captura dura un fotograma del vídeo.
            self.e['pagina'] = {**p, 'imatge': Path(cami), 'id': Path(cami).stem, 'durada': 0}
            self.clau()
            self.t += 1 / 30
        self.e['pagina'] = {**p, 'id': p['imatge'].stem, 'mobil': self.e.get('mobil', False),
                            **({'durada': 0} if p.get('fotogrames') else {})}
        if self.e.get('costat'):
            # Escriptori i telèfon de costat: la mateixa pàgina en dues amplades.
            t = self.captures.pagina(fitxers, MIDA_PAGINA, obre=self.e.get('obre', 'index.html'), mobil=True,
                                     servidor=self.e.get('servidor', False), recursos=self.recursos)
            self.e['pagina']['costat'] = {'imatge': str(t['imatge']), 'mida': t['mida'], 'id': t['imatge'].stem}
        self.e['modificat'] = False

    def valida(self):
        """Passa el fitxer obert pel validador i en mostra els missatges, amb les línies marcades."""
        missatges = self.captures.valida(self.text(self.e['actiu']))
        self.e['validacio'] = {'missatges': missatges}
        self.e['errors'] = sorted({m['linia'] for m in missatges if m.get('linia')})
        if 'tornada' not in self.e:
            self.e['tornada'] = self.e.get('adreca')
        self.e['adreca'] = 'validator.w3.org/nu'
        self.e['modificat'] = False

    def escriu(self, nom, codi, text=None, pega=False):
        """Canvia el fitxer pel codi nou: les línies noves s’escriuen una darrere l’altra mentre
        la veu presenta què farem. Amb `pega`, surten totes de cop, com un text enganxat."""
        self.neteja()
        self.e['actiu'] = nom
        if nom not in self.e['fitxers']:
            # Un fitxer nou: surt a l’explorador (en ambre) i en una pestanya.
            self.e['nous'] = [nom]
            if 'obert' in self.e:
                self.e['obert'] = self.e['obert'] + [nom]
        abans = self.e['fitxers'].get(nom, [])
        nou = codi.rstrip('\n').split('\n') if codi.strip() else []
        # Es comparen sense el sagnat: una línia que només es desplaça no s’ha de tornar a escriure.
        parells = difflib.SequenceMatcher(None, [l['text'].strip() for l in abans], [l.strip() for l in nou],
                                          autojunk=False)
        linies, inici, escrites = [], self.t + .4, 0
        for operacio, a0, a1, b0, b1 in parells.get_opcodes():
            if operacio == 'equal':
                for vella, text_nou in zip(abans[a0:a1], nou[b0:b1]):
                    canvi = {'text': text_nou, 'instant': True} if vella['text'] != text_nou else {}
                    linies.append({**vella, **canvi, 'cursor': False})
                continue
            for text_nou in nou[b0:b1]:
                self.linies += 1
                if pega:
                    linies.append({'id': f'l{self.linies}', 'text': text_nou})
                    continue
                linies.append({'id': f'l{self.linies}', 'text': text_nou, 'inici': inici, 'cps': CPS})
                inici += len(text_nou.strip()) / CPS + .25
                escrites += 1
        escrits = [l for l in linies if l.get('inici') is not None and l['inici'] >= self.t]
        if escrits:
            escrits[-1]['cursor'] = True
        self.e['fitxers'] = {**self.e['fitxers'], nom: linies}
        self.e['modificat'] = True
        self.clau(nota=None, **({'subtitol': plain(text)} if text else {}))
        parla = self.veu.diu(self.t + .2, text) + .2 + .5 if text else 0
        self.t = max(inici + .5, self.t + parla)

    def pas(self, targeta, text, **canvis):
        """Pantalla de pas: es buida, mostra el pas i després hi torna tot (sense les marques)."""
        self.neteja()
        self.diu(text, minim=3.6, targeta=targeta, **canvis)
        self.t += 1.0
        self.clau({'retard': .5, 'escalonat': .05, 'escalonat_max': .6}, targeta=None)
        self.t += 1.6

    def ordre(self, a):
        """Una ordre a la terminal de sota: s’escriu, s’explica per parts i en surt el resultat."""
        self.neteja()
        terminal = list(self.e.get('terminal') or [])
        if 'ordre' not in a:
            # Només sortida: el que escriu un programa que ja és en marxa (el registre del servidor).
            for linia in a['sortida']:
                self.linies += 1
                terminal.append({'id': f't{self.linies}', 'tipus': 'sortida', 'text': linia})
            self.e['terminal'] = terminal
            return
        # Una ordre llarga es parteix amb \ al final de la línia, i les següents porten el «>» de la shell.
        inici = self.t + .3
        for k, linia in enumerate(a['ordre'].rstrip('\n').split('\n')):
            self.linies += 1
            terminal.append({'id': f't{self.linies}', 'tipus': 'ordre', 'text': linia, 'inici': inici, 'cps': 16,
                             **({'simbol': '>'} if k else {})})
            inici += len(linia) / 16 + .2
        self.e['terminal'] = terminal
        self.clau(**({'subtitol': plain(a['presenta'])} if a.get('presenta') else {}))
        parla = self.veu.diu(self.t + .2, a['presenta']) + .2 + .5 if a.get('presenta') else 0
        self.t += max(inici - self.t + .5, parla)
        for part in a.get('parts', []):
            self.diu(part[2], nota={'part': part[0], 'text': part[1], 'terminal': True})
        self.neteja()
        for linia in a.get('sortida', []):
            self.linies += 1
            terminal.append({'id': f't{self.linies}', 'tipus': 'sortida', 'text': linia})
        self.e['terminal'] = list(terminal)

    def accio(self, a):
        navegador = a.get('navegador') or {}
        # Es queden: la vista de telèfon, la pàgina oberta, les seccions marcades i les eines.
        for clau in ('mobil', 'obre', 'marca', 'inspector', 'arbre', 'fosc', 'costat', 'consola'):
            if clau in navegador:
                if navegador[clau] is None:
                    self.e.pop(clau, None)
                else:
                    self.e[clau] = navegador[clau]
        fer = {k: navegador.get(k) for k in ('clic', 'omple', 'passa', 'prem', 'selecciona', 'apreta', 'desplaça',
                                             'fotogrames', 'avalua', 'focus', 'temps', 'recarrega', 'atura')}
        if 'codi' in a:
            self.escriu(a.get('fitxer', self.e['actiu']), a['codi'], a.get('presenta'), a.get('pega', False))
            for part in a.get('parts', []):
                if len(part) != 3:
                    raise ValueError(f'Cada part ha de tenir [part, nota, frase]; posa entre cometes les frases '
                                     f'amb comes: {part}')
                self.diu(part[2], nota={'part': part[0], 'text': part[1]})
            # Desem: el punt de la pestanya desapareix i el navegador es torna a carregar (o, si
            # som al validador, es torna a validar).
            self.neteja()
            if a.get('valida'):
                self.valida()
            elif a.get('desa', True):
                self.carrega(**fer)
        elif 'valida' in a:
            self.neteja()
            if a.get('presenta'):
                self.diu(a['presenta'])
            self.valida()
        elif 'ordre' in a or 'sortida' in a:
            self.ordre(a)
        elif 'obre' in a:
            # Canvia el fitxer obert a l’editor.
            self.neteja()
            self.e['actiu'] = a['obre']
        elif 'navegador' in a:
            # Al navegador: un clic, escriure en un camp, canviar de pàgina, el telèfon, les eines...
            self.neteja()
            # En sortir del validador, la barra torna a dir l’adreça de la pàgina.
            if self.e.pop('validacio', None) is not None:
                self.e['adreca'] = self.e.pop('tornada', None)
            self.e.pop('errors', None)
            if a.get('presenta'):
                self.diu(a['presenta'], estat=a.get('abans'))
            self.carrega(**fer)
        if any(k in a for k in ('codi', 'valida', 'ordre', 'sortida', 'obre', 'navegador')):
            if a.get('resultat'):
                self.diu(a['resultat'], estat=a.get('estat'))
            else:
                self.clau(estat=a.get('estat'))
                self.t += 1.6
        elif 'diu' in a:
            self.neteja()
            self.diu(a['diu'], estat=a.get('estat'))
        else:
            self.clau(estat=a.get('estat'))
            self.t += a.get('espera', 0)


def guio(carpeta, config, tema, veu, captures):
    ll = yaml.safe_load((carpeta/'llico.yaml').read_text(encoding='utf-8'))
    numero, passos = int(carpeta.name[:2]), ll['passos']
    titol, subtitol = ll['capcalera']
    fitxers = {nom: [{'id': f'{nom}:{i}', 'text': l} for i, l in enumerate((text or '').rstrip('\n').split('\n'))
                     if text] for nom, text in ll['fitxers'].items()}
    inicial = {'llico': (numero, ll['titol']), 'pas': (0, len(passos)), 'fitxers': fitxers,
               'actiu': next(iter(fitxers), None), **(ll.get('estat') or {})}
    g = Guio(tema, inicial, veu, captures)
    # Fitxers que no són text (imatges): a la carpeta `recursos/` de la lliçó.
    g.recursos = {nom: str(carpeta/origen) for nom, origen in (ll.get('recursos') or {}).items()}
    g.e['recursos'] = list(g.recursos)
    if g.e.get('actiu'):
        g.carrega()
    for t, objectes, opcions in capcalera.targeta(tema, numero, titol, subtitol):
        g.linia.clau(t, objectes, **opcions)
    # Després de la sintonia, la veu anuncia la lliçó i la targeta es manté.
    g.t = capcalera.DURADA
    presentacio = f'{spoken_number(numero)}. {ll.get("presentacio", ll["titol"])}.'
    g.linia.clau(g.t, list(g.linia.claus[-1]['objectes'].values())
                 + [o for o in vistes.objectes({**g.e, 'subtitol': plain(presentacio)}, tema)
                    if o['id'].startswith('subtitol')])
    g.t += max(2.2, veu.diu(g.t + .15, presentacio) + .15 + .7)
    g.e['progres'] = (g.t, None)    # el final es coneix en acabar el guió
    apren.narra(g, ll, plain)
    g.clau()
    g.t += .9
    g.diu(ll['inici_parlat'])
    for n, pas in enumerate(passos, 1):
        g.pas({'n': n, 'total': len(passos), 'titol': pas['titol'], 'objectiu': pas['objectiu']}, pas['parlat'],
              pas=(n, len(passos)))
        for accio in pas['accions']:
            g.accio(accio)
        g.neteja()
        g.clau()
    final = g.t
    practica = ll['practica'] if isinstance(ll['practica'], dict) else {'text': ll['practica'],
                                                                         'parlat': ll['practica']}
    resum = {'idees': [plain(i) for i in ll['resum']], 'practica': plain(practica['text']), 'visibles': 0}
    g.diu('En resum.', minim=1.6, resum=resum)
    for k, idea in enumerate(ll['resum'], 1):
        g.diu(idea, resum={**resum, 'visibles': k})
    g.diu(f'Per practicar: {practica["parlat"]}', resum={**resum, 'visibles': 4})
    g.t += 1.5
    for clau in g.linia.claus:
        if 'progres' in clau['objectes']:
            clau['objectes']['progres']['final'] = final
    return g.linia, g.t


def produeix(carpeta, config, tema, args):
    carpeta = carpeta.resolve()
    sortida, build = carpeta/'output', carpeta/'build'
    sortida.mkdir(exist_ok=True)
    build.mkdir(exist_ok=True)
    veu = Veu(config, carpeta/'audio', args.veu)
    captures = Captures(build)
    try:
        linia, durada = guio(carpeta, config, tema, veu, captures)
    finally:
        captures.tanca()
    pintor = Pintor(tema)
    pintor.tipus.update(vistes.tipus(pintor))
    pintor.tipus.update(capcalera.tipus(pintor))
    moments = [capcalera.DURADA * .6] + [durada * k / 11 for k in range(1, 11)] + [durada - .5]
    if args.fotos:
        captures = {t: pintor.fotograma(linia.en(t), t) for t in moments}
    else:
        muda, sintonia = build/'sense-audio.mp4', build/'sintonia.wav'
        captures = renderitza(linia, pintor, durada, config['fps'], muda, moments)
        capcalera.genera_sintonia(build/'sintonia-original.wav')
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', build/'sintonia-original.wav', '-af',
                        'loudnorm=I=-18:TP=-2:LRA=7', '-ar', '48000', '-ac', '2', sintonia], check=True)
        # Sintonia i frases, cadascuna al seu instant, en una sola pista.
        entrades, filtres = ['-i', sintonia], []
        for i, (t, wav) in enumerate(veu.clips, start=1):
            entrades += ['-i', wav]
            filtres.append(f'[{i}:a]adelay={round(t * 1000)}:all=1[v{i}]')
        mescla = ''.join(f'[v{i}]' for i in range(1, len(veu.clips) + 1))
        filtres.append(f'[0:a]{mescla}amix=inputs={len(veu.clips) + 1}:normalize=0:dropout_transition=0,'
                       f'apad,atrim=duration={durada}[a]')
        pista = build/'pista.wav'
        subprocess.run(['ffmpeg', '-y', '-v', 'error', *entrades, '-filter_complex', ';'.join(filtres),
                        '-map', '[a]', '-ar', '48000', '-c:a', 'pcm_s16le', pista], check=True)
        videos = carpeta.parent/config.get('videos', 'output')
        videos.mkdir(exist_ok=True)
        video = videos/f'{carpeta.name}.mp4'
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', muda, '-i', pista, '-map', '0:v', '-map', '1:a',
                        '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart',
                        video], check=True)
        print(f'{video} ({durada // 60:.0f} min {durada % 60:02.0f} s, {"amb" if args.veu else "sense"} veu)')
    # Miniatura de YouTube: la targeta del títol, completa i encara sense subtítols.
    miniatura = pintor.fotograma(linia.en(capcalera.DURADA - .05), capcalera.DURADA - .05)
    miniatura.convert('RGB').resize((1280, 720), Image.LANCZOS).save(sortida/'miniatura.jpg', quality=92)
    w, h = 960, 540
    full = Image.new('RGB', (2 * w, (len(captures) + 1) // 2 * h), 'black')
    for i, im in enumerate(captures.values()):
        full.paste(im.resize((w, h), Image.LANCZOS), ((i % 2) * w, (i // 2) * h))
    full.save(sortida/'full-de-contacte.jpg', quality=88)
    print(f'Full de contacte: {sortida/"full-de-contacte.jpg"}')


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('cami', type=Path, help='Carpeta d’una lliçó (Desenvolupament Web/03-estructura-html) o de la sèrie')
    parser.add_argument('--veu', action='store_true', help='Genera la locució amb Azure')
    parser.add_argument('--fotos', action='store_true', help='Només el full de contacte, sense vídeo')
    args = parser.parse_args()
    serie = args.cami if (args.cami/'serie.yaml').exists() else args.cami.parent
    config = yaml.safe_load((serie/'serie.yaml').read_text(encoding='utf-8'))
    tema = Tema.de_serie(config)
    llicons = sorted(serie.glob('[0-9][0-9]-*/llico.yaml')) if args.cami == serie else [args.cami/'llico.yaml']
    for fitxer in llicons:
        print(f'— {fitxer.parent.name}', flush=True)
        produeix(fitxer.parent, config, tema, args)


if __name__ == '__main__':
    main()
