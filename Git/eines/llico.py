#!/usr/bin/env python3
"""Produeix un vídeo de la sèrie de Git a partir de `NN-nom/llico.yaml` i `captura.json`.

Segueix la guia d’estil (README.md): capçalera amb sintonia, frase del punt de partida,
passos amb la seva pantalla, ordres que s’escriuen, s’expliquen per parts i s’executen,
l’esquema «Què passa» i el resum final. Cada moment dura el que dura la frase que el narra.

    python Git/eines/captura.py Git/04-tres-zones        # primer, les sortides reals
    python Git/eines/llico.py Git/04-tres-zones          # vídeo sense veu
    python Git/eines/llico.py Git/04-tres-zones --veu    # amb la veu d’Azure
    python Git/eines/llico.py Git/04-tres-zones --fotos  # només el full de contacte

Format de `llico.yaml`, com a Terminal, amb aquestes diferències:

    preparacio: [mkdir book-club, ...]   # ordres fora de càmera: el punt de partida
    estat: {vista: grafic}               # zones (per defecte) o grafic
    passos:
      - titol: ...
        accions:
          - ordre: git add books.txt     # la sortida i l’esquema surten de captura.json
            qui: guifre                  # l’altra persona, amb una terminal nova (fins al proper qui)
            parts: [[git add, prepara, Amb git add preparem el canvi.]]
            abans: {moviment: {flux: {de: carpeta, a: stage}}}   # en prémer Retorn (opcional)
            resultat: ...
          - edita: books.txt             # l’editor: el fitxer, amb les línies noves en verd
            linies: [Dune, Solaris, Kindred]
            diu: Afegim un llibre.
          - mira: books.txt              # el fitxer real a l’editor, sense canviar-lo; amb `diu`
          - fora: git push -q            # passa fora de càmera; amb `qui` i `diu` (opcionals)
          - ordre: git commit            # amb l’editor que Git obre: el que hi deixem i què es diu
            editor: [{linies: [Add a title], diu: ..., abans: ...}]   # `abans`: frase amb el text original
          - ordre: sudo apt install git  # amb `sortida`, no s’executa: es mostra la del guió
            sortida: [...]

Les accions `tecla` i `pantalla` funcionen com a Terminal (nano, less). Si el guió canvia,
cal tornar a capturar: una ordre que no coincideix amb la captura atura el vídeo.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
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
from motor.guions import plain as _plain  # noqa: E402
from motor.serie import spoken_number  # noqa: E402
from motor.tema import Tema  # noqa: E402
import capcalera  # noqa: E402
import vistes  # noqa: E402

CPS = 16          # caràcters per segon en escriure una ordre
LECTURA = 15      # caràcters per segon estimats quan no hi ha veu
PAUSA = .8        # silenci després de cada frase
MARQUES = ('moviment', 'ressalta', 'destaca', 'premuda')


def plain(text):
    """Text dels subtítols: «punt [[settings]]» es llegeix així però s’escriu «.settings»."""
    return _plain(re.sub(r'\b[Pp]unt \[\[([^\]]+)\]\]', r'.\1', text))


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


def aplica(e, canvis, t=0):
    for clau, valor in (canvis or {}).items():
        if valor is None:
            e.pop(clau, None)
        else:
            # Els paquets d’un flux nou surten en aquest instant.
            if isinstance(valor, dict) and isinstance(valor.get('flux'), dict) and 'des_de' not in valor['flux']:
                valor = {**valor, 'flux': {**valor['flux'], 'des_de': t}}
            e[clau] = valor


class Guio:
    """Construeix la línia de temps avançant un rellotge al ritme de la locució."""

    def __init__(self, tema, inicial, veu, captures):
        self.tema, self.e, self.linia, self.t, self.linies, self.veu = tema, inicial, Linia(durada=.7), 0, 0, veu
        self.captures = iter(captures)

    def captura(self, que):
        """La captura de la següent acció; si no és la que toca, el guió ha canviat."""
        c = next(self.captures, None)
        if not c or c['accio'] != que:
            raise ValueError(f'«{que}» no coincideix amb captura.json: torna a executar captura.py')
        return c

    def clau(self, opcions=None, estat=None, **canvis):
        aplica(self.e, estat, self.t)
        self.e.update(canvis)
        self.linia.clau(self.t, vistes.objectes(self.e, self.tema), **(opcions or {}))
        # Una línia editada canvia de cop només en aquesta clau; després es mou com les altres.
        self.e['terminal'] = [{**l, 'instant': False} if l.get('instant') else l
                              for l in self.e.get('terminal') or []]

    def diu(self, text, minim=2.4, **canvis):
        """Una frase de la veu: el moment dura el que dura la frase i una pausa."""
        self.clau(subtitol=plain(text), **canvis)
        self.t += max(minim, self.veu.diu(self.t + .2, text) + .2 + PAUSA)

    def _linia(self, **linia):
        self.linies += 1
        self.e['terminal'] = self.e.get('terminal', []) + [{'id': f'l{self.linies}', **linia}]

    def simbol(self):
        return self.e.get('prompt') or vistes.prompt(self.e.get('aqui', vistes.CASA), self.e.get('repo'),
                                                     self.e.get('qui', 'ermessenda'))

    def escriu(self, ordre, text=None, mostra=None, resposta=False):
        """Escriu l’ordre, amb el prompt de la carpeta actual, mentre la veu presenta què farem.
        Amb `resposta`, és la resposta a la pregunta de l’última línia (el «yes» d’ssh), i
        s’escriu al seu costat."""
        t0, inici = self.t, self.t + .3
        for marca in MARQUES:
            self.e.pop(marca, None)
        aplica(self.e, mostra, self.t)
        linies = self.e.get('terminal') or []
        if resposta:
            self.e['terminal'] = linies[:-1]
            self._linia(tipus='ordre', text=ordre, inici=inici, cps=CPS, simbol=linies[-1]['text'], resposta=True)
        else:
            if linies and linies[-1].get('buida') and not linies[-1]['text']:
                # El prompt buit que ja hi era és on escrivim.
                self.e['terminal'] = linies[:-1]
            self._linia(tipus='ordre', text=ordre, inici=inici, cps=CPS, simbol=self.simbol())
        self.clau(nota=None, **({'subtitol': plain(text)} if text else {}))
        parla = self.veu.diu(self.t + .2, text) + .2 + .5 if text else 0
        self.t = t0 + max(.3 + len(ordre) / CPS + .7, parla)

    def explica(self, part, nota, text):
        self.diu(text, nota={'part': part, 'text': nota})

    def executa(self, sortida, tipus='sortida', text=None, estat=None):
        self.clau(nota=None)
        self.t += .5
        for linia in sortida:
            linia = linia if isinstance(linia, dict) else {'text': str(linia)}
            for k, tros in enumerate(self.parteix(linia['text'], bool(linia.get('etiqueta')))):
                self._linia(tipus=linia.get('tipus', tipus), text=tros, etiqueta=None if k else linia.get('etiqueta'))
        if text:
            self.diu(text, estat=estat)
        else:
            self.clau(estat=estat)
            self.t += 1.5

    def parteix(self, text, etiqueta=False):
        """Com la terminal, una sortida massa llarga continua a la línia següent (per un espai, o
        just a la vora si és una sola paraula, com $PATH)."""
        font, ample = self.tema.font(vistes.SORTIDA, codi=True), vistes.TERMINAL[2] - 64 - (160 if etiqueta else 0)
        trossos = []
        while font.getlength(text) > ample:
            tall = max((i for i, ch in enumerate(text) if ch == ' ' and font.getlength(text[:i]) <= ample), default=0)
            if tall:
                trossos.append(text[:tall])
                text = text[tall + 1:]
            else:
                tall = max(i for i in range(1, len(text)) if font.getlength(text[:i]) <= ample)
                trossos.append(text[:tall])
                text = text[tall:]
        return trossos + [text]

    def pas(self, targeta, text, **canvis):
        """Pantalla de pas: es buida, mostra el pas i després hi torna tot (sense les marques)."""
        for marca in MARQUES:
            self.e.pop(marca, None)
        self.diu(text, minim=3.6, targeta=targeta, nota=None, **canvis)
        self.t += 1.0
        self.clau({'retard': .5, 'escalonat': .05, 'escalonat_max': .6}, targeta=None)
        self.t += 1.6

    def _edita(self, text=None, mes='', simbol=None):
        """Canvia l’última línia d’ordre: text nou de cop, o lletres que s’hi escriuen."""
        linies = self.e['terminal']
        i = max(k for k, l in enumerate(linies) if l['tipus'] == 'ordre')
        l = dict(linies[i], instant=True, buida=False)
        if text is not None:
            l['text'] = text
            l['inici'] = self.t - len(text) / CPS - .05
        if mes:
            l['inici'] = self.t - len(l['text']) / CPS
            l['text'] += mes
        if simbol:
            l['simbol'] = self.simbol() if simbol == 'prompt' else simbol
        self.e['terminal'] = linies[:i] + [l] + linies[i + 1:]
        return l

    def pantalla(self, linies):
        """Un programa a pantalla completa: la terminal mostra només el que hi dibuixa."""
        if getattr(self, 'abans_pantalla', None) is None:
            self.abans_pantalla = self.e.get('terminal') or []
        # Cada fila de la pantalla té un identificador fix: el que no canvia es queda quiet.
        self.pantalles = getattr(self, 'pantalles', 0) + (0 if self.e.get('terminal') is not self.abans_pantalla else 1)
        files = []
        # Les línies que s’escriuen van una darrere l’altra, i el cursor només és a l’última.
        linies = [l if isinstance(l, dict) else {'text': str(l)} for l in linies]
        escrites = [i for i, l in enumerate(linies) if l.get('tipus') == 'escriu']
        inici = self.t + .3
        for i, linia in enumerate(linies):
            id = f'p{self.pantalles}:{i}:{linia.get("tipus", "sortida")}'
            if linia.get('tipus') == 'escriu':
                files.append({'id': id, 'tipus': 'ordre', 'text': linia['text'], 'inici': inici, 'cps': CPS,
                              'simbol': '', 'cursor': i == escrites[-1]})
                inici += len(linia['text']) / CPS + .25
            else:
                files.append({'id': id, 'tipus': linia.get('tipus', 'sortida'), 'text': linia['text']})
        self.e['terminal'] = files

    def tecla(self, a):
        """Una tecla premuda damunt de la línia que estem escrivint."""
        self.e.pop('premuda', None)
        if a.get('mes'):
            self._edita(mes=a['mes'])
            self.clau(nota=None)
            self.t += len(a['mes']) / CPS + .4
        ordres = [l for l in self.e.get('terminal') or [] if l['tipus'] == 'ordre']
        l = self._edita(a.get('linia'), simbol=a.get('simbol')) if ordres else None
        if a['tecla'] and (a['tecla'] != 'Retorn' or a.get('mostra_tecla')):
            self.tecles = getattr(self, 'tecles', 0) + 1
            self.e['premuda'] = (a['tecla'], self.tecles)
        if a.get('neteja'):
            self.e['terminal'] = [l]
        if 'pantalla' in a:
            self.pantalla(a['pantalla'])
        if a.get('surt'):
            # En sortir del programa, la terminal torna a ser com era, amb un prompt nou.
            self.e['terminal'] = self.abans_pantalla
            self.abans_pantalla = None
            self._linia(tipus='ordre', text='', inici=self.t, cps=CPS, simbol=self.simbol(), buida=True)
        for linia in a.get('sortida', []):
            linia = linia if isinstance(linia, dict) else {'text': str(linia)}
            for k, tros in enumerate(self.parteix(linia['text'], bool(linia.get('etiqueta')))):
                self._linia(tipus=linia.get('tipus', 'sortida'), text=tros, etiqueta=None if k else linia.get('etiqueta'))
        if a.get('repeteix'):
            self._linia(tipus='ordre', text=l['text'], inici=self.t - len(l['text']) / CPS - .05, cps=CPS,
                        simbol=l['simbol'], instant=True)
        if a.get('prompt'):
            self._linia(tipus='ordre', text='', inici=self.t, cps=CPS, simbol=self.simbol(), buida=True)
        if a.get('diu'):
            self.diu(a['diu'], nota=None, estat=a.get('estat'))
        else:
            self.clau(nota=None, estat=a.get('estat'))
            self.t += a.get('espera', 1.4)

    def editor(self, nom, linies, noves, text):
        """L’editor a l’esquema: el fitxer, amb les línies noves en verd, mentre la veu ho explica."""
        self.clau(nota=None)
        self.diu(text, estat={'document': {'nom': nom, 'linies': linies, 'noves': noves}})

    def accio(self, a):
        if 'fora' not in a and a.get('qui') and a['qui'] != self.e.get('qui', 'ermessenda'):
            # Una altra persona: una altra terminal.
            c = self.captura(f'qui {a["qui"]}')
            self.e['qui'], self.e['terminal'] = a['qui'], []
            self.clau(estat={'repo': c['repo'], 'aqui': c['aqui']})
        if 'ordre' in a:
            self.escriu(a['ordre'], a.get('presenta'), a.get('mostra'))
            for part in a.get('parts', []):
                if len(part) != 3:
                    raise ValueError(f'«{a["ordre"]}»: cada part ha de tenir [part, nota, frase]; '
                                     f'posa entre cometes les frases amb comes: {part}')
                self.explica(*part)
            if a.get('abans'):
                self.clau(nota=None, estat=a['abans'])
            self.t += a.get('espera', 0)
            c = self.captura(a['ordre'])
            foto = {**(a.get('estat') or {}), 'repo': c['repo'], 'aqui': c['aqui']}
            for ed, obert in zip(a.get('editor', []), c.get('editors', [])):
                if ed.get('abans'):
                    self.editor(obert['nom'], obert['abans'], [], ed['abans'])
                self.editor(obert['nom'], ed['linies'], [], ed['diu'])
                self.clau(estat={'document': None})
            if 'pantalla' in a:
                self.clau(nota=None)
                self.t += .4
                self.pantalla(a['pantalla'])
                self.diu(a['resultat'], estat=foto) if a.get('resultat') else self.clau(estat=foto)
            else:
                self.executa(c['sortida'], 'sortida', a.get('resultat'), foto)
            if a.get('despres'):
                self.clau(estat=a['despres'])
                self.t += 1.4
        elif 'edita' in a:
            c = self.captura(f'edita {a["edita"]}')
            self.editor(a['edita'], a['linies'], c['noves'], a['diu'])
            self.clau(estat={**(a.get('estat') or {}), 'document': None, 'repo': c['repo'], 'aqui': c['aqui']})
            self.t += 1.2
        elif 'mira' in a:
            c = self.captura(f'mira {a["mira"]}')
            self.editor(a['mira'], c['linies'], [], a['diu'])
            self.clau(estat={'document': None})
            self.t += 1.2
        elif 'fora' in a:
            c = self.captura(f'fora {a["fora"]}')
            foto = {**(a.get('estat') or {}), 'repo': c['repo'], 'aqui': c['aqui']}
            self.diu(a['diu'], estat=foto) if a.get('diu') else self.clau(estat=foto)
        elif 'tecla' in a:
            self.tecla(a)
        elif 'diu' in a:
            if a.get('prompt'):
                # El prompt torna a aparèixer, buit i amb el cursor parpellejant.
                self._linia(tipus='ordre', text='', inici=self.t, cps=CPS, simbol=self.simbol(), buida=True)
            self.diu(a['diu'], estat=a.get('estat'))
        elif 'escriu' in a:
            self.escriu(a['escriu'], a.get('presenta'), a.get('mostra'), a.get('resposta', False))
            for part in a.get('parts', []):
                self.explica(*part)
        else:
            self.clau(estat=a.get('estat'))
            self.t += a.get('espera', 0)


def guio(carpeta, config, tema, veu):
    ll = yaml.safe_load((carpeta/'llico.yaml').read_text(encoding='utf-8'))
    numero, passos = int(carpeta.name[:2]), ll['passos']
    titol, subtitol = ll['capcalera']
    inicial = {'llico': (numero, ll['titol']), 'pas': (0, len(passos)), 'fets': 0}
    captura = json.loads((carpeta/'captura.json').read_text(encoding='utf-8'))
    g = Guio(tema, inicial, veu, captura['accions'])
    aplica(g.e, ll.get('estat'))
    aplica(g.e, {k: v for k, v in captura['inici'].items() if v is not None})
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
              pas=(n, len(passos)), fets=n - 1)
        for accio in pas['accions']:
            g.accio(accio)
        g.clau(fets=n, camera=None)
    final = g.t
    # Resum: les tres idees, una per frase, i l’acció de pràctica.
    # La pràctica pot dur un text per a la pantalla diferent del que es diu: {text, parlat}.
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
    linia, durada = guio(carpeta, config, tema, veu)
    pintor = Pintor(tema)
    pintor.tipus.update(vistes.tipus(pintor))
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
    parser.add_argument('cami', type=Path, help='Carpeta d’una lliçó (Git/04-tres-zones) o de la sèrie')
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
