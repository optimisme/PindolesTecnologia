#!/usr/bin/env python3
"""Produeix un vídeo de la sèrie de Patrons de disseny a partir de `NN-nom/llico.yaml`.

    python "Patrons de disseny/eines/captura.py" "Patrons de disseny/11-strategy"   # les sortides reals
    python "Patrons de disseny/eines/llico.py" "Patrons de disseny/11-strategy" --fotos
    python "Patrons de disseny/eines/llico.py" "Patrons de disseny/11-strategy" --veu

Accions d’un pas (tota acció pot portar `diu`, `escena`, `envia` i `marca`):

    - codi: price.pseudo        # obre o canvia un fitxer: `linies` és el text sencer. Les línies
      linies: |                 # que no canvien llisquen, les noves s’escriuen en verd i les
        ...                     # que es treuen es tornen vermelles abans de marxar
      marca: [3, 4]             # línies ressaltades (números des d’1)
      diu: ...
    - executa: true             # compila i executa el fitxer obert: l’ordre i la sortida reals
      diu: ...
    - tanca: true               # amaga la consola
    - escena:                   # canvia «Què passa»: es fusiona amb l’escena que hi ha
        caixes: {client: {pos: [20, 30], text: Client}, vell: null}
        fletxes: [{de: client, a: regla, text: preu}]
        actiu: [client]
      envia:                    # missatges que viatgen, un darrere l’altre, durant la frase
        - {de: client, a: regla, text: preu(10)}
      diu: ...

Les caixes i les fletxes es descriuen a vistes.py.
"""
import argparse
from difflib import SequenceMatcher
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
from motor.guions import plain  # noqa: E402
from motor.serie import spoken_number  # noqa: E402
from motor.tema import Tema  # noqa: E402
import capcalera  # noqa: E402
import vistes  # noqa: E402

LECTURA = 15      # caràcters per segon estimats quan no hi ha veu
PAUSA = .8        # silenci després de cada frase
VIATGE = 1.25     # el que tarda un missatge a arribar, amb un respir
ESCRIPTURA = 110  # caràcters per segon d’una línia nova de codi
ORDRES = {'c': 'clang {f} -o {b} && ./{b}', 'cpp': 'clang++ -std=c++20 {f} -o {b} && ./{b}', 'java': 'java {f}', 'py': 'python3 {f}',
          'js': 'node {f}', 'go': 'go run {f}', 'rs': 'rustc {f} && ./{b}', 'hs': 'runghc {f}',
          'm': 'clang -framework Foundation {f} -o {b} && ./{b}', 'erl': 'escript {f}'}


def linies_de(a):
    return a['linies'].rstrip('\n').split('\n') if isinstance(a['linies'], str) else [str(l) for l in a['linies']]


def clau_codi(nom, linies):
    return hashlib.sha1((nom + '\n' + '\n'.join(linies)).encode()).hexdigest()[:12]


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
        escena = {'id': 'v' + hashlib.sha1(narracio.encode()).hexdigest()[:12], 'narration': narracio, 'segments': segments}
        wav, paraules = synthesize(escena, self.config, self.carpeta)
        self.clips.append((t, wav))
        return paraules[-1]['end'] + .1


class Guio:
    """Construeix la línia de temps avançant un rellotge al ritme de la locució."""

    def __init__(self, tema, inicial, veu, captures):
        self.tema, self.e, self.linia, self.t, self.veu = tema, inicial, Linia(durada=.7), 0, veu
        self.captures, self.n_linia, self.n_viatge, self.n_consola = captures, 0, 0, 0

    def clau(self, opcions=None, **canvis):
        self.e.update(canvis)
        self.linia.clau(self.t, vistes.objectes(self.e, self.tema), **(opcions or {}))

    def fusiona(self, canvi):
        s = {k: dict(v) if isinstance(v, dict) else v for k, v in (self.e.get('escena') or {}).items()}
        for clau, valor in (canvi or {}).items():
            if clau == 'caixes':
                caixes = s.setdefault('caixes', {})
                for id, c in (valor or {}).items():
                    if c is None:
                        caixes.pop(id, None)
                    else:
                        caixes[id] = {**caixes.get(id, {}), **c}
            elif clau == 'neteja':
                s = {'caixes': {}, 'fletxes': [], 'actiu': []}
            else:
                s[clau] = valor
        ids = s.get('caixes', {})
        s['fletxes'] = [f for f in s.get('fletxes') or [] if f['de'] in ids and f['a'] in ids]
        self.e['escena'] = s

    def marcat(self, marca):
        f = self.e.get('fitxer')
        if f:
            self.e['fitxer'] = {**f, 'marca': marca or []}

    def codi(self, a):
        nom, noves = a['codi'], linies_de(a)
        for l in noves:
            if len(l) > vistes.CARACTERS_MAX:
                raise ValueError(f'{nom}: línia de més de {vistes.CARACTERS_MAX} caràcters: {l}')
        f = self.e.get('fitxer')
        if f and f['nom'] == nom:
            velles = f['linies']
            parells = SequenceMatcher(None, [l['text'] for l in velles], noves, autojunk=False).get_opcodes()
            if any(op in ('delete', 'replace') for op, *_ in parells):
                # Les línies que marxen es tornen vermelles abans d’anar-se’n.
                treu = {i for op, a0, a1, _, _ in parells if op in ('delete', 'replace') for i in range(a0, a1)}
                self.e['fitxer'] = {**f, 'marca': [], 'linies': [{**l, 'nova': False, 'esborra': i in treu} for i, l in enumerate(velles)]}
                self.clau()
                self.t += .75
            linies = []
            for op, a0, a1, b0, b1 in parells:
                if op == 'equal':
                    linies += [{'id': l['id'], 'text': l['text']} for l in velles[a0:a1]]
                else:
                    linies += [self.nova(t) for t in noves[b0:b1]]
        else:
            linies = [self.nova(t) for t in noves]
        inici, total = self.t + .3, 0
        escrites = [l for l in linies if l.get('nova')]
        if not f or f['nom'] != nom:
            # Un fitxer nou s’escriu sencer: el verd és per al que canvia en un fitxer que ja hi era.
            for l in linies:
                l['ressalta'] = False
        for l in escrites:
            if l['text']:
                l['inici'], l['cps'] = inici + total / ESCRIPTURA, ESCRIPTURA
                total += len(l['text'])
        self.e['fitxer'] = {'nom': nom, 'linies': linies, 'marca': a.get('marca') or []}
        self.e['ultima'] = clau_codi(nom, noves)
        self.e['consola'] = None
        return .3 + total / ESCRIPTURA + .4

    def nova(self, text):
        self.n_linia += 1
        return {'id': f'l{self.n_linia}', 'text': text, 'nova': True}

    def executa(self, a):
        f = self.e['fitxer']
        c = self.captures.get(clau_codi(f['nom'], [l['text'] for l in f['linies']]))
        if not c:
            raise ValueError(f'{f["nom"]}: no hi ha sortida capturada; executa captura.py')
        self.n_consola += 1
        inici = self.t + .3
        ordre = c['ordre']
        self.e['consola'] = {'ordre': ordre, 'inici': inici, 'n': self.n_consola, 'sortida': []}
        self.clau()
        self.t += .3 + len(ordre) / 45 + .5
        self.e['consola'] = {**self.e['consola'], 'sortida': c['sortida']}

    def accio(self, a):
        minim = 0
        if 'codi' in a:
            minim = self.codi(a)
        elif 'marca' in a:
            self.marcat(a['marca'])
        if a.get('executa'):
            self.executa(a)
        if a.get('tanca'):
            self.e['consola'] = None
        if 'escena' in a:
            self.fusiona(a['escena'])
        t0 = self.t
        text = a.get('diu')
        viatges = a.get('envia') or []
        self.clau(subtitol=plain(text) if text else self.e.get('subtitol'), viatges=[])
        parla = 0
        if text:
            parla = self.veu.diu(t0 + .2, text) + .2 + PAUSA
        self.t += .3
        for v in viatges:
            self.n_viatge += 1
            actiu = [v['de']]
            self.fusiona({'actiu': actiu})
            self.clau(viatges=[{**v, 'n': self.n_viatge, 'des_de': self.t}])
            self.t += VIATGE
            if v.get('ok', True):
                self.fusiona({'actiu': [v['a']]})
                self.clau(viatges=[])
                self.t += .55
        if viatges:
            self.fusiona({'actiu': a.get('escena', {}).get('actiu', [])})
        self.t = max(self.t, t0 + max(parla, minim, 1.2 if not text else 2.4))
        if viatges:
            self.clau(viatges=[])

    def diu(self, text, minim=2.4, **canvis):
        self.clau(subtitol=plain(text), **canvis)
        self.t += max(minim, self.veu.diu(self.t + .2, text) + .2 + PAUSA)

    def pas(self, targeta, text, **canvis):
        self.e['viatges'] = []
        self.diu(text, minim=3.6, targeta=targeta, **canvis)
        self.t += .8
        self.clau({'retard': .5, 'escalonat': .05, 'escalonat_max': .6}, targeta=None)
        self.t += 1.4


def guio(carpeta, config, tema, veu):
    ll = yaml.safe_load((carpeta/'llico.yaml').read_text(encoding='utf-8'))
    numero, passos = int(carpeta.name[:2]), ll['passos']
    titol, subtitol = ll['capcalera']
    captura = carpeta/'captura.json'
    captures = json.loads(captura.read_text(encoding='utf-8')) if captura.exists() else {}
    g = Guio(tema, {'llico': (numero, ll['titol']), 'pas': (0, len(passos))}, veu, captures)
    if ll.get('escena'):
        g.fusiona(ll['escena'])
    for t, objectes, opcions in capcalera.targeta(tema, numero, titol, subtitol):
        g.linia.clau(t, objectes, **opcions)
    g.t = capcalera.DURADA
    presentacio = f'{spoken_number(numero)}. {ll.get("presentacio", ll["titol"])}.'
    g.linia.clau(g.t, list(g.linia.claus[-1]['objectes'].values())
                 + [o for o in vistes.objectes({**g.e, 'subtitol': plain(presentacio)}, tema) if o['id'].startswith('subtitol')])
    g.t += max(2.2, veu.diu(g.t + .15, presentacio) + .15 + .7)
    apren.narra(g, ll, plain)
    g.clau()
    g.t += .9
    g.diu(ll['inici_parlat'])
    trams = []
    for n, pas in enumerate(passos, 1):
        inici = g.t
        g.pas({'n': n, 'total': len(passos), 'titol': pas['titol'], 'objectiu': pas['objectiu']}, pas['parlat'],
              pas=(n, len(passos)), nom_pas=pas['titol'])
        for accio in pas['accions']:
            g.accio(accio)
        trams.append((inici, g.t))
    g.clau(viatges=[])
    practica = ll['practica'] if isinstance(ll['practica'], dict) else {'text': ll['practica'], 'parlat': ll['practica']}
    resum = {'idees': [plain(i) for i in ll['resum']], 'practica': plain(practica['text']), 'visibles': 0}
    g.diu('En resum.', minim=1.6, resum=resum)
    for k, idea in enumerate(ll['resum'], 1):
        g.diu(idea, resum={**resum, 'visibles': k})
    g.diu(f'Per practicar: {practica["parlat"]}', resum={**resum, 'visibles': 4})
    g.t += 1.5
    # La barra es coneix en acabar el guió: cada tram s’omple durant el seu pas.
    for clau in g.linia.claus:
        for k, (inici, final) in enumerate(trams):
            o = clau['objectes'].get(f'progres:{k}')
            if o:
                o.update(inici=inici, final=final)
    return g.linia, g.t, trams


def produeix(carpeta, config, tema, args):
    carpeta = carpeta.resolve()
    sortida, build = carpeta/'output', carpeta/'build'
    sortida.mkdir(exist_ok=True)
    veu = Veu(config, carpeta/'audio', args.veu)
    linia, durada, trams = guio(carpeta, config, tema, veu)
    pintor = Pintor(tema)
    pintor.tipus.update(vistes.tipus(pintor))
    moments = [capcalera.DURADA * .6] + [durada * k / 15 for k in range(1, 15)] + [durada - .5]
    if args.fotos:
        captures = {t: pintor.fotograma(linia.en(t), t) for t in moments}
    else:
        build.mkdir(exist_ok=True)
        muda, sintonia = build/'sense-audio.mp4', build/'sintonia.wav'
        captures = renderitza(linia, pintor, durada, config['fps'], muda, moments)
        capcalera.genera_sintonia(build/'sintonia-original.wav')
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', build/'sintonia-original.wav', '-af',
                        'loudnorm=I=-18:TP=-2:LRA=7', '-ar', '48000', '-ac', '2', sintonia], check=True)
        entrades, filtres = ['-i', sintonia], []
        for i, (t, wav) in enumerate(veu.clips, start=1):
            entrades += ['-i', wav]
            filtres.append(f'[{i}:a]adelay={round(t * 1000)}:all=1[v{i}]')
        mescla = ''.join(f'[v{i}]' for i in range(1, len(veu.clips) + 1))
        filtres.append(f'[0:a]{mescla}amix=inputs={len(veu.clips) + 1}:normalize=0:dropout_transition=0,apad,atrim=duration={durada}[a]')
        pista = build/'pista.wav'
        subprocess.run(['ffmpeg', '-y', '-v', 'error', *entrades, '-filter_complex', ';'.join(filtres),
                        '-map', '[a]', '-ar', '48000', '-c:a', 'pcm_s16le', pista], check=True)
        videos = carpeta.parent/config.get('videos', 'output')
        videos.mkdir(exist_ok=True)
        video = videos/f'{carpeta.name}.mp4'
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', muda, '-i', pista, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac',
                        '-b:a', '192k', '-shortest', '-movflags', '+faststart', video], check=True)
        print(f'{video} ({durada // 60:.0f} min {durada % 60:02.0f} s, {"amb" if args.veu else "sense"} veu)')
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
    parser.add_argument('cami', type=Path, help='Carpeta d’una lliçó o de la sèrie')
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
