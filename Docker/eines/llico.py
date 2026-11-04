#!/usr/bin/env python3
"""Produeix un vídeo de la sèrie de Docker a partir de `NN-nom/llico.yaml`.

La lliçó segueix la guia d’estil (README.md): capçalera amb sintonia, frase del punt de
partida, passos amb la seva pantalla, ordres que s’escriuen, s’expliquen per parts i
després s’executen, l’esquema «Què passa» i el resum final. Cada moment dura el que dura
la frase que el narra.

    python Docker/eines/llico.py Docker/05-ports            # vídeo sense veu (temps estimats)
    python Docker/eines/llico.py Docker/05-ports --veu      # amb la veu d’Azure
    python Docker/eines/llico.py Docker/05-ports --fotos    # només el full de contacte
    python Docker/eines/llico.py Docker                     # totes les lliçons amb llico.yaml

Sense `--veu` no es fa cap crida a Azure: el vídeo porta la sintonia i els subtítols, per
revisar-lo abans de generar la locució. El vídeo queda a Docker/output/NN-nom.mp4; el full
de contacte i la miniatura de YouTube (la targeta del títol, 1280×720), a NN-nom/output/.

Format de `llico.yaml`:

    titol: Ports
    capcalera: [Ports, Connecta el contenidor amb el teu ordinador]
    estat: {imatges: [nginx:1.27]}          # esquema inicial (vegeu vistes.py)
    inici_parlat: Docker està en marxa ...
    passos:
      - titol: Engeguem nginx
        objectiu: Un servidor web dins d’un contenidor.
        parlat: "Pas u: engeguem un servidor web."
        accions:
          - ordre: docker run -d --name web nginx:1.27   # o una llista de línies acabades en « \»
            presenta: Frase mentre s’escriu (opcional).
            parts: [[-d, en segon pla, Guionet de el deixa en segon pla.]]
            abans: {flux: {cami: [curl, port:8080]}}   # en prémer Retorn (opcional)
            espera: 1.5                                 # abans de la sortida (opcional)
            sortida: [3f2a9c1d8e7b, {text: Hello, tipus: text}]
            tipus: sortida | error | ok
            resultat: Frase després d’executar.
            estat: {contenidor: {nom: web, estat: creat}}
            despres: {contenidor: {nom: web, estat: marxa}}
            simbol: '/ #'                               # ordre dins d’un contenidor
            continua: '->'                              # indicador de les línies següents
          - diu: Frase sense ordre.
            estat: {camera: {a: ct:web, zoom: 1.4}}
          - estat: {camera: null}
            espera: 1
    resum: [tres idees]
    practica: Acció per a l’alumnat.

Claus especials d’`estat`: `contenidor` (afegeix o actualitza pel nom; `esborra: true` el
treu), `imatge`, `client` (pel camp `id`), `port_host`; `flux` rep l’instant actual si no
en porta, i `concepte` també quan porta una `ordre` nova. La resta de claus se substitueixen
tal qual (`null` les treu).
"""
import argparse
import hashlib
import re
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
from motor.guions import plain as _plain  # noqa: E402
from motor.serie import spoken_number  # noqa: E402
from motor.tema import Tema  # noqa: E402
import capcalera  # noqa: E402
import vistes  # noqa: E402

CPS = 16          # caràcters per segon en escriure una ordre
LECTURA = 15      # caràcters per segon estimats quan no hi ha veu
PAUSA = .8        # silenci després de cada frase


def plain(text):
    """Text dels subtítols: «punt [[env]]» es llegeix així però s’escriu «.env»."""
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


def aplica(e, canvis, t):
    """Aplica canvis a l’estat de l’esquema (vegeu el format al principi del fitxer)."""
    for clau, valor in (canvis or {}).items():
        if clau == 'contenidor':
            for ct in valor if isinstance(valor, list) else [valor]:
                llista = list(e.get('contenidors', []))
                actual = next((x for x in llista if x['nom'] == ct['nom']), None)
                if ct.get('esborra'):
                    llista = [x for x in llista if x['nom'] != ct['nom']]
                elif actual:
                    nou = {**actual, **ct}
                    if ct.get('estat') and ct['estat'] != actual.get('estat'):
                        nou['pols'] = t
                    nou = {k: v for k, v in nou.items() if v is not None}
                    llista[llista.index(actual)] = nou
                else:
                    llista.append({k: v for k, v in ct.items() if v is not None})
                e['contenidors'] = llista
        elif clau == 'imatge':
            e['imatges'] = list(dict.fromkeys(e.get('imatges', []) + [valor]))
        elif clau == 'treu_imatge':
            e['imatges'] = [x for x in e.get('imatges', []) if x != valor]
        elif clau == 'client':
            llista = list(e.get('clients', []))
            ids = [x['id'] for x in llista]
            if valor.get('esborra'):
                llista = [x for x in llista if x['id'] != valor['id']]
            elif valor['id'] in ids:
                i = ids.index(valor['id'])
                llista[i] = {k: v for k, v in {**llista[i], **valor}.items() if v is not None}
            else:
                llista.append(valor)
            e['clients'] = llista
        elif clau == 'port_host':
            e['ports_host'] = list(dict.fromkeys(e.get('ports_host', []) + [str(valor)]))
        elif clau == 'flux' and valor:
            e['flux'] = {'des_de': t, **valor}
        elif clau == 'concepte' and valor and valor.get('ordre'):
            # L’ordre del concepte s’escriu a partir d’aquest instant (o continua si és la mateixa).
            anterior = e.get('concepte') or {}
            des_de = anterior.get('des_de', t) if anterior.get('ordre') == valor['ordre'] else t
            e['concepte'] = {'des_de': des_de, **valor}
        elif valor is None:
            e.pop(clau, None)
        else:
            e[clau] = valor


class Guio:
    """Construeix la línia de temps avançant un rellotge al ritme de la locució."""

    def __init__(self, tema, inicial, veu):
        self.tema, self.e, self.linia, self.t, self.linies, self.veu = tema, inicial, Linia(durada=.7), 0, 0, veu

    def clau(self, opcions=None, estat=None, **canvis):
        aplica(self.e, estat, self.t)
        self.e.update(canvis)
        self.linia.clau(self.t, vistes.objectes(self.e, self.tema), **(opcions or {}))

    def diu(self, text, minim=2.4, **canvis):
        """Una frase de la veu: el moment dura el que dura la frase i una pausa."""
        self.clau(subtitol=plain(text), **canvis)
        self.t += max(minim, self.veu.diu(self.t + .2, text) + .2 + PAUSA)

    def _linia(self, **linia):
        self.linies += 1
        self.e['terminal'] = self.e.get('terminal', []) + [{'id': f'l{self.linies}', **linia}]

    def escriu(self, ordre, text=None, simbol='$', continua='>'):
        """Escriu l’ordre mentre la veu, si n’hi ha, presenta què farem.

        Una ordre llarga pot ser una llista de línies: les següents continuen amb `continua`."""
        linies = ordre if isinstance(ordre, list) else [ordre]
        t0, inici = self.t, self.t + .3
        self._linia(tipus='ordre', text=linies[0], inici=inici, cps=CPS, simbol=simbol)
        self.clau(nota=None, **({'subtitol': plain(text)} if text else {}))
        parla = self.veu.diu(self.t + .2, text) + .2 + .5 if text else 0
        # Cada línia següent apareix quan s’acaba d’escriure l’anterior, com en prémer Retorn.
        for linia in linies[1:]:
            inici += len(self.e['terminal'][-1]['text']) / CPS + .3
            self.t = inici - .1
            self._linia(tipus='ordre', text=linia, inici=inici, cps=CPS, simbol=continua)
            self.clau()
        inici += len(linies[-1]) / CPS
        self.t = t0 + max(inici - t0 + .7, parla)

    def explica(self, part, nota, text):
        self.diu(text, nota={'part': part, 'text': nota})

    def executa(self, sortida, tipus='sortida', text=None, estat=None):
        self.clau(nota=None)
        self.t += .5
        for linia in sortida:
            linia = linia if isinstance(linia, dict) else {'text': str(linia)}
            self._linia(tipus=linia.get('tipus', tipus), text=linia['text'], etiqueta=linia.get('etiqueta'))
        if text:
            self.diu(text, estat=estat)
        else:
            self.clau(estat=estat)
            self.t += 1.5

    def pas(self, targeta, text, **canvis):
        """Pantalla de pas: es buida, mostra el pas i després hi torna tot."""
        self.diu(text, minim=3.6, targeta=targeta, nota=None, **canvis)
        self.t += 1.0
        self.clau({'retard': .5, 'escalonat': .05, 'escalonat_max': .6}, targeta=None)
        self.t += 1.6

    def accio(self, a):
        if 'ordre' in a:
            self.escriu(a['ordre'], a.get('presenta'), a.get('simbol', '$'), a.get('continua', '>'))
            for part in a.get('parts', []):
                if len(part) != 3:
                    raise ValueError(f'«{a["ordre"]}»: cada part ha de tenir [part, nota, frase]; '
                                     f'posa entre cometes les frases amb comes: {part}')
                self.explica(*part)
            if a.get('abans'):
                self.clau(nota=None, estat=a['abans'])
            self.t += a.get('espera', 0)
            self.executa(a.get('sortida', []), a.get('tipus', 'sortida'), a.get('resultat'), a.get('estat'))
            if a.get('despres'):
                self.clau(estat=a['despres'])
                self.t += 1.4
        elif 'diu' in a:
            self.diu(a['diu'], estat=a.get('estat'))
        else:
            self.clau(estat=a.get('estat'))
            self.t += a.get('espera', 0)


def guio(carpeta, tema, veu):
    ll = yaml.safe_load((carpeta/'llico.yaml').read_text(encoding='utf-8'))
    numero, passos = int(carpeta.name[:2]), ll['passos']
    titol, subtitol = ll['capcalera']
    inicial = {'llico': (numero, ll['titol']), 'pas': (0, len(passos)), 'fets': 0}
    g = Guio(tema, inicial, veu)
    aplica(g.e, ll.get('estat'), 0)
    for t, objectes, opcions in capcalera.targeta(tema, numero, titol, subtitol):
        g.linia.clau(t, objectes, **opcions)
    # Després de la sintonia, la veu anuncia la lliçó i la targeta es manté.
    g.t = capcalera.DURADA
    presentacio = f'{spoken_number(numero)}. {ll.get("presentacio", ll["titol"])}.'
    g.linia.clau(g.t, list(g.linia.claus[-1]['objectes'].values())
                 + [o for o in vistes.objectes({**g.e, 'subtitol': presentacio}, tema) if o['id'].startswith('subtitol')])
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
    resum = {'idees': [plain(i) for i in ll['resum']], 'practica': plain(ll['practica']), 'visibles': 0}
    g.diu('En resum.', minim=1.6, resum=resum)
    for k, idea in enumerate(ll['resum'], 1):
        g.diu(idea, resum={**resum, 'visibles': k})
    g.diu(f'Per practicar: {ll["practica"]}', resum={**resum, 'visibles': 4})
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
    linia, durada = guio(carpeta, tema, veu)
    pintor = Pintor(tema)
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
        video = videos/f'{carpeta.name}.mp4'
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', muda, '-i', pista, '-map', '0:v', '-map', '1:a',
                        '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart',
                        video], check=True)
        print(f'{video} ({durada // 60:.0f} min {durada % 60:02.0f} s, {"amb" if args.veu else "sense"} veu)')
    # Miniatura de YouTube: la targeta del títol, completa i encara sense subtítols.
    miniatura = pintor.fotograma(linia.en(capcalera.DURADA - .05), capcalera.DURADA - .05)
    miniatura.convert('RGB').resize((1280, 720), Image.LANCZOS).save(sortida/'miniatura.jpg', quality=92)
    w, h = 960, 540
    full = Image.new('RGB', (2 * w, (len(captures) + 1) // 2 * h), 'white')
    for i, im in enumerate(captures.values()):
        full.paste(im.resize((w, h), Image.LANCZOS), ((i % 2) * w, (i // 2) * h))
    full.save(sortida/'full-de-contacte.jpg', quality=88)
    print(f'Full de contacte: {sortida/"full-de-contacte.jpg"}')


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('cami', type=Path, help='Carpeta d’una lliçó (Docker/05-ports) o de la sèrie (Docker)')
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
