#!/usr/bin/env python3
"""Produeix un vídeo de la sèrie de Xarxes a partir de `NN-nom/llico.yaml`.

És el compilador de la sèrie d’SSH (vegeu-ne el format a SSH/eines/llico.py), amb aquestes
diferències:

- Cada màquina del laboratori té la seva terminal: el prompt és «ermessenda@laptop:~$» al
  laptop i «root@server:~#» a la resta. `sessio: 2` parteix la terminal i la de sota comença
  al laptop; amb `abans: {maquina: server}` passa a ser la del server.
- `paquets` (a `estat`) surten en l’instant de la clau: cada un fa el camí una vegada, salt a
  salt (vegeu vistes.py). L’esquema és el mapa de la xarxa, amb zones, interfícies i la taula
  de rutes.
- La barra de progrés va per passos: el tros de cada pas s’omple quan s’acaba.
- `entra: server` comença a la terminal de l’ordinador i hi escriu «docker compose exec server
  bash»; després la terminal passa a ser la del server, amb el seu color. Cada terminal que
  s’obre comença així.

    python Xarxes/eines/llico.py Xarxes/08-dues-xarxes          # vídeo sense veu
    python Xarxes/eines/llico.py Xarxes/08-dues-xarxes --veu    # amb la veu d’Azure
    python Xarxes/eines/llico.py Xarxes/08-dues-xarxes --fotos  # només el full de contacte
    python Xarxes/eines/llico.py Xarxes/08-dues-xarxes --revisio  # sense veu, a output/revisio
"""
import argparse
import hashlib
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
MARQUES = ('destaca', 'premuda', 'paquets', 'quadre', 'sequencia', 'rajoles')
SESSIO = ('terminal', 'maquina', 'prompt', 'carpeta')   # el que té cada terminal quan n’hi ha dues


def plain(text):
    """Text dels subtítols: «punt [[settings]]» es llegeix així però s’escriu «.settings». Les
    opcions ja s’escriuen com es teclegen (`-v`); la veu les diu en català (`opcions_parlades`)."""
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
            # Els paquets nous surten en aquest instant.
            if clau == 'paquets':
                valor = [m if 'des_de' in m else {**m, 'des_de': t} for m in valor]
            # L’editor es pot canviar a trossos: sense `linies`, només canvia el que s’hi diu.
            if clau == 'editor' and 'linies' not in valor and e.get('editor'):
                valor = {k: v for k, v in {**e['editor'], **valor}.items() if v is not None}
            # La seqüència també: `visibles` en mostra més, i cada fletxa recorda quan surt.
            if clau == 'sequencia':
                valor = {**e['sequencia'], **valor} if 'parts' not in valor else valor
                surten = list(valor.get('surten', []))
                while len(surten) < valor['visibles']:
                    surten.append(t + valor.get('ritme', .9) * (len(surten) - len(valor.get('surten', []))))
                valor['surten'] = surten
            e[clau] = valor


class Guio:
    """Construeix la línia de temps avançant un rellotge al ritme de la locució."""

    def __init__(self, tema, inicial, veu):
        self.tema, self.e, self.linia, self.t, self.linies, self.veu = tema, inicial, Linia(durada=.7), 0, 0, veu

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
        linia = {'maquina': self.e.get('maquina', 'laptop'), **linia}
        # El cursor només és a l’última ordre: les anteriors el perden.
        anteriors = [{**l, 'cursor': False} if l.get('cursor') else l for l in self.e.get('terminal', [])]
        self.e['terminal'] = anteriors + [{'id': f'l{self.linies}', **linia}]

    def simbol(self):
        return vistes.prompt(self.e)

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
            # Una ordre en diverses línies: cada una s’escriu després de l’anterior, amb «>».
            for k, tros in enumerate([ordre] if isinstance(ordre, str) else ordre):
                self._linia(tipus='ordre', text=tros, inici=inici, cps=CPS, simbol=self.simbol() if k == 0 else '>',
                            cursor=False)
                inici += len(tros) / CPS + .35
            self.e['terminal'][-1]['cursor'] = True
        self.clau(nota=None, **({'subtitol': plain(text)} if text else {}))
        parla = self.veu.diu(self.t + .2, text) + .2 + .5 if text else 0
        self.t = t0 + max(inici - t0 + .7, parla)

    def explica(self, part, nota, text, estat=None):
        """Una part de l’ordre: subratllat, bafarada i la frase. Amb `estat`, també canvia el mapa."""
        self.diu(text, nota={'part': part, 'text': nota}, estat=estat)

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
        just a la vora si la paraula és llarga, com $PATH o una clau pública)."""
        font, ample = self.tema.font(vistes.SORTIDA_MIN, codi=True), vistes.TERMINAL[2] - 64 - (160 if etiqueta else 0)
        trossos = []
        while font.getlength(text) > ample:
            tall = max((i for i, ch in enumerate(text) if ch == ' ' and font.getlength(text[:i]) <= ample), default=0)
            if tall and font.getlength(text[:tall]) > ample * .6:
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
        aplica(self.e, a.get('abans'), self.t)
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

    def sessio(self, n):
        """Canvia la terminal on escrivim. La primera vegada que es demana la 2, la terminal es parteix
        i la nova surt a sota, al laptop; `sessio: 0` la torna a ajuntar i deixa només la 1."""
        if n == 0:
            if self.e.get('sessio', 1) == 2:
                self.sessio(1)
            self.e.pop('altra', None)
            self.e.pop('sessio', None)
            return
        if self.e.get('sessio', 1) == n:
            return
        for marca in MARQUES:
            self.e.pop(marca, None)
        altra = self.e.get('altra', {'maquina': 'laptop', 'terminal': []})
        self.e['altra'] = {k: self.e[k] for k in SESSIO if k in self.e}
        for k in SESSIO:
            self.e.pop(k, None)
        self.e.update(altra)
        self.e['sessio'] = n

    def entra(self, maquina, text=None):
        """De la terminal de l’ordinador a una màquina del laboratori, amb docker compose exec. La
        terminal canvia de color i d’etiqueta; les línies d’abans s’hi queden, amb el seu color."""
        # Si el mapa estava apropat, primer s’allunya: l’ordre s’ha de veure sencera.
        if self.e.pop('camera', None):
            self.clau(nota=None)
            self.t += 1
        self.e['maquina'] = 'ordinador'
        self.e.pop('prompt', None)
        self.escriu(f'docker compose exec {maquina} bash', text or
                    f'Entrem al {maquina}. Des del nostre ordinador, ho fem amb docker compose exec.')
        self.clau(nota=None)
        self.t += 1.2
        self.e['maquina'] = maquina
        self._linia(tipus='ordre', text='', inici=self.t, cps=CPS, simbol=self.simbol(), buida=True)
        self.clau(nota=None)
        self.t += 1.8

    def accio(self, a):
        if 'sessio' in a:
            self.sessio(a['sessio'])
        if 'entra' in a:
            aplica(self.e, a.get('abans'), self.t)
            self.entra(a['entra'], a.get('presenta'))
        elif 'ordre' in a:
            self.escriu(a['ordre'], a.get('presenta'), a.get('mostra'))
            for part in a.get('parts', []):
                if len(part) not in (3, 4):
                    raise ValueError(f'«{a["ordre"]}»: cada part ha de tenir [part, nota, frase] (i, si cal, estat); '
                                     f'posa entre cometes les frases amb comes: {part}')
                self.explica(*part)
            if a.get('abans'):
                self.clau(nota=None, estat=a['abans'])
            self.t += a.get('espera', 0)
            if 'pantalla' in a:
                self.clau(nota=None)
                self.t += .4
                self.pantalla(a['pantalla'])
                self.diu(a['resultat'], estat=a.get('estat')) if a.get('resultat') else self.clau(estat=a.get('estat'))
            else:
                self.executa(a.get('sortida', []), a.get('tipus', 'sortida'), a.get('resultat'), a.get('estat'))
            if a.get('despres'):
                self.clau(estat=a['despres'])
                self.t += 1.4
        elif 'tecla' in a:
            self.tecla(a)
        elif 'diu' in a:
            # `abans` canvia l’estat abans del prompt (en entrar al servidor, el prompt ja és el seu).
            aplica(self.e, a.get('abans'), self.t)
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
    g = Guio(tema, inicial, veu)
    aplica(g.e, ll.get('estat'))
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
    # Els capítols de YouTube: cada pas i el resum, des de l’instant en què comencen.
    g.linia.capitols = [(0.0, 'Capçalera i presentació')]
    for n, pas in enumerate(passos, 1):
        g.linia.capitols.append((g.t, pas['titol']))
        g.pas({'n': n, 'total': len(passos), 'titol': pas['titol'], 'objectiu': pas['objectiu']}, pas['parlat'],
              pas=(n, len(passos)), fets=n - 1)
        for accio in pas['accions']:
            g.accio(accio)
        g.clau(fets=n, camera=None)
    final = g.t
    for marca in MARQUES:
        g.e.pop(marca, None)
    g.linia.capitols.append((g.t, 'Resum i pràctica'))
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
        if args.revisio:
            videos = videos/'revisio'
        videos.mkdir(parents=True, exist_ok=True)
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
    parser.add_argument('cami', type=Path, help='Carpeta d’una lliçó (Xarxes/08-dues-xarxes) o de la sèrie')
    parser.add_argument('--veu', action='store_true', help='Genera la locució amb Azure')
    parser.add_argument('--fotos', action='store_true', help='Només el full de contacte, sense vídeo')
    parser.add_argument('--revisio', action='store_true', help='Deixa el vídeo a output/revisio: no toca el que ja té veu')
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
