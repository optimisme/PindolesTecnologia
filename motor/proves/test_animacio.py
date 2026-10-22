"""Les transicions entre moments són contínues i el tema per defecte és el de Git."""
import unittest

from motor import dibuix
from motor.animacio import Linia, Pintor, obj
from motor.tema import Tema


def fila(**props):
    return obj('fila', 'rect', **{'x': 0, 'y': 100, 'w': 200, 'h': 40, **props})


class TransicionsTest(unittest.TestCase):
    def test_un_objecte_nou_entra_esvaint_se_cap_amunt(self):
        linia = Linia(durada=1, corba='lineal')
        linia.clau(0, [fila()])
        meitat = linia.en(.5)['fila']
        self.assertAlmostEqual(meitat['opacitat'], .5)
        self.assertGreater(meitat['y'], 100)
        self.assertEqual(linia.en(1)['fila'].get('opacitat', 1), 1)

    def test_un_objecte_que_ja_hi_era_interpola_posicio_i_color(self):
        linia = Linia(durada=1, corba='lineal')
        linia.clau(0, [fila(fons='#000000')], durada=0)
        linia.clau(1, [fila(fons='#FFFFFF', x=100)])
        meitat = linia.en(1.5)['fila']
        self.assertAlmostEqual(meitat['x'], 50)
        self.assertEqual(meitat['fons'], '#808080FF')

    def test_un_objecte_que_desapareix_surt_i_despres_ja_no_hi_es(self):
        linia = Linia(durada=1, corba='lineal')
        linia.clau(0, [fila()], durada=0)
        linia.clau(1, [])
        self.assertAlmostEqual(linia.en(1.25)['fila']['opacitat'], .75)
        self.assertNotIn('fila', linia.en(2))

    def test_un_moment_que_interromp_una_transicio_parteix_del_que_es_veia(self):
        linia = Linia(durada=1, corba='lineal')
        linia.clau(0, [fila()])
        linia.clau(.5, [fila(x=100)])
        self.assertAlmostEqual(linia.en(.5)['fila']['opacitat'], .5)
        self.assertAlmostEqual(linia.en(1)['fila']['opacitat'], .75)
        self.assertEqual(linia.en(1.5)['fila']['x'], 100)


class TemaTest(unittest.TestCase):
    def test_sense_tema_es_fa_servir_el_de_git(self):
        tema = Tema.de_serie({})
        self.assertEqual(tema.mida, (dibuix.W, dibuix.H))
        self.assertEqual(tema.colors['fons'], dibuix.BG)
        self.assertEqual(tema.colors['accent'], dibuix.ORANGE)

    def test_el_tema_de_la_serie_sobreescriu_mida_i_colors(self):
        tema = Tema.de_serie({'tema': {'nom': 'clar', 'resolucio': [640, 360], 'colors': {'fons': '#FFFFFF'}}})
        imatge = Pintor(tema).fotograma({}, 0)
        self.assertEqual(imatge.size, (640, 360))
        self.assertEqual(imatge.getpixel((10, 10)), (255, 255, 255))
        self.assertEqual(tema.colors['vora'], dibuix.BORDER)


if __name__ == '__main__':
    unittest.main()
