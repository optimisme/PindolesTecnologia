import unittest

from motor import apren
from motor.tema import Tema


class GuioFals:
    """Guarda les frases i les claus, com el Guio de les sèries, sense veu ni vistes."""

    def __init__(self):
        self.t, self.frases, self.claus = 0, [], []

    def diu(self, text, minim=2.4, **canvis):
        self.frases.append((text, canvis))
        self.t += minim

    def clau(self, opcions=None, **canvis):
        self.claus.append((opcions, canvis))


class Apren(unittest.TestCase):
    def test_sense_apren_no_fa_res(self):
        g = GuioFals()
        apren.narra(g, {'titol': 'Moure’s'}, str)
        self.assertEqual((g.t, g.frases, g.claus), (0, [], []))

    def test_llegeix_els_punts_un_a_un_i_buida_la_pantalla(self):
        g = GuioFals()
        apren.narra(g, {'apren': ['U.', 'Dos.', 'Tres.']}, str)
        self.assertEqual([f[0] for f in g.frases], [apren.PRESENTACIO, 'U.', 'Dos.', 'Tres.'])
        self.assertEqual([f[1]['apren']['visibles'] for f in g.frases], [0, 1, 2, 3])
        self.assertEqual(g.claus, [(apren.TORNADA, {'apren': None})])

    def test_un_sol_punt_com_a_text(self):
        self.assertEqual(apren.punts({'apren': 'Només una idea.'}), ['Només una idea.'])

    def test_dibuixa_els_punts_visibles(self):
        ids = []
        afegeix = lambda id, *args, **extra: ids.append(id)  # noqa: E731
        tema = Tema(mida=(1920, 1080))
        apren.dibuixa({'punts': ['U.', 'Dos.', 'Tres.'], 'visibles': 2}, tema, afegeix, afegeix, {})
        self.assertIn('apren:etiqueta', ids)
        self.assertIn('apren:1:text', ids)
        self.assertNotIn('apren:2:text', ids)


if __name__ == '__main__':
    unittest.main()
