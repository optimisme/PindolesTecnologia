#!/usr/bin/env python3
"""Web estàtica amb les lliçons escrites, per publicar a GitHub Pages.

Cada sèrie amb un `web.yaml` a la seva carpeta surt a la web. Les pàgines es generen dels
mateixos `llico.yaml` que els vídeos: una correcció a la lliçó arriba a tots dos llocs. El
`web.yaml` només diu el que la lliçó no diu:

    titol         el nom de la sèrie a la web, si no és el de `serie.yaml`
    ordre         la posició de la sèrie a la pàgina principal
    prompt        `carpeta` si el prompt mostra la carpeta on som, sense usuari ni màquina
    esquema       `docker` si la lliçó dibuixa l’ordinador, les imatges i els contenidors;
                  `web` si s’escriu codi i cada versió es veu en funcionament;
                  `sql` si es dibuixen les taules de la base de dades;
                  `xarxes` si es dibuixa el mapa de la xarxa i els paquets que hi viatgen;
                  `git` si es dibuixen les zones i l’historial, a partir de `captura.json`;
                  `dialeg` si les lliçons són converses, a `dialegs/NN-nom/dialeg.yaml`
    mapa          amb `xarxes`: les xarxes, les adreces de cada màquina i per a què serveix
    rutes         {carpeta: nom}, per a les lliçons que es dirien igual
    grups         {nom del grup: primera lliçó}, si `serie.yaml` no porta comentaris
    descripcio    la presentació de la sèrie a l’índex
    cerca         exemples per al cercador de l’índex de la sèrie
    llista        identificador de la llista de YouTube; surt a l’índex de la sèrie
    videos        {nom de la lliçó: identificador de YouTube}; sense, la pàgina no té vídeo
    capitols      amb `dialeg`: {nom de la lliçó: [segon on comença cada pas al vídeo]}
    redireccions  {nom antic d’una lliçó: nom de la que l’ha substituïda}
    noms          termes de [[...]] que són noms propis: van com el text
    normal        termes de [[...]] que són paraules, no codi: van en cursiva
    codi          paraules i ordres que al text van en lletra de codi
    escrit        {el que diu la veu: el que s’escriu}, per a la llengua parlada; una entrada
                  que ja no surt enlloc és un error
    patrons       {expressió regular: el que s’escriu}, per al que es repeteix amb variacions

    python web/genera.py                # escriu la web a web/output
    python -m http.server -d web/output # per mirar-la
"""
import argparse
from difflib import SequenceMatcher
import hashlib
import html
import json
from pathlib import Path
import re
import shutil
import sys
from urllib.parse import quote

import yaml

ARREL = Path(__file__).resolve().parents[1]
WEB = ARREL/'web'
BASE = 'https://optimisme.github.io/PindolesTecnologia/'
NOM_WEB = 'Píndoles de Tecnologia'
USUARI = 'ermessenda'
CASA = '/home/ermessenda'
ROLS = {'laptop': 'des d’on treballem', 'server': 'el servidor', 'bastion': 'la porta d’entrada',
        'ordinador': 'el teu, de veritat'}
LLOCS = {'laptop': 'LOCAL', 'ordinador': 'ORDINADOR'}
SESSIO = ('maquina', 'prompt', 'carpeta')   # el que té cada terminal quan n’hi ha dues
CURTA = 6     # línies d’una sortida que es veu sencera d’un cop d’ull
LLARG = 6     # línies a partir de les quals un fitxer de configuració es pot baixar
PLEGAT = 20   # línies a partir de les quals un fitxer de partida surt plegat
PROP = 2      # línies que no canvien que es deixen al voltant de les noves
# Al començament d’un exemple: el que surt a la consola arriba a la pàgina de la lliçó (web.js).
# Els colors del codi, amb els mateixos trossos que al vídeo (Desenvolupament Web/eines/vistes.py).
HTML = re.compile(r'(?P<comentari><!--.*?(?:-->|$))|(?P<etiqueta></?[!\w-]+)|(?P<tanca>/?>)'
                  r'|(?P<valor>"[^"]*"?)|(?P<atribut>[\w-]+(?==))|(?P<igual>=)')
JS = re.compile(r'(?P<comentari>//.*$)|(?P<valor>"[^"]*"?|\'[^\']*\'?|`[^`]*`?|\b\d+\b)'
                r'|(?P<etiqueta>\b(?:const|let|function|if|else|for|of|return|new)\b)'
                r'|(?P<atribut>(?<=\.)[A-Za-z_]\w*)|(?P<puntuacio>[{}()\[\];.,=])')
CSS = re.compile(r'(?P<comentari>/\*.*?(?:\*/|$))|(?P<atribut>[\w-]+(?=\s*:))|(?P<puntuacio>[{}:;])')
YAML = re.compile(r'(?P<comentari>(?:^|(?<=\s))#.*$)|(?P<atribut>[\w.-]+(?=:(?:\s|$)))|(?P<valor>"[^"]*"?|\'[^\']*\'?)'
                  r'|(?P<puntuacio>:(?=\s|$)|^\s*-(?=\s))')
DOCKERFILE = re.compile(r'(?P<comentari>^\s*#.*$)|(?P<etiqueta>^\s*[A-Z]{2,}\b)|(?P<valor>"[^"]*"?|\'[^\']*\'?)'
                        r'|(?P<puntuacio>[\[\],])')
SQL = re.compile(r"(?P<comentari>--.*$)|(?P<valor>'[^']*'?|\b\d+\b)"
                 r'|(?P<etiqueta>\b(?:CREATE|TABLE|DATABASE|USE|INSERT|INTO|VALUES|SELECT|FROM|WHERE|PRIMARY|KEY|UNIQUE|NOT|NULL|'
                 r'CHECK|DEFAULT|FOREIGN|REFERENCES|DROP|IF|EXISTS|GENERATED|ALWAYS|AS|IDENTITY|AUTO_INCREMENT|LOCK|TABLES|WRITE|UNLOCK)\b)'
                 r'|(?P<atribut>\b(?:INTEGER|INT|TEXT|VARCHAR|DATE|REAL|BOOLEAN)\b)|(?P<puntuacio>[(),;])')
LLENGUES = {'html': HTML, 'svg': HTML, 'js': JS, 'css': CSS, 'yml': YAML, 'dockerfile': DOCKERFILE, 'sql': SQL}
CLAUS_CODI = (r'abstract|as|async|await|break|case|catch|class|const|continue|data|def|defer|deriving|do|elif|else|end|enum|export|extends|'
              r'false|final|fn|for|from|func|function|fun|go|if|impl|implements|import|in|instanceof|interface|let|loop|match|module|mut|new|'
              r'nil|None|null|package|private|protected|pub|public|receive|return|self|spawn|static|struct|super|switch|then|this|throw|trait|'
              r'True|true|try|type|typedef|use|val|var|void|where|while|with|yield')


def llengua(comentari):
    return re.compile(rf'(?P<comentari>{comentari}.*$)|(?P<valor>@?"[^"]*"?|\b\d[\d.]*\b)|(?P<etiqueta>\b(?:{CLAUS_CODI})\b)')


LLENGUES.update({extensio_: llengua('//') for extensio_ in ('pseudo', 'c', 'cpp', 'java', 'go', 'rs', 'm')})
LLENGUES.update({'py': llengua('#'), 'hs': llengua('--'), 'erl': llengua('%')})
NOMS_LLENGUES = {'pseudo': 'Pseudocodi', 'c': 'C', 'cpp': 'C++', 'java': 'Java', 'py': 'Python', 'js': 'JavaScript', 'go': 'Go', 'rs': 'Rust',
                 'hs': 'Haskell', 'm': 'Objective-C', 'erl': 'Erlang'}
ESCENA_AREA = (820, 744)    # la mida de l’esquema, en les mateixes unitats que al vídeo
CAT = re.compile(r'cat ([\w./-]+)')   # una ordre que mostra un fitxer sencer
CONSOLA = ('<script>(function(){function e(t,a){parent.postMessage({consola:t,text:[].map.call(a,function(x){'
           'return typeof x=="object"?JSON.stringify(x):String(x)}).join(" ")},"*")}'
           '["log","info","warn","error"].forEach(function(t){var o=console[t];console[t]=function(){e(t,arguments);'
           'o.apply(console,arguments)}});addEventListener("error",function(v){e("error",[v.message])})})()</script>')
MARQUES = ('salt', 'fantasma', 'ressalta', 'esborra', 'nota_arbre', 'destaca', 'macos')   # duren una ordre
# Com es diuen les opcions d’una lletra: «guionet ela» és -l i «guionet erra majúscula», -R.
LLETRES = {'a': 'a', 'be': 'b', 'ce': 'c', 'cu': 'q', 'de': 'd', 'e': 'e', 'efa': 'f', 'ela': 'l', 'ena': 'n',
           'erra': 'r', 'ese': 's', 'i': 'i', 'nou': '9', 'o': 'o', 'pe': 'p', 'te': 't', 'u': 'u', 've': 'v',
           'c': 'c', 'p': 'p', 'r': 'r', 'v': 'v'}
JUNTES = {'ela a': 'la', 'ela te': 'lt', 'erra efa': 'rf', 'erra ena': 'rn', 'ese hac': 'sh'}
OPCIO = re.compile(rf'\b[Gg]uionet ({"|".join(sorted([*JUNTES, *LLETRES], key=len, reverse=True))})'
                   r'(?![\w-])( majúscula)?')
# El que no s’hauria de llegir mai a la web: si en surt, falta una entrada a `escrit`.
PARLAT = re.compile(r'\[\[|\]\]|\bControl [A-Z]|titlla i (?:punt|interrogant)|\b[Aa]rrova (?!i\b)|\bI P\b|[Gg]uionet (?!final|vol|escriu|del)\w'
                    r'|[Dd]oble ve\b|\b[Ee]rra\b|\bena\b|(?<!mica )més gran que|punt t x t|[Dd]òlar (?!al\b)\w|\b[Pp]unt barra')
CAMPS = {'ordre', 'presenta', 'parts', 'sortida', 'estat', 'resultat', 'mostra', 'abans', 'sessio', 'diu',
         'tecla', 'mostra_tecla', 'prompt', 'escriu', 'resposta', 'linia', 'mes', 'simbol', 'repeteix', 'neteja',
         'pantalla', 'surt', 'espera', 'despres', 'tipus', 'continua',
         'codi', 'fitxer', 'navegador', 'valida', 'pega', 'desa', 'obre', 'entra',
         'edita', 'linies', 'mira', 'fora', 'qui', 'editor'}
NOMS_DIALEG = {'ona': 'Ona', 'pau': 'Pau', 'berta': 'Berta', 'nil': 'Nil', 'shell': 'Shell'}
PREM = re.compile(r'\b[Pp]r[eé]m(?:o|er)?\b|^Surt|^I per sortir|^Doncs')
DE_QUI = {'ona': 'de l’Ona', 'pau': 'd’en Pau', 'berta': 'de la Berta', 'nil': 'd’en Nil', 'shell': 'de la Shell'}
LLICO = r'(?P<llico>\b[Ll]liçó (?P<numero>\d+)(?! de(?:l curs de)? [A-Z]))'   # les d’un altre curs no s’enllacen
CODI_GENERIC = (r'\b\d{1,3}(?:\.\d{1,3}){3}(?:/\d+|:\d+)?\b', r'~(?:/[\w.*-]*[\w*])*/?', r'(?<![\w<])/(?:etc|var|home)(?:/[\w.*-]*[\w*])+/?', r'(?<![\w.])\.(?:ssh|pub|bashrc|settings)\b',
                r'(?<![\w.-])--?[A-Za-z][\w-]*(?:=\w+)?', r'\b[\w.-]+\.(?:txt|pub|log|html|local|yaml|sh|d|sql|db|csv|conf|com)\b',
                r'\b\w+@\w+\b', r'\b\w+=\w*', r'\$[A-Z]+\b', r'\bid_ed25519[\w.]*', r'\bssh-[a-z-]+',
                r'\bssh_host_\*', r'\b[a-z0-9]+_\w+\b')


def esc(text):
    return html.escape(str(text), quote=True)


def majuscula(text):
    return text[0].upper() + text[1:]


def minuscula(text):
    """«Un port del servidor» → «un port del servidor»; «ProxyJump» es queda igual."""
    primera = text.split()[0]
    return text[0].lower() + text[1:] if primera[1:] == primera[1:].lower() and primera[0].isupper() else text


class Text:
    """Passa la llengua parlada a l’escrita i marca el codi."""

    def __init__(self, config, prefix, llicons):
        self.escrit = config.get('escrit') or {}
        self.patrons = [(re.compile(k), v) for k, v in (config.get('patrons') or {}).items()]
        self.usades = set()
        self.normal, self.noms = set(config.get('normal') or []), set(config.get('noms') or [])
        self.prefix, self.llicons, self.avisos = prefix, llicons, []
        paraules = sorted(config.get('codi') or [], key=len, reverse=True)
        fixes = [r'(?<![\w.’-])' + re.escape(p) + r'(?![\w-])' for p in paraules]
        self.patro = re.compile(LLICO + '|(?P<codi>' + '|'.join([*CODI_GENERIC, *fixes]) + ')')

    def escriu(self, text):
        for parlat, escrit in self.escrit.items():
            if parlat in text:
                self.usades.add(parlat)
                text = text.replace(parlat, escrit)
        for patro, escrit in self.patrons:
            text = patro.sub(escrit, text)
        text = re.sub(r'\b[Dd]oble guionet \[\[([^\]]+)\]\]', r'[[--\1]]', text)
        text = re.sub(r'\b[Gg]uionet \[\[([^\]]+)\]\]', r'[[-\1]]', text)
        text = OPCIO.sub(self.opcio, text)
        text = re.sub(r'\b[Pp]unt \[\[([^\]]+)\]\]', r'[[.\1]]', text)
        return re.sub(r'\[\[([^\[\]]*)\[\[([^\[\]]*)\]\]([^\[\]]*)\]\]', r'[[\1\2\3]]', text)   # una marca dins d’una altra

    @staticmethod
    def opcio(m):
        lletra = JUNTES.get(m[1]) or LLETRES[m[1]]
        return f'[[-{lletra.upper() if m[2] else lletra}]]'

    def pla(self, text):
        """Sense marques, per a les metadades de la pàgina."""
        return re.sub(r'\[\[(.*?)\]\]', r'\1', self.escriu(str(text)))

    def tros(self, text):
        sortida, pos = [], 0
        for m in self.patro.finditer(text):
            sortida.append(esc(text[pos:m.start()]))
            if m['llico']:
                desti = self.llicons.get(int(m['numero']))
                sortida.append(f'<a href="{self.prefix}{desti}/">{esc(m["llico"])}</a>' if desti else esc(m['llico']))
            else:
                sortida.append(f'<code>{esc(m["codi"])}</code>')
            pos = m.end()
        return ''.join(sortida) + esc(text[pos:])

    def __call__(self, text):
        escrit = self.escriu(str(text))
        trossos = re.split(r'\[\[(.*?)\]\]', escrit)
        sortida = []
        for i, tros in enumerate(trossos):
            if i % 2 == 0:
                sortida.append(self.tros(tros))
            elif re.fullmatch(r'(\S )+\S', tros):      # lletres soltes per a la veu: «U D P»
                sortida.append(esc(tros.replace(' ', '')))
            elif tros in self.noms:
                sortida.append(esc(tros))
            elif tros in self.normal:
                sortida.append(f'<i lang="en">{esc(tros)}</i>')
            else:
                sortida.append(f'<code>{esc(tros)}</code>')
        pagina = re.sub(r'</code>(:?) <code>', r'\1 ', ''.join(sortida))
        if PARLAT.search(pagina):
            self.avisos.append(f'llengua parlada: {escrit}')
        return pagina


def clau_patro(nom, linies):
    return hashlib.sha1((nom + '\n' + '\n'.join(linies)).encode()).hexdigest()[:12]


def geometria_caixa(c):
    """El rectangle d’una caixa, com a Patrons de disseny/eines/vistes.py però sense mesurar la lletra."""
    aw, ah = ESCENA_AREA
    x, y = aw * c['pos'][0] / 100, ah * c['pos'][1] / 100
    if c.get('tipus') == 'grup':
        w, h = aw * c['mida'][0] / 100, ah * c['mida'][1] / 100
    else:
        w = max([len(str(c.get('text', ''))) * 15 + 44, len(str(c.get('sub', ''))) * 10.5 + 36, c.get('ample', 150)]
                + [len(str(k)) * 13 + 44 for k in c.get('camps', [])])
        h = 44 if c.get('tipus') == 'nota' else 66 + (28 if c.get('sub') else 0) + 34 * len(c.get('camps', []))
    return {**{k: c[k] for k in ('text', 'sub', 'camps', 'tipus', 'color') if k in c}, 'x': x - w / 2, 'y': y - h / 2, 'w': w, 'h': h}


def linies_noves(vell, nou):
    parells = SequenceMatcher(None, [l.strip() for l in vell], [l.strip() for l in nou], autojunk=False)
    marca = {i + 1 for op, _, _, b0, b1 in parells.get_opcodes() if op != 'equal' for i in range(b0, b1)}
    return marca | {b1 for op, _, _, b0, b1 in parells.get_opcodes() if op == 'delete'}      # on s’ha tret


class Pagina:
    """Recorre una lliçó com el compilador del vídeo, però n’escriu blocs en lloc d’animar-los."""

    mes_vistes = {}

    def __init__(self, inicial, text, carpeta=False):
        self.e, self.text, self.blocs, self.terminals = {}, text, [], []
        self.carpeta, self.pendents, self.mostrades = carpeta, {}, set()
        self.edicio, self.simbol, self.arbre_vist = '', '', None
        self.reinicia_pas()
        self.aplica(inicial)
        self.vist = None
        self.vigila(0)

    def reinicia_pas(self):
        self.missatges, self.notes, self.tub = [], [], False

    def aplica(self, canvis):
        for clau, valor in (canvis or {}).items():
            if valor is None:
                self.e.pop(clau, None)
                continue
            self.e[clau] = valor
            if clau == 'destaca':
                self.destaca(valor)
        if self.e.get('connexio') == 'tub':
            self.tub = True
        for clau, llista in (('missatges', self.missatges), ('notes', self.notes)):
            llista.extend(x for x in (canvis or {}).get(clau) or [] if x not in llista)

    def prompt(self):
        if 'prompt' in self.e:
            return self.e['prompt']
        if not self.carpeta:
            return f'{USUARI}@{self.e.get("maquina", "laptop")}:{self.e.get("carpeta", "~")}$'
        ruta, casa = self.e.get('aqui', CASA), self.e.get('casa', CASA)
        if ruta == casa or ruta.startswith(casa + '/'):
            ruta = '~' + ruta[len(casa):]
        return f'{ruta.rsplit("/", 1)[-1] or "/"} %' if self.e.get('shell') == 'zsh' else f'{ruta}$'

    def sessio(self, n):
        if n == 0:
            if self.e.get('sessio', 1) == 2:
                self.sessio(1)
            self.e.pop('altra', None)
            self.e.pop('sessio', None)
        elif self.e.get('sessio', 1) != n:
            altra = self.e.get('altra', {'maquina': 'laptop'})
            self.e['altra'] = {k: self.e[k] for k in SESSIO if k in self.e}
            for k in SESSIO:
                self.e.pop(k, None)
            self.e.update(altra)
            self.e['sessio'] = n

    def frase(self, text):
        if not text:
            return
        anterior = self.blocs[-1] if self.blocs else None
        if anterior and anterior['tipus'] == 'frase' and anterior['html'].endswith(','):    # la veu la parteix en dues
            anterior['html'] += ' ' + self.text(text)
        else:
            self.blocs.append({'tipus': 'frase', 'html': self.text(text)})

    def terminal(self):
        lloc = None
        if 'altra' in self.e:
            lloc = 'de dalt' if self.e.get('sessio', 1) == 1 else 'de sota'
        bloc = {'tipus': 'terminal', 'maquina': self.e.get('maquina', 'laptop'), 'lloc': lloc, 'linies': []}
        if self.carpeta:
            windows = '>' in self.e.get('prompt', '')
            bloc.update(maquina='terminal', shell='Windows' if windows else self.e.get('shell', 'bash'))
        self.blocs.append(bloc)
        self.terminals.append(bloc)
        return bloc

    def sortida(self, bloc, linies, tipus='sortida'):
        for linia in linies or []:
            linia = linia if isinstance(linia, dict) else {'text': str(linia)}
            bloc['linies'].append({'tipus': linia.get('tipus', tipus), 'text': linia['text'],
                                   'etiqueta': linia.get('etiqueta'), 'marques': []})

    def parts(self, parts):
        if parts:
            self.blocs.append({'tipus': 'parts', 'parts': [(p[0], self.text(p[2])) for p in parts]})
            for part in parts:
                if len(part) == 4:
                    self.aplica(part[3])

    def destaca(self, d):
        """La marca va a la sortida que tenim a prop; si és llarga o queda lluny, se’n copia la línia."""
        anterior = next((b for b in reversed(self.blocs) if b['tipus'] != 'parts'), None)
        sencera = re.compile(rf'(?<!\S){re.escape(d["text"])}(?!\S)')
        for coincideix in (sencera.search, lambda text: d['text'] in text):
            for bloc in reversed(self.terminals):
                for linia in reversed(bloc['linies']):
                    if linia['tipus'] not in ('ordre', 'pantalla', 'tecla', 'resposta') and coincideix(linia['text']):
                        if bloc is anterior or (len(bloc['linies']) <= CURTA and bloc in self.blocs[-3:]):
                            linia['marques'].append(d)
                        else:
                            self.blocs.append({**bloc, 'extracte': True, 'linies': [{**linia, 'marques': [d]}]})
                        return

    def pantalla(self, bloc, linies):
        """El que dibuixa un programa a pantalla completa, com less o nano."""
        if linies:
            bloc['linies'].append({'tipus': 'pantalla', 'files': [l if isinstance(l, dict) else {'text': str(l)}
                                                                  for l in linies]})

    def accio(self, a):
        if desconeguts := set(a) - CAMPS:
            raise ValueError(f'Camps sense tractar a la web: {sorted(desconeguts)}')
        inici = len(self.blocs)
        self.fes(a)
        self.vigila(inici)

    def fes(self, a):
        if 'sessio' in a:
            self.sessio(a['sessio'])
        if 'ordre' in a or 'escriu' in a:
            for marca in MARQUES:
                self.e.pop(marca, None)
        if 'ordre' in a:
            self.aplica(a.get('mostra'))
            self.frase(a.get('presenta'))
            bloc = self.terminal()
            ordre = a['ordre'] if isinstance(a['ordre'], list) else [a['ordre']]
            bloc['linies'].append({'tipus': 'ordre', 'text': '\n'.join(ordre), 'simbol': a.get('simbol') or self.prompt(),
                                   'continua': a.get('continua', '>')})
            self.sortida(bloc, a.get('sortida'), a.get('tipus', 'sortida'))
            mostrat = CAT.fullmatch(ordre[0]) if a.get('sortida') and len(ordre) == 1 else None
            if mostrat and extensio(mostrat[1]) in LLENGUES:
                bloc['fitxer'] = mostrat[1]
            self.pantalla(bloc, a.get('pantalla'))
            self.parts(a.get('parts'))
            self.aplica(a.get('abans'))
            self.aplica(a.get('estat'))
            self.frase(a.get('resultat'))
            self.aplica(a.get('despres'))
        elif 'tecla' in a:
            self.aplica(a.get('abans'))
            tecla = a['tecla'] if a['tecla'] != 'Retorn' or a.get('mostra_tecla') else ''
            canvia = a.get('linia') is not None or a.get('mes')
            if tecla or canvia or a.get('sortida') or a.get('pantalla'):
                ultim = self.blocs[-1] if self.blocs else None
                bloc = ultim if ultim and ultim['tipus'] == 'terminal' and not ultim.get('extracte') else self.terminal()
                if tecla:
                    bloc['linies'].append({'tipus': 'tecla', 'text': self.text.pla(tecla)})
                if canvia:
                    self.edicio = a['linia'] if a.get('linia') is not None else self.edicio + a['mes']
                    self.simbol = self.prompt() if a.get('simbol') == 'prompt' else a.get('simbol', self.simbol)
                    bloc['linies'].append({'tipus': 'resposta', 'text': self.edicio, 'simbol': self.simbol})
                self.sortida(bloc, a.get('sortida'))
                self.pantalla(bloc, a.get('pantalla'))
                if a.get('repeteix'):
                    bloc['linies'].append({'tipus': 'resposta', 'text': self.edicio, 'simbol': self.simbol})
            self.aplica(a.get('estat'))
            self.frase(a.get('diu'))
        elif 'diu' in a:
            self.aplica(a.get('abans'))
            self.aplica(a.get('estat'))
            self.frase(a['diu'])
        elif 'escriu' in a:
            self.aplica(a.get('mostra'))
            self.frase(a.get('presenta'))
            self.edicio, self.simbol = a['escriu'], self.prompt()
            if a.get('resposta'):
                self.simbol = next(l['text'] for b in reversed(self.terminals) for l in reversed(b['linies'])
                                   if l['tipus'] not in ('tecla', 'pantalla'))
            self.terminal()['linies'].append({'tipus': 'resposta', 'text': a['escriu'], 'simbol': self.simbol})
            self.parts(a.get('parts'))
        else:
            self.aplica(a.get('estat'))

    def mostra_vista(self, clau, valor, pos):
        """Afegeix una vista, si no l’hem ensenyat igual; torna quants blocs hi ha afegit."""
        igual = repr((clau, {k: v for k, v in valor.items() if k not in ('actiu', 'ordre')}))    # no canvien el dibuix
        if igual in self.mostrades or (clau == 'document' and not valor.get('ressalta') and not valor.get('marca')):
            return 0
        self.mostrades.add(igual)
        self.blocs.insert(pos, {'tipus': 'vista', 'clau': clau, 'valor': valor})
        return 1

    def vigila(self, pos):
        """Les vistes creixen frase a frase: surten quan en canvia el contingut, abans de l’acció que el canvia."""
        for clau, identitat in {**VISTES, **self.mes_vistes}.items():
            valor, pendent = self.e.get(clau), self.pendents.get(clau)
            if not valor or buida(clau, valor):
                valor = None
            if pendent and (valor is None or identitat(valor) != identitat(pendent)):
                pos += self.mostra_vista(clau, pendent, pos)
            if valor is None:
                self.pendents.pop(clau, None)
            else:
                self.pendents[clau] = valor

    def tanca_vistes(self, tot=False):
        for clau, valor in list(self.pendents.items()):
            if tot or complet(valor):
                self.mostra_vista(clau, valor, len(self.blocs))

    def arbre(self, titol):
        """L’arbre de carpetes, quan ha canviat des de l’últim que hem ensenyat."""
        if not self.e.get('arbre'):
            return
        files_ = list(files(self.e['arbre'], self.e.get('ocults')))
        signatura = (files_, self.e.get('aqui'), self.e.get('arrel'), self.e.get('enllacos'))
        if signatura == self.arbre_vist:
            return
        rutes = {f[0] for f in files_}
        self.blocs.append({'tipus': 'arbre', 'titol': titol, 'files': files_, 'aqui': self.e.get('aqui', CASA),
                           'arrel': self.e.get('arrel'), 'nous': rutes - self.rutes if self.arbre_vist else set(),
                           'enllacos': self.e.get('enllacos') or [], 'casa': self.e.get('casa', CASA)})
        self.arbre_vist, self.rutes = signatura, rutes

    def esquema(self, titol):
        """Com queda tot al final del pas, i el que hi ha viatjat. Si no ha canviat res, no surt."""
        self.tanca_vistes()
        self.arbre(titol)
        maquines = self.e.get('maquines') or {}
        abans = {f['nom'] for m in (self.vist or {}).values() for f in m.get('fitxers') or []} if self.vist else None
        signatura = (repr(maquines), repr(self.missatges), repr(self.notes), self.tub)
        repetit = self.vist is not None and getattr(self, 'signatura', None) == signatura
        self.signatura = signatura
        if maquines and not repetit and (self.missatges or self.notes or self.tub or maquines != self.vist):
            self.blocs.append({'tipus': 'esquema', 'titol': titol, 'maquines': maquines, 'nous': abans,
                               'actual': self.e.get('maquina', 'laptop'), 'missatges': list(self.missatges),
                               'notes': list(self.notes), 'tub': self.tub, 'docker': self.e.get('docker')})
        self.vist = maquines
        self.reinicia_pas()


class PaginaDocker(Pagina):
    """L’esquema de Docker: l’ordinador, amb les imatges, els contenidors i els volums."""

    DIBUIX = ('fitxers', 'imatges', 'ports_host', 'contenidors', 'volums')

    def __init__(self, inicial, text):
        self.ordre_concepte, self.dibuix = None, None
        super().__init__(inicial, text)

    def aplica(self, canvis):
        """Com `aplica` a Docker/eines/llico.py, sense els temps de l’animació."""
        canvis = dict(canvis or {})
        cts = canvis.pop('contenidor', [])
        for ct in cts if isinstance(cts, list) else [cts]:
            self.contenidor(ct)
        if 'imatge' in canvis:
            self.e['imatges'] = list(dict.fromkeys(self.e.get('imatges', []) + [canvis.pop('imatge')]))
        if 'treu_imatge' in canvis:
            treta = canvis.pop('treu_imatge')
            self.e['imatges'] = [x for x in self.e.get('imatges', []) if x != treta]
        if 'port_host' in canvis:
            self.e['ports_host'] = list(dict.fromkeys(self.e.get('ports_host', []) + [str(canvis.pop('port_host'))]))
        ordre = (canvis.get('concepte') or {}).get('ordre')
        if ordre and ordre != self.ordre_concepte:
            self.terminal()['linies'].append({'tipus': 'ordre', 'text': ordre, 'simbol': '$'})
            self.ordre_concepte = ordre
        super().aplica(canvis)
        flux = canvis.get('flux')
        if flux and flux.get('ok') is False:
            nota = {'text': ' → '.join(map(nom_flux, flux['cami'])) + (f': {flux["nota"]}' if flux.get('nota') else ': no arriba'),
                    'color': 'error'}
            if nota not in self.notes:
                self.notes.append(nota)

    def contenidor(self, ct):
        llista = list(self.e.get('contenidors', []))
        actual = next((x for x in llista if x['nom'] == ct['nom']), None)
        if ct.get('esborra'):
            llista = [x for x in llista if x['nom'] != ct['nom']]
        elif actual:
            llista[llista.index(actual)] = {k: v for k, v in {**actual, **ct}.items() if v is not None}
        else:
            llista.append({k: v for k, v in ct.items() if v is not None})
        self.e['contenidors'] = llista

    def prompt(self):
        return '$'

    def terminal(self):
        bloc = super().terminal()
        bloc.update(maquina='terminal', shell=self.e.get('carpeta', 'HelloDocker'))
        return bloc

    def esquema(self, titol):
        notes = list(self.notes)
        super().esquema(titol)
        estat = {k: self.e.get(k) or [] for k in self.DIBUIX}
        if any(estat.values()) and (notes or estat != self.dibuix):
            anterior = self.dibuix or {}
            nous = {nom_peca(x) for k in self.DIBUIX for x in estat[k]} - {nom_peca(x) for k in anterior for x in anterior[k]}
            self.blocs.append({'tipus': 'docker', 'titol': titol, 'estat': estat, 'notes': notes,
                               'nous': nous if self.dibuix else set()})
        self.dibuix = estat


class PaginaWeb(Pagina):
    """Codi que s’escriu i la pàgina que en surt: cada versió dels fitxers es publica sencera."""

    def __init__(self, dades, text):
        self.fitxers, self.versions, self.inici, self.altre = dict(dades['fitxers']), [], True, False
        super().__init__(dades.get('estat'), text)

    def destaca(self, d):
        """Al vídeo, una bafarada sobre la pàgina: aquí ja ho explica la frase."""

    def prompt(self):
        return '$'

    def terminal(self):
        bloc = super().terminal()
        bloc.update(maquina='terminal', shell='Terminal')
        return bloc

    def bloc_codi(self, nom, abans=None, marca=None):
        """El fitxer amb les línies noves marcades; les que no canvien, només les de prop."""
        linies = self.fitxers[nom].rstrip('\n').split('\n')
        if marca is None and abans:
            marca = linies_noves(abans.rstrip('\n').split('\n'), linies)
        return {'tipus': 'codi', 'nom': nom, 'linies': linies, 'marca': marca or set(), 'copia': self.fitxers[nom]}

    def altre_fitxer(self, nom):
        """Al vídeo es veuen dos fitxers alhora: un cop per pas, el que no s’edita es pot desplegar."""
        altre = self.e.get('dividit')
        if self.altre and altre != nom and (self.fitxers.get(altre) or '').strip():
            self.blocs.append({**self.bloc_codi(altre), 'altre': True})
            self.altre = False

    def resultat(self, navegador=None):
        """La pàgina tal com és ara, si n’hi ha cap per veure."""
        navegador = navegador or {}
        pagines = [n for n, c in self.fitxers.items() if n.endswith('.html') and c.strip()]
        nom = navegador.get('obre') or self.e.get('pagina') or 'index.html'
        nom = nom if nom in pagines else next(iter(pagines), None)
        if not nom:
            return
        self.e['pagina'] = nom
        if not self.versions or self.versions[-1] != self.fitxers:
            self.versions.append(dict(self.fitxers))
        self.blocs.append({'tipus': 'resultat', 'versio': len(self.versions), 'pagina': nom,
                           'adreca': self.e.get('adreca') or f'HelloWeb/{nom}', 'mobil': navegador.get('mobil')})

    def repeteix_resultat(self, navegador):
        """Una acció al navegador es prova a la pàgina de sobre; si queda lluny, se’n torna a posar una."""
        if self.fitxers and not any(b['tipus'] == 'resultat' for b in self.blocs[-4:]) or 'obre' in navegador or 'mobil' in navegador:
            self.resultat(navegador)

    def fes(self, a):
        navegador = a.get('navegador') or {}
        if 'codi' in a:
            nom = a.get('fitxer', self.e.get('actiu') or next(iter(self.fitxers)))
            abans = self.fitxers.get(nom)
            self.e['actiu'], self.fitxers[nom] = nom, a['codi']
            self.altre_fitxer(nom)
            self.frase(a.get('presenta'))
            self.blocs.append(self.bloc_codi(nom, abans))
            self.parts(a.get('parts'))
            if a.get('desa', True) and not a.get('valida'):
                self.resultat(navegador)
            self.aplica(a.get('estat'))
            self.frase(a.get('resultat'))
        elif 'valida' in a or 'obre' in a:
            self.e['actiu'] = a.get('obre', self.e.get('actiu'))
            self.frase(a.get('presenta'))
            self.aplica(a.get('estat'))
            self.frase(a.get('resultat'))
        elif 'ordre' in a:
            super().fes(a)
        elif 'sortida' in a:
            self.sortida(self.terminals[-1], a['sortida'])
            self.frase(a.get('resultat'))
        elif 'navegador' in a:
            self.aplica(a.get('abans'))
            self.frase(a.get('presenta'))
            self.repeteix_resultat(navegador)
            self.aplica(a.get('estat'))
            self.frase(a.get('resultat'))
        else:
            ressalta = (a.get('estat') or {}).get('ressalta'), (a.get('estat') or {}).get('ressalta_dalt')
            self.aplica(a.get('abans'))
            self.aplica(a.get('estat'))
            for linies, nom in zip(ressalta, (self.e.get('actiu'), self.e.get('dividit'))):
                if linies and nom in self.fitxers:
                    self.blocs.append(self.bloc_codi(nom, marca=set(linies)))
            self.frase(a.get('diu'))

    def esquema(self, titol):
        self.altre = not self.inici
        if self.inici:
            self.inici = False
            for nom, codi in self.fitxers.items():
                if codi.strip():
                    self.blocs.append({**self.bloc_codi(nom), 'plegat': True})
            self.resultat()
        super().esquema(titol)


class PaginaSql(Pagina):
    """Les taules de la base de dades; el client de cada motor té el seu prompt."""

    mes_vistes = {'motors': lambda v: v['titol'], 'fitxer': lambda v: v['nom'], 'conjunts': lambda v: v['titol'],
                  'parelles': lambda v: repr((v['esquerra']['nom'], v['dreta']['nom'], v.get('mode'), v.get('filtre')))}

    def __init__(self, inicial, text, recursos):
        self.recursos, self.taules = recursos, {}
        super().__init__(inicial, text, True)

    def terminal(self):
        bloc = super().terminal()
        prompt = self.e.get('prompt', '')
        bloc['shell'] = {'sqlite>': 'SQLite', 'mysql>': 'MySQL'}.get(prompt, 'PostgreSQL' if prompt else self.e.get('shell', 'bash'))
        return bloc

    def continua(self, ordre):
        """El prompt de les línies que continuen una ordre, com a SQL/eines/llico.py."""
        prompt = self.e.get('prompt')
        if not prompt:
            return '>'
        if prompt == 'mysql>':
            return '    ->'
        if prompt[-2:] in ('=#', '=>'):
            obert = sum(l.count('(') - l.count(')') for l in ordre) > 0
            return f'{prompt[:-2]}{"$" if sum(l.count("$$") for l in ordre) % 2 else "(" if obert else "-"}{prompt[-1]}'
        return '   ...>'

    def fes(self, a):
        if isinstance(a.get('ordre'), list):
            a = {**a, 'continua': self.continua(a['ordre'])}
        super().fes(a)

    def mostra_vista(self, clau, valor, pos):
        if clau == 'fitxer':
            valor = {'nom': valor['nom'], 'linies': valor['linies'], 'recurs': self.recursos.get(valor['nom'])}
        elif clau == 'sistemes':
            valor = {**valor, 'titol': 'Com s’instal·la a cada sistema'}
        return super().mostra_vista(clau, valor, pos)

    def esquema(self, titol):
        super().esquema(titol)
        noves = []
        for t in self.e.get('taules') or []:
            taula = {'nom': t['nom'], 'columnes': t['columnes'][:t.get('visibles', len(t['columnes']))], 'files': t.get('files') or []}
            if not t.get('pla') and not t.get('esborra') and self.taules.get(t['nom']) != taula:
                self.taules[t['nom']] = taula
                noves.append({**taula, 'noves': t.get('noves', 0)})
        if noves:
            self.blocs.append({'tipus': 'taules', 'titol': titol, 'base': (self.e.get('base') or {}).get('nom'), 'taules': noves})


class PaginaXarxes(Pagina):
    """El mapa de la xarxa, amb els paquets de cada pas; cada lliçó entra a les màquines del laboratori."""

    mes_vistes = {'editor': lambda v: v.get('nom'), 'quadre': lambda v: repr((v['titol'], v.get('formula'))),
                  'rajoles': lambda v: v['titol'], 'sequencia': lambda v: v.get('titol') or repr(v.get('actors')),
                  'taula': lambda v: repr((v['maquina'], v.get('titol')))}

    def __init__(self, inicial, text, mapa):
        self.mapa, self.mapa_vist, self.editors = mapa, None, {}
        super().__init__(inicial, text)

    def reinicia_pas(self):
        super().reinicia_pas()
        self.paquets = []

    def aplica(self, canvis):
        for clau in ('quadre', 'sequencia', 'rajoles', 'editor'):       # sense el contingut, només diu fins on es veu
            if (canvis or {}).get(clau) and self.e.get(clau) and not {'files', 'parts', 'missatges', 'linies'} & set(canvis[clau]):
                canvis = {**canvis, clau: {**self.e[clau], **canvis[clau]}}
        super().aplica(canvis)
        for p in (canvis or {}).get('paquets') or []:
            viatge = {k: p.get(k) for k in ('cami', 'text', 'cap', 'cap2')} | {'ok': p.get('ok', True)}
            if viatge not in self.paquets:
                self.paquets.append(viatge)

    def prompt(self):
        if 'prompt' in self.e:
            return self.e['prompt']
        maquina = self.e.get('maquina', 'laptop')
        if maquina == 'ordinador':
            return '$'
        return f'{USUARI if maquina == "laptop" else "root"}@{maquina}:{self.e.get("carpeta", "~")}{"$" if maquina == "laptop" else "#"}'

    def terminal(self):
        bloc = super().terminal()
        bloc['nom'] = 'el teu ordinador' if bloc['maquina'] == 'ordinador' else bloc['maquina']
        return bloc

    def sessio(self, n):
        if n and self.e.get('sessio', 1) != n:
            self.e.setdefault('altra', {'maquina': 'laptop'})
        super().sessio(n)

    def fes(self, a):
        if 'entra' not in a:
            super().fes(a)
            return
        if 'sessio' in a:
            self.sessio(a['sessio'])
        self.aplica(a.get('abans'))
        self.e['maquina'] = 'ordinador'
        self.e.pop('prompt', None)
        self.frase(a.get('presenta') or f'Entrem al {a["entra"]}. Des del nostre ordinador, ho fem amb docker compose exec.')
        self.terminal()['linies'].append({'tipus': 'ordre', 'text': f'docker compose exec {a["entra"]} bash', 'simbol': '$'})
        self.e['maquina'] = a['entra']
        self.aplica(a.get('estat'))

    def mostra_vista(self, clau, valor, pos):
        if clau == 'editor':
            if not valor.get('linies'):
                return 0
            nom, linies = '/'.join(filter(None, (valor.get('carpeta'), valor['nom']))), valor['linies']
            vell = self.editors.get(nom)
            self.editors[nom] = linies
            clau, valor = 'fitxer', {'nom': nom, 'linies': linies, 'marca': linies_noves(vell, linies) if vell else set(),
                                     'recurs': '\n'.join(linies) + '\n'}
        elif clau in ('quadre', 'rajoles', 'sequencia'):
            valor = {k: v for k, v in valor.items() if k not in ('visibles', 'destaca', 'ritme', 'amples')}
        elif clau == 'taula':
            valor = {k: v for k, v in valor.items() if k != 'destaca'}
        return super().mostra_vista(clau, valor, pos)

    def esquema(self, titol):
        self.tanca_vistes()
        maquines, xarxes = self.e.get('maquines') or {}, self.e.get('xarxes') or []
        signatura = repr(({m: {k: d.get(k) for k in ('ports', 'mur')} for m, d in maquines.items()}, xarxes, self.e.get('ipv6')))
        if maquines and (signatura != self.mapa_vist or self.paquets or self.notes):
            self.blocs.append({'tipus': 'xarxa', 'titol': titol, 'nou': signatura != self.mapa_vist,   # el mapa, només si ha canviat
                               'maquines': maquines, 'xarxes': xarxes, 'mapa': self.mapa,
                               'ipv6': self.e.get('ipv6'), 'paquets': self.paquets, 'notes': list(self.notes)})
        self.mapa_vist = signatura
        self.reinicia_pas()


class PaginaGit(Pagina):
    """Les sortides, les zones i l’historial surten de `captura.json`, com al vídeo."""

    mes_vistes = {'taula': lambda v: repr(v['files'][0]), 'objectes': lambda v: v['commit'][0],
                  'pr': lambda v: repr((v['numero'], v.get('estat'), len(v.get('comentaris') or [])))}

    def __init__(self, inicial, text, captura):
        self.captures, self.git_vist = iter(captura['accions']), None
        super().__init__({**(inicial or {}), **{k: v for k, v in captura['inici'].items() if v is not None}}, text, True)

    def prompt(self):
        """Com a Git/eines/vistes.py: la carpeta, i la branca o l’operació a mitges."""
        qui, repo = self.e.get('qui', USUARI), self.e.get('repo')
        ruta, casa = self.e.get('aqui', CASA), f'/home/{self.e.get("qui", USUARI)}'
        if ruta == casa or ruta.startswith(casa + '/'):
            ruta = '~' + ruta[len(casa):]
        persona = '' if qui == USUARI else f'{qui}:'
        if not repo:
            return f'{persona}{ruta}$'
        git = repo.get('branca') or (f'({repo["cap"]}...)' if repo.get('cap') else 'main')
        return f'{persona}{ruta} ({git}{"|" + repo["operacio"] if repo.get("operacio") else ""})$'

    def fitxer(self, nom, linies, noves, frase):
        self.frase(frase)
        self.blocs.append({'tipus': 'codi', 'nom': nom, 'linies': linies, 'marca': set(noves), 'copia': '\n'.join(linies) + '\n'})

    def fes(self, a):
        foto = lambda c: {k: c[k] for k in ('repo', 'aqui')}    # noqa: E731
        if 'fora' not in a and a.get('qui') and a['qui'] != self.e.get('qui', USUARI):
            self.e['qui'] = a['qui']
            self.aplica(foto(next(self.captures)))
        if 'edita' in a:
            c = next(self.captures)
            self.fitxer(a['edita'], a['linies'], c['noves'], a['diu'])
            self.aplica({**(a.get('estat') or {}), **foto(c)})
        elif 'mira' in a:
            self.fitxer(a['mira'], next(self.captures)['linies'], [], a['diu'])
        elif 'fora' in a:
            self.aplica({**(a.get('estat') or {}), **foto(next(self.captures))})
            self.frase(a.get('diu'))
        elif a.get('ordre'):
            c = next(self.captures)
            for marca in MARQUES:
                self.e.pop(marca, None)
            self.frase(a.get('presenta'))
            terminal = len(self.blocs)
            super().fes({**{k: v for k, v in a.items() if k not in ('presenta', 'editor')}, 'sortida': c['sortida'],
                         'estat': {**(a.get('estat') or {}), **foto(c)}})
            for ed, obert in zip(a.get('editor', []), c.get('editors', [])):
                self.blocs.insert(terminal + 1, {'tipus': 'frase', 'html': self.text(ed['diu'])})
                self.blocs.insert(terminal + 2, {'tipus': 'codi', 'nom': obert['nom'], 'linies': ed['linies'], 'marca': set(),
                                                 'copia': '\n'.join(ed['linies']) + '\n'})
                terminal += 2
        else:
            super().fes(a)

    def mostra_vista(self, clau, valor, pos):
        return super().mostra_vista('taula_git' if clau == 'taula' else clau, valor, pos)

    def esquema(self, titol):
        self.tanca_vistes()
        repo, vista = self.e.get('repo'), self.e.get('vista', 'zones')
        signatura = repr((repo, vista))
        if repo and vista != 'res' and signatura != self.git_vist:
            self.blocs.append({'tipus': 'git', 'titol': titol, 'repo': repo, 'vista': vista})
        self.git_vist = signatura
        self.reinicia_pas()


class PaginaPatrons(Pagina):
    """El codi de cada versió, la sortida real i, per a cada pas, l’esquema animat que surt al vídeo."""

    def __init__(self, text, captura):
        super().__init__(None, text)
        self.captures, self.obert, self.quadres = captura, None, []
        self.escena = {'caixes': {}, 'fletxes': [], 'actiu': []}

    def fusiona(self, canvi):
        for clau, valor in (canvi or {}).items():
            if clau == 'caixes':
                for id, c in (valor or {}).items():
                    if c is None:
                        self.escena['caixes'].pop(id, None)
                    else:
                        self.escena['caixes'][id] = {**self.escena['caixes'].get(id, {}), **c}
            elif clau == 'neteja':
                self.escena = {'caixes': {}, 'fletxes': [], 'actiu': []}
            else:
                self.escena[clau] = valor

    def quadre(self, a):
        """Un moment de l’esquema: les caixes amb la seva mida, les fletxes i els missatges que hi viatgen."""
        caixes = {i: geometria_caixa(c) for i, c in self.escena['caixes'].items()}
        fletxes = [f for f in self.escena['fletxes'] if f['de'] in caixes and f['a'] in caixes]
        self.quadres.append({'caixes': caixes, 'fletxes': fletxes, 'actiu': self.escena.get('actiu') or [],
                             'viatges': a.get('envia') or [], 'frase': self.text.pla(a['diu']) if a.get('diu') else ''})

    def accio(self, a):
        if 'escena' in a:
            self.fusiona(a['escena'])
        if ('escena' in a or a.get('envia')) and self.escena['caixes']:
            self.quadre(a)
        if a.get('executa'):
            c = self.captures[clau_patro(self.obert['nom'], self.obert['linies'])]
            self.blocs.append({'tipus': 'execucio', 'ordre': c['ordre'], 'sortida': c['sortida']})
        self.frase(a.get('diu'))
        if 'codi' in a:
            linies = a['linies'].rstrip('\n').split('\n') if isinstance(a['linies'], str) else [str(l) for l in a['linies']]
            mateix = self.obert and self.obert['nom'] == a['codi']
            marca = set(a.get('marca') or []) | (linies_noves(self.obert['linies'], linies) if mateix else set())
            self.obert = {'nom': a['codi'], 'linies': linies}
            self.blocs.append({'tipus': 'codi', 'nom': a['codi'], 'linies': linies, 'marca': {m for m in marca if m <= len(linies)},
                               'copia': '\n'.join(linies) + '\n', 'sencer': True})

    def pestanyes(self):
        """Quan un pas compara llenguatges, cada llenguatge va a la seva pestanya."""
        codis = [i for i, b in enumerate(self.blocs) if b['tipus'] == 'codi' and not b['nom'].endswith('.pseudo')]
        if len({extensio(self.blocs[i]['nom']) for i in codis}) < 2:
            return
        grups, primer = [], codis[0]
        for bloc in self.blocs[primer:]:
            if bloc['tipus'] == 'codi' and (not grups or grups[-1][0] != extensio(bloc['nom'])):
                grups.append((extensio(bloc['nom']), []))
            grups[-1][1].append(bloc)
        self.blocs[primer:] = [{'tipus': 'pestanyes', 'grups': grups}]

    def esquema(self, titol):
        self.pestanyes()
        if self.quadres:
            self.blocs.insert(0, {'tipus': 'escena', 'quadres': self.quadres})
        self.quadres = []
        self.reinicia_pas()


class PaginaDialeg(Pagina):
    """Una conversa (Terminal/eines/dialeg.py): qui parla, el que escriu a la terminal i les preguntes per pensar."""

    CAMPS = {*NOMS_DIALEG, 'veu', 'velocitat', 'pausa', 'cara', 'nota', 'escriu', 'mostra', 'usuari', 'executa', 'tecla', 'linia',
             'mes', 'simbol', 'repeteix', 'surt', 'pregunta', 'correcta', 'espera', 'estat', 'pantalla', 'sortida', 'demana',
             'respon', 'obre'}
    mes_vistes = {'persones': lambda v: repr((v['fitxer'], v.get('cadena'))), 'patro': repr}
    DE_SEGUIDA = ('persones', 'patro', 'document', 'anatomia', 'permisos', 'canals')    # no esperen el final del pas

    def __init__(self, dades, text):
        self.elenc = dades.get('personatges', ['ona', 'pau'])
        self.propies, self.signes = dades.get('terminals', False), dades.get('signes') or {}
        self.usuari, self.demana = None, None
        super().__init__(dades.get('estat'), text, carpeta=True)

    def comenca_pas(self, bloc):
        for marca in MARQUES:
            self.e.pop(marca, None)
        self.demana = None
        self.aplica(bloc.get('estat'))
        self.mostra_arbre()

    def aplica(self, canvis):
        canvis = dict(canvis or {})
        if 'taula' in canvis:            # el patró de chmod; a les altres sèries, `taula` és una altra cosa
            canvis['patro'] = canvis.pop('taula')
        if canvis.get('persones') and not canvis['persones'].get('cadena'):
            canvis['persones'] = None    # només les cares: a la pàgina ja se sap qui parla
        for nou, vell in (('persones', 'patro'), ('patro', 'persones')):
            if canvis.get(nou):
                self.e.pop(vell, None)
        super().aplica(canvis)

    def mostra_vista(self, clau, valor, pos):
        # `actiu` i companyia només canvien què s’il·lumina al vídeo: el dibuix de la pàgina és el mateix.
        if clau == 'patro' and valor.get('columnes', 3) < 3:
            return 0
        dibuix = html_vista({'clau': clau, 'valor': valor})
        if dibuix in self.mostrades:
            return 0
        self.mostrades.add(dibuix)
        self.blocs.insert(pos, {'tipus': 'vista', 'clau': clau, 'valor': valor})
        return 1

    def mostra_arbre(self):
        if self.e.get('arbre'):
            self.arbre('Les carpetes')

    def terminal(self):
        bloc = super().terminal()
        if self.propies and self.usuari:
            bloc.update(nom=f'Terminal {DE_QUI[self.usuari]}')
        return bloc

    def al_final(self):
        """La terminal que tenim just a sobre, o una de nova que repeteix l’ordre escrita."""
        ultim = self.blocs[-1] if self.blocs else None
        if ultim and ultim['tipus'] == 'terminal' and not ultim.get('extracte'):
            return ultim
        bloc = self.terminal()
        if self.edicio and self.demana is None:
            bloc['linies'].append({'tipus': 'resposta', 'text': self.edicio, 'simbol': self.simbol})
        return bloc

    @staticmethod
    def qui(a):
        return next((q for q in NOMS_DIALEG if q in a), None)

    def diu(self, a):
        qui = self.qui(a)
        if qui:
            self.blocs.append({'tipus': 'dialeg', 'qui': qui, 'html': self.text(a[qui])})
        if a.get('nota'):
            self.blocs.append({'tipus': 'parts', 'parts': [(a['nota'][0], self.text(a['nota'][1]))]})

    def accio(self, a):
        if desconeguts := set(a) - self.CAMPS:
            raise ValueError(f'Camps sense tractar a la web: {sorted(desconeguts)}')
        inici = len(self.blocs)
        self.fes(a)
        self.vigila(inici)
        for clau in self.DE_SEGUIDA:
            if clau in self.pendents and complet(self.pendents[clau]):
                # Mentre l’ordre no s’ha executat, l’esquema va abans: la sortida ha de quedar sota l’ordre.
                self.mostra_vista(clau, self.pendents[clau], len(self.blocs) - ('escriu' in a))
        if {'arbre', 'aqui'} & set({**(a.get('mostra') or {}), **(a.get('estat') or {})}):
            self.mostra_arbre()
        if 'pregunta' in a:
            self.blocs.append({'tipus': 'pregunta', 'opcions': [self.text(o) for o in a['pregunta']], 'correcta': a.get('correcta')})

    def fes(self, a):
        estat = dict(a.get('estat') or {})
        if 'usuari' in a:
            self.usuari = a['usuari']
            self.e['prompt'] = self.usuari + self.signes.get(self.usuari, '$')
        if 'escriu' in a:
            for marca in MARQUES:
                self.e.pop(marca, None)
            self.aplica(a.get('mostra'))
            self.edicio, self.simbol, self.demana = a['escriu'], self.prompt(), None
            self.diu(a)
            self.terminal()['linies'].append({'tipus': 'ordre', 'text': self.edicio, 'simbol': self.simbol})
            self.aplica(estat)
        elif 'executa' in a:
            if a['executa']:
                self.sortida(self.al_final(), a['executa'])
            self.edicio, self.demana = ('', a['demana'].strip() or None) if a.get('demana') else ('', None)
            if self.demana:
                self.sortida(self.al_final(), [self.demana])
            self.aplica(estat)
            self.diu(a)
        elif 'respon' in a:
            self.diu(a)
            bloc = self.al_final()
            if bloc['linies'] and bloc['linies'][-1]['text'] == self.demana:
                bloc['linies'].pop()
            bloc['linies'].append({'tipus': 'resposta', 'text': a['respon'], 'simbol': self.demana or ''})
            self.sortida(bloc, a.get('sortida'))
            self.demana = a.get('demana')
            if self.demana:
                self.sortida(bloc, [self.demana])
            self.aplica(estat)
        elif 'pantalla' in a or 'tecla' in a:
            abans = PREM.search(self.text.pla(a.get(self.qui(a), '')))    # «Prem Tab» va abans; «Ha acabat el nom», després
            if abans:
                self.diu(a)
            bloc = self.al_final()
            if a.get('tecla'):
                bloc['linies'].append({'tipus': 'tecla', 'text': self.text.pla(a['tecla'])})
            if a.get('linia') is not None or a.get('mes'):
                self.edicio = a['linia'] if a.get('linia') is not None else self.edicio + a['mes']
                self.simbol = self.prompt() if a.get('simbol') == 'prompt' else a.get('simbol', self.simbol)
                atura = self.edicio.startswith('^')
                bloc['linies'].append({'tipus': 'resposta', 'text': self.edicio, 'simbol': '' if atura else self.simbol})
                if atura:
                    self.edicio = ''
            self.sortida(bloc, a.get('sortida'))
            self.pantalla(bloc, a.get('pantalla'))
            if a.get('pantalla') or a.get('surt'):
                self.edicio = ''        # som dins d’un programa, o en sortim: l’ordre ja no hi és
            if a.get('repeteix'):
                bloc['linies'].append({'tipus': 'resposta', 'text': self.edicio, 'simbol': self.simbol})
            self.aplica(estat)
            if not abans:
                self.diu(a)
        else:
            self.aplica(estat)
            self.diu(a)


def nom_peca(peca):
    return peca['nom'] if isinstance(peca, dict) else peca


def nom_flux(pas):
    if pas.startswith('port:'):
        return f'port {pas[5:]}'
    return {'cli': 'la terminal', 'docker': 'Docker'}.get(pas, pas)


def files(arbre, ocults=False, pare='', nivell=1):
    """Files de l’arbre en ordre de lectura: (ruta, nom, nivell, és carpeta), com a Terminal/eines/vistes.py."""
    if not pare and arbre:
        yield '/', '/', 0, True
    for nom, fill in (arbre or {}).items():
        ruta = f'{pare}/{nom}'
        if nom.startswith('.') and not ocults:
            continue
        if isinstance(fill, dict):
            yield ruta, nom, nivell, True
            yield from files(fill, ocults, ruta, nivell + 1)
        elif isinstance(fill, list):
            yield ruta, nom, nivell, True
            for fitxer in fill:
                if ocults or not fitxer.startswith('.'):
                    yield f'{ruta}/{fitxer}', fitxer, nivell + 1, False
        else:
            yield ruta, nom, nivell, False


def buida(clau, v):
    if clau == 'capes':
        return not v.get('visibles')
    if clau == 'anatomia':
        return not v.get('peces')
    if clau == 'canals':
        return not ('sortida' in v or 'errors' in v)
    if clau == 'canonada':
        return not any(e.get('dades') for e in v['etapes'])
    return 'files' in v and not v.get('visibles', 1)


def complet(v):
    if 'linies' in v or 'columnes' in v or 'missatges' in v or 'parts' in v:
        return True
    if 'fase' in v:
        return v['fase'] >= FASES[v['nom']]
    return v.get('visibles', 3 if 'files' not in v else len(v['files'])) >= (len(v['files']) if 'files' in v else 3)


FASES = {'problema': 4, 'vm': 3, 'imatge': 4, 'llocs': 3, 'decisio': 5, 'depurar': 7}   # la darrera de cada dibuix
VISTES = {'capes': lambda v: 'capes',
          'concepte': lambda v: v['nom'],
          'esquema': lambda v: repr(sorted(c['id'] for c in v['caixes'])),
          'sistemes': lambda v: 'sistemes',
          'apps': lambda v: 'apps',
          'tecles': lambda v: 'tecles',
          'diferencies': lambda v: v['titol'],
          'anatomia': lambda v: repr(v['peces']),
          'document': lambda v: repr((v['nom'], v.get('ressalta'), v.get('marca'))),
          'canals': repr,
          'canonada': lambda v: v['etapes'][0]['ordre'],
          'permisos': lambda v: repr((v['cadena'], v.get('numeros'), v.get('bits')))}


# ---------------------------------------------------------------- HTML dels blocs
def html_terminal(b):
    if all(l['tipus'] == 'tecla' for l in b['linies']):      # només una tecla: no cal dibuixar-hi la terminal
        return ''.join(f'<p class="premem sola">Premem <kbd>{esc(l["text"])}</kbd></p>' for l in b['linies'])
    maquina = b['maquina']
    etiqueta = LLOCS.get(maquina, 'REMOT')
    qui = 'el teu ordinador' if maquina == 'ordinador' else f'{USUARI}@{maquina}'
    if maquina == 'terminal':
        etiqueta, qui = b['shell'], ''
    if b.get('nom'):
        etiqueta, qui = b['nom'], ''
    lloc = f'<span class="lloc">terminal {b["lloc"]}</span>' if b['lloc'] else ''
    extracte = '<span class="lloc">un tros de la sortida</span>' if b.get('extracte') else ''
    fitxer = b.get('fitxer')
    classes = f' fitxer-cat t-{esc(extensio(fitxer))}' if fitxer else ''
    files = []
    for l in b['linies']:
        if l['tipus'] == 'ordre':
            simbols = ''.join(f'<span class="simbol">{esc(l["simbol"] if i == 0 else l.get("continua", ">"))}</span> {esc(t)}\n'
                              for i, t in enumerate(l['text'].split('\n')))
            copia = (f'<button type="button" class="copia" data-copia="{esc(l["text"])}" '
                     'aria-label="Copia l’ordre">Copia</button>') if l['text'] else ''
            files.append(f'<div class="ordre"><pre>{simbols.rstrip()}</pre>{copia}</div>')
        elif l['tipus'] == 'pantalla':
            files.append('<pre class="pantalla">' + '\n'.join(
                f'<span class="{esc(f.get("tipus", "sortida"))}">{esc(f["text"]) or " "}</span>' for f in l['files'])
                + '</pre>')
        elif l['tipus'] == 'resposta':
            files.append(f'<pre class="resposta"><span class="simbol">{esc(l["simbol"])}</span> {esc(l["text"])}</pre>')
        elif l['tipus'] == 'tecla':
            files.append(f'<p class="premem">Premem <kbd>{esc(l["text"])}</kbd></p>')
        else:
            text = acolorit(fitxer, l['text']) if fitxer and not l['marques'] and l['tipus'] == 'sortida' else esc(l['text'])
            for d in l['marques']:
                paraula = rf'(?<!\S){re.escape(esc(d["text"]))}(?!\S)'
                patro = paraula if re.search(paraula, text) else re.escape(esc(d['text']))
                text = re.sub(patro, lambda m: f'<mark>{m[0]}</mark>', text)
            afegits = ''.join(f'<span class="etiqueta">{esc(x)}</span>' for x in
                              [l.get('etiqueta'), *[d.get('nota') for d in l['marques']]] if x)
            files.append(f'<pre class="{esc(l["tipus"])}">{text}{afegits}</pre>')
    nom_fitxer = f'<span class="lloc nom-fitxer">{esc(fitxer)}</span>' if fitxer else ''
    sencer = fitxer and not b.get('extracte') and not any(l.get('etiqueta') for l in b['linies'])
    if sencer:
        nom_fitxer += baixada(fitxer, [l['text'] for l in b['linies'] if l['tipus'] == 'sortida'])
    return (f'<div class="terminal m-{esc(maquina)}{classes}" translate="no"><div class="barra"><b>{etiqueta}</b>'
            f'<span>{esc(qui)}</span>{lloc}{extracte}{nom_fitxer}</div><div class="cos">{"".join(files)}</div></div>')


def html_maquina(nom, m, b):
    activa = nom == b['actual']
    elements = [f'<li class="servei">{esc(m["servei"])}</li>'] if m.get('servei') else []
    for f in m.get('fitxers') or []:
        classes = ['fitxer']
        if f.get('estat') in ('ok', 'error'):
            classes.append(f['estat'])
        elif f.get('estat') == 'nou' or (b['nous'] is not None and f['nom'] not in b['nous']):
            classes.append('nou')
        tipus = {'privada': 'clau privada', 'publica': 'clau pública'}.get(f.get('tipus'))
        cap = f'<span class="tipus {f["tipus"]}">{tipus}</span>' if tipus else ''
        nota = f'<small>{esc(f["nota"])}</small>' if f.get('nota') else ''
        linia = f'<code>{esc(f["linia"])}</code>' if f.get('linia') else ''
        elements.append(f'<li class="{" ".join(classes)}"><span class="nom" translate="no">{esc(f["nom"])}</span>'
                        f'{cap}{nota}{linia}</li>')
    aqui = '<em>ets aquí</em>' if activa else ''
    llista = f'<ul>{"".join(elements)}</ul>' if elements else ''
    return (f'<div class="maquina m-{esc(nom)}{" activa" if activa else ""}"><div class="cap"><b translate="no">'
            f'{esc(nom)}</b><span>{esc(ROLS.get(nom, ""))}</span>{aqui}</div>{llista}</div>')


def html_esquema(b):
    noms = list(b['maquines'])
    trossos = []
    for i, nom in enumerate(noms):
        trossos.append(html_maquina(nom, b['maquines'][nom], b))
        if i + 1 == len(noms):
            break
        tocs = []
        for m in b['missatges']:
            if m['de'] in noms and m['a'] in noms and min(noms.index(m['de']), noms.index(m['a'])) == i:
                fletxa = '↓' if noms.index(m['de']) < noms.index(m['a']) else '↑'
                creu = ' <span class="no">✕ no arriba</span>' if m.get('ok', True) is False else ''
                tocs.append(f'<li><span class="m-{esc(m["de"])}">{fletxa}</span> {esc(m["text"])}{creu}</li>')
        tub = '<span class="xifrat">canal xifrat</span>' if b['tub'] else ''
        trossos.append(f'<div class="cami{" tub" if b["tub"] else ""}">{tub}'
                       f'{"<ul>" + "".join(tocs) + "</ul>" if tocs else ""}</div>')
    notes = ''.join(f'<li class="c-{esc(n.get("color", "avis"))}">{esc(n["text"])}</li>' for n in b['notes'])
    notes = f'<ul class="notes">{notes}</ul>' if notes else ''
    docker = '<p class="docker">Les màquines són contenidors de Docker, al teu ordinador.</p>' if b['docker'] else ''
    return f'<figure class="esquema"><figcaption>{esc(b["titol"])}</figcaption>{"".join(trossos)}{notes}{docker}</figure>'


def html_arbre(b):
    rutes = {e['de']: e for e in b['enllacos']}
    arrel = b['arrel']
    files_ = []
    for ruta, nom, nivell, carpeta in b['files']:
        if arrel and ruta != arrel and not ruta.startswith(arrel + '/'):
            continue
        nivell -= (arrel.count('/') if arrel else 0)
        classes = ['carpeta' if carpeta else 'fitxer'] + (['nou'] if ruta in b['nous'] else [])
        aqui = '<em>ets aquí</em>' if ruta == b['aqui'] else ''
        casa = '<small>~</small>' if ruta == b['casa'] else ''
        cap = ''
        if ruta in rutes:
            enllac = rutes[ruta]
            cap = f'<small class="{esc(enllac.get("tipus", "simbolic"))}">→ {esc(enllac["a"].rsplit("/", 1)[-1])}</small>'
        nom = f'{esc(nom)}/' if carpeta and nom != '/' else esc(nom)
        files_.append(f'<li class="{" ".join(classes)}" style="--nivell:{nivell}"><span>{nom}</span>{casa}{cap}{aqui}</li>')
    return f'<figure class="esquema arbre"><figcaption>{esc(b["titol"])}</figcaption><ul translate="no">{"".join(files_)}</ul></figure>'


def figura(titol, cos, nota=None):
    peu = f'<p class="docker">{esc(nota)}</p>' if nota else ''
    return f'<figure class="esquema"><figcaption>{esc(titol)}</figcaption>{cos}{peu}</figure>'


def html_docker(b):
    def llista(peces, classe=''):
        return ''.join(f'<li class="peca{classe}{" nou" if nom_peca(p) in b["nous"] else ""}">{esc(nom_peca(p))}</li>' for p in peces)

    def fila(nom, peces):
        return f'<div class="fila"><b>{nom}</b><ul translate="no">{llista(peces)}</ul></div>' if peces else ''

    e = b['estat']
    cts = ''.join(html_contenidor(c, b['nous']) for c in e['contenidors'])
    zona = f'<div class="zona-docker"><b>Docker</b>{cts}</div>' if cts else ''
    notes = ''.join(f'<li class="c-{esc(n["color"])}">{esc(n["text"])}</li>' for n in b['notes'])
    return (f'<figure class="esquema ordinador"><figcaption>{esc(b["titol"])}</figcaption>'
            f'{fila("Fitxers", e["fitxers"])}{fila("Imatges", e["imatges"])}{fila("Ports", e["ports_host"])}{zona}'
            f'{fila("Volums i carpetes", e["volums"])}{"<ul class=notes>" + notes + "</ul>" if notes else ""}</figure>')


def html_contenidor(c, nous):
    estat = {'creat': 'creat', 'marxa': 'en marxa', 'aturat': 'aturat'}[c.get('estat', 'creat')]
    if etiqueta := c.get('etiqueta'):
        estat = etiqueta if etiqueta.startswith(estat) else f'{estat} · {etiqueta}'
    detalls = []
    if c.get('port'):
        detalls.append(f'{c["publicat"]} → {c["port"]}' if c.get('publicat') else f'port {c["port"]}')
    detalls += [c['munta']] if c.get('munta') else []
    detalls += [f'xarxa {x}' for x in c.get('xarxes', []) if x != 'bridge']
    detalls += c.get('variables', [])
    detalls += [c['it']] if isinstance(c.get('it'), str) else []
    peces = ''.join(f'<li class="peca">{esc(d)}</li>' for d in detalls)
    desc = f'<span>{esc(c["desc"])}</span>' if c.get('desc') else ''
    return (f'<div class="contenidor e-{esc(c.get("estat", "creat"))}{" nou" if c["nom"] in nous else ""}"><div class="cap">'
            f'<b translate="no">{esc(c.get("titol", c["nom"]))}</b>{desc}<em>{esc(estat)}</em></div>'
            + (f'<ul translate="no">{peces}</ul>' if peces else '') + '</div>')


CONCEPTES = {
    'problema': ('El teu programa, en un altre ordinador', None, (
        ('El teu ordinador', None, ('helloDocker.py', 'Python 3.12', 'Flask 3.0', 'llibreries del sistema'), (True, 'Funciona')),
        ('Un altre ordinador', None, ('helloDocker.py', 'Python 3.9', 'sense Flask'), (False, 'No funciona')),
        ('Un altre ordinador, amb el contenidor', 'el contenidor ho porta tot',
         ('helloDocker.py', 'Python 3.12', 'Flask 3.0', 'llibreries del sistema'), (True, 'Ara també funciona')))),
    'vm': ('Màquines virtuals i contenidors', None, (
        ('Màquines virtuals', 'un sistema sencer per a cada una: GB i minuts',
         ('Aplicacions A i B', 'un sistema convidat per a cada aplicació', 'hipervisor', 'sistema operatiu', 'maquinari'), None),
        ('Contenidors', 'comparteixen el sistema: MB i segons',
         ('aplicacions A, B i C', 'Docker', 'sistema operatiu', 'maquinari'), None))),
    'imatge': ('De la recepta als contenidors', 'Una imatge, tants contenidors com en vulguem.', (
        ('Dockerfile', 'la recepta', ('FROM python:3.12', 'COPY . /app', 'CMD python app.py'), None),
        ('Imatge', 'el motlle: surt de docker build', ('capes, l’una sobre l’altra',), None),
        ('Contenidors', 'el que surt de docker run', ('contenidor 1', 'contenidor 2', 'contenidor 3'), None))),
    'llocs': ('Tres llocs per a les dades', None, (
        ('Capa del contenidor', 'dins del contenidor', ('es crea i s’esborra amb ell',), (False, 'Es perd amb docker rm')),
        ('Volum', 'el gestiona Docker', ('per a dades de l’aplicació', '-v dades:/ruta'), (True, 'Es conserva')),
        ('Bind mount', 'una carpeta de l’ordinador', ('la veus i l’edites des de fora', '-v "$(pwd)":/app'), (True, 'Es conserva'))))}
DECISIO = (('No s’han de conservar quan esborres el contenidor', 'Capa del contenidor', 'fitxers temporals'),
           ('S’han de conservar i les edites des de l’ordinador', 'Bind mount', 'el codi, mentre el desenvolupem'),
           ('S’han de conservar i no les edites des de fora', 'Volum', 'la base de dades'))
DEPURAR = (('El contenidor està en marxa?', 'Per què s’ha aturat', 'docker logs · docker inspect', 'lliçons 4 i 7'),
           ('Respon des de l’ordinador?', 'Els ports i les adreces', 'docker ps · -p · --host 0.0.0.0', 'lliçons 5 i 11'),
           ('Arriba als altres serveis?', 'La xarxa i els noms', 'mateixa xarxa · nom del servei', 'lliçons 21 i 25'),
           ('Tot respon i encara falla?', 'Mirem-hi a dins', 'docker exec · printenv · ls · cat', 'lliçons 4 i 26'))


def html_concepte(nom):
    if nom == 'decisio':
        files_ = [f'<tr><td>{esc(a)}</td><th>{esc(b)}</th><td>{esc(c)}</td></tr>' for a, b, c in DECISIO]
        return figura('On guardem les dades', html_taula(('Les dades…', 'Fem servir', 'Per exemple'), files_))
    if nom == 'depurar':
        files_ = [f'<tr><th>{esc(a)}</th><td>{esc(b)}</td><td><code>{esc(c)}</code></td><td>{esc(d)}</td></tr>'
                  for a, b, c, d in DEPURAR]
        return figura('Quan alguna cosa falla', html_taula(('Pregunta', 'Si la resposta és no', 'Què fem servir', 'On ho vam veure'), files_))
    titol, nota, targetes = CONCEPTES[nom]
    cos = []
    for nom_targeta, sub, peces, resultat in targetes:
        sub = f'<small>{esc(sub)}</small>' if sub else ''
        final = f'<p class="{"si" if resultat[0] else "no"}">{"✓" if resultat[0] else "✕"} {esc(resultat[1])}</p>' if resultat else ''
        cos.append(f'<div class="targeta"><b>{esc(nom_targeta)}</b>{sub}<ul>'
                   + ''.join(f'<li class="peca">{esc(p)}</li>' for p in peces) + f'</ul>{final}</div>')
    return figura(titol, f'<div class="targetes">{"".join(cos)}</div>', nota)


def extensio(nom):
    base = nom.rsplit('/', 1)[-1].lower()
    if base.startswith('dockerfile'):
        return 'dockerfile'
    tipus = base.rsplit('.', 1)[-1] if '.' in base else ''
    return 'yml' if tipus == 'yaml' else tipus


def acolorit(nom, linia):
    """Una línia de codi, amb cada tros del seu color segons el tipus de fitxer."""
    patro = LLENGUES.get(extensio(nom))
    if not patro:
        return esc(linia)
    sortida, pos, css_valor = [], 0, False
    es_css = patro is CSS

    def pla(tros, selector):
        if es_css and tros.strip():
            return f'<span class="k-{"valor" if css_valor else "etiqueta" if selector else "text"}">{esc(tros)}</span>'
        return esc(tros)

    for m in patro.finditer(linia):
        sortida.append(pla(linia[pos:m.start()], '{' in linia[m.start():]))
        tipus = {'tanca': 'etiqueta', 'igual': 'puntuacio'}.get(m.lastgroup, m.lastgroup)
        sortida.append(f'<span class="k-{tipus}">{esc(m.group())}</span>')
        css_valor = m.group() == ':' or (css_valor and m.group() not in ';}')
        pos = m.end()
    sortida.append(pla(linia[pos:], not css_valor))
    return ''.join(sortida)


def enllac_baixada(nom, contingut):
    base = nom.rsplit('/', 1)[-1]
    return f'<a class="baixa" download="{esc(base)}" href="data:text/plain;charset=utf-8,{quote(contingut)}">Baixa-ho</a>'


def baixada(nom, linies):
    """L’enllaç per baixar un fitxer llarg de YAML o un Dockerfile, sense haver-lo de copiar."""
    if extensio(nom) not in ('yml', 'dockerfile') or len(linies) < LLARG:
        return ''
    return enllac_baixada(nom, '\n'.join(linies) + '\n')


def html_codi(b):
    marca, linies = b['marca'], b['linies']
    visibles = {i for i in range(1, len(linies) + 1) if not marca or b.get('sencer') or len(linies) <= PROP * 4
                or any(abs(i - m) <= PROP for m in marca)}
    files_, anterior = [], 0
    for i in sorted(visibles):
        if i != anterior + 1:
            files_.append('<span class="salt-codi">⋯</span>')
        files_.append(f'<span class="l{" nou" if i in marca else ""}"><i>{i}</i>{acolorit(b["nom"], linies[i - 1]) or " "}</span>')
        anterior = i
    if anterior != len(linies):
        files_.append('<span class="salt-codi">⋯</span>')
    cos = (f'<div class="terminal m-terminal fitxer-codi t-{esc(extensio(b["nom"]))}" translate="no"><div class="barra"><b>{esc(b["nom"])}</b>'
           f'{enllac_baixada(b["nom"], b["recurs"]) if b.get("recurs") else baixada(b["nom"], b["copia"].rstrip(chr(10)).split(chr(10)))}</div>'
           f'<div class="cos"><div class="ordre"><pre>{"".join(files_)}</pre><button type="button" class="copia" '
           f'data-copia="{esc(b["copia"])}" aria-label="Copia el fitxer sencer">Copia</button></div></div></div>')
    if b.get('altre'):
        return f'<details class="partida"><summary><code>{esc(b["nom"])}</code>: l’altre fitxer</summary>{cos}</details>'
    if b.get('plegat') and len(linies) > PLEGAT:
        return f'<details class="partida"><summary><code>{esc(b["nom"])}</code>: el fitxer de partida</summary>{cos}</details>'
    return cos


def html_resultat(b):
    desti = f'exemple/{b["versio"]}/{esc(b["pagina"])}'
    return (f'<figure class="navegador{" mobil" if b["mobil"] else ""}"><div class="adreca"><span translate="no">{esc(b["adreca"])}</span>'
            f'<a href="{desti}" target="_blank" rel="noopener">Obre-la a part</a></div>'
            f'<iframe data-exemple="{desti}" title="La pàgina d’aquest pas"></iframe></figure>')


def html_que_passa(v):
    caixes = {c['id']: c for c in v['caixes']}
    cos = []
    for c in sorted(v['caixes'], key=lambda c: c.get('x', 0)):
        sub = f'<small>{esc(c["sub"])}</small>' if c.get('sub') else ''
        cos.append(f'<div class="targeta"><b>{esc(c["text"])}</b>{sub}</div>')
    fletxes = ''.join(f'<li>{esc(caixes[f["de"]]["text"])} → {esc(caixes[f["a"]]["text"])}'
                      + (f': {esc(f["text"])}' if f.get('text') else '') + '</li>'
                      for f in v.get('fletxes') or [] if f['de'] in caixes and f['a'] in caixes)
    return figura('Què passa', f'<div class="targetes">{"".join(cos)}</div>'
                  + (f'<ul class="fletxes">{fletxes}</ul>' if fletxes else ''))


def linies_document(v):
    ressalta, marca = v.get('ressalta'), v.get('marca') or []
    files_ = []
    for i, text in enumerate(v['linies'], 1):
        dins = (ressalta and ressalta[0] <= i <= ressalta[1]) or i in marca
        files_.append(f'<li{" class=dins" if dins else ""}><span>{i}</span><code>{esc(text) or " "}</code></li>')
    return f'<ol class="document" translate="no">{"".join(files_)}</ol>'


def html_canals(v):
    def desti(lloc, fitxer):
        return {'pantalla': 'la pantalla', 'null': 'enlloc (/dev/null)'}.get(lloc, fitxer or lloc)
    mode = f' <code>{esc(v["mode"])}</code>' if v.get('mode') else ''
    contingut = ''.join(f'<code>{esc(l)}</code>' for l in v.get('contingut') or [])
    files_ = ''.join(f'<tr><th>{nom}</th><td>{esc(desti(v[canal], v.get("fitxer")))}{mode if v[canal] == "fitxer" else ""}</td></tr>'
                     for canal, nom in (('sortida', 'Sortida normal (1)'), ('errors', 'Errors (2)')) if canal in v)
    return (f'<table class="taula">{files_}</table>'
            + (f'<div class="contingut">{contingut}</div>' if contingut else ''))


def html_canonada(v):
    etapes = []
    for e in v['etapes']:
        dades = ''.join(f'<li>{esc(d)}</li>' for d in e.get('dades') or [])
        etapes.append(f'<li><code>{esc(e["ordre"])}</code>{"<ul>" + dades + "</ul>" if dades else ""}</li>')
    final = f'<p class="final">↓ <code>{esc(v["final"])}</code></p>' if v.get('final') else ''
    return f'<ol class="canonada" translate="no">{"".join(etapes)}</ol>{final}'


def html_permisos(v):
    c = v['cadena']
    grups = (('tipus', c[0], 'el tipus'), ('usuari', c[1:4], v.get('propietari') or 'la propietària'),
             ('grup', c[4:7], f'el grup {v["grup"]}' if v.get('grup') else 'el grup'), ('altres', c[7:10], 'la resta'))
    def valor(tros):
        bits = ''.join('0' if x == '-' else '1' for x in tros)
        return f'{bits} = {int(bits, 2)}'
    caselles = ''.join(
        f'<li class="p-{k}"><code>{esc(t)}</code><small>{esc(q)}</small>'
        + (f'<small>{valor(t)}</small>' if (v.get('numeros') or v.get('bits')) and k != 'tipus' else '') + '</li>'
        for k, t, q in grups)
    return f'<ul class="permisos" translate="no">{caselles}</ul>'


def cel(valor):
    return '<i class="null">NULL</i>' if valor is None else esc(valor)


def html_taules(b):
    cos = []
    for t in b['taules']:
        cap = ''.join(f'<th>{esc(c[0])}<small>{esc(c[1])}</small></th>' for c in t['columnes'])
        n = len(t['columnes'])
        noves = len(t['files']) - t['noves']
        files_ = ''.join(f'<tr{" class=nou" if i >= noves else ""}>{"".join(f"<td>{cel(c)}</td>" for c in f[:n])}</tr>'
                         for i, f in enumerate(t['files']))
        cos.append(f'<div class="dades" translate="no"><table class="taula"><caption>{esc(t["nom"])}</caption><thead><tr>{cap}</tr></thead>'
                   f'<tbody>{files_}</tbody></table></div>')
    return figura(f'{b["titol"]}: {b["base"]}' if b['base'] else b['titol'], ''.join(cos))


def html_sequencia(v):
    cos = []
    for part in v.get('parts') or [v]:
        files_ = ''.join(f'<li><span>{esc(m["de"])} → {esc(m["a"])}</span><code>{esc(m["text"])}</code>'
                         f'{"<small>" + esc(m["nota"]) + "</small>" if m.get("nota") else ""}</li>' for m in part['missatges'])
        titol = f'<b>{esc(part["titol"])}</b>' if part.get('titol') else ''
        peu = f'<p class="docker">{esc(part["peu"])}</p>' if part.get('peu') else ''
        cos.append(f'<div class="sequencia">{titol}<ol translate="no">{files_}</ol>{peu}</div>')
    return ''.join(cos)


def html_node(nom, m, b, adreces):
    ip = ''.join(f'<code>{esc(i)} {esc(a)}</code>' for i, a in adreces)
    ports = ''.join(f'<li class="{esc(p.get("estat", ""))}">{esc(p["port"])} {esc(p.get("nom", ""))}</li>' for p in m.get('ports') or [])
    mur = f'<p class="mur">tallafoc: <code>{esc(m["mur"]["regla"])}</code></p>' if m.get('mur') else ''
    nota = f'<small>{esc(m["nota"])}</small>' if m.get('nota') else ''
    return (f'<div class="node m-{esc(nom)}{" " + esc(m["estat"]) if m.get("estat") in ("ok", "error") else ""}" translate="no">'
            f'<b>{esc(nom)}</b><span>{esc(b["mapa"]["rols"].get(nom, ""))}</span>{ip}'
            f'{"<ul class=ports>" + ports + "</ul>" if ports else ""}{mur}{nota}</div>')


def html_xarxa(b):
    mapa = b['mapa']
    interficies = mapa['interficies6' if b['ipv6'] else 'interficies']
    rangs = mapa['xarxes6' if b['ipv6'] else 'xarxes']

    def adreces(nom, zona=None):
        return [(i, a) for i, a, x in interficies.get(nom, ()) if x == zona or (zona is None and x in b['xarxes'])]

    def zona(nom):
        nodes = ''.join(html_node(m, d, b, adreces(m, nom)) for m, d in b['maquines'].items() if m != 'router' and adreces(m, nom))
        return f'<div class="zona z-{esc(nom)}"><h3>{esc(nom)} <code>{esc(rangs[nom])}</code></h3><div class="nodes">{nodes}</div></div>'

    router = html_node('router', b['maquines']['router'], b, adreces('router')) if 'router' in b['maquines'] else ''
    zones = [zona(nom) for nom in b['xarxes']]
    cos = ''.join([*zones[:1], router, *zones[1:]])
    viatges = ''
    for p in b['paquets']:
        camins = ' → '.join(p['cami'])
        caps = ' · '.join(filter(None, (p['cap'], p['cap2'])))
        viatges += (f'<li{"" if p["ok"] else " class=no"}><span>{esc(camins)}{"" if p["ok"] else " ✕"}</span>'
                    f'<code>{esc(p["text"])}</code>{"<small>" + esc(caps) + "</small>" if caps else ""}</li>')
    viatges = f'<ul class="viatges" translate="no">{viatges}</ul>' if viatges else ''
    notes = ''.join(f'<li>{esc(n["text"])}</li>' for n in b['notes'])
    mapa_ = f'<div class="mapa">{cos}</div>' if b['nou'] else ''
    return figura(b['titol'] if b['nou'] else 'En aquest pas', f'{mapa_}{viatges}{"<ul class=notes-mapa>" + notes + "</ul>" if notes else ""}')


def html_parelles(v):
    """Cada fila de l’esquerra amb la seva parella; les que no en tenen, com queden segons el JOIN."""
    esquerra, dreta, mode = v['esquerra'], v['dreta'], v.get('mode')
    parella = dict(map(tuple, v['enllacos']))
    per_clau = {f[0]: f for f in dreta['files']}
    cap = [*esquerra['columnes'], '', *dreta['columnes']]
    buit = [None] * len(dreta['columnes'])
    files_ = []
    for f in esquerra['files']:
        unida = per_clau.get(parella.get(f[0]))
        apagada = (not unida and mode == 'join') or ('filtre' in v and f[0] not in v['filtre'])
        drets = ''.join(f'<td>{cel(c)}</td>' for c in unida or buit) if unida or mode == 'left' else '<td></td>' * len(buit)
        files_.append(f'<tr{" class=apagada" if apagada else ""}>{"".join(f"<td>{cel(c)}</td>" for c in f)}'
                      f'<td aria-hidden="true">{"→" if unida else ""}</td>{drets}</tr>')
    for f in dreta['files']:
        if f[0] not in parella.values():
            files_.append(f'<tr class=apagada>{"<td></td>" * (len(esquerra["columnes"]) + 1)}{"".join(f"<td>{cel(c)}</td>" for c in f)}</tr>')
    taula = html_taula(cap, files_)
    return figura(f'Les files de {esquerra["nom"]} i {dreta["nom"]}', f'<div class="dades" translate="no">{taula}</div>')


def html_conjunts(v):
    ple = v.get('ple') or [0, 0, 0]
    zones = ((f'Només a {v["esquerra"]}', v['a']), ('A totes dues', v['ab']), (f'Només a {v["dreta"]}', v['b']))
    cap = ''.join(f'<th>{esc(nom)}</th>' for nom, _ in zones)
    valors = ''.join(f'<td{" class=dins" if p else ""}>{esc(", ".join(map(str, z)))}</td>' for (_, z), p in zip(zones, ple))
    return figura(v['titol'], f'<table class="taula conjunts"><thead><tr>{cap}</tr></thead><tbody><tr>{valors}</tr></tbody></table>', v.get('nota'))


def html_taula(capcalera, files_):
    cap = ''.join(f'<th>{esc(c)}</th>' for c in capcalera)
    return f'<table class="taula"><thead><tr>{cap}</tr></thead><tbody>{"".join(files_)}</tbody></table>'


def tecles(llista):
    return ' '.join(f'<kbd>{esc(t)}</kbd>' for t in llista)


def carrils(commits, primer):
    """Els carrils de l’historial, com `carrils` a Git/eines/vistes.py."""
    actius, llista = [primer] if primer else [], []
    for c in commits:
        if c['hash'] in actius:
            l = actius.index(c['hash'])
            actius = [None if k != l and h == c['hash'] else h for k, h in enumerate(actius)]
        else:
            l = actius.index(None) if None in actius else len(actius)
            actius[l:l + 1] = [c['hash']]
        actius[l] = c['pares'][0] if c['pares'] else None
        for pare in c['pares'][1:]:
            if pare not in actius:
                lliure = actius.index(None) if None in actius else len(actius)
                actius[lliure:lliure + 1] = [pare]
        llista.append(l)
    return llista


def html_historial(commits, repo):
    if not commits:
        return '<p class="buit">Encara no hi ha cap commit.</p>'
    fila, ample = 34, 18
    llista = carrils(commits, next((c['hash'] for c in commits if 'main' in c['refs']), None))
    pos = {c['hash']: (11 + l * ample, fila / 2 + i * fila, l) for i, (c, l) in enumerate(zip(commits, llista))}
    formes, files_ = [], []
    for c in commits:
        x, y, l = pos[c['hash']]
        for k, pare in enumerate(c['pares']):
            if pare in pos:
                px, py, pl = pos[pare]
                colze = py - fila * .7 if x != px else py
                formes.append(f'<path class="c{(pl if k else l) % 4}" d="M{x} {y}L{x} {colze}L{px} {py}"/>')
        refs = []
        if c['hash'] == repo.get('cap'):
            refs.append('<span class="ref head">HEAD</span>')
        refs += [f'<span class="ref{" remota" if "/" in r else ""}">{esc(r)}</span>' for r in c['refs']]
        refs += [f'<span class="ref etiqueta-git">{esc(t)}</span>' for t in c.get('tags', [])]
        files_.append(f'<li><code>{esc(c["hash"])}</code><span class="missatge">{esc(c["missatge"])}</span>{"".join(refs)}</li>')
    for c in commits:
        x, y, l = pos[c['hash']]
        formes.append(f'<circle class="p{l % 4}" cx="{x}" cy="{y}" r="6"/>')
    alt, amplada = fila * len(commits), 22 + (max(llista)) * ample
    return (f'<div class="historial" translate="no"><svg width="{amplada}" height="{alt}" aria-hidden="true">{"".join(formes)}</svg>'
            f'<ol>{"".join(files_)}</ol></div>')


def html_zones(repo):
    files_ = []
    for f in repo['fitxers']:
        celes = []
        for zona in ('carpeta', 'stage', 'repo'):
            classe = 'conflicte' if f.get('conflicte') and zona != 'repo' else 'dif' if f.get(zona) != f.get('repo') else ''
            celes.append(f'<td class="{classe}">{esc(f.get(zona, "–"))}</td>')
        files_.append(f'<tr><th><code>{esc(f["nom"])}</code></th>{"".join(celes)}</tr>')
    return f'<div class="dades zones" translate="no">{html_taula(("Fitxer", "Carpeta", "Preparació", "Repositori"), files_)}</div>' if files_ else ''


def html_git(b):
    repo, vista, cos = b['repo'], b['vista'], ''
    if vista == 'remot':
        r = repo.get('remot') or {}
        cos = (f'<h4>origin <code>{esc(r.get("adreca", ""))}</code></h4>{html_historial(r.get("commits") or [], {})}'
               f'<h4>El nostre repositori</h4>{html_historial(repo["commits"], repo)}')
    elif vista == 'grafic':
        noms = ' '.join(f'<code>{esc(f["nom"])}</code>' for f in repo['fitxers'] if f.get('carpeta'))
        cos = f'{html_historial(repo["commits"], repo)}<p class="carpeta-git">A la carpeta: {noms}</p>'
    else:
        cos = html_zones(repo) + html_historial(repo['commits'], repo)
    return figura(b['titol'], cos)


def html_pr(v):
    estats = {'obert': 'Oberta', 'aprovat': 'Aprovada', 'fusionat': 'Fusionada'}
    comentaris = ''.join(f'<li><b>{esc(q)}</b> {esc(t)}</li>' for q, t in (v.get('comentaris') or [])[:v.get('visibles', 9)])
    return figura(f'Pull request #{v["numero"]}: {v["titol"]}',
                  f'<p><span class="ref">{estats[v.get("estat", "obert")]}</span> <code>{esc(v["de"])} → {esc(v["a"])}</code></p>'
                  + (f'<ul class="notes">{comentaris}</ul>' if comentaris else ''), 'Un esquema del que es veu a GitHub.')


def html_objectes(v):
    (commit, linies), (arbre, entrades) = v['commit'], v['arbre']
    files_ = [f'<tr><th>commit</th><td><code>{esc(commit)}</code></td><td>{"<br>".join(esc(l) for l in linies)}</td></tr>',
              f'<tr><th>tree</th><td><code>{esc(arbre)}</code></td><td>{"<br>".join(esc(l) for l in entrades)}</td></tr>']
    files_ += [f'<tr><th>blob</th><td><code>{esc(h)}</code></td><td>{esc(n)}</td></tr>' for n, h in v['blobs']]
    return figura('Un commit per dins', f'<table class="taula" translate="no">{"".join(files_)}</table>')


def html_vista(b):
    clau, v = b['clau'], b['valor']
    if clau == 'taula_git':
        files_ = [f'<tr><th translate="no"><code>{esc(f[0])}</code></th>{"".join(f"<td>{esc(c)}</td>" for c in f[1:])}</tr>'
                  for f in v['files'][:v.get('visibles', len(v['files']))]]
        return figura(v.get('titol') or 'En una taula', html_taula(v['cap'], files_) if v.get('cap')
                      else f'<table class="taula">{"".join(files_)}</table>')
    if clau == 'pr':
        return html_pr(v)
    if clau == 'objectes':
        return html_objectes(v)
    if clau == 'concepte':
        return html_concepte(v['nom'])
    if clau == 'esquema':
        return html_que_passa(v)
    if clau == 'document':
        return figura(v['nom'], linies_document(v), v.get('nota'))
    if clau == 'canals':
        return figura(f'On va el que escriu {v["ordre"]}', html_canals(v))
    if clau == 'canonada':
        return figura('La canonada', html_canonada(v))
    if clau == 'permisos':
        return figura(f'Els permisos {v["cadena"]}', html_permisos(v), v.get('nota'))
    if clau == 'persones':
        return figura(f'Els permisos de {v["fitxer"]}', html_permisos(v))
    if clau == 'patro':
        return html_patro(v)
    if clau == 'fitxer':
        return html_codi({'nom': v['nom'], 'linies': v['linies'], 'marca': v.get('marca', set()), 'recurs': v['recurs'],
                          'copia': v['recurs'] or '\n'.join(v['linies']) + '\n'})
    if clau == 'quadre':
        files_ = [f'<tr>{"".join(f"<td>{esc(c)}</td>" for c in f)}</tr>' for f in v['files']]
        return figura(v['titol'], f'<div class="dades">{html_taula(v["columnes"], files_)}</div>', v.get('formula'))
    if clau == 'taula':
        files_ = [f'<tr{" class=nou" if i == v.get("nova") else ""}>{"".join(f"<td>{esc(c)}</td>" for c in f)}</tr>'
                  for i, f in enumerate(v['files'])]
        taula = html_taula(v.get('cap') or ('Destí', 'Per on'), files_)
        return figura(v.get('titol') or f'Taula de rutes de {v["maquina"]}', f'<div class="dades" translate="no">{taula}</div>')
    if clau == 'rajoles':
        files_ = [f'<tr><th>{esc(f[0])}</th><td>{esc(f[1])}</td><td>{esc(f[2])}</td></tr>' for f in v['files']]
        return figura(v['titol'], f'<table class="taula">{"".join(files_)}</table>', v.get('peu'))
    if clau == 'sequencia':
        return figura(v.get('titol') or 'Els missatges', html_sequencia(v))
    if clau == 'parelles':
        return html_parelles(v)
    if clau == 'conjunts':
        return html_conjunts(v)
    if clau == 'motors':
        files_ = [f'<tr><th>{esc(f[0])}</th><td translate="no">{esc(f[1])}</td></tr>' for f in v['files'][:v.get('visibles', 3)]]
        return figura(v['titol'], f'<table class="taula">{"".join(files_)}</table>', v.get('nota'))
    if clau == 'anatomia':
        peces = ''.join(f'<li class="a-{esc(t)}"><code>{esc(p)}</code><small>{esc(t)}</small></li>' for p, t in v['peces'])
        return figura('Les peces de l’ordre', f'<ul class="anatomia" translate="no">{peces}</ul>')
    if clau == 'capes':
        capes = (('terminal', 'la finestra on escrivim'), ('shell', 'llegeix el que escrivim i ho entén'),
                 ('sistema', 'fa la feina, amb els fitxers i els programes'))
        files_ = [f'<tr><th>{n}</th><td>{d}</td></tr>' for n, d in capes[:v.get('visibles', 3)]]
        return figura('Les tres peces', f'<table class="taula">{"".join(files_)}</table>', v.get('nota'))
    visibles = v['files'][:v.get('visibles', len(v['files']))]
    if clau == 'tecles':
        files_ = [f'<tr><td>{tecles(t)}</td><td>{esc(d)}</td></tr>' for t, d in visibles]
        return figura('Les tecles', html_taula(('Tecles', 'Què fan'), files_))
    if clau == 'diferencies':
        files_ = [f'<tr><th>{esc(f[0])}</th><td><code>{esc(f[1])}</code>{" " + esc(f[2]) if len(f) > 2 else ""}</td></tr>'
                  for f in visibles]
        return figura(v['titol'], f'<table class="taula">{"".join(files_)}</table>')
    if clau == 'sistemes':
        files_ = [f'<tr><th>{esc(f["nom"])}</th><td>{tecles(f["tecles"]) if f.get("tecles") else "<code>" + esc(f["ordre"]) + "</code>"}'
                  f'</td><td>{esc(f["com"])}</td><td><code>{esc(f["shell"])}</code></td></tr>' for f in visibles]
        if v.get('titol'):
            return figura(v['titol'], html_taula(('Sistema', 'Ordre', 'Com', 'Shell'), files_))
        return figura('Com s’obre a cada sistema', html_taula(('Sistema', 'Com', 'I després', 'Shell'), files_))
    files_ = [f'<tr><th>{esc(f["nom"])}</th><td>{esc(f["desc"])}</td><td><code>{esc(f["prompt"])}</code></td>'
              f'<td class="{"si" if f.get("ok") else "no"}">{esc(f.get("nota", ""))}</td></tr>' for f in visibles]
    return figura('Les terminals de Windows', html_taula(('Terminal', 'Què és', 'Prompt', ''), files_))


def html_execucio(b):
    sortida = ''.join(f'<pre class="sortida">{esc(l) or " "}</pre>' for l in b['sortida'])
    return (f'<div class="terminal m-terminal" translate="no"><div class="barra"><b>Execució real</b></div><div class="cos">'
            f'<div class="ordre"><pre><span class="simbol">$</span> {esc(b["ordre"])}</pre></div>{sortida}</div></div>')


def html_escena(b):
    return (f'<figure class="escena" data-quadres="{esc(json.dumps(b["quadres"], ensure_ascii=False))}">'
            f'<figcaption>Què passa</figcaption><svg viewBox="-8 -8 {ESCENA_AREA[0] + 16} {ESCENA_AREA[1] + 16}" role="img" aria-label="Esquema animat"></svg>'
            '<p class="frase-escena" aria-live="polite"></p><div class="controls"><button type="button" class="enrere" aria-label="Moment anterior">←</button>'
            '<button type="button" class="reprodueix">Reprodueix</button><button type="button" class="endavant" aria-label="Moment següent">→</button>'
            '<span class="compte"></span></div></figure>')


def html_pestanyes(b):
    botons = ''.join(f'<button type="button" role="tab" data-llengua="{esc(l)}">{esc(NOMS_LLENGUES[l])}</button>' for l, _ in b['grups'])
    panells = ''.join(f'<div class="panell" role="tabpanel" data-llengua="{esc(l)}">{"".join(html_bloc(x) for x in blocs)}</div>' for l, blocs in b['grups'])
    return f'<div class="pestanyes"><div class="llista-pestanyes" role="tablist" aria-label="Llenguatge">{botons}</div>{panells}</div>'


def html_dialeg(b, arrel='../../'):
    nom = NOMS_DIALEG[b['qui']]
    return (f'<div class="dialeg d-{b["qui"]}"><img src="{arrel}cares/{b["qui"]}.png" alt="" width="44" height="44">'
            f'<div><b>{nom}</b><p>{b["html"]}</p></div></div>')


def html_pregunta(b):
    if not b['opcions']:
        return '<p class="pregunta">Pensa-hi un moment abans de continuar.</p>'
    opcions = ''.join(f'<li>{o}</li>' for o in b['opcions'])
    n = b['correcta']
    return (f'<div class="pregunta"><b>Què en penses?</b><ol type="A">{opcions}</ol><details><summary>Mira la resposta</summary>'
            f'<p><b>{"ABC"[n - 1]}.</b> {b["opcions"][n - 1]}</p></details></div>')


def html_patro(v):
    """El patró de chmod: per a qui, què fem i quin permís."""
    columnes = (('Per a qui', (('u', 'user, la propietària'), ('g', 'group, el grup'), ('o', 'others, la resta'), ('a', 'all, tothom'))),
                ('Què fem', (('+', 'afegeix'), ('-', 'treu'))),
                ('Quin permís', (('r', 'read, llegir'), ('w', 'write, escriure'), ('x', 'execute, executar'))))
    ordre = v.get('ordre') or [None] * 3
    files_ = ''.join(f'<tr><th>{t}</th><td>' + ''.join(
        f'<span class="{"tria" if c == ordre[i] else "opcio"}"><code>{esc(c)}</code> {esc(d)}</span> ' for c, d in opcions) + '</td></tr>'
        for i, (t, opcions) in enumerate(columnes[:v.get('columnes', 3)]))
    titol = f'chmod {"".join(ordre)}' if v.get('ordre') else 'El patró de chmod'
    return figura(titol, f'<table class="taula patro">{files_}</table>')


def html_bloc(b):
    if b['tipus'] == 'dialeg':
        return html_dialeg(b)
    if b['tipus'] == 'pregunta':
        return html_pregunta(b)
    if b['tipus'] == 'execucio':
        return html_execucio(b)
    if b['tipus'] == 'escena':
        return html_escena(b)
    if b['tipus'] == 'pestanyes':
        return html_pestanyes(b)
    if b['tipus'] == 'vista':
        return html_vista(b)
    if b['tipus'] == 'arbre':
        return html_arbre(b)
    if b['tipus'] == 'frase':
        return f'<p>{b["html"]}</p>'
    if b['tipus'] == 'terminal':
        return html_terminal(b)
    if b['tipus'] == 'esquema':
        return html_esquema(b)
    if b['tipus'] == 'git':
        return html_git(b)
    if b['tipus'] == 'docker':
        return html_docker(b)
    if b['tipus'] == 'taules':
        return html_taules(b)
    if b['tipus'] == 'xarxa':
        return html_xarxa(b)
    if b['tipus'] == 'codi':
        return html_codi(b)
    if b['tipus'] == 'resultat':
        return html_resultat(b)
    files = ''.join((f'<dt translate="no"><code>{esc(p)}</code></dt>' if esc(p) not in t[:len(p) + 40] else '')
                    + f'<dd>{t}</dd>' for p, t in b['parts'])    # si la frase ja comença amb la part, no cal repetir-la
    return f'<dl class="parts">{files}</dl>'


# ---------------------------------------------------------------- pàgines
def plantilla(titol, descripcio, cami, cos, arrel):
    return f'''<!doctype html>
<html lang="ca">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(titol)}</title>
<meta name="description" content="{esc(descripcio)}">
<link rel="canonical" href="{BASE}{cami}">
<meta property="og:title" content="{esc(titol)}">
<meta property="og:description" content="{esc(descripcio)}">
<meta property="og:type" content="article">
<meta property="og:locale" content="ca_ES">
<link rel="icon" href="{arrel}capsula.png">
<script>try{{document.documentElement.dataset.tema=localStorage.getItem('tema')||'clar'}}catch(e){{}}</script>
<link rel="stylesheet" href="{arrel}estil.css">
<script src="{arrel}web.js" defer></script>
</head>
<body{f' class="curs-{cami.split("/")[0]}"' if cami else ''}>
<header class="capcalera"><a href="{arrel}"><img src="{arrel}capsula.png" alt="" width="28" height="28">{NOM_WEB}</a><button type="button" class="tema" id="tema">Tema fosc</button></header>
{cos}
<footer class="peu"><p>{NOM_WEB}: tecnologia en lliçons curtes.</p></footer>
</body>
</html>
'''


def capitols(carpeta):
    """{títol del pas: segon on comença} de la fitxa de YouTube."""
    fitxa = carpeta/'youtube.md'
    if not fitxa.exists():
        return {}
    marques = re.findall(r'^(\d+):(\d\d) (.+)$', fitxa.read_text(encoding='utf-8'), re.M)
    return {t: int(m) * 60 + int(s) for m, s, t in marques}


def html_video(identificador, titol):
    return (f'<iframe class="video" src="https://www.youtube-nocookie.com/embed/{esc(identificador)}" title="{esc(titol)}" '
            'loading="lazy" referrerpolicy="strict-origin-when-cross-origin" '
            'allow="encrypted-media; picture-in-picture" allowfullscreen></iframe>')


def llico(serie, l, anterior, seguent, text):
    dades = l['dades']
    if serie['config'].get('esquema') == 'docker':
        pagina = PaginaDocker(dades.get('estat'), text)
    elif serie['config'].get('esquema') == 'xarxes':
        pagina = PaginaXarxes(dades.get('estat'), text, serie['config']['mapa'])
    elif serie['config'].get('esquema') == 'sql':
        pagina = PaginaSql(dades.get('estat'), text, serie['recursos'])
    elif serie['config'].get('esquema') == 'web':
        pagina = l['pagina'] = PaginaWeb(dades, text)
    elif serie['config'].get('esquema') == 'patrons':
        captura = l['carpeta']/'captura.json'
        pagina = PaginaPatrons(text, yaml.safe_load(captura.read_text(encoding='utf-8')) if captura.exists() else {})
    elif serie['config'].get('esquema') == 'git':
        pagina = PaginaGit(dades.get('estat'), text, yaml.safe_load((l['carpeta']/'captura.json').read_text(encoding='utf-8')))
    else:
        pagina = Pagina(dades.get('estat'), text, serie['config'].get('prompt') == 'carpeta')
    pagina.esquema('Punt de partida')
    cos = [''.join(html_bloc(b) for b in pagina.blocs)]
    temps = capitols(l['carpeta'])
    video = serie['config'].get('videos', {}).get(l['nom']) if serie['config'].get('videos') else None
    for n, pas in enumerate(dades['passos'], 1):
        pagina.blocs = []
        pagina.terminals = pagina.terminals[-1:]
        for accio in pas['accions']:
            pagina.accio(accio)
        pagina.esquema('Al final d’aquest pas')
        if n == len(dades['passos']):
            pagina.tanca_vistes(tot=True)
        salt = ''
        if video and pas['titol'] in temps:
            segons = temps[pas['titol']]
            salt = (f'<a class="salt" href="https://www.youtube.com/watch?v={esc(video)}&amp;t={segons}s">'
                    f'al vídeo, {segons // 60}:{segons % 60:02}</a>')
        cos.append(f'<section id="pas-{n}"><h2><span>{n}</span> {text(pas["titol"])}{salt}</h2>'
                   f'<p class="objectiu">{text(pas["objectiu"])}</p>'
                   f'{"".join(html_bloc(b) for b in pagina.blocs)}</section>')
    practica = dades['practica']['text'] if isinstance(dades['practica'], dict) else dades['practica']
    resum = ''.join(f'<li>{text(i)}</li>' for i in dades['resum'])
    titol, subtitol = dades['capcalera']
    enllacos = [f'<a rel="prev" href="../{anterior["nom"]}/">← {text(anterior["dades"]["titol"])}</a>' if anterior else '<span></span>',
                f'<a rel="next" href="../{seguent["nom"]}/">{text(seguent["dades"]["titol"])} →</a>' if seguent else '<span></span>']
    cap = (f'<nav class="molles"><a href="../">{esc(serie["nom"])}</a> · Lliçó {l["numero"]} de '
           f'{len(serie["llicons"]) - 1}</nav><h1>{text(titol)}</h1><p class="subtitol">{text(subtitol)}</p>'
           + (html_video(video, dades['titol']) if video else '')
           + (f'<section class="apren"><h2>Què aprendràs</h2><ol>'
              + ''.join(f'<li>{text(p)}</li>' for p in dades['apren']) + '</ol></section>'
              if dades.get('apren') else '')
           + f'<p class="entrada">{text(dades["inici_parlat"])}</p>')
    final = (f'<section class="resum"><h2>En resum</h2><ul>{resum}</ul></section>'
             f'<section class="practica"><h2>Practica-ho</h2><p>{text(majuscula(practica))}</p></section>'
             f'<nav class="veines">{"".join(enllacos)}</nav>')
    if serie['config'].get('esquema') == 'patrons':
        trams = ''.join(f'<a href="#pas-{n}" title="{esc(text.pla(p["titol"]))}" aria-label="Pas {n}: {esc(text.pla(p["titol"]))}"><i></i></a>'
                        for n, p in enumerate(dades['passos'], 1))
        cap = (f'<nav class="progres-llico" aria-label="Progrés de la lliçó"><p></p><div>{trams}</div></nav>') + cap
    cami = f'{serie["prefix"]}/{l["nom"]}/'
    return plantilla(f'{text.pla(titol)}: {minuscula(text.pla(subtitol))} · {serie["nom"]}',
                     text.pla(dades['inici_parlat']), cami,
                     f'<main class="llico">{cap}{"".join(cos)}{final}</main>', '../../')


def llico_dialeg(serie, l, anterior, seguent, text):
    """La pàgina d’una lliçó en diàleg: la mateixa conversa que el vídeo, per llegir-la amb calma."""
    dades = l['dades']
    pagina = PaginaDialeg(dades, text)
    video = (serie['config'].get('videos') or {}).get(l['nom'])
    segons = (serie['config'].get('capitols') or {}).get(l['nom']) or []
    cos = []
    for n, pas in enumerate(dades['blocs'], 1):
        pagina.blocs = []
        pagina.terminals = pagina.terminals[-1:]
        pagina.comenca_pas(pas)
        for accio in pas['accions']:
            pagina.accio(accio)
        pagina.tanca_vistes(tot=n == len(dades['blocs']))
        salt = ''
        if video and len(segons) == len(dades['blocs']):
            s = segons[n - 1]
            salt = (f'<a class="salt" href="https://www.youtube.com/watch?v={esc(video)}&amp;t={s}s">'
                    f'al vídeo, {s // 60}:{s % 60:02}</a>')
        cos.append(f'<section id="pas-{n}"><h2><span>{n}</span> {text(pas["titol"])}{salt}</h2>'
                   f'{"".join(html_bloc(b) for b in pagina.blocs)}</section>')
    titol, subtitol = dades['capcalera']
    objectiu = parlat(dades['objectiu'])
    punts = ''.join(f'<li>{text(p)}</li>' for p in dades['objectiu']['punts'])
    resum = ''.join(f'<li>{text(parlat(i))}</li>' for i in dades['resum'])
    enllacos = [f'<a rel="prev" href="../{anterior["nom"]}/">← {text(anterior["dades"]["titol"])}</a>' if anterior else '<span></span>',
                f'<a rel="next" href="../{seguent["nom"]}/">{text(seguent["dades"]["titol"])} →</a>' if seguent else '<span></span>']
    cap = (f'<nav class="molles"><a href="../">{esc(serie["nom"])}</a> · Lliçó {l["numero"]} de {len(serie["llicons"])}</nav>'
           f'<h1>{text(titol)}</h1><p class="subtitol">{text(subtitol)}</p>' + (html_video(video, dades['titol']) if video else '')
           + f'<section class="apren"><h2>Què aprendràs</h2><ol>{punts}</ol></section><p class="entrada">{text(objectiu)}</p>')
    final = (f'<section class="resum"><h2>En resum</h2><ul>{resum}</ul></section><nav class="veines">{"".join(enllacos)}</nav>')
    return plantilla(f'{text.pla(titol)}: {minuscula(text.pla(subtitol))} · {serie["nom"]}', text.pla(objectiu),
                     f'{serie["prefix"]}/{l["nom"]}/', f'<main class="llico">{cap}{"".join(cos)}{final}</main>', '../../')


def parlat(frase):
    """El text d’una frase `ona: text`, sigui de qui sigui."""
    return next(frase[q] for q in NOMS_DIALEG if q in frase)


def ordres_llico(dades):
    if 'blocs' in dades:
        return ' '.join(a['escriu'] for b in dades['blocs'] for a in b['accions'] if 'escriu' in a)
    return ' '.join(a['ordre'] if isinstance(a.get('ordre'), str) else ' '.join(a.get('ordre', []))
                    for p in dades['passos'] for a in p['accions'])


def html_redireccio(desti):
    return (f'<!doctype html><html lang="ca"><meta charset="utf-8"><title>Aquesta lliçó ha canviat de lloc</title>'
            f'<link rel="canonical" href="{BASE}{desti}"><meta http-equiv="refresh" content="0; url={BASE}{desti}">'
            f'<p>Aquesta lliçó ara és <a href="{BASE}{desti}">aquí</a>.</p></html>\n')


def index_serie(serie, text):
    grups = []
    for grup, llicons in serie['grups']:
        files = []
        for l in llicons:
            dades = l['dades']
            resum = [parlat(i) if isinstance(i, dict) else i for i in dades['resum']]
            cerca = ' '.join([text.pla(dades['titol']), *map(text.pla, dades['capcalera']), ordres_llico(dades),
                              *map(text.pla, resum)]).lower()
            files.append(f'<li data-cerca="{esc(cerca)}"><a href="{l["nom"]}/"><span class="n">{l["numero"]}</span>'
                         f'<b>{text(dades["titol"])}</b><small>{text(dades["capcalera"][1])}</small></a></li>')
        grups.append(f'<section class="grup"><h2>{esc(grup)}</h2><ol>{"".join(files)}</ol></section>')
    cerca = ('<label class="cerca"><span>Busca una lliçó, una ordre o una idea</span>'
             '<input type="search" id="cerca" autocomplete="off" '
             f'placeholder="{esc(serie["config"]["cerca"])}"></label>'
             '<p class="sense" id="sense" hidden>Cap lliçó no coincideix.</p>')
    llista = serie['config'].get('llista')
    llista = (f'<p><a href="https://www.youtube.com/playlist?list={esc(llista)}">Totes les lliçons en vídeo, a YouTube</a></p>'
              if llista else '')
    cos = (f'<main class="serie"><h1>{esc(serie["nom"])}</h1><p class="entrada">{esc(serie["config"]["descripcio"])}</p>'
           f'{llista}{cerca}{"".join(grups)}</main>')
    return plantilla(serie['nom'], serie['config']['descripcio'], f'{serie["prefix"]}/', cos, '../')


def index_web(series):
    files = ''.join(f'<li class="curs-{esc(s["prefix"])}"><a href="{s["prefix"]}/"><b>{esc(s["nom"])}</b><small>{esc(s["config"]["descripcio"])}</small>'
                    f'<span class="n">{len(s["llicons"])} lliçons</span></a></li>' for s in series)
    entrada = 'Cursos de tecnologia dividits en lliçons curtes i fàcils d’entendre.'
    return plantilla(NOM_WEB, entrada, '',
                     f'<main class="serie"><h1>{NOM_WEB}</h1><p class="entrada">{entrada}</p>'
                     f'<ul class="series">{files}</ul></main>', '')


def carrega(carpeta):
    """Una sèrie: l’ordre i els grups surten de `serie.yaml`; els comentaris de `llicons` són els grups."""
    config = yaml.safe_load((carpeta/'serie.yaml').read_text(encoding='utf-8'))
    web = yaml.safe_load((carpeta/'web.yaml').read_text(encoding='utf-8'))
    dialeg = web.get('esquema') == 'dialeg'
    fitxers = sorted(carpeta.glob('dialegs/[0-9][0-9]-*/dialeg.yaml' if dialeg else '[0-9][0-9]-*/llico.yaml'))
    if config['llicons'] and not dialeg and len(fitxers) < len(config['llicons']):
        print(f'{carpeta.name}: {len(fitxers)} lliçons escrites de {len(config["llicons"])}. Encara no surt a la web.')
        return None
    if config['llicons'] and not dialeg and len(fitxers) != len(config['llicons']):
        raise ValueError(f'{carpeta.name}: {len(fitxers)} lliçons i {len(config["llicons"])} a serie.yaml')
    rutes = web.get('rutes') or {}
    llicons = [{'nom': rutes.get(f.parent.name, f.parent.name[3:]), 'numero': int(f.parent.name[:2]), 'carpeta': f.parent,
                'dades': yaml.safe_load(f.read_text(encoding='utf-8'))} for f in fitxers]
    grups, i = [], 0
    if web.get('grups'):
        for nom, inici in web['grups'].items():
            grups.append((nom, []))
        inicis = list(web['grups'].values())
        for l in llicons:
            grups[sum(l['numero'] >= inici for inici in inicis) - 1][1].append(l)
    bloc = '' if web.get('grups') else (carpeta/'serie.yaml').read_text(encoding='utf-8').split('\nllicons:\n')[1].split('\n\n')[0]
    for linia in bloc.splitlines():
        if linia.strip().startswith('#'):
            grups.append((linia.strip(' #'), []))
        elif linia.strip().startswith('- '):
            grups[-1][1].append(llicons[i])
            i += 1
    return {'nom': web.get('titol', config['nom']), 'prefix': config['etiqueta_curta'].lower(), 'config': web, 'llicons': llicons,
            'grups': grups, 'carpeta': carpeta,
            'recursos': {f.name: f.read_text(encoding='utf-8') for f in (carpeta/'recursos').glob('*') if f.is_file()}
            if web.get('esquema') == 'sql' else {}}


def escriu_exemples(l, desti):
    """Cada versió, en una carpeta: la pàgina funciona com la de la lliçó, amb els seus fitxers al costat."""
    for n, fitxers in enumerate(l['pagina'].versions, 1):
        arrel = desti/'exemple'/str(n)
        for nom, codi in fitxers.items():
            (arrel/nom).parent.mkdir(parents=True, exist_ok=True)
            if nom.endswith('.html') and '<script' in ''.join(fitxers.values()):
                codi = re.sub(r'(<head[^>]*>)', lambda m: m[1] + CONSOLA, codi, count=1)
            (arrel/nom).write_text(codi, encoding='utf-8')
        for nom, origen in (l['dades'].get('recursos') or {}).items():
            (arrel/nom).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(l['carpeta']/origen, arrel/nom)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--sortida', type=Path, default=WEB/'output')
    args = parser.parse_args()
    if args.sortida.exists():
        shutil.rmtree(args.sortida)
    args.sortida.mkdir(parents=True)
    series = sorted(filter(None, (carrega(f.parent) for f in ARREL.glob('*/web.yaml'))), key=lambda s: s['config']['ordre'])
    avisos, adreces = [], ['']
    for serie in series:
        numeros = {l['numero']: l['nom'] for l in serie['llicons']}
        arrel = args.sortida/serie['prefix']
        text = Text(serie['config'], '../', numeros)
        for i, l in enumerate(serie['llicons']):
            desti = arrel/l['nom']
            desti.mkdir(parents=True)
            anterior = serie['llicons'][i - 1] if i else None
            seguent = serie['llicons'][i + 1] if i + 1 < len(serie['llicons']) else None
            escriu_llico = llico_dialeg if serie['config'].get('esquema') == 'dialeg' else llico
            (desti/'index.html').write_text(escriu_llico(serie, l, anterior, seguent, text), encoding='utf-8')
            if 'pagina' in l:
                escriu_exemples(l, desti)
            adreces.append(f'{serie["prefix"]}/{l["nom"]}/')
        for vell, nou in (serie['config'].get('redireccions') or {}).items():
            if nou not in numeros.values() or vell in numeros.values():
                raise ValueError(f'{serie["nom"]}: redirecció impossible, de {vell} a {nou}')
            (arrel/vell).mkdir(parents=True)
            (arrel/vell/'index.html').write_text(html_redireccio(f'{serie["prefix"]}/{nou}/'), encoding='utf-8')
        text.prefix = ''
        (arrel/'index.html').write_text(index_serie(serie, text), encoding='utf-8')
        adreces.append(f'{serie["prefix"]}/')
        avisos += [f'{serie["nom"]}: {a}' for a in dict.fromkeys(text.avisos)]
        avisos += [f'{serie["nom"]}: «{p}» ja no surt enlloc' for p in text.escrit if p not in text.usades]
    (args.sortida/'index.html').write_text(index_web(series), encoding='utf-8')
    for nom in ('estil.css', 'web.js', 'capsula.png'):
        shutil.copy(WEB/nom, args.sortida/nom)
    shutil.copytree(WEB/'cares', args.sortida/'cares')
    (args.sortida/'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {BASE}sitemap.xml\n')
    entrades = ''.join(f'<url><loc>{BASE}{a}</loc></url>' for a in adreces)
    (args.sortida/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns='
                                            f'"http://www.sitemaps.org/schemas/sitemap/0.9">{entrades}</urlset>\n')
    print(f'{len(adreces)} pàgines a {args.sortida}')
    if avisos:
        sys.exit('\n'.join(avisos))


if __name__ == '__main__':
    main()
