"""Tema visual d’una sèrie: mida del fotograma, paleta i fonts.

Cada sèrie pot definir `tema` a `serie.yaml`; si no en té, fa servir el tema fosc de la
sèrie de Git. Els colors de `tema.colors` sobreescriuen els del tema fosc, de manera
que una paleta incompleta continua funcionant.
"""
from functools import lru_cache
from pathlib import Path

from PIL import ImageColor, ImageFont

FOSC = {
    'fons': '#0D1422', 'panell': '#151F31', 'vora': '#2C3A50', 'ombra': '#00000000',
    'text': '#F5F7FC', 'secundari': '#AAB8CD', 'accent': '#FF845E', 'accent_suau': '#2A2230',
    'en_marxa': '#71E2B6', 'aturat': '#AAB8CD', 'error': '#F17878', 'avis': '#EEC36E',
    'destacat': '#B8A0FF', 'terminal_fons': '#080F1C', 'terminal_capcalera': '#151F31',
}

FONT_DIRS = [Path.home()/'Library/Fonts', Path('/Library/Fonts'), Path('/System/Library/Fonts'),
             Path('/System/Library/Fonts/Supplemental'), Path('/usr/share/fonts/truetype'),
             Path('/usr/share/fonts/opentype')]
# Pesos que fan servir les vistes. Cada candidat és (fitxer, índex de la col·lecció o
# nom de la variació). Si la família del tema no hi és, es prova la següent.
FAMILIES = {
    'Inter': {p: [(f'Inter-{n}.ttf', 0), (f'Inter-{n}.otf', 0), ('InterVariable.ttf', n)]
              for p, n in (('regular', 'Regular'), ('mitja', 'Medium'), ('negreta', 'Bold'))},
    'JetBrains Mono': {p: [(f'JetBrainsMono-{n}.ttf', 0)]
                       for p, n in (('regular', 'Regular'), ('mitja', 'Medium'), ('negreta', 'Bold'))},
    'Arial': {'regular': [('Arial.ttf', 0)], 'mitja': [('Arial.ttf', 0)], 'negreta': [('Arial Bold.ttf', 0)]},
    'SF': {p: [('SFNS.ttf', n)] for p, n in (('regular', 'Regular'), ('mitja', 'Medium'), ('negreta', 'Semibold'))},
    'Helvetica Neue': {'regular': [('HelveticaNeue.ttc', 0)], 'mitja': [('HelveticaNeue.ttc', 10)],
                       'negreta': [('HelveticaNeue.ttc', 1)]},
    'SF Mono': {p: [('SFNSMono.ttf', n)] for p, n in (('regular', 'Regular'), ('mitja', 'Medium'), ('negreta', 'Semibold'))},
    'Menlo': {'regular': [('Menlo.ttc', 0)], 'mitja': [('Menlo.ttc', 0)], 'negreta': [('Menlo.ttc', 1)]},
    'DejaVu Sans': {'regular': [('dejavu/DejaVuSans.ttf', 0)], 'mitja': [('dejavu/DejaVuSans.ttf', 0)],
                    'negreta': [('dejavu/DejaVuSans-Bold.ttf', 0)]},
    'DejaVu Sans Mono': {p: [('dejavu/DejaVuSansMono.ttf', 0)] for p in ('regular', 'mitja', 'negreta')},
}
PESOS_SF = {'Regular': 400, 'Medium': 510, 'Semibold': 590, 'Bold': 700}
RECANVIS = {'text': ['SF', 'Helvetica Neue', 'Arial', 'DejaVu Sans'],
            'codi': ['SF Mono', 'Menlo', 'DejaVu Sans Mono']}


def _carrega(fitxer, quin, mida):
    for carpeta in FONT_DIRS:
        cami = carpeta/fitxer
        if not cami.exists():
            continue
        if isinstance(quin, int):
            return ImageFont.truetype(str(cami), mida, index=quin)
        font = ImageFont.truetype(str(cami), mida)
        font.set_variation_by_name(quin)
        eixos = font.get_variation_axes()
        noms = [e['name'] for e in eixos]
        if b'Optical Size' in noms:
            # La instància amb nom és per a 28 punts: més petit, les lletres s’enganxen (el «:» de
            # «localhost:8000» desapareix dins la «t»). La mida òptica ha de ser la del text.
            valors = [e['default'] for e in eixos]
            valors[noms.index(b'Optical Size')] = min(max(mida, eixos[noms.index(b'Optical Size')]['minimum']),
                                                      eixos[noms.index(b'Optical Size')]['maximum'])
            if b'Weight' in noms:
                valors[noms.index(b'Weight')] = PESOS_SF.get(quin, 400)
            font.set_variation_by_axes(valors)
        return font
    return None


class Tema:
    def __init__(self, nom='fosc', mida=(1280, 720), colors=None, fonts=None):
        self.nom = nom
        self.mida = tuple(mida)
        self.colors = {**FOSC, **(colors or {})}
        self.fonts = {'text': 'Arial', 'codi': 'Menlo', **(fonts or {})}

    @classmethod
    def de_serie(cls, config):
        """Tema definit a `serie.yaml` (`tema`) o, si no n’hi ha, el fosc de Git."""
        tema = (config or {}).get('tema') or {}
        return cls(tema.get('nom', 'fosc'), tema.get('resolucio', (1280, 720)),
                   tema.get('colors'), tema.get('fonts'))

    def color(self, nom):
        """Color RGBA a partir del nom de la paleta o d’un valor #RRGGBB[AA]."""
        return ImageColor.getcolor(self.colors.get(nom, nom), 'RGBA')

    def font(self, mida, pes='regular', codi=False):
        return self._font(round(mida), pes, 'codi' if codi else 'text')

    @lru_cache(maxsize=None)
    def _font(self, mida, pes, tipus):
        for familia in [self.fonts[tipus]] + RECANVIS[tipus]:
            for fitxer, quin in FAMILIES.get(familia, {}).get(pes, []):
                font = _carrega(fitxer, quin, mida)
                if font:
                    return font
        raise RuntimeError(f'No hi ha cap font disponible per a «{self.fonts[tipus]}» ({tipus}, {pes}).')


DEFECTE = Tema()
