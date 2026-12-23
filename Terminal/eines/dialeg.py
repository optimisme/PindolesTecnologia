#!/usr/bin/env python3
"""Produeix la versió en diàleg d’una lliçó, amb l’Ona, en Pau i companyia, a partir de `dialegs/NN-nom/dialeg.yaml`.

Aprofita la terminal, l’arbre i la capçalera de la sèrie (llico.py i vistes.py) i hi afegeix
els personatges, les preguntes amb temps per pensar i les seves veus.
La lliçó original (`llico.yaml`) i el seu vídeo no canvien.

    python Terminal/eines/dialeg.py Terminal/dialegs/29-permisos           # vídeo mut, durades estimades
    python Terminal/eines/dialeg.py Terminal/dialegs/29-permisos --veu     # veus d’ElevenLabs (gasta crèdits)
    python Terminal/eines/dialeg.py Terminal/dialegs/29-permisos --veu local  # veus locals, gratuïtes
    python Terminal/eines/dialeg.py Terminal/dialegs/29-permisos --fotos   # només el full de contacte

El vídeo es desa a `Terminal/output/dialegs/NN-nom.mp4`; el full de contacte i els subtítols
SRT, a l’`output/` de la seva carpeta. Per preparar les veus, vegeu requirements-dialeg.txt.

Format de `dialeg.yaml`: `titol`, `capcalera`, `presentacio`, `estat` (com a llico.yaml), `blocs`,
`resum` i, si cal, `practica` i `personatges` (dos o tres; si no hi són, [ona, pau]). El primer va a
l’esquerra i la resta, a la dreta. Cada bloc té `accions`, i comença amb la terminal neta. Una frase és
`ona: text` (o `pau`, `berta`, `nil`), amb aquestes claus opcionals:

    veu: text                 com es pronuncia, si no n’hi ha prou amb lexic.yaml
    velocitat: 1.0            de la síntesi
    pausa: .35                segons de silenci després de la frase
    estat: {...}              canvis de l’esquema (les claus de vistes.py)
    cara: sorpresa            expressió de qui parla: sorpresa, alegre, trista o dubte
    nota: [part, text]        bafarada sota una part de l’ordre escrita

La mateixa acció pot dur, a més:

    escriu: ls logs           escriu l’ordre sense executar-la (`mostra`: canvis en començar)
    usuari: nil               qui escriu, o de qui és la terminal que es veu. El prompt és «nil$», del seu color
    executa: [línies]         prem Retorn i mostra la sortida ([] si no n’hi ha)
    tecla: Ctrl+C             una tecla; `linia` és com queda l’ordre. Ctrl+C i Ctrl+Z deixen un prompt nou
    pregunta: [opcions]       després de la frase, deixa `espera` segons per pensar. `correcta` és el
                              número de l’opció bona, que es marca en executar o amb la frase següent.
                              [] és una pregunta oberta

A més de les vistes de vistes.py, `estat` pot dur `persones`, els permisos d’un fitxer amb una cara a
sota de cada tros: {fitxer, cadena, actiu: tipus | usuari | grup | altres, lletres: rwx, prova: {nil: false}}.
`taula` és el patró de chmod: {columnes: 1-3, files: [u, g, o, a], ordre: [o, +, r]}; `files` limita les files
de la primera columna i `ordre` encén les peces d’una ordre.

Amb `terminals: true`, cada personatge té la seva terminal, del seu color, i conserva el que hi ha escrit. Passa
al davant quan hi escriu algú. Només per a lliçons amb usuaris o ordinadors diferents.
`signes: {pau: '%'}` canvia el final del seu prompt, com el del zsh del Mac.
`objectiu: {ona: text, punts: [...]}` obre el vídeo amb «Què aprendràs». Amb `fitxa: cadena`, el resum és una
fitxa per aturar i copiar: una frase del `resum` per a cada part (els trossos, les lletres i chmod).

Amb `continua: true`, un bloc comença amb la pantalla de l’anterior (un programa que encara és obert).
Amb `prompt: false`, un bloc comença amb la terminal buida, i `obre: true` en una frase hi fa sortir el prompt.
`pantalla: [línies]` obre un programa a pantalla completa (man, nano), `tecla` amb `pantalla` en canvia el que es veu,
i `tecla: q` amb `surt: true` en surt.

Si l’ordre pregunta alguna cosa (rm -i), `executa` porta `demana: text`, i l’acció següent, `respon: n`.
Si l’ordre no acaba, `demana: ' '` deixa el cursor sense prompt, i `tecla: Ctrl+C` amb `linia: ^C` l’atura.
Una contrasenya no es veu: `respon: ''`. Amb `sortida: [línies]`, el que escriu l’ordre després de la resposta,
i amb `demana`, una altra pregunta.
"""
import argparse
from array import array
from functools import lru_cache
import hashlib
import json
import math
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import re
import subprocess
import wave

import yaml
from PIL import Image, ImageDraw

import llico  # noqa: F401  (afegeix l’arrel del repositori al camí dels mòduls)
import capcalera
import veu_eleven
import vistes
from llico import CPS, MARQUES, Guio, aplica
from motor.animacio import Pintor, obj, renderitza
from motor.tema import Tema

EINES = Path(__file__).resolve().parent
capcalera.ARRENCADA = tuple(l.replace('ermessenda', 'ona') for l in capcalera.ARRENCADA)
PYTHON_VEU = EINES/'build/veu/venv/bin/python'
NOMS = {'ona': 'Ona', 'pau': 'Pau', 'berta': 'Berta', 'nil': 'Nil', 'shell': 'Shell'}
COLORS = {'ona': '#7FA2FF', 'pau': '#79EFC6', 'berta': '#C79BFF', 'nil': '#FF9D6E', 'shell': '#67E3F0'}
# La lletra de la terminal, més gran que a la sèrie original: es llegeix bé al mòbil.
vistes.CODI, vistes.SORTIDA, vistes.LINIA_H, vistes.LINIES_MAX, vistes.MARGE = 32, 29, 54, 13, 44
vistes.DOC_FILA, vistes.DOC_MIDA = 58, 27
PAUSA = .35
# La veu local és només catalana: lexic.yaml té els fonemes de les paraules angleses, triats d’oïda.
PRONUNCIA = yaml.safe_load(Path(__file__).with_name('lexic.yaml').read_text(encoding='utf-8'))
ANGLES = re.compile(r'(?<!\w)(?:%s)(?!\w)' % '|'.join(
    re.escape(p) for p in sorted(PRONUNCIA, key=len, reverse=True)), re.I)
PROCESSOS = 4         # parts del vídeo que es dibuixen alhora
LECTURA = 15          # caràcters per segon estimats quan no hi ha veu


# Veus i sons ------------------------------------------------------------------------------

class Veus:
    """Demana cada frase a veu_eleven.py o a veu_local.py, i recorda on comença. Les frases fetes es reaprofiten."""

    def __init__(self, carpeta, motor):
        self.carpeta, self.motor, self.frases, self.proces = carpeta, motor, [], None

    def prepara(self, qui, a):
        """El text que es pronuncia, la velocitat i el fitxer on es desa la frase."""
        parlat, velocitat = a.get('veu', a[qui]), a.get('velocitat', 1.0)
        if self.motor == 'local':
            parlat = ANGLES.sub(lambda m: f'‹{PRONUNCIA[m[0].lower()]}›', parlat)
        if self.motor == 'eleven' and qui not in veu_eleven.VEUS:
            raise SystemExit(f'Falta triar la veu de {NOMS[qui]} a veu_eleven.py.')
        marca = f'{veu_eleven.MODEL} {veu_eleven.VEUS[qui]} ' if self.motor == 'eleven' else ''
        nom = hashlib.sha1(f'{marca}{qui} {velocitat} {parlat}'.encode()).hexdigest()[:14]
        return parlat, velocitat, self.carpeta/f'{nom}.wav'

    def diu(self, t, qui, a):
        parlat, velocitat, wav = self.prepara(qui, a)
        if self.motor:
            self.carpeta.mkdir(parents=True, exist_ok=True)
            if not wav.exists():
                self._sintetitza(parlat, qui, velocitat, wav)
            with wave.open(str(wav)) as w:
                durada = w.getnframes() / w.getframerate()
        else:
            wav, durada = None, len(parlat) / LECTURA + .3
        self.frases.append({'t': t, 'durada': durada, 'qui': qui, 'text': a[qui], 'wav': wav})
        return durada

    def _sintetitza(self, text, qui, velocitat, wav):
        if self.motor == 'eleven':
            veu_eleven.diu(text, qui, velocitat, wav)
            print(f'  {NOMS[qui]}: {text}', flush=True)
            return
        if self.proces is None:
            if not PYTHON_VEU.exists():
                raise SystemExit('Falten les veus: segueix les instruccions d’eines/requirements-dialeg.txt.')
            self.proces = subprocess.Popen([PYTHON_VEU, EINES/'veu_local.py'], stdin=subprocess.PIPE,
                                           stdout=subprocess.PIPE, text=True)
        self.proces.stdin.write(json.dumps({'text': text, 'qui': qui, 'velocitat': velocitat,
                                            'wav': str(wav)}) + '\n')
        self.proces.stdin.flush()
        resposta = self.proces.stdout.readline()
        if not resposta:
            raise RuntimeError(f'La síntesi ha fallat a «{text}».')
        print(f'  {NOMS[qui]}: {text}  [{json.loads(resposta)["ipa"]}]', flush=True)


def genera_so(cami, notes, caiguda, volum, durada=.6, sr=48000):
    """Un so curt i suau: les notes (MIDI) entren una darrere l’altra."""
    mostres = array('h')
    for i in range(int(durada * sr)):
        t, v = i / sr, 0
        for k, midi in enumerate(notes):
            local = t - k * .09
            if local > 0:
                v += math.sin(2 * math.pi * 440 * 2 ** ((midi - 69) / 12) * local) \
                    * min(1, local / .004) * math.exp(-local * caiguda)
        mostres.append(round(v * volum * 32767))
    with wave.open(str(cami), 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(mostres.tobytes())


# Dibuix -----------------------------------------------------------------------------------

# fons, roba, pell i cabells de cada personatge.
ASPECTE = {'ona': ('#FFCC40', '#FF704E', '#FFBF95', '#254DDC'), 'pau': ('#B9CCFF', '#79EFC6', '#E79B67', '#2A3350'),
           'berta': ('#E9DCFF', '#8E5BE8', '#9A6242', '#2B1B22'), 'nil': ('#CDEFE6', '#FF9D6E', '#FFD3B3', '#C4491B')}


def _retrat_shell(im, d, boca, ulls, cara, e):
    """La Shell no és una persona: és una finestra de terminal, amb dos cursors per ulls i un guió baix per boca."""
    llum, fosc = COLORS['shell'], '#0B0E12'

    def caixa(x0, y0, x1, y1):
        return tuple((v + 66) * e for v in (x0, y0, x1, y1))

    def ratlla(*punts):
        d.line([((x + 66) * e, (y + 66) * e) for x, y in punts], fill=llum, width=round(5 * e), joint='curve')

    d.ellipse(caixa(-64, -64, 64, 64), fill='#12363D')
    d.rounded_rectangle(caixa(-44, -36, 44, 38), 12 * e, fill=fosc, outline=llum, width=round(3.5 * e))
    d.line(caixa(-42, -21, 42, -21), fill=llum, width=round(2.5 * e))
    for x in (-35, -27, -19):
        d.ellipse(caixa(x - 2.4, -30.9, x + 2.4, -26.1), fill=llum)
    for x in (-17, 17):
        if not ulls:
            ratlla((x - 6, 0), (x + 6, 0))
        elif cara == 'alegre':
            ratlla((x - 7, 3), (x, -7), (x + 7, 3))
        else:
            alt = 11 if cara == 'sorpresa' else 5 if cara == 'dubte' and x > 0 else 8
            d.rectangle(caixa(x - 5, -alt - 1, x + 5, alt - 1), fill=llum)
    if boca:
        d.rounded_rectangle(caixa(-10, 14, 10, 28), 3 * e, fill=llum)
    elif cara == 'trista':
        ratlla((-10, 27), (0, 21), (10, 27))
    else:
        ratlla((-10, 24), (10, 24))
    return im


@lru_cache(maxsize=128)
def _retrat(qui, boca, ulls, cara=None, mida=112):
    """Cara d’un personatge dins d’un cercle, dibuixada a 4× i reduïda."""
    e = 4 * mida / 132
    im = Image.new('RGBA', (4 * mida, 4 * mida), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if qui == 'shell':
        return _retrat_shell(im, d, boca, ulls, cara, e).resize((mida, mida), Image.LANCZOS)
    tinta = '#101318'
    fons, roba, pell, cabells = ASPECTE[qui]

    def caixa(x0, y0, x1, y1):
        return tuple((v + 66) * e for v in (x0, y0, x1, y1))

    def poli(*punts):
        return [((x + 66) * e, (y + 66) * e) for x, y in punts]

    def rodones(*llista):
        for x, y, r in llista:
            d.ellipse(caixa(x - r, y - r, x + r, y + r), fill=cabells)

    d.ellipse(caixa(-64, -64, 64, 64), fill=fons)
    if qui == 'ona':
        d.rounded_rectangle(caixa(-45, -50, 45, 44), 36 * e, fill=cabells)
    elif qui == 'berta':
        # Monyo i cabells arrissats.
        rodones((0, -52, 17), (-34, -20, 14), (34, -20, 14), (-37, -2, 11), (37, -2, 11))
    d.ellipse(caixa(-42, 24, 42, 104), fill=roba)
    d.rounded_rectangle(caixa(-33, -42, 33, 38), 30 * e, fill=pell)
    if qui == 'ona':
        # Serrell de costat.
        d.pieslice(caixa(-40, -54, 40, 26), 180, 360, fill=cabells)
        d.polygon(poli((-34, -14), (4, -14), (-30, 2)), fill=cabells)
        d.polygon(poli((4, -14), (34, -14), (32, -4)), fill=cabells)
    elif qui == 'pau':
        rodones((-30, -34, 15), (-14, -46, 16), (6, -48, 16), (24, -40, 15), (34, -26, 10), (-37, -22, 9))
    elif qui == 'berta':
        rodones((-25, -33, 12), (-9, -39, 12), (9, -39, 12), (25, -33, 12))
        for x in (-35, 35):
            d.ellipse(caixa(x - 5, 14, x + 5, 24), fill='#FFCC40')
    else:
        # En Nil: cabells de punta i pigues.
        d.pieslice(caixa(-35, -48, 35, 8), 180, 360, fill=cabells)
        for x, alt in ((-28, 50), (-14, 59), (2, 62), (18, 57), (30, 46)):
            d.polygon(poli((x - 12, -28), (x + 3, -alt), (x + 11, -28)), fill=cabells)
        for x, y in ((-22, 9), (-17, 13), (17, 13), (22, 9)):
            d.ellipse(caixa(x - 1.6, y - 1.6, x + 1.6, y + 1.6), fill='#D98A60')
    if qui == 'pau':
        for x in (-15, 15):
            d.ellipse(caixa(x - 13, -13, x + 13, 13), fill='#FFF2D6', outline=tinta, width=round(3.5 * e))
        d.line(poli((-3, -2), (3, -2)), fill=tinta, width=round(3.5 * e))
    gruix = round(3.5 * e)
    for x in (-15, 15):
        alt = (7 if cara == 'sorpresa' else 5.5) if ulls else 1.2
        d.ellipse(caixa(x - 4, -alt, x + 4, alt), fill=tinta)
        # Celles: amunt, cap avall per fora, o només una d’alçada.
        fora, dins = {'sorpresa': (-17, -19), 'trista': (-9, -15)}.get(cara, (0, 0))
        if cara == 'dubte':
            fora = dins = -18 if x > 0 else -12
        if fora:
            s = 1 if x > 0 else -1
            d.line(poli((x - 7 * s, dins), (x + 7 * s, fora)), fill=tinta, width=gruix)
    if cara == 'sorpresa':
        r = 9 if boca else 6
        d.ellipse(caixa(-r, 20 - r, r, 20 + r), fill=tinta)
    elif boca:
        d.ellipse(caixa(-8, 14, 8, 27), fill=tinta)
    elif cara == 'alegre':
        d.chord(caixa(-14, 2, 14, 28), 10, 170, fill=tinta)
    elif cara == 'trista':
        d.arc(caixa(-10, 17, 10, 32), 200, 340, fill=tinta, width=gruix)
    elif cara == 'dubte':
        d.line(poli((-8, 21), (8, 18)), fill=tinta, width=gruix)
    else:
        d.arc(caixa(-11, 8, 11, 25), 20, 160, fill=tinta, width=gruix)
    mascara = Image.new('L', im.size, 0)
    ImageDraw.Draw(mascara).ellipse(caixa(-64, -64, 64, 64), fill=255)
    retallat = Image.new('RGBA', im.size, (0, 0, 0, 0))
    retallat.paste(im, (0, 0), mascara)
    return retallat.resize((mida, mida), Image.LANCZOS)


def retrat(im, o, t):
    parla = o['des_de'] <= t <= o['fins']
    boca = parla and math.sin((t - o['des_de']) * 21) > -.1
    parpelleig = (t + 1.3 * list(NOMS).index(o['qui'])) % 4.1 > .13
    cara = _retrat(o['qui'], boca, parpelleig, o.get('cara'), o.get('mida', 112))
    im.paste(cara, (round(o['x']), round(o['y'])), cara)


def parteix(text, font, ample):
    """Una frase llarga, en dues línies equilibrades."""
    if font.getlength(text) <= ample:
        return [text]
    p = text.split()
    k = min(range(1, len(p)), key=lambda k: abs(font.getlength(' '.join(p[:k])) - font.getlength(' '.join(p[k:]))))
    return [' '.join(p[:k]), ' '.join(p[k:])]


def dibuixa_dialeg(e, tema):
    """La franja de baix: el primer personatge a l’esquerra, la resta a la dreta i, entremig, el que diu qui parla."""
    if not e.get('parla'):
        return []
    c, W = tema.colors, tema.mida[0]
    p, o = e['parla'], []
    estil = dict(fix=True, durada=.25, entra={'dy': 8})
    elenc = e.get('elenc') or ['ona', 'pau']
    dreta = W - 64 - 112 - 124 * (len(elenc) - 2)
    for i, qui in enumerate(elenc):
        x = dreta + 124 * (i - 1) if i else 64
        parla = p['qui'] == qui
        o.append(obj(f'dialeg:{qui}', 'retrat', x=x, y=950, qui=qui, z=61,
                     cara=p.get('cara') if parla else None, des_de=p['des_de'] if parla else -1,
                     fins=p['fins'] if parla else -1, **{**estil, 'opacitat': 1 if parla else .45}))
    color = COLORS[p['qui']]
    x0, x1 = 204, dreta - 28
    o.append(obj('dialeg:caixa', 'rect', x=x0, y=952, w=x1 - x0, h=108, fons=c['panell'], vora=color, gruix=2,
                 radi=26, z=60, **estil))
    esquerra = p['qui'] == elenc[0]
    o.append(obj('dialeg:nom', 'text', x=x0 + 32 if esquerra else x1 - 32, y=1006, text=NOMS[p['qui']], mida=26,
                 color=color, pes='negreta', ancora='lm' if esquerra else 'rm', z=61, **estil))
    linies = parteix(p['text'], tema.font(34), x1 - x0 - 260)
    for k, linia in enumerate(linies):
        o.append(obj(f'dialeg:{p["des_de"]}:{k}', 'text', x=(x0 + x1) / 2, y=1006 + (k - (len(linies) - 1) / 2) * 44,
                     text=linia, mida=34, color=c['text'], ancora='mm', z=61, **estil))
    return o


TERMINAL, TERMINAL_PROPIA = vistes.TERMINAL, (856, 154, 1000, 772)     # amb pestanyes a sobre
DE_QUI = {'ona': 'Terminal de l’Ona', 'pau': 'Terminal d’en Pau', 'berta': 'Terminal de la Berta',
          'nil': 'Terminal d’en Nil'}


def dibuixa_pestanyes(e, tema):
    """Una pestanya per personatge; la de qui escriu és encesa."""
    if 'terminals' not in e:
        return []
    c, o, elenc = tema.colors, [], e['elenc']
    x, _, w, _ = vistes.TERMINAL
    ample = (w - 14 * (len(elenc) - 1)) / len(elenc)
    for i, qui in enumerate(elenc):
        x0, viva = x + i * (ample + 14), qui == e['actiu']
        extra = {'opacitat': 1 if viva else .5, 'durada': .35}
        o.append(obj(f'pestanya:{qui}', 'rect', x=x0, y=94, w=ample, h=52, radi=14, gruix=3 if viva else 1,
                     fons=c['terminal_capcalera' if viva else 'fons'], vora=COLORS[qui], **extra))
        o.append(obj(f'pestanya:cara:{qui}', 'retrat', x=x0 + 10, y=99, mida=42, qui=qui, des_de=-1, fins=-1, z=1,
                     **extra))
        o.append(obj(f'pestanya:nom:{qui}', 'text', x=x0 + 62, y=120, text=DE_QUI[qui], mida=22, color=COLORS[qui],
                     pes='negreta' if viva else 'mitja', ancora='lm', z=1, **extra))
    return o


PER_A_QUI = (('u', 'user', 'propietària', '#7FA2FF'), ('g', 'group', 'grup', '#C79BFF'),
             ('o', 'others', 'la resta', '#FF9D6E'), ('a', 'all', 'tothom', None))
PERMISOS = (('r', 'read', 'llegir'), ('w', 'write', 'escriure'), ('x', 'execute', 'executar'))


def paraula(o, id, x, y, lletra, angles, catala, tema, color, viu=1, mida=27, **extra):
    """La paraula anglesa amb la lletra del permís encesa i, a sota, què vol dir."""
    c, font = tema.colors, tema.font(mida, 'negreta', codi=True)
    i = angles.index(lletra)
    for k, (tros, to) in enumerate(((angles[:i], c['text']), (lletra, color), (angles[i + 1:], c['text']))):
        if tros:
            o.append(obj(f'{id}:{k}', 'text', x=x + font.getlength(angles[:i] if k == 1 else angles[:i + 1] if k else ''),
                         y=y, text=tros, mida=mida, codi=True, pes='negreta', color=to, ancora='lm', opacitat=viu,
                         **extra))
    o.append(obj(f'{id}:ca', 'text', x=x, y=y + mida * .95, text=catala, mida=mida * .8, color=c['secundari'],
                 ancora='lm', opacitat=viu, **extra))


def taula(tema, x, y, w, columnes=3, files='ugoa', ordre=None, id='taula', **extra):
    """El patró de chmod: per a qui, què fem i quin permís. `ordre` encén les peces d’una ordre."""
    c, o = tema.colors, []
    parts = ((0, .4, 'PER A QUI', [(l, a, t, k or c['text']) for l, a, t, k in PER_A_QUI if l in files]),
             (.4, .27, 'QUÈ FEM', [('+', None, 'afegir', c['en_marxa']), ('-', None, 'treure', c['error'])]),
             (.67, .33, 'QUIN PERMÍS', [(*p, c['avis']) for p in PERMISOS]))
    for n, (dx, dw, titol, fila) in enumerate(parts[:columnes]):
        x0, ample = x + dx * w, dw * w - 12
        triada = ordre and ordre[n]
        o.append(obj(f'{id}:titol:{n}', 'text', x=x0 + ample / 2, y=y + 14, text=titol, mida=21, pes='negreta',
                     color=c['secundari'], ancora='mm', z=2, **extra))
        for f, (lletra, angles, catala, color) in enumerate(fila):
            fy, encesa = y + 40 + f * 84, triada == lletra
            viu = 1 if encesa or not triada else .35
            o.append(obj(f'{id}:{n}:{lletra}', 'rect', x=x0, y=fy, w=ample, h=74, radi=12, z=2, gruix=3 if encesa else 1,
                         fons=c['terminal_capcalera' if encesa else 'fons'], vora=color if encesa else c['vora'],
                         opacitat=viu, **extra))
            o.append(obj(f'{id}:{n}:{lletra}:l', 'text', x=x0 + 32, y=fy + 37, text=lletra, mida=38, codi=True,
                         pes='negreta', color=color, ancora='mm', z=3, opacitat=viu, **extra))
            if angles:
                paraula(o, f'{id}:{n}:{lletra}:p', x0 + 62, fy + 25, lletra, angles, catala, tema, color, viu, z=3,
                        **extra)
            else:
                o.append(obj(f'{id}:{n}:{lletra}:ca', 'text', x=x0 + 62, y=fy + 37, text=catala, mida=25,
                             color=c['text'], ancora='lm', z=3, opacitat=viu, **extra))
    return o


def dibuixa_taula(e, tema):
    k = e.get('taula')
    if not k:
        return []
    c, o = tema.colors, []
    x, y, w, _ = vistes.DIAGRAMA
    ordre = k.get('ordre')
    peces = ordre or ['?', '?', '?']
    tons = (dict((q[0], q[3]) for q in PER_A_QUI).get(peces[0]) or c['text'],
            c['error' if peces[1] == '-' else 'en_marxa'], c['avis'])
    font = tema.font(54, 'negreta', codi=True)
    lletra = font.getlength('m')
    x0 = x + w / 2 - lletra * 4.6
    o.append(obj('patro:chmod', 'text', x=x0, y=y + 120, text='chmod', mida=54, codi=True, pes='negreta',
                 color=c['text'], ancora='lm', z=2))
    for n, (peca, to) in enumerate(zip(peces, tons)):
        if n >= k.get('columnes', 3):
            break
        px = x0 + lletra * (6 + n * 1.35)
        o.append(obj(f'patro:caixa:{n}', 'rect', x=px - 4, y=y + 80, w=lletra + 8, h=80, radi=10, z=2, gruix=2,
                     fons=c['fons'], vora=to if ordre else c['vora']))
        o.append(obj(f'patro:{n}:{peca}', 'text', x=px + lletra / 2, y=y + 120, text=peca, mida=54, codi=True,
                     pes='negreta', color=to if ordre else c['secundari'], ancora='mm', z=3, corba='rebot',
                     durada=.6, entra={'escala': .7, 'dy': 0}))
    return o + taula(tema, x + 26, y + 208, w - 40, k.get('columnes', 3), k.get('files', 'ugoa'), ordre)


def dibuixa_fitxa(e, tema):
    """El resum per aturar i copiar: a l’esquerra, com es llegeixen els permisos; a la dreta, com es canvien."""
    k = e.get('fitxa')
    if not k:
        return []
    c, W, o = tema.colors, tema.mida[0], []
    estil = dict(durada=.7, retard=.3, entra={'dy': 24})

    def text(id, x, y, contingut, mida, color='text', **extra):
        o.append(obj(f'fitxa:{id}', 'text', x=x, y=y, text=contingut, mida=mida, color=c.get(color, color), z=2,
                     **{'ancora': 'mm', **estil, **extra}))

    text('titol', W / 2, 62, 'EN RESUM', 28, 'accent', pes='negreta')
    if k['visibles'] >= 3:
        text('atura', W - 64, 62, 'Atura el vídeo i copia-la', 24, 'secundari', ancora='rm')
    for lat, x in (('ls', 64), ('chmod', 976)):
        if lat == 'chmod' and k['visibles'] < 3:
            continue
        o.append(obj(f'fitxa:{lat}', 'rect', x=x, y=104, w=880, h=806, fons=c['panell'], vora=c['vora'], gruix=1,
                     radi=22, z=0, **estil))
    text('ls:que', 504, 148, 'Llegir els permisos', 30, pes='negreta')
    text('ls:ordre', 504, 200, 'ls -l', 36, 'accent', codi=True, pes='negreta')
    casella = 68
    x0 = 504 - (10 * casella + 3 * 26) / 2
    for i, lletra in enumerate(k['cadena']):
        n = (i + 2) // 3
        x = x0 + i * casella + n * 26
        color = c['text'] if not n else PER_A_QUI[n - 1][3]
        o.append(obj(f'fitxa:caixa:{i}', 'rect', x=x + 3, y=246, w=casella - 6, h=92, fons=c['fons'], vora=color, gruix=2,
                     radi=10, z=1, **estil))
        text(f'lletra:{i}', x + casella / 2, 292, lletra, 48, color, codi=True, pes='negreta')
    text('tipus', x0 + casella / 2, 366, 'tipus', 24, 'secundari')
    for n, (_, angles, catala, color) in enumerate(PER_A_QUI[:3], 1):
        text(f'paper:{n}', x0 + (3 * n - .5) * casella + n * 26, 366, catala, 26, color, pes='negreta')
    if k['visibles'] >= 2:
        for f, (lletra, angles, catala) in enumerate(PERMISOS):
            y = 424 + f * 112
            o.append(obj(f'fitxa:fila:{f}', 'rect', x=184, y=y, w=640, h=96, fons=c['fons'], vora=c['vora'], gruix=1,
                         radi=14, z=1, **estil))
            text(f'fila:{f}:l', 234, y + 48, lletra, 54, 'avis', codi=True, pes='negreta')
            paraula(o, f'fitxa:fila:{f}:p', 300, y + 32, lletra, angles, catala, tema, c['avis'], mida=36, z=2, **estil)
        text('no', 504, 800, 'Un guionet vol dir que aquell permís no hi és', 27, 'secundari')
    if k['visibles'] >= 3:
        text('chmod:que', 1416, 148, 'Canviar els permisos', 30, pes='negreta')
        text('chmod:ordre', 1416, 200, 'chmod o+r plan.txt', 36, 'accent', codi=True, pes='negreta')
        o += taula(tema, 1004, 246, 836, id='fitxa:taula', **estil)
        for f, (ordre, que) in enumerate((('g+w', 'el grup hi pot escriure'), ('o-r', 'la resta no el pot llegir'),
                                          ('+x', 'tothom el pot executar'))):
            y = 684 + f * 66
            text(f'exemple:{f}', 1040, y, ordre, 38, 'accent', codi=True, pes='negreta', ancora='lm')
            text(f'exemple:{f}:que', 1160, y, que, 29, ancora='lm')
    return o


TROSSOS = (('usuari', 1, 'propietària'), ('grup', 4, 'grup'), ('altres', 7, 'la resta'))


def dibuixa_persones(e, tema):
    """Els permisos d’un fitxer: a sota de cada tros de tres lletres, la persona a qui toca i què pot fer.
    La lletra que encara no s’ha explicat (`lletres`) no surt; `prova` marca a qui li ha funcionat."""
    k = e.get('persones')
    if not k:
        return []
    c, o = tema.colors, []
    x, y, w, _ = vistes.DIAGRAMA
    salt = dict(corba='rebot', durada=.6, entra={'escala': .8, 'dy': 0})
    o.append(obj(f'pers:fitxer:{k["fitxer"]}', 'text', x=x + w / 2, y=y + 76, text=k['fitxer'], mida=32,
                 color=c['text'], codi=True, pes='negreta', ancora='mm', z=2))
    cadena, actiu = k.get('cadena'), k.get('actiu')
    casella, lletres = 58, k.get('lletres', '')

    def caselles(primera, x0, nom, color):
        for j, lletra in enumerate(cadena[primera:primera + (3 if primera else 1)]):
            encesa = actiu in (None, nom)
            o.append(obj(f'pers:caixa:{primera + j}', 'rect', x=x0 + j * casella + 3, y=y + 116, w=casella - 6, h=82,
                         fons=c['fons'], vora=color if encesa else c['vora'], gruix=3 if actiu == nom else 1, radi=10,
                         z=2, **salt))
            o.append(obj(f'pers:lletra:{primera + j}:{lletra}', 'text', x=x0 + (j + .5) * casella, y=y + 157,
                         text=lletra, mida=44, color=color if encesa else c['secundari'], codi=True, pes='negreta',
                         ancora='mm', z=3, **salt))

    if cadena:
        caselles(0, x + 28, 'tipus', c['text'])
    for i, (qui, (nom, primera, paper)) in enumerate(zip(e.get('elenc', []), TROSSOS)):
        color = COLORS[qui]
        # Sense la cadena, les tres persones van centrades; amb la cadena, cadascuna a sota del seu tros.
        x0 = x + 110 + i * 214 if cadena else x + 78 + i * 214
        mig = x0 + 1.5 * casella
        viu = 1 if actiu in (None, nom) else .4
        o.append(obj(f'pers:cara:{qui}', 'retrat', x=mig - 66, y=y + 226, mida=132, qui=qui, des_de=-1, fins=-1,
                     cara={True: 'alegre', False: 'trista'}.get(k.get('prova', {}).get(qui)), opacitat=viu, z=2,
                     durada=.5))
        o.append(obj(f'pers:nom:{qui}', 'text', x=mig, y=y + 386, text=NOMS[qui], mida=30, color=color, pes='negreta',
                     ancora='mm', z=2, opacitat=viu))
        if cadena:
            caselles(primera, x0, nom, color)
            o.append(obj(f'pers:paper:{qui}', 'text', x=mig, y=y + 420, text=paper, mida=23, color=c['secundari'],
                         ancora='mm', z=2, opacitat=viu))
        if qui in k.get('prova', {}):
            be = k['prova'][qui]
            o.append(obj(f'pers:prova:{qui}:{be}', 'punt', x=mig + 50, y=y + 340, r=21, z=4,
                         color=c['en_marxa' if be else 'error'], **salt))
            o.append(obj(f'pers:prova:marca:{qui}:{be}', 'marca', x=mig + 50, y=y + 340, mida=9, ok=be, gruix=5,
                         color=c['terminal_fons'], z=5, **salt))
        for f, (lletra, angles, catala) in enumerate(PERMISOS):
            if not cadena or lletra not in lletres:
                continue
            pot, fy = cadena[primera + f] == lletra, y + 462 + f * 74
            o.append(obj(f'pers:fila:{qui}:{f}', 'rect', x=mig - 100, y=fy, w=200, h=62, radi=12, z=1, gruix=2,
                         fons=c['accent_suau'] if pot else c['fons'], vora=c['en_marxa'] if pot else c['vora'],
                         opacitat=viu, entra={'dy': 16}))
            paraula(o, f'pers:que:{qui}:{f}', mig - 86, fy + 21, lletra, angles, catala, tema,
                    color if pot else c['secundari'], viu * (1 if pot else .6), 24, z=2, entra={'dy': 16})
            o.append(obj(f'pers:pot:{qui}:{f}:{pot}', 'marca', x=mig + 80, y=fy + 31, mida=8, ok=pot, gruix=4,
                         color=c['en_marxa' if pot else 'error'], z=2, opacitat=viu, **salt))
    return o


def dibuixa_pregunta(e, tema):
    """La pregunta, a la part baixa de la terminal: opcions i una barra amb el temps per pensar."""
    q = e.get('pregunta')
    if not q:
        return []
    c, o = tema.colors, []
    x, y, w, h = vistes.TERMINAL
    n = len(q['opcions'])
    alt = 122 + n * 62
    x0, y0, ample = x + 24, y + h - 24 - alt, w - 48
    estil = dict(durada=.45, corba='suau', entra={'dy': 24})
    o.append(obj('pregunta', 'rect', x=x0, y=y0, w=ample, h=alt, fons=c['panell'], vora=c['avis'], gruix=2, radi=18,
                 z=5, **estil))
    o.append(obj('pregunta:titol', 'text', x=x0 + 28, y=y0 + 36, text='QUÈ EN PENSES?' if n else 'EL TEU TORN',
                 mida=22, color=c['avis'], pes='negreta', ancora='lm', z=6, **estil))
    o.append(obj('pregunta:pausa', 'text', x=x0 + ample - 28, y=y0 + 36, text='Atura el vídeo si vols més temps',
                 mida=22, color=c['secundari'], ancora='rm', z=6, **estil))
    for i, opcio in enumerate(q['opcions'], 1):
        fy = y0 + 66 + (i - 1) * 62
        bona, dolenta = q.get('resolta') and i == q['correcta'], q.get('resolta') and i != q['correcta']
        extra = {**estil, 'opacitat': .4 if dolenta else 1}
        o.append(obj(f'pregunta:{i}', 'rect', x=x0 + 24, y=fy, w=ample - 48, h=52, radi=12, z=6,
                     fons=c['accent_suau'] if bona else c['fons'], vora=c['en_marxa'] if bona else c['vora'],
                     gruix=2, **extra))
        o.append(obj(f'pregunta:{i}:lletra', 'text', x=x0 + 52, y=fy + 26, text='ABC'[i - 1], mida=26,
                     color=c['en_marxa'] if bona else c['avis'], pes='negreta', ancora='mm', z=7, **extra))
        o.append(obj(f'pregunta:{i}:text', 'text', x=x0 + 86, y=fy + 26, text=opcio, mida=28, color=c['text'],
                     ancora='lm', z=7, **extra))
        if bona:
            o.append(obj('pregunta:marca', 'marca', x=x0 + ample - 56, y=fy + 26, mida=11, ok=True,
                         color=c['en_marxa'], gruix=5, z=7, corba='rebot', entra={'escala': .6, 'dy': 0}))
    o.append(obj('pregunta:temps', 'barra', x=x0 + 28, y=y0 + alt - 32, w=ample - 56, h=10, inici=q['inici'],
                 final=q['final'], fons=c['vora'], color=c['avis'], z=6, **estil))
    return o


# Guió -------------------------------------------------------------------------------------

def qui_parla(a):
    return next((q for q in NOMS if q in a), None)


class GuioDialeg(Guio):
    def __init__(self, tema, inicial, veus):
        super().__init__(tema, inicial, veus)
        self.sons = []
        self.signes = {}

    def clau(self, opcions=None, estat=None, **canvis):
        aplica(self.e, estat, self.t)
        self.e.update(canvis)
        objectes = vistes.objectes(self.e, self.tema) + dibuixa_dialeg(self.e, self.tema)
        if self.e.get('fitxa'):
            objectes = [o for o in objectes if o['id'].startswith(('subtitol', 'dialeg', '_camera'))]
            objectes += dibuixa_fitxa(self.e, self.tema)
        elif not self.e.get('resum') and not self.e.get('apren'):
            objectes += dibuixa_persones(self.e, self.tema) + dibuixa_pregunta(self.e, self.tema) \
                + dibuixa_taula(self.e, self.tema) + dibuixa_pestanyes(self.e, self.tema)
        for o in objectes:
            if 'terminals' in self.e and o['id'] == 'terminal':
                o.update(vora=COLORS[self.e['actiu']], gruix=3)
            if 'terminals' in self.e and o['id'] == 'terminal:titol':
                o.update(text=DE_QUI[self.e['actiu']], id=f'terminal:titol:{self.e["actiu"]}')
            if o['tipus'] == 'ordre' and o['simbol'][:-1] in COLORS:
                o['prompt'] = COLORS[o['simbol'][:-1]]
        self.linia.clau(self.t, objectes, **(opcions or {}))
        self.e['terminal'] = [{**l, 'instant': False} if l.get('instant') else l
                              for l in self.e.get('terminal') or []]

    def usa(self, qui):
        """Passa a la terminal d’un altre personatge; si no en té de pròpia, només canvia el prompt."""
        self.e['prompt'] = qui + self.signes.get(qui, '$')
        if 'terminals' in self.e and qui != self.e['actiu']:
            self.e['terminals'][self.e['actiu']] = self.e['terminal']
            self.e.update(actiu=qui, terminal=self.e['terminals'].get(qui, []))

    def frase(self, a):
        """Prepara la frase de l’acció a partir d’ara i torna quan acaba, amb la pausa."""
        qui = qui_parla(a)
        if not qui:
            return self.t + a.get('pausa', 1.2)
        inici = self.t + .12
        fi = inici + self.veu.diu(inici, qui, a)
        self.e['parla'] = {'qui': qui, 'text': a[qui], 'des_de': inici, 'fins': fi, 'cara': a.get('cara')}
        return fi + a.get('pausa', PAUSA)

    def accio(self, a):
        # La resposta marcada es queda fins a la frase següent.
        if (self.e.get('pregunta') or {}).get('resolta') or 'escriu' in a or 'tecla' in a:
            self.e.pop('pregunta', None)
        self.e.pop('nota', None)
        self.e.pop('premuda', None)
        # A l’esquerra només hi cap un esquema: el nou substitueix l’altre.
        for nou, vell in (('persones', 'taula'), ('taula', 'persones')):
            if (a.get('estat') or a.get('mostra') or {}).get(nou):
                self.e.pop(vell, None)
        if 'usuari' in a:
            self.usa(a['usuari'])
        if 'escriu' in a:
            fi = self.frase(a)
            self.escriu(a['escriu'], None, a.get('mostra'))
            self.t = max(self.t, fi)
        elif 'executa' in a:
            self.resol()
            self.clau()
            self.t += .3
            for linia in a['executa']:
                linia = linia if isinstance(linia, dict) else {'text': str(linia)}
                for k, tros in enumerate(self.parteix(linia['text'], bool(linia.get('etiqueta')))):
                    self._linia(tipus=linia.get('tipus', 'sortida'), text=tros,
                                etiqueta=None if k else linia.get('etiqueta'))
            # Després d’un cd, el prompt nou ja és el de l’altra carpeta.
            self.e.update({k: v for k, v in (a.get('estat') or {}).items() if k in ('aqui', 'prompt')})
            if a.get('demana'):
                # L’ordre espera una resposta: encara no hi ha prompt.
                self._linia(tipus='ordre', text='', inici=self.t, cps=CPS, simbol=a['demana'], resposta=True)
            else:
                self._linia(tipus='ordre', text='', inici=self.t, cps=CPS, simbol=self.simbol(), buida=True)
            fi = self.frase(a)
            self.clau(estat=a.get('estat'))
            self.t = fi
        elif 'respon' in a:
            fi = self.frase(a)
            if 'prompt' in (a.get('estat') or {}):
                self.e['prompt'] = a['estat']['prompt']
            self.tecla({'tecla': '', 'mes': a['respon'], 'sortida': a.get('sortida', []), 'prompt': not a.get('demana'),
                        'estat': a.get('estat'), 'espera': 0})
            if a.get('demana'):
                self._linia(tipus='ordre', text='', inici=self.t, cps=CPS, simbol=a['demana'], resposta=True)
                self.clau()
            self.t = max(self.t, fi)
        elif 'pantalla' in a and 'tecla' not in a:
            self.clau()
            self.t += .3
            self.pantalla(a['pantalla'])
            fi = self.frase(a)
            self.clau(estat=a.get('estat'))
            self.t = fi
        elif 'tecla' in a:
            fi = self.frase(a)
            # Només Ctrl+C i Ctrl+Z deixen un prompt nou; `sortida` i `repeteix` són la llista de noms que ensenya Tab.
            self.tecla({**{k: a.get(k) for k in ('tecla', 'linia', 'mes', 'simbol', 'repeteix', 'surt', 'estat')},
                        **({'pantalla': a['pantalla']} if 'pantalla' in a else {}), 'mostra_tecla': 'pantalla' in a,
                        'sortida': a.get('sortida', []), 'prompt': a['tecla'] in ('Ctrl+C', 'Ctrl+Z'), 'espera': 0})
            self.t = max(self.t, fi)
        else:
            self.resol()
            if a.get('obre'):
                self._linia(tipus='ordre', text='', inici=self.t, cps=CPS, simbol=self.simbol(), buida=True)
            fi = self.frase(a)
            nota = a.get('nota')
            self.clau(estat=a.get('estat'), **({'nota': {'part': nota[0], 'text': nota[1]}} if nota else {}))
            self.t = fi
        if 'pregunta' in a:
            espera = a.get('espera', 4.5)
            self.e['pregunta'] = {'opcions': a['pregunta'], 'correcta': a.get('correcta'),
                                  'inici': self.t, 'final': self.t + espera}
            self.sons.append((self.t, 'pregunta'))
            if 'terminals' in self.e:
                # El que ja hi havia puja, perquè la pregunta no tapi ni això ni la sortida que vindrà.
                lliure = vistes.TERMINAL[3] - 84 - 24 - 122 - 62 * len(a['pregunta'])
                self.e['terminal'] = self.e['terminal'][2 - int(lliure // vistes.LINIA_H):]
            self.clau()
            self.t += espera

    def resol(self):
        """Marca la resposta bona de la pregunta que hi ha a la pantalla."""
        pregunta = self.e.get('pregunta')
        if pregunta:
            self.e['pregunta'] = {**pregunta, 'resolta': True}
            self.sons.append((self.t + .25, 'resposta'))

    def simbol(self):
        """El prompt: fix, amb `prompt`, o el de la carpeta on som, amb `aqui`."""
        return self.e.get('prompt') or vistes.prompt(self.e.get('aqui', vistes.CASA), self.e.get('shell', 'bash'),
                                                     self.e.get('casa', vistes.CASA))

    def bloc(self, n, total, prompt=True, estat=None, continua=False):
        """Un bloc nou: la terminal es neteja i queda un prompt buit. `estat` és d’on parteix el bloc."""
        for marca in (*MARQUES, 'pregunta', 'nota'):
            self.e.pop(marca, None)
        aplica(self.e, estat)
        self.e.update(pas=(n, total))
        if continua or self.e.get('terminal') and 'terminals' in self.e:
            return
        self.e['terminal'] = []
        if not prompt:
            return
        self._linia(tipus='ordre', text='', inici=self.t, cps=CPS, simbol=self.simbol(), buida=True)


def valida(ll):
    """Errors del guió que, si no, només es veurien al vídeo."""
    elenc = ll.get('personatges', ['ona', 'pau'])
    if not 2 <= len(elenc) <= 3 or set(elenc) - set(NOMS):
        raise ValueError(f'Els personatges han de ser dos o tres d’aquests: {", ".join(NOMS)}.')
    for bloc in ll['blocs']:
        for a in bloc['accions']:
            if (qui_parla(a) or elenc[0]) not in elenc:
                raise ValueError(f'«{a[qui_parla(a)]}» la diu algú que no és a `personatges`.')
            opcions = a.get('pregunta')
            if opcions and not 1 <= a.get('correcta', 0) <= len(opcions):
                raise ValueError(f'Falta la resposta correcta de la pregunta «{a[qui_parla(a)]}».')
            if not qui_parla(a) and not {'executa', 'escriu', 'tecla', 'respon'} & set(a):
                raise ValueError(f'Una acció no té qui la digui: {a}')


def serie(carpeta):
    """La carpeta de la sèrie, que és la primera cap amunt amb serie.yaml."""
    return next(p for p in carpeta.resolve().parents if (p/'serie.yaml').exists())


def guio(carpeta, tema, veus):
    ll = yaml.safe_load((carpeta/'dialeg.yaml').read_text(encoding='utf-8'))
    valida(ll)
    numero, blocs = int(carpeta.name[:2]), ll['blocs']
    g = GuioDialeg(tema, {'elenc': ll.get('personatges'), 'llico': (numero, ll['titol']), 'pas': (0, len(blocs))}, veus)
    aplica(g.e, ll.get('estat'))
    vistes.TERMINAL, vistes.LINIES_MAX = (TERMINAL_PROPIA, 12) if ll.get('terminals') else (TERMINAL, 13)
    g.signes = ll.get('signes', {})
    if ll.get('terminals'):
        g.e.update(terminals={}, actiu=g.e['prompt'][:-1])
    for t, objectes, opcions in capcalera.targeta(tema, numero, *ll['capcalera']):
        g.linia.clau(t, objectes, **opcions)
    g.t = capcalera.DURADA
    fi = g.frase(ll['presentacio'])
    g.linia.clau(g.t, list(g.linia.claus[-1]['objectes'].values()) + dibuixa_dialeg(g.e, tema))
    g.t = fi + .2
    g.e['progres'] = (g.t, None)
    if 'objectiu' in ll:
        fi = g.frase(ll['objectiu'])
        g.clau(apren={'punts': ll['objectiu']['punts']})
        g.t = max(fi, g.t + 4.5)
        g.clau({'retard': .3}, apren=None)
    for n, bloc in enumerate(blocs, 1):
        g.bloc(n, len(blocs), bloc.get('prompt', True), bloc.get('estat'), bloc.get('continua', False))
        for a in bloc['accions']:
            g.accio(a)
        g.t += .5
    final = g.t
    g.e.pop('pregunta', None)
    practica = ll.get('practica')
    resum = {'idees': [i[qui_parla(i)] for i in ll['resum']], 'practica': practica and practica['text']}
    for k, idea in enumerate(ll['resum'], 1):
        fi = g.frase(idea)
        g.clau(**({'fitxa': {'cadena': ll['fitxa'], 'visibles': k}} if 'fitxa' in ll
                  else {'resum': {**resum, 'visibles': k}}))
        g.t = fi + .2
    if practica:
        fi = g.frase(practica)
        g.clau(resum={**resum, 'visibles': len(ll['resum']) + 1})
    g.t = fi + (6 if 'fitxa' in ll else 2.5)
    for clau in g.linia.claus:
        if 'progres' in clau['objectes']:
            clau['objectes']['progres']['final'] = final
    return g


# Muntatge ---------------------------------------------------------------------------------

def escriu_srt(frases, cami):
    def marca(t):
        ms = round(t * 1000)
        return f'{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}'
    cami.write_text('\n'.join(f'{i}\n{marca(f["t"])} --> {marca(f["t"] + f["durada"])}\n{NOMS[f["qui"]]}: {f["text"]}\n'
                              for i, f in enumerate(frases, 1)), encoding='utf-8')


def pista(g, build):
    """Sintonia, frases i sons de les preguntes, cadascun al seu instant."""
    capcalera.genera_sintonia(build/'sintonia-original.wav')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', build/'sintonia-original.wav', '-af',
                    'loudnorm=I=-20:TP=-2:LRA=7', '-ar', '48000', '-ac', '2', build/'sintonia.wav'], check=True)
    genera_so(build/'pregunta.wav', [76, 81], 9, .07)
    genera_so(build/'resposta.wav', [74, 78, 81], 7, .07)
    peces = [(0, build/'sintonia.wav')] + [(f['t'], f['wav']) for f in g.veu.frases if f['wav']] \
        + [(t, build/f'{so}.wav') for t, so in g.sons]
    entrades = [x for _, wav in peces for x in ('-i', wav)]
    filtres = [f'[{i}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={round(t * 1000)}:all=1[p{i}]'
               for i, (t, _) in enumerate(peces)]
    filtres.append(''.join(f'[p{i}]' for i in range(len(peces)))
                   + f'amix=inputs={len(peces)}:normalize=0:dropout_transition=0,apad,atrim=duration={g.t},'
                     'loudnorm=I=-16:LRA=7:TP=-1.6[a]')
    cami = build/'pista.wav'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', *entrades, '-filter_complex', ';'.join(filtres), '-map', '[a]',
                    '-ar', '48000', '-c:a', 'pcm_s16le', cami], check=True)
    return cami


def fes_pintor(tema):
    pintor = Pintor(tema)
    pintor.tipus.update({**vistes.tipus(pintor), 'retrat': retrat})
    return pintor


class Tram:
    """Un tros de la línia de temps, per dibuixar-lo en un altre procés amb `renderitza`."""

    def __init__(self, linia, tema, inici):
        self.linia, self.pintor, self.tema, self.inici = linia, fes_pintor(tema), tema, inici

    def en(self, t):
        return self.linia.en(t + self.inici)

    def fotograma(self, escena, t):
        return self.pintor.fotograma(escena, t + self.inici)


def renderitza_tram(linia, tema, inici, fotogrames, fps, desti):
    tram = Tram(linia, tema, inici / fps)
    renderitza(tram, tram, (fotogrames - .5) / fps, fps, desti)


def renderitza_en_parts(linia, tema, durada, fps, build):
    total = math.ceil(durada * fps)
    talls = [total * k // PROCESSOS for k in range(PROCESSOS + 1)]
    parts = [build/f'part{k}.mp4' for k in range(PROCESSOS)]
    with ProcessPoolExecutor(PROCESSOS) as grup:
        tasques = [grup.submit(renderitza_tram, linia, tema, a, b - a, fps, part)
                   for a, b, part in zip(talls, talls[1:], parts)]
        for tasca in tasques:
            tasca.result()
    (build/'parts.txt').write_text(''.join(f"file '{p.name}'\n" for p in parts))
    muda = build/'muda.mp4'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-i', build/'parts.txt', '-c', 'copy', muda],
                   check=True)
    return muda


def produeix(carpeta, config, args):
    carpeta = carpeta.resolve()
    videos = serie(carpeta)/config.get('videos', 'output')
    if videos.is_symlink() and not videos.exists():
        raise SystemExit(f'No trobo {videos.readlink()}: connecta el disc on es desen els vídeos.')
    sortida, build = carpeta/'output', carpeta/'build/dialeg'
    sortida.mkdir(exist_ok=True)
    build.mkdir(parents=True, exist_ok=True)
    tema = Tema.de_serie(config)
    g = guio(carpeta, tema, Veus(carpeta/'audio/dialeg', args.veu))
    pintor = fes_pintor(tema)
    # Un fotograma cap al final de cada frase, quan tot ja és a lloc.
    moments = [round((f['t'] + f['durada'] * .9) * config['fps']) / config['fps'] for f in g.veu.frases]
    moments += [round((q - .5) * config['fps']) / config['fps'] for q in
                sorted({c['objectes']['pregunta:temps']['final'] for c in g.linia.claus
                        if 'pregunta:temps' in c['objectes']})]
    moments.sort()
    captures = {t: pintor.fotograma(g.linia.en(t), t) for t in moments}
    if not args.fotos:
        muda = renderitza_en_parts(g.linia, tema, g.t, config['fps'], build)
        video = videos/'dialegs'/f'{carpeta.name}.mp4'
        video.parent.mkdir(exist_ok=True)
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', muda, '-i', pista(g, build), '-map', '0:v', '-map', '1:a',
                        '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', video],
                       check=True)
        escriu_srt(g.veu.frases, sortida/'dialeg.srt')
        print(video)
    print(f'Durada: {g.t // 60:.0f} min {g.t % 60:02.0f} s, {len(g.veu.frases)} frases')
    w, h, columnes = 640, 360, 4
    full = Image.new('RGB', (columnes * w, -(-len(captures) // columnes) * h), 'black')
    for i, im in enumerate(captures.values()):
        full.paste(im.resize((w, h), Image.LANCZOS), (i % columnes * w, i // columnes * h))
    full.save(sortida/'dialeg-fotos.jpg', quality=88)
    print(f'Full de contacte: {sortida/"dialeg-fotos.jpg"}')


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('cami', type=Path, help='Carpeta amb dialeg.yaml')
    parser.add_argument('--veu', nargs='?', const='eleven', choices=('eleven', 'local'),
                        help='Genera les veus de l’Ona i en Pau: eleven (per defecte) o local')
    parser.add_argument('--fotos', action='store_true', help='Només el full de contacte, sense vídeo')
    args = parser.parse_args()
    config = yaml.safe_load((serie(args.cami)/'serie.yaml').read_text(encoding='utf-8'))
    produeix(args.cami, config, args)


if __name__ == '__main__':
    main()
