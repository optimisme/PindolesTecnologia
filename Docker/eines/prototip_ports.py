#!/usr/bin/env python3
"""Prototip de la lliçó 5 (Ports): capçalera amb sintonia, guia pas a pas i transicions.

Produeix un clip amb la sintonia i la veu d’Azure (català, amb les ordres i els termes
tècnics en anglès i una pausa de 250 ms en cada canvi d’idioma). Cada moment dura el que
dura la frase real, i cada ordre segueix el patró de la sèrie: s’escriu, se n’expliquen
les parts i només després s’executa. La veu es desa a Docker/audio/ i es reaprofita
mentre el text no canviï. Les sortides de la terminal són de mostra; la de
`docker ps` només conserva les columnes que la lliçó comenta.

    python Docker/eines/prototip_ports.py            # vídeo i full de contacte a Docker/output/
    python Docker/eines/prototip_ports.py --fotos    # només el full de contacte
    python Docker/eines/prototip_ports.py --sense-veu  # temps estimats, sense Azure
"""
import argparse
from pathlib import Path
import subprocess
import sys

import yaml
from PIL import Image

ARREL = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ARREL))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from motor.animacio import Linia, Pintor, renderitza  # noqa: E402
from motor.tema import Tema  # noqa: E402
from motor.guions import Language, plain  # noqa: E402
from motor.serie import spoken_number  # noqa: E402
from motor.veu import synthesize  # noqa: E402
import capcalera  # noqa: E402
import vistes  # noqa: E402

CPS = 16          # caràcters per segon en escriure una ordre
LECTURA = 15      # caràcters per segon estimats quan no hi ha veu
PAUSA = .8        # silenci després de cada frase


class Veu:
    """Locució de cada frase amb Azure; torna quant dura i recorda on comença."""

    def __init__(self, config, activa):
        veu = config['veu']
        self.idioma, self.activa, self.clips = Language(config), activa, []
        self.config = {'voice': veu['nom'], 'language_rates': veu['velocitats'],
                       'language_switch_pause_ms': veu['pausa_canvi_idioma_ms'],
                       'speech_endpoint': veu.get('endpoint')}

    def diu(self, t, text):
        if not self.activa:
            return len(plain(text)) / LECTURA
        narracio, segments = self.idioma.segments(text)
        import hashlib
        escena = {'id': 'v' + hashlib.sha1(narracio.encode()).hexdigest()[:12], 'narration': narracio,
                  'segments': segments}
        wav, paraules = synthesize(escena, self.config, ARREL/'Docker/audio/prototip-05')
        self.clips.append((t, wav))
        return paraules[-1]['end'] + .1


class Guio:
    """Construeix la línia de temps avançant un rellotge al ritme de la locució."""

    def __init__(self, tema, inicial, veu, t=0):
        self.tema, self.e, self.linia, self.t, self.linies = tema, inicial, Linia(durada=.7), t, 0
        self.veu = veu

    def clau(self, opcions=None, **canvis):
        self.e.update(canvis)
        self.linia.clau(self.t, vistes.objectes(self.e, self.tema), **(opcions or {}))

    def diu(self, text, minim=2.4, **canvis):
        """Una frase de la veu: el moment dura el que dura la frase i una pausa."""
        self.clau(subtitol=plain(text), **canvis)
        self.t += max(minim, self.veu.diu(self.t + .2, text) + .2 + PAUSA)

    def espera(self, segons):
        self.t += segons

    def _linia(self, **linia):
        self.linies += 1
        self.e['terminal'] = self.e.get('terminal', []) + [{'id': f'l{self.linies}', **linia}]

    def escriu(self, ordre, text=None):
        """Escriu l’ordre mentre la veu, si n’hi ha, presenta què farem."""
        self._linia(tipus='ordre', text=ordre, inici=self.t + .3, cps=CPS)
        self.clau(nota=None, **({'subtitol': plain(text)} if text else {}))
        parla = self.veu.diu(self.t + .2, text) + .2 + .5 if text else 0
        self.t += max(.3 + len(ordre) / CPS + .7, parla)

    def explica(self, part, nota, subtitol):
        self.diu(subtitol, nota={'part': part, 'text': nota})

    def executa(self, *sortida, tipus='sortida', subtitol=None, **canvis):
        self.clau(nota=None)
        self.t += .5
        for text in sortida:
            self._linia(tipus=tipus, text=text)
        if subtitol:
            self.diu(subtitol, **canvis)
        else:
            self.clau(**canvis)
            self.t += 1.5

    def pas(self, targeta, subtitol, **canvis):
        """Pantalla de pas: es buida, mostra el pas i després hi torna tot."""
        self.diu(subtitol, minim=3.6, targeta=targeta, nota=None, **canvis)
        self.t += 1.0
        self.clau({'retard': .5, 'escalonat': .05, 'escalonat_max': .6}, targeta=None)
        self.t += 1.6


def guio(tema, config, veu):
    numero, titol, subtitol_capcalera = 5, 'Ports', 'Connecta el contenidor amb el teu ordinador'
    linia_intro = capcalera.targeta(tema, numero, titol, subtitol_capcalera)
    g = Guio(tema, {'llico': (numero, titol), 'pas': (0, 3), 'fets': 0}, veu)
    for t, objectes, opcions in linia_intro:
        g.linia.clau(t, objectes, **opcions)
    # Després de la sintonia, la veu anuncia la lliçó i la targeta es manté.
    g.t = capcalera.DURADA
    presentacio = f'{spoken_number(numero)}. {titol}.'
    g.linia.clau(g.t, [o for o in g.linia.claus[-1]['objectes'].values()]
                 + [o for o in vistes.objectes({'subtitol': presentacio, **g.e}, tema)
                    if o['id'].startswith('subtitol')])
    g.t += max(2.2, veu.diu(g.t + .15, presentacio) + .15 + .7)
    g.e['progres'] = (g.t, None)    # el final es coneix en acabar el guió
    g.clau()
    g.t += .9

    g.diu('Docker està en marxa i la imatge nginx ja és a l’ordinador. Encara no hi ha cap contenidor.')

    # Pas 1 · Engeguem nginx
    g.pas({'n': 1, 'total': 3, 'titol': 'Engeguem nginx', 'objectiu': 'Un servidor web dins d’un contenidor.'},
          'Pas u: engeguem un servidor web dins d’un contenidor.', pas=(1, 3))
    g.escriu('docker run -d --name web nginx:1.27')
    g.explica('docker run', 'crea un contenidor i l’engega',
              'Amb docker run creem un contenidor a partir d’una imatge i l’engeguem.')
    g.explica('-d', 'en segon pla', 'Guionet de el deixa en segon pla i ens torna la terminal.')
    g.explica('--name web', 'el nom del contenidor', 'Doble guionet [[name]] li dona el nom web.')
    g.explica('nginx:1.27', 'la imatge: un servidor web', 'nginx és la imatge: un servidor web, amb la versió fixada.')
    g.executa('3f2a9c1d8e7b', subtitol='Docker ens torna l’identificador. El contenidor ja és dins de Docker.',
              contenidor={'nom': 'web', 'estat': 'creat'})
    g.clau(contenidor={'nom': 'web', 'estat': 'marxa', 'pols': g.t})
    g.espera(1.2)
    g.escriu('docker ps', 'Comprovem què hi ha en marxa amb docker ps.')
    g.executa('NAMES   IMAGE        STATUS        PORTS', 'web     nginx:1.27   Up 9 seconds',
              subtitol='El contenidor web està en marxa. La columna [[PORTS]] és buida.')
    g.diu('Sense ports publicats, el servidor només és accessible des de dins de Docker.')

    # Pas 2 · Connectem amb el servidor (i veiem per què encara no es pot)
    g.pas({'n': 2, 'total': 3, 'titol': 'Connectem amb el servidor',
           'objectiu': 'No podem connectar amb el servidor que hi ha dins del contenidor.'},
          'Pas dos: provem de connectar amb el servidor des de l’ordinador.', fets=1, pas=(2, 3))
    g.escriu('curl localhost:8080', 'Amb curl fem una petició web des de la terminal.')
    g.clau(curl=True)
    g.explica('localhost', 'el teu ordinador', 'localhost és el nostre propi ordinador.')
    g.explica('8080', 'el port on truquem', 'I 8080 és el port de l’ordinador on fem la petició.')
    g.clau(port_host=True, nota=None)
    g.espera(.6)
    g.clau(flux={'des_de': g.t, 'ok': False})
    g.espera(1.6)
    g.executa('curl: (7) Failed to connect to localhost', 'port 8080: Connection refused', tipus='error',
              subtitol='La connexió es rebutja: al port 8080 de l’ordinador no hi escolta ningú.')
    g.diu('nginx escolta al port 80, però dins del contenidor. Des de l’ordinador no s’hi pot arribar.',
          camera=(480, 600, 1.45))
    g.clau(camera=None, flux=None)
    g.espera(1.2)

    # Pas 3 · Publiquem el port
    g.pas({'n': 3, 'total': 3, 'titol': 'Publiquem el port',
           'objectiu': 'Connectem el port 8080 de l’ordinador amb el 80 del contenidor.'},
          'Pas tres: publiquem el port.', fets=2, pas=(3, 3))
    # Reiniciar no canvia els ports: es fixen en crear el contenidor.
    g.escriu('docker restart web', 'Podríem pensar que n’hi ha prou de reiniciar el contenidor.')
    g.explica('docker restart', 'l’atura i el torna a engegar', 'Amb docker restart l’aturem i el tornem a engegar.')
    g.executa('web', contenidor={'nom': 'web', 'estat': 'aturat'})
    g.clau(contenidor={'nom': 'web', 'estat': 'marxa', 'pols': g.t})
    g.espera(1.4)
    g.escriu('docker ps', 'Mirem-ne els ports.')
    g.executa('NAMES   IMAGE        STATUS        PORTS', 'web     nginx:1.27   Up 2 seconds',
              subtitol='La columna [[PORTS]] continua buida. Reiniciar no canvia la configuració.')
    g.diu('Els ports es decideixen quan es crea el contenidor. Per canviar-los, n’hem de crear un de nou.',
          nota_ct='els ports es fixen en crear-lo', camera=(560, 640, 1.4))
    g.clau(camera=None)
    g.espera(1.2)
    g.escriu('docker rm -f web', 'Per això, primer esborrem el contenidor que ja tenim.')
    g.explica('-f', 'l’atura abans d’esborrar-lo', 'Guionet efa l’atura abans d’esborrar-lo.')
    g.executa('web', subtitol='El contenidor ja no hi és. La imatge, sí: en podem crear un altre amb el mateix nom.',
              contenidor=None, nota_ct=None)
    g.escriu('docker run -d --name web -p 8080:80 nginx:1.27', 'Tornem a crear-lo, ara amb un port publicat.')
    g.explica('-p', 'publica un port', 'Guionet pe publica un port.')
    g.explica('8080:80', 'ordinador : contenidor',
              'A l’esquerra, el port de l’ordinador; a la dreta, el port del contenidor.')
    g.executa('9b41e07c5a2d', contenidor={'nom': 'web', 'estat': 'creat', 'publicat': True},
              subtitol='Docker connecta el port 8080 de l’ordinador amb el 80 del contenidor.')
    g.clau(contenidor={'nom': 'web', 'estat': 'marxa', 'publicat': True, 'pols': g.t})
    g.espera(1.2)
    g.escriu('docker ps', 'Ho comprovem amb docker ps.')
    g.executa('NAMES   IMAGE        STATUS        PORTS', 'web     nginx:1.27   Up 5 seconds  0.0.0.0:8080->80/tcp',
              subtitol='Ara la columna [[PORTS]] mostra la connexió: del 8080 cap al 80.')
    g.escriu('curl localhost:8080', 'Tornem a fer la petició.')
    g.espera(.4)
    g.clau(flux={'des_de': g.t, 'ok': True})
    g.espera(2.4)
    g.executa('<title>Welcome to nginx!</title>', tipus='ok', fets=3, resposta=True,
              subtitol='Ara sí: la petició arriba a nginx i ens respon la pàgina de benvinguda.')
    g.diu('Recorda: un contenidor només és accessible des de fora pels ports que publiquem amb guionet pe.',
          camera=(400, 560, 1.25))
    g.clau(camera=None, flux=None)
    g.espera(2.5)
    final = g.t - 2.5
    for clau in g.linia.claus:
        if 'progres' in clau['objectes']:
            clau['objectes']['progres']['final'] = final
    return g.linia, g.t


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--fotos', action='store_true', help='Només el full de contacte, sense vídeo')
    parser.add_argument('--sense-veu', action='store_true', help='Sense Azure: temps estimats i només la sintonia')
    args = parser.parse_args()
    config = yaml.safe_load((ARREL/'Docker/serie.yaml').read_text(encoding='utf-8'))
    tema = Tema.de_serie(config)
    pintor = Pintor(tema)
    veu = Veu(config, not args.sense_veu)
    linia, durada = guio(tema, config, veu)
    moments = [.9, 2.6, 5.5, 12.0, 26.0, 33.0, 52.0, 60.0, 80.0, 98.0, 112.0, 118.0]
    moments = [m for m in moments if m < durada]
    sortida = ARREL/'Docker/output'
    if args.fotos:
        captures = {t: pintor.fotograma(linia.en(t), t) for t in moments}
    else:
        build = ARREL/'Docker/build'
        build.mkdir(exist_ok=True)
        muda, sintonia = build/'prototip-sense-audio.mp4', build/'sintonia.wav'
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
        video = sortida/'prototip-05-ports.mp4'
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', muda, '-i', pista, '-map', '0:v', '-map', '1:a',
                        '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart',
                        video], check=True)
        print(f'Vídeo: {video} ({durada:.1f} s)')
    w, h = 960, 540
    full = Image.new('RGB', (2 * w, (len(captures) + 1) // 2 * h), 'white')
    for i, im in enumerate(captures.values()):
        full.paste(im.resize((w, h), Image.LANCZOS), ((i % 2) * w, (i // 2) * h))
    full.save(sortida/'prototip-05-ports.jpg', quality=90)
    print(f'Full de contacte: {sortida/"prototip-05-ports.jpg"}')


if __name__ == '__main__':
    main()
