import unittest

from web.genera import Pagina, PaginaDialeg, PaginaDocker, PaginaGit, carrils, html_git, PaginaSql, PaginaWeb, PaginaXarxes, Text, plantilla, acolorit, baixada, extensio, html_codi, html_codi, html_bloc, html_parelles, html_terminal, minuscula

CONFIG = {'normal': ['verbose'], 'codi': ['ssh', 'known_hosts'],
          'escrit': {'ermessenda arrova server': 'ermessenda@server', 'Control C': 'Ctrl+C'}}


class TestText(unittest.TestCase):
    def setUp(self):
        self.text = Text(CONFIG, '../', {14: 'ssh-agent'})

    def test_la_llengua_parlada_passa_a_escrita(self):
        self.assertEqual(self.text('Escrivim ermessenda arrova server.'),
                         'Escrivim <code>ermessenda@server</code>.')
        self.assertEqual(self.text('Ho parem amb Control C.'), 'Ho parem amb Ctrl+C.')
        self.assertIn('<code>.pub</code>', self.text('Acaba en punt [[pub]].'))

    def test_les_opcions_dites_es_tornen_a_escriure(self):
        self.assertEqual(self.text('Amb guionet ela i guionet a.'), 'Amb <code>-l</code> i <code>-a</code>.')
        self.assertEqual(self.text('Guionet erra majúscula mira més.'), '<code>-R</code> mira més.')
        self.assertEqual(self.text('Guionet ela a les ajunta.'), '<code>-la</code> les ajunta.')
        self.assertEqual(self.text('Doble guionet [[help]] ajuda.'), '<code>--help</code> ajuda.')
        self.assertEqual(self.text('El guionet final.'), 'El guionet final.')

    def test_els_termes_son_codi_o_paraules(self):
        self.assertEqual(self.text('[[known_hosts]]'), '<code>known_hosts</code>')
        self.assertEqual(self.text('vol dir [[verbose]]'), 'vol dir <i lang="en">verbose</i>')
        self.assertEqual(self.text('[[U D P]]'), 'UDP')

    def test_una_marca_dins_d_una_altra_es_una_sola(self):
        self.assertEqual(self.text('Amb [[repeat(1, [[minmax()]])]].'), 'Amb <code>repeat(1, minmax())</code>.')

    def test_el_codi_seguit_es_ajunta(self):
        self.assertEqual(self.text('Amb ssh -v ho veiem.'), 'Amb <code>ssh -v</code> ho veiem.')

    def test_un_nom_propi_va_com_el_text(self):
        text = Text({'noms': ['Docker Hub'], 'codi': ['ls']}, '../', {})
        self.assertEqual(text('De [[Docker Hub]].'), 'De Docker Hub.')
        self.assertEqual(text('Engega’ls amb ls.'), 'Engega’ls amb <code>ls</code>.')

    def test_les_paraules_catalanes_no_son_opcions(self):
        self.assertEqual(self.text('Dona-li la clau.'), 'Dona-li la clau.')

    def test_una_llico_es_un_enllac(self):
        self.assertEqual(self.text('Com a la lliçó 14.'), 'Com a la <a href="../ssh-agent/">lliçó 14</a>.')
        self.assertEqual(self.text('Com a la lliçó 99.'), 'Com a la lliçó 99.')

    def test_avisa_del_que_no_sap_escriure(self):
        self.text('Una adreça I P.')
        self.assertEqual(len(self.text.avisos), 1)

    def test_escapa_l_html(self):
        self.assertIn('&lt;b&gt;', self.text('un <b>'))


class TestDialeg(unittest.TestCase):
    def pagina(self, *accions, **dades):
        pagina = PaginaDialeg({'estat': {'casa': '/home/ona', 'aqui': '/home/ona'}, **dades}, Text(CONFIG, '../', {}))
        for accio in accions:
            pagina.accio(accio)
        return pagina

    def test_la_sortida_queda_sota_l_ordre(self):
        pagina = self.pagina({'escriu': 'ls', 'ona': 'Ho miro.'}, {'executa': ['trip'], 'pau': 'Ja ho tens.'})
        self.assertEqual([b['tipus'] for b in pagina.blocs], ['dialeg', 'terminal', 'dialeg'])
        self.assertEqual([l['text'] for l in pagina.blocs[1]['linies']], ['ls', 'trip'])

    def test_si_hi_ha_una_frase_entremig_l_ordre_es_repeteix(self):
        pagina = self.pagina({'escriu': 'ls'}, {'pau': 'Què sortirà?'}, {'executa': ['trip']})
        self.assertEqual([l['text'] for l in pagina.blocs[-1]['linies']], ['ls', 'trip'])

    def test_una_pregunta_de_l_ordre_porta_la_resposta_al_costat(self):
        pagina = self.pagina({'escriu': 'rm -i a'}, {'executa': [], 'demana': 'remove a?'}, {'respon': 'n'})
        self.assertEqual([(l.get('simbol'), l['text']) for l in pagina.blocs[-1]['linies']], [('~$', 'rm -i a'), ('remove a?', 'n')])

    def test_cada_personatge_te_la_seva_terminal(self):
        pagina = self.pagina({'escriu': 'ls', 'usuari': 'nil'}, terminals=True, personatges=['ona', 'nil'])
        self.assertEqual(pagina.blocs[0]['nom'], 'Terminal d’en Nil')
        self.assertEqual(pagina.blocs[0]['linies'][0]['simbol'], 'nil$')

    def test_la_resposta_de_la_pregunta_no_es_veu_fins_que_la_demanes(self):
        pagina = self.pagina({'ona': 'Quantes?', 'pregunta': ['Una', 'Dues'], 'correcta': 2})
        self.assertIn('<details><summary>Mira la resposta</summary><p><b>B.</b> Dues</p>', html_bloc(pagina.blocs[-1]))

    def test_un_camp_desconegut_es_un_error(self):
        with self.assertRaises(ValueError):
            self.pagina({'ona': 'Hola', 'inventat': 1})


class TestPagina(unittest.TestCase):
    def pagina(self, *accions):
        pagina = Pagina({'maquina': 'laptop', 'maquines': {'laptop': {}, 'server': {}}}, Text(CONFIG, '../', {}))
        for accio in accions:
            pagina.accio(accio)
        return pagina

    def test_una_frase_partida_es_torna_a_ajuntar(self):
        pagina = self.pagina({'diu': 'Primer el nom,'}, {'diu': 'i després la clau.'}, {'diu': 'Una altra.'})
        self.assertEqual([b['html'] for b in pagina.blocs if b['tipus'] == 'frase'],
                         ['Primer el nom, i després la clau.', 'Una altra.'])

    def test_el_prompt_segueix_la_maquina(self):
        pagina = self.pagina({'ordre': 'ssh lab', 'estat': {'maquina': 'server'}}, {'ordre': 'hostname'})
        simbols = [b['linies'][0]['simbol'] for b in pagina.blocs if b['tipus'] == 'terminal']
        self.assertEqual(simbols, ['ermessenda@laptop:~$', 'ermessenda@server:~$'])

    def test_el_prompt_pot_mostrar_la_carpeta(self):
        pagina = Pagina({'aqui': '/home/ermessenda/docs'}, Text(CONFIG, '../', {}), carpeta=True)
        self.assertEqual(pagina.prompt(), '~/docs$')
        pagina.aplica({'shell': 'zsh'})
        self.assertEqual(pagina.prompt(), 'docs %')

    def test_una_vista_que_creix_surt_una_sola_vegada(self):
        files_ = [[['Tab'], 'completa'], [['Ctrl', 'C'], 'atura']]
        pagina = Pagina({}, Text(CONFIG, '../', {}), carpeta=True)
        for visibles in (1, 2):
            pagina.accio({'diu': 'Una frase.', 'estat': {'tecles': {'files': files_, 'visibles': visibles}}})
        pagina.esquema('Al final')
        vistes = [b for b in pagina.blocs if b['tipus'] == 'vista']
        self.assertEqual([v['valor']['visibles'] for v in vistes], [2])

    def test_una_tecla_continua_la_sortida_que_te_a_sobre(self):
        pagina = self.pagina({'ordre': 'ssh lab', 'sortida': ['password:']},
                             {'tecla': 'Retorn', 'mostra_tecla': True, 'sortida': ['Welcome']})
        self.assertEqual(len(pagina.terminals), 1)
        self.assertEqual([l['tipus'] for l in pagina.terminals[0]['linies']], ['ordre', 'sortida', 'tecla', 'sortida'])

    def test_la_marca_prefereix_la_paraula_sencera(self):
        pagina = self.pagina({'ordre': 'ls', 'sortida': ['sshd_config  sshd_config.d'],
                              'estat': {'destaca': {'text': 'sshd_config'}}})
        self.assertIn('<mark>sshd_config</mark>  sshd_config.d', html_terminal(pagina.terminals[0]))

    def test_un_camp_nou_no_passa_desapercebut(self):
        with self.assertRaises(ValueError):
            self.pagina({'inventat': 1})

    def test_el_titol_conserva_les_majuscules_dels_noms(self):
        self.assertEqual(minuscula('ProxyJump'), 'ProxyJump')
        self.assertEqual(minuscula('Un port'), 'un port')


class TestPaginaDocker(unittest.TestCase):
    def pagina(self, inicial=None):
        return PaginaDocker(inicial, Text(CONFIG, '../', {}))

    def test_els_contenidors_es_van_actualitzant(self):
        pagina = self.pagina()
        pagina.aplica({'contenidor': {'nom': 'web', 'estat': 'creat', 'port': '80'}})
        pagina.aplica({'contenidor': {'nom': 'web', 'estat': 'marxa', 'publicat': '8080'}})
        self.assertEqual(pagina.e['contenidors'], [{'nom': 'web', 'estat': 'marxa', 'port': '80', 'publicat': '8080'}])
        pagina.aplica({'contenidor': {'nom': 'web', 'esborra': True}})
        self.assertEqual(pagina.e['contenidors'], [])

    def test_l_ordre_porta_el_seu_simbol_i_la_sortida_el_seu_tipus(self):
        pagina = self.pagina()
        pagina.accio({'ordre': 'ls /', 'simbol': '/ #', 'sortida': ['no'], 'tipus': 'error'})
        linies = pagina.terminals[0]['linies']
        self.assertEqual((linies[0]['simbol'], linies[1]['tipus']), ('/ #', 'error'))
        self.assertEqual(pagina.terminals[0]['shell'], 'HelloDocker')

    def test_l_esquema_surt_quan_canvia(self):
        pagina = self.pagina({'imatges': ['nginx:1.27']})
        pagina.esquema('Punt de partida')
        pagina.esquema('Al final')
        pagina.accio({'diu': 'Una frase.', 'estat': {'contenidor': {'nom': 'web', 'estat': 'marxa'}}})
        pagina.esquema('Al final')
        dibuixos = [b for b in pagina.blocs if b['tipus'] == 'docker']
        self.assertEqual([b['titol'] for b in dibuixos], ['Punt de partida', 'Al final'])
        self.assertEqual(dibuixos[1]['nous'], {'web'})
        self.assertIn('en marxa', html_bloc(dibuixos[1]))

    def test_un_camí_que_falla_queda_anotat(self):
        pagina = self.pagina({'imatges': ['nginx:1.27']})
        pagina.accio({'diu': 'Una frase.', 'estat': {'flux': {'cami': ['curl', 'port:8080'], 'ok': False, 'nota': 'ningú'}}})
        pagina.esquema('Al final')
        self.assertIn('curl → port 8080: ningú', html_bloc(pagina.blocs[-1]))

    def test_un_concepte_surt_una_sola_vegada_i_acabat(self):
        pagina = self.pagina()
        for fase in (1, 2, 3):
            pagina.accio({'diu': 'Una frase.', 'estat': {'concepte': {'nom': 'vm', 'fase': fase}}})
            pagina.esquema('Al final')
        vistes = [b for b in pagina.blocs if b['tipus'] == 'vista']
        self.assertEqual([v['valor']['fase'] for v in vistes], [3])

    def test_l_ordre_d_un_concepte_es_pot_copiar(self):
        pagina = self.pagina()
        pagina.accio({'diu': 'Una frase.', 'estat': {'concepte': {'nom': 'depurar', 'fase': 1, 'ordre': 'docker ps'}}})
        self.assertEqual(pagina.terminals[0]['linies'][0]['text'], 'docker ps')


class TestPaginaWeb(unittest.TestCase):
    def pagina(self):
        return PaginaWeb({'fitxers': {'index.html': '<h1>Hi</h1>\n', 'styles.css': ''}}, Text(CONFIG, '../', {}))

    def test_cada_versio_dels_fitxers_es_guarda_sencera(self):
        pagina = self.pagina()
        pagina.esquema('Punt de partida')
        pagina.accio({'codi': 'h1 {\n  color: red;\n}\n', 'fitxer': 'styles.css', 'resultat': 'Vermell.'})
        self.assertEqual([v['styles.css'] for v in pagina.versions], ['', 'h1 {\n  color: red;\n}\n'])
        self.assertEqual(pagina.blocs[-2]['versio'], 2)

    def test_les_linies_noves_es_marquen(self):
        pagina = self.pagina()
        pagina.accio({'codi': '<h1>Hi</h1>\n<p>Bye</p>\n', 'fitxer': 'index.html'})
        self.assertEqual(pagina.blocs[0]['marca'], {2})
        self.assertIn('class="l nou"><i>2</i><span class="k-etiqueta">&lt;p</span>', html_codi(pagina.blocs[0]))

    def test_cada_tipus_de_fitxer_te_els_seus_colors(self):
        self.assertIn('t-css', html_codi({'nom': 'a/styles.css', 'linies': ['p {'], 'marca': set(), 'copia': ''}))
        self.assertEqual(acolorit('styles.css', 'color: red;'), '<span class="k-atribut">color</span>'
                         '<span class="k-puntuacio">:</span><span class="k-valor"> red</span><span class="k-puntuacio">;</span>')
        self.assertEqual(acolorit('books.txt', '<p>'), '&lt;p&gt;')

    def test_yaml_i_dockerfile_tenen_els_seus_colors(self):
        self.assertEqual(extensio('app/Dockerfile'), 'dockerfile')
        self.assertEqual(extensio('compose.yaml'), extensio('.github/workflows/imatge.yml'))
        self.assertIn('<span class="k-atribut">image</span>', acolorit('compose.yaml', '    image: nginx:1.27'))
        self.assertIn('<span class="k-etiqueta">FROM</span>', acolorit('Dockerfile', 'FROM python:3.12-slim'))

    def test_un_cat_mostra_el_fitxer_amb_el_seu_color(self):
        pagina = PaginaDocker(None, Text(CONFIG, '../', {}))
        pagina.accio({'ordre': 'cat Dockerfile', 'sortida': ['FROM alpine']})
        pagina.accio({'ordre': 'cat notes.txt', 'sortida': ['hola']})
        self.assertIn('fitxer-cat t-dockerfile', html_terminal(pagina.terminals[0]))
        self.assertNotIn('fitxer-cat', html_terminal(pagina.terminals[1]))

    def test_cada_pas_ofereix_l_altre_fitxer(self):
        pagina = PaginaWeb({'fitxers': {'index.html': '<p>Hola</p>', 'styles.css': ''},
                            'estat': {'actiu': 'styles.css', 'dividit': 'index.html'}}, Text(CONFIG, '../', {}))
        pagina.esquema('Punt de partida')
        pagina.fes({'codi': 'p { color: red; }'})
        pagina.esquema('Al final d’aquest pas')
        pagina.fes({'codi': 'p { color: blue; }'})
        pagina.fes({'codi': 'p { color: green; }'})
        altres = [b for b in pagina.blocs if b.get('altre')]
        self.assertEqual([b['nom'] for b in altres], ['index.html'])
        self.assertIn('l’altre fitxer', html_codi(altres[0]))

    def test_el_client_d_sql_te_el_seu_prompt_i_el_seu_nom(self):
        pagina = PaginaSql({'prompt': 'library=#'}, Text(CONFIG, '../', {}), {})
        pagina.accio({'ordre': ['CREATE TABLE a (', 'id INT'], 'sortida': []})
        linia = pagina.terminals[0]['linies'][0]
        self.assertEqual((pagina.terminals[0]['shell'], linia['continua']), ('PostgreSQL', 'library(#'))

    def test_una_taula_nomes_surt_quan_canvia(self):
        pagina = PaginaSql({}, Text(CONFIG, '../', {}), {})
        taula = {'nom': 'books', 'columnes': [['id', 'INT']], 'files': [[1]]}
        pagina.accio({'estat': {'taules': [taula]}})
        pagina.esquema('Pas')
        pagina.accio({'estat': {'taules': [{**taula, 'filtre': [1]}]}})
        pagina.esquema('Pas')
        pagina.accio({'estat': {'taules': [{**taula, 'files': [[1], [2]], 'noves': 1}]}})
        pagina.esquema('Pas')
        self.assertEqual([len(b['taules'][0]['files']) for b in pagina.blocs if b['tipus'] == 'taules'], [1, 2])

    def test_el_left_join_deixa_null_i_el_join_apaga(self):
        v = {'esquerra': {'nom': 'members', 'columnes': ['id'], 'files': [[1], [2]]},
             'dreta': {'nom': 'loans', 'columnes': ['id'], 'files': [[7]]}, 'enllacos': [[1, 7]]}
        self.assertIn('NULL', html_parelles({**v, 'mode': 'left'}))
        self.assertIn('class=apagada', html_parelles({**v, 'mode': 'join'}))

    def test_una_llico_d_un_altre_curs_no_s_enllaca(self):
        text = Text(CONFIG, '../', {1: 'hola'})
        self.assertIn('href', text('Mira la lliçó 1.'))
        self.assertNotIn('href', text('Mira la lliçó 1 del curs de Docker.'))

    def test_cada_pagina_te_el_boto_del_tema_i_el_color_del_curs(self):
        pagina = plantilla('T', 'D', 'sql/select/', '', '../../')
        self.assertIn('<body class="curs-sql">', pagina)
        self.assertIn('id="tema"', pagina)
        self.assertIn('<body>', plantilla('T', 'D', '', '', ''))

    def test_entrar_a_una_maquina_del_laboratori(self):
        pagina = PaginaXarxes({'maquina': 'ordinador'}, Text(CONFIG, '../', {}), {})
        pagina.accio({'entra': 'server'})
        pagina.accio({'ordre': 'ip a', 'sortida': []})
        entrada, ordre = pagina.terminals
        self.assertEqual(entrada['linies'][0]['text'], 'docker compose exec server bash')
        self.assertEqual((entrada['maquina'], ordre['linies'][0]['simbol']), ('ordinador', 'root@server:~#'))

    def test_el_mateix_paquet_surt_una_vegada_per_pas(self):
        pagina = PaginaXarxes({}, Text(CONFIG, '../', {}), {})
        paquet = {'cami': ['laptop', 'router'], 'text': 'ping'}
        pagina.accio({'estat': {'paquets': [paquet]}})
        pagina.accio({'estat': {'paquets': [{**paquet, 'retard': 2}]}})
        self.assertEqual(len(pagina.paquets), 1)

    def test_un_fitxer_llarg_es_pot_baixar(self):
        linies = ['services:'] + [f'  bd{i}: {{}}' for i in range(8)]
        self.assertIn('download="compose.yaml"', baixada('app/compose.yaml', linies))
        self.assertEqual(baixada('compose.yaml', linies[:3]), '')
        self.assertEqual(baixada('styles.css', linies), '')

    def test_una_sortida_resumida_no_es_pot_baixar(self):
        pagina = PaginaDocker(None, Text(CONFIG, '../', {}))
        sortida = ['services:'] + [f'  bd{i}: {{}}' for i in range(8)]
        pagina.accio({'ordre': 'cat compose.yaml', 'sortida': sortida})
        pagina.accio({'ordre': 'cat compose.yaml', 'sortida': [*sortida, {'text': 'x', 'etiqueta': 'resumit'}]})
        self.assertIn('download=', html_terminal(pagina.terminals[0]))
        self.assertNotIn('download=', html_terminal(pagina.terminals[1]))

    def test_un_codi_que_no_es_desa_no_te_pagina(self):
        pagina = self.pagina()
        pagina.accio({'codi': '<h1>Bye</h1>\n', 'fitxer': 'index.html', 'desa': False})
        self.assertEqual(pagina.versions, [])

    def test_sense_html_no_hi_ha_pagina(self):
        pagina = PaginaWeb({'fitxers': {'styles.css': ''}}, Text(CONFIG, '../', {}))
        pagina.esquema('Punt de partida')
        self.assertEqual(pagina.blocs, [])


class TestGit(unittest.TestCase):
    REPO = {'branca': 'main', 'cap': 'b', 'operacio': None, 'stash': [],
            'commits': [{'hash': 'b', 'pares': ['a'], 'refs': ['main'], 'tags': [], 'missatge': 'Add <b>'},
                        {'hash': 'a', 'pares': [], 'refs': [], 'tags': ['v1'], 'missatge': 'First'}],
            'fitxers': [{'nom': 'books.txt', 'carpeta': 'v2', 'stage': 'v1', 'repo': 'v1'}]}

    def pagina(self, *accions):
        captura = {'inici': {'aqui': '/home/ermessenda/book-club', 'repo': self.REPO}, 'accions': list(accions)}
        return PaginaGit({}, Text(CONFIG, '../', {}), captura)

    def test_el_prompt_diu_la_branca_i_l_operacio(self):
        pagina = self.pagina()
        self.assertEqual(pagina.prompt(), '~/book-club (main)$')
        pagina.e['repo'] = {**self.REPO, 'operacio': 'MERGING'}
        self.assertEqual(pagina.prompt(), '~/book-club (main|MERGING)$')
        pagina.e['repo'] = {**self.REPO, 'branca': None}
        self.assertEqual(pagina.prompt(), '~/book-club ((b...))$')

    def test_la_sortida_surt_de_la_captura(self):
        foto = {'aqui': '/home/ermessenda/book-club', 'repo': self.REPO}
        pagina = self.pagina({'accio': 'git status', 'sortida': ['On branch main'], **foto})
        pagina.accio({'ordre': 'git status', 'presenta': 'Mirem.'})
        terminal = next(b for b in pagina.blocs if b['tipus'] == 'terminal')
        self.assertEqual(terminal['linies'][1]['text'], 'On branch main')

    def test_la_branca_principal_es_queda_al_primer_carril(self):
        commits = [{'hash': 'c', 'pares': ['a']}, {'hash': 'b', 'pares': ['a']}, {'hash': 'a', 'pares': []}]
        self.assertEqual(carrils(commits, 'b'), [1, 0, 0])

    def test_les_zones_marquen_el_que_difereix_del_repositori(self):
        html = html_git({'titol': 'Pas', 'repo': self.REPO, 'vista': 'zones'})
        self.assertIn('class="dif">v2', html)
        self.assertIn('Add &lt;b&gt;', html)


if __name__ == '__main__':
    unittest.main()
