"""Capa d’animació: escenes d’objectes amb identificador estable i transicions automàtiques.

Una vista descriu cada moment com una llista d’objectes (`obj`). Una `Linia` guarda
aquests moments amb el temps en què comencen i, per a qualsevol instant, calcula
l’escena intermèdia comparant identificadors:

- un objecte que només és al moment nou entra (s’esvaeix cap amunt i creix lleument);
- un objecte que hi és als dos interpola posició, mida, opacitat i colors;
- un objecte que ja no hi és surt (s’esvaeix).

Si un moment nou arriba abans que acabi la transició anterior, parteix de l’escena tal
com es veia en aquell instant, de manera que no hi ha salts. El `Pintor` dibuixa
l’escena amb el tema de la sèrie, amb vores i ombres suavitzades.

    linia = Linia()
    linia.clau(0, [obj('fila', 'rect', x=40, y=80, w=300, h=56)])
    linia.clau(1, [obj('fila', 'rect', x=40, y=80, w=300, h=56, fons='accent_suau')])
    imatge = Pintor(tema).fotograma(linia.en(1.2), 1.2)
"""
import math
from functools import lru_cache
import subprocess

from PIL import Image, ImageColor, ImageDraw, ImageFilter


def lineal(t):
    return t


def sortida(t):
    return 1 - (1 - t) ** 3


def rebot(t):
    """Sortida amb un rebot lleu: l’objecte passa una mica de la mida final i hi torna."""
    c = 1.5
    return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2


def suau(t):
    return -(math.cos(math.pi * t) - 1) / 2


CORBES = {'lineal': lineal, 'sortida': sortida, 'rebot': rebot, 'suau': suau}
ENTRADA = {'opacitat': 0, 'dy': 18, 'escala': .97}
SORTIDA = {'opacitat': 0}


def clamp(t):
    return max(0.0, min(1.0, t))


def obj(id, tipus, **props):
    return {'id': id, 'tipus': tipus, **props}


def _es_color(valor):
    return isinstance(valor, str) and valor.startswith('#') and len(valor) in (7, 9)


def _mescla_color(a, b, p):
    ca, cb = ImageColor.getcolor(a, 'RGBA'), ImageColor.getcolor(b, 'RGBA')
    return '#' + ''.join(f'{round(x + (y - x) * p):02X}' for x, y in zip(ca, cb))


def mescla(a, b, p):
    """Valor intermedi entre a i b; el que no es pot interpolar canvia a la meitat."""
    if a == b:
        return b
    numeric = (int, float)
    if isinstance(a, numeric) and isinstance(b, numeric) and not isinstance(a, bool) and not isinstance(b, bool):
        return a + (b - a) * p
    if _es_color(a) and _es_color(b):
        return _mescla_color(a, b, p)
    if isinstance(a, (tuple, list)) and isinstance(b, (tuple, list)) and len(a) == len(b):
        return type(b)(mescla(x, y, p) for x, y in zip(a, b))
    return b if p >= .5 else a


def _desplaca(o, canvis):
    v = dict(o)
    v['opacitat'] = canvis.get('opacitat', 0) * o.get('opacitat', 1)
    for eix, clau in (('x', 'dx'), ('y', 'dy')):
        if eix in o and clau in canvis:
            v[eix] = o[eix] + canvis[clau]
    if 'escala' in canvis:
        v['escala'] = o.get('escala', 1) * canvis['escala']
    return v


NEUTRES = {'opacitat': 1, 'escala': 1}  # valor d’una propietat que l’objecte no indica


def _mescla_obj(a, b, p):
    def valor(o, altre, k):
        return o[k] if k in o else NEUTRES.get(k, altre.get(k))
    return {k: mescla(valor(a, b, k), valor(b, a, k), p) for k in {**a, **b}}


class Linia:
    """Successió de moments (claus) amb transicions automàtiques entre ells."""

    def __init__(self, durada=.55, corba='sortida', escalonat=.06):
        self.defecte = {'durada': durada, 'corba': corba, 'escalonat': escalonat}
        self.claus = []
        self._inicis = {}

    def clau(self, temps, objectes, **opcions):
        if self.claus and temps < self.claus[-1]['temps']:
            raise ValueError(f'Les claus han d’anar en ordre: {temps} < {self.claus[-1]["temps"]}')
        self.claus.append({'temps': temps, 'objectes': {o['id']: o for o in objectes},
                           **self.defecte, **opcions})
        self._inicis.clear()

    @property
    def final(self):
        return self.claus[-1]['temps'] if self.claus else 0

    def en(self, t):
        index = max((i for i, c in enumerate(self.claus) if c['temps'] <= t), default=None)
        return {} if index is None else self._estat(index, t)

    def _inici(self, index):
        if index == 0:
            return {}
        if index not in self._inicis:
            self._inicis[index] = self._estat(index - 1, self.claus[index]['temps'])
        return self._inicis[index]

    def _estat(self, index, t):
        clau, abans = self.claus[index], self._inici(index)
        local, ara, grups = t - clau['temps'], clau['objectes'], {}
        resultat = {}
        for id in list(ara) + [id for id in abans if id not in ara]:
            b, a = ara.get(id), abans.get(id)
            retard = 0
            if a is None:
                # Els objectes d’un mateix `grup` entren junts. L’escalonat es limita perquè
                # una escena plena no trigui a aparèixer.
                ordre = grups.setdefault(b.get('grup', id), len(grups))
                retard = min(ordre * clau['escalonat'], clau.get('escalonat_max', .36))
                # `retard` (de la clau o de l’objecte) espera que surti el que hi havia.
                retard += b.get('retard', clau.get('retard', 0))
            font = b or a
            durada = font.get('durada', clau['durada'])
            p = 1 if durada <= 0 else clamp((local - retard) / durada)
            p = CORBES[font.get('corba', clau['corba'])](p)
            if a is None:
                a = _desplaca(b, {**ENTRADA, **b.get('entra', {})})
            if b is None:
                if p >= 1:
                    continue
                b = _desplaca(a, {**SORTIDA, **a.get('surt', {})})
            resultat[id] = _mescla_obj(a, b, p) if p < 1 else b
        return resultat


@lru_cache(maxsize=256)
def _forma(w, h, radi, color, vora=None, gruix=2, ombra=None, escala=3):
    """Rectangle arrodonit suavitzat (i la seva ombra) com a imatge RGBA amb marge."""
    marge = 28 if ombra else 2
    W, H = w + 2 * marge, h + 2 * marge
    sortida = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    if ombra:
        mascara = Image.new('L', (W, H), 0)
        ImageDraw.Draw(mascara).rounded_rectangle((marge, marge + 6, marge + w, marge + h + 6), radi, fill=255)
        mascara = mascara.filter(ImageFilter.GaussianBlur(14))
        capa = Image.new('RGBA', (W, H), ImageColor.getcolor(ombra, 'RGBA')[:3] + (0,))
        capa.putalpha(mascara.point(lambda v: v * ImageColor.getcolor(ombra, 'RGBA')[3] // 255))
        sortida.alpha_composite(capa)

    def ple(inset, fill):
        gran = Image.new('L', (W * escala, H * escala), 0)
        ImageDraw.Draw(gran).rounded_rectangle(
            ((marge + inset) * escala, (marge + inset) * escala, (marge + w - inset) * escala,
             (marge + h - inset) * escala), max(0, radi - inset) * escala, fill=255)
        alfa = gran.resize((W, H), Image.LANCZOS)
        capa = Image.new('RGBA', (W, H), ImageColor.getcolor(fill, 'RGBA'))
        capa.putalpha(alfa.point(lambda v: v * ImageColor.getcolor(fill, 'RGBA')[3] // 255))
        sortida.alpha_composite(capa)

    if vora:
        ple(0, vora)
        ple(gruix, color)
    else:
        ple(0, color)
    return sortida, marge


@lru_cache(maxsize=128)
def _anell(radi, gruix, color):
    escala, costat = 4, 2 * radi + 4
    gran = Image.new('L', (costat * escala, costat * escala), 0)
    c = costat * escala / 2
    ImageDraw.Draw(gran).ellipse((c - radi * escala, c - radi * escala, c + radi * escala, c + radi * escala),
                                 outline=255, width=max(1, int(gruix * escala)))
    capa = Image.new('RGBA', (costat, costat), ImageColor.getcolor(color, 'RGBA'))
    capa.putalpha(gran.resize((costat, costat), Image.LANCZOS))
    return capa


class Pintor:
    """Dibuixa una escena amb el tema d’una sèrie. Les sèries hi poden afegir tipus propis."""

    def __init__(self, tema, tipus=None):
        self.tema = tema
        self.tipus = {'rect': self.rect, 'text': self.text, 'punt': self.punt, 'linia': self.linia,
                      'flux': self.flux, 'ordre': self.ordre, 'marca': self.marca, 'barra': self.barra,
                      'camera': lambda *a: None,
                      **(tipus or {})}

    def color(self, nom):
        valor = self.tema.colors.get(nom, nom)
        return valor if len(valor) == 9 else valor + 'FF'

    def fotograma(self, escena, t):
        im = Image.new('RGB', self.tema.mida, self.tema.colors['fons'])
        ordre = sorted(escena.values(), key=lambda o: o.get('z', 0))
        for o in ordre:
            if not o.get('fix'):
                im = self._dibuixa(im, o, t)
        camera = escena.get('_camera')
        if camera and camera.get('zoom', 1) > 1.001:
            im = self._enquadra(im, camera)
        for o in ordre:
            if o.get('fix'):
                im = self._dibuixa(im, o, t)
        return im

    def _dibuixa(self, im, o, t):
        opacitat = o.get('opacitat', 1)
        if opacitat <= .01:
            return im
        if opacitat >= .99:
            self.tipus[o['tipus']](im, o, t)
            return im
        capa = im.copy()
        self.tipus[o['tipus']](capa, o, t)
        return Image.blend(im, capa, opacitat)

    def _enquadra(self, im, camera):
        W, H = im.size
        w, h = W / camera['zoom'], H / camera['zoom']
        x = min(max(camera.get('cx', W / 2) - w / 2, 0), W - w)
        y = min(max(camera.get('cy', H / 2) - h / 2, 0), H - h)
        return im.resize((W, H), Image.BICUBIC, box=(x, y, x + w, y + h))

    # Tipus d’objecte bàsics ------------------------------------------------------------

    def rect(self, im, o, t):
        escala = o.get('escala', 1)
        w, h = max(1, round(o['w'] * escala)), max(1, round(o['h'] * escala))
        x, y = o['x'] + (o['w'] - w) / 2, o['y'] + (o['h'] - h) / 2
        forma, marge = _forma(w, h, round(o.get('radi', 12) * escala), self.color(o.get('fons', 'panell')),
                              self.color(o['vora']) if o.get('vora') else None, o.get('gruix', 2),
                              self.color(o.get('ombra_color', 'ombra')) if o.get('ombra') else None)
        im.paste(forma, (round(x) - marge, round(y) - marge), forma)

    def font(self, o):
        return self.tema.font(o.get('mida', 22) * o.get('escala', 1), o.get('pes', 'regular'), o.get('codi', False))

    def text(self, im, o, t):
        ImageDraw.Draw(im).text((o['x'], o['y']), o['text'], font=self.font(o),
                                fill=self.color(o.get('color', 'text')), anchor=o.get('ancora', 'la'))

    def punt(self, im, o, t):
        r = o.get('r', 7) * o.get('escala', 1)
        forma, marge = _forma(round(2 * r), round(2 * r), round(r), self.color(o.get('color', 'accent')))
        im.paste(forma, (round(o['x'] - r) - marge, round(o['y'] - r) - marge), forma)
        if 'pols_des_de' in o:
            # Un anell que creix i s’esvaeix marca el canvi d’estat.
            p = (t - o['pols_des_de']) / .9
            if 0 <= p < 1:
                radi = round(r + 3 * r * sortida(p))
                c = ImageColor.getcolor(self.color(o.get('color', 'accent')), 'RGBA')
                anell = _anell(radi, 2.5, '#%02X%02X%02X%02X' % (c[:3] + (round(200 * (1 - p)),)))
                im.paste(anell, (round(o['x'] - anell.width / 2), round(o['y'] - anell.height / 2)), anell)

    def linia(self, im, o, t):
        """Línia (o fletxa) suavitzada, opcionalment discontínua."""
        punts = [(o['x1'], o['y1']), (o['x2'], o['y2'])]
        self._traca(im, punts, self.color(o.get('color', 'vora')), o.get('gruix', 3),
                    o.get('discontinua', False), o.get('fletxa', False))

    def _traca(self, im, punts, color, gruix, discontinua=False, fletxa=False):
        e = 4
        xs, ys = [p[0] for p in punts], [p[1] for p in punts]
        x0, y0 = int(min(xs)) - 20, int(min(ys)) - 20
        w, h = int(max(xs)) - x0 + 20, int(max(ys)) - y0 + 20
        mascara = Image.new('L', (w * e, h * e), 0)
        d = ImageDraw.Draw(mascara)
        (ax, ay), (bx, by) = [((x - x0) * e, (y - y0) * e) for x, y in punts]
        llarg = math.hypot(bx - ax, by - ay) or 1
        ux, uy = (bx - ax) / llarg, (by - ay) / llarg
        fi = llarg - (gruix * 4 * e if fletxa else 0)
        pas = 14 * e if discontinua else fi
        s = 0
        while s < fi:
            s2 = min(fi, s + pas)
            d.line((ax + ux * s, ay + uy * s, ax + ux * s2, ay + uy * s2), fill=255, width=int(gruix * e))
            s = s2 + (9 * e if discontinua else 0)
        if fletxa:
            px, py, mida = -uy, ux, gruix * 2.6 * e
            d.polygon([(bx, by), (bx - ux * mida * 1.6 + px * mida, by - uy * mida * 1.6 + py * mida),
                       (bx - ux * mida * 1.6 - px * mida, by - uy * mida * 1.6 - py * mida)], fill=255)
        capa = Image.new('RGBA', (w, h), ImageColor.getcolor(color, 'RGBA'))
        capa.putalpha(mascara.resize((w, h), Image.LANCZOS))
        im.paste(capa, (x0, y0), capa)

    def flux(self, im, o, t):
        """Paquets que recorren un camí. Si `ok` és fals, s’aturen a `atura` i hi apareix ✕."""
        (ax, ay), (bx, by) = (o['x1'], o['y1']), (o['x2'], o['y2'])
        color = self.color(o.get('color', 'accent'))
        self._traca(im, [(ax, ay), (bx, by)], self.color(o.get('guia', 'vora')), 2, True, False)
        local, ok = t - o.get('des_de', 0), o.get('ok', True)
        limit = 1 if ok else o.get('atura', .7)
        periode = o.get('periode', .9)
        for i in range(o.get('paquets', 3)):
            p = (local - i * periode / 3) / periode
            if p < 0 or (p > 1 and not o.get('continu', ok)):
                continue
            p = p % 1 if ok else min(p, 1)
            if not ok and local > periode * 1.4:
                continue
            q = sortida(p) * limit
            x, y = ax + (bx - ax) * q, ay + (by - ay) * q
            self.punt(im, {'x': x, 'y': y, 'r': 7, 'color': color}, t)
        if not ok and local > periode:
            self.marca(im, {'x': ax + (bx - ax) * limit, 'y': ay + (by - ay) * limit, 'mida': 13,
                            'ok': False, 'color': 'error', 'gruix': 5}, t)

    def barra(self, im, o, t):
        """Barra de progrés que s’omple contínuament entre `inici` i `final` (en segons)."""
        self.rect(im, {**o, 'radi': o['h'] / 2, 'fons': o.get('fons', 'vora')}, t)
        p = clamp((t - o['inici']) / max(o['final'] - o['inici'], .001))
        if p * o['w'] >= o['h']:
            self.rect(im, {**o, 'w': p * o['w'], 'radi': o['h'] / 2, 'fons': o.get('color', 'accent')}, t)

    def marca(self, im, o, t):
        """✔ o ✕ dibuixats amb traços: no depenen que la font tingui els símbols."""
        x, y, m = o['x'], o['y'], o.get('mida', 10) * o.get('escala', 1)
        color, gruix = self.color(o.get('color', 'text')), o.get('gruix', 3)
        if o.get('ok', True):
            self._traca(im, [(x - m, y), (x - m * .3, y + m * .7)], color, gruix)
            self._traca(im, [(x - m * .3, y + m * .7), (x + m, y - m * .7)], color, gruix)
        else:
            for s in (-1, 1):
                self._traca(im, [(x - m, y - m * s), (x + m, y + m * s)], color, gruix)

    def ordre(self, im, o, t):
        """Ordre de terminal que s’escriu caràcter a caràcter, amb cursor i parts ressaltades."""
        font = self.font({**o, 'codi': True})
        d = ImageDraw.Draw(im)
        x, y = o['x'], o['y']
        simbol = o.get('simbol', '$')
        if simbol:
            # Sense símbol (un editor a pantalla completa), el text comença al marge.
            d.text((x, y), simbol, font=font, fill=self.color(o.get('prompt', 'accent')))
            x += font.getlength(simbol + ' ')
        text = o['text']
        n = len(text) if 'inici' not in o or not text else int(
            clamp((t - o['inici']) * o.get('cps', 30) / len(text)) * len(text))
        for part in o.get('destaca', []):
            ini = text.find(part)
            if 0 <= ini and ini + len(part) <= n:
                x0, x1 = x + font.getlength(text[:ini]), x + font.getlength(text[:ini + len(part)])
                self.rect(im, {'x': x0 - 5, 'y': y - 5, 'w': x1 - x0 + 10, 'h': font.size + 12, 'radi': 6,
                               'fons': o.get('destaca_color', 'accent_suau')}, t)
        d.text((x, y), text[:n], font=font, fill=self.color(o.get('color', 'text')))
        if o.get('cursor', True) and (n < len(text) or int(t * 2) % 2 == 0):
            cx = x + font.getlength(text[:n]) + 2
            d.rectangle((cx, y + 1, cx + font.size * .55, y + font.size + 3), fill=self.color('accent'))


def renderitza(linia, pintor, durada, fps, desti, previsualitzacions=None):
    """Codifica la línia de temps a MP4 (sense àudio). Torna els fotogrames demanats."""
    w, h = pintor.tema.mida
    codificador = subprocess.Popen(
        ['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', str(fps),
         '-i', 'pipe:0', '-an', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p',
         '-movflags', '+faststart', str(desti)], stdin=subprocess.PIPE)
    captures = {}
    try:
        for n in range(math.ceil(durada * fps)):
            t = n / fps
            im = pintor.fotograma(linia.en(t), t)
            if previsualitzacions and any(abs(t - p) < .5 / fps for p in previsualitzacions):
                captures[round(t, 2)] = im.copy()
            codificador.stdin.write(im.tobytes())
        codificador.stdin.close()
        if codificador.wait() != 0:
            raise RuntimeError('Ha fallat la codificació del vídeo.')
    except BaseException:
        codificador.kill()
        codificador.wait()
        raise
    return captures
