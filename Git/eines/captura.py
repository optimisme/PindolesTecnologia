#!/usr/bin/env python3
"""Reprodueix una lliçó en un contenidor i en desa les sortides reals a `captura.json`.

    docker build -t git-lab Git/recursos        # una vegada
    python Git/eines/captura.py Git/04-tres-zones
    python Git/eines/captura.py Git             # totes les lliçons

Cada lliçó comença en un contenidor nou, amb Git 2.43 (ubuntu:24.04). Les dates són fixes,
i per això els hashos dels commits surten sempre iguals. Hi ha dues persones, cadascuna amb
la seva sessió de bash: `ermessenda` i `guifre`. Després de cada acció es fa una foto del
repositori de la sessió, que és el que dibuixa l’esquema «Què passa»:

    {aqui: ruta, repo: {branca, cap, operacio, commits: [{hash, pares, refs, tags, missatge}, ...],
                        fitxers: [{nom, carpeta: v2, stage: v1, repo: v1, conflicte}, ...],
                        stash: [...], remot: {adreca, commits}}}

Les versions (v1, v2...) són els continguts diferents de cada fitxer, en l’ordre en què
apareixen. Una línia de sortida tota vermella o verda (git status, git diff) es marca com a
`error` o `ok`, els mateixos colors que veuria qui ho escriu.

GitHub: a dins del contenidor, `git@github.com:` és /srv/github, un repositori de veritat al
qual es connecta el protocol de Git de veritat (`file://`). A la sortida, l’adreça es
torna a escriure com la de GitHub. El mateix fa Desenvolupament Web a la lliçó de publicar.
Accions (a més de `edita`, vegeu llico.py):

    - ordre: sudo apt install git     # amb `sortida`, no s’executa: la sortida és la del guió
      sortida: [...]
    - fora: git push -q               # fora de càmera, però l’esquema canvia
      qui: guifre
    - mira: books.txt                 # el contingut real del fitxer, a l’editor de l’esquema
    - ordre: git commit
      editor:                         # el que Git obre a l’editor (`abans`) i el que hi deixem
        - {linies: [Add a title], diu: ...}

`qui: guifre` en una acció canvia de sessió fins al proper `qui`. `sense_config: true` a la
lliçó deixa Git sense nom ni branca per defecte (lliçó 1).
"""
import difflib
import json
from pathlib import Path
import re
import shlex
import subprocess
import sys
import uuid

import yaml

FI = '<<<fi>>>'
INICI = 1767600000       # 5 de gener del 2026
COMUNS = ['core.pager cat', 'color.ui always', 'advice.detachedHead true', 'log.decorate short',
          'url.file:///srv/github/.insteadOf git@github.com:',
          'url.file:///srv/github/.insteadOf https://github.com/']
NOMS = {'ermessenda': 'Ermessenda', 'guifre': 'Guifré'}
SENCERA = re.compile(r'^\s*(?:\x1b\[(31|32)m[^\x1b]*\x1b\[m)+$')    # `+` a git diff són dos trossos verds
ANSI = re.compile(r'\x1b\[[0-9;]*[A-Za-z]')
XARXA = re.compile(r'^git (push|pull|fetch|clone)\b')    # amb una terminal, com el que veuria qui ho escriu
FUNCIONS = (Path(__file__).resolve().parents[1]/'recursos'/'preparacio.sh').read_text(encoding='utf-8')


def net(text):
    """Una línia com es veu: el que torna a escriure amb `\\r` (progrés) substitueix l’anterior."""
    text = text.rstrip('\r').rsplit('\r', 1)[-1].replace('file:///srv/github/', 'github.com:')
    return re.sub(r'\s+$', '', text.replace('/srv/github/', 'github.com:'))


def linia(text):
    text = net(text)
    pla = ANSI.sub('', text).expandtabs(8)
    m = SENCERA.match(text)
    if m:
        return {'text': pla, 'tipus': 'error' if m[1] == '31' else 'ok'}
    if re.match(r'(error|fatal):', pla):
        return {'text': pla, 'tipus': 'error'}
    return pla


class Sessio:
    def __init__(self, contenidor, nom, config):
        self.nom, self.c = nom, contenidor
        self.p = subprocess.Popen(['docker', 'exec', '-i', '-u', nom, '-w', f'/home/{nom}', contenidor.nom,
                                   'bash', '--norc'], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  stderr=subprocess.STDOUT)
        self.p.stdin.write(FUNCIONS.encode() + b'\n')
        for valor in COMUNS + (config if contenidor.config else []):
            clau, v = valor.split(' ', 1)
            self.sh(f'git config --global --add {clau} {shlex.quote(v)}')

    def sh(self, ordre):
        self.p.stdin.write(f'{{ {ordre}\n}} 2>&1 </dev/null; printf "\\n{FI}\\n"\n'.encode())
        self.p.stdin.flush()
        linies = []
        # En binari: el `\r` del progrés no és un final de línia.
        while (l := self.p.stdout.readline()) != b'':
            if (l := l.decode(errors='replace').rstrip('\n')) == FI:
                return linies[:-1]
            linies.append(l)
        raise RuntimeError(f'La sessió de {self.nom} ha acabat (cometes obertes?): {ordre}')

    def executa(self, ordre):
        """Una ordre de la lliçó: un minut després de l’anterior."""
        self.c.minut += 1
        data = f'{INICI + self.c.minut * 60} +0100'
        self.sh(f'export GIT_AUTHOR_DATE={shlex.quote(data)} GIT_COMMITTER_DATE={shlex.quote(data)}')
        if XARXA.match(ordre):
            ordre = f'script -qefc {shlex.quote(ordre)} /dev/null'
        return self.sh(ordre)

    def historia(self, git, cua):
        commits = []
        for l in self.sh(f"{git} log {cua} --topo-order --format='%h|%p|%D|%s' 2>/dev/null"):
            h, pares, refs, missatge = l.split('|', 3)
            refs = [r.replace('HEAD -> ', '') for r in refs.split(', ') if r and r != 'HEAD']
            commits.append({'hash': h, 'pares': pares.split(), 'missatge': missatge,
                            'refs': [r for r in refs if not r.startswith('tag: ') and r != 'origin/HEAD'],
                            'tags': [r[5:] for r in refs if r.startswith('tag: ')]})
        return commits

    def operacio(self):
        """L’operació a mitges, com la mostra el prompt de Git."""
        comprova = ('d=$(git rev-parse --git-dir); '
                    'if [ -d $d/rebase-merge ]; then echo "$(cat $d/rebase-merge/msgnum) $(cat $d/rebase-merge/end) '
                    '$(cat $d/rebase-merge/head-name)"; '
                    'elif [ -f $d/MERGE_HEAD ]; then echo MERGING; '
                    'elif [ -f $d/CHERRY_PICK_HEAD ]; then echo CHERRY-PICKING; '
                    'elif [ -f $d/REVERT_HEAD ]; then echo REVERTING; '
                    'elif [ -f $d/BISECT_LOG ]; then echo BISECTING; fi')
        l = self.sh(comprova)
        if not l:
            return None, None
        trossos = l[0].split()
        if len(trossos) == 3:
            return f'REBASE {trossos[0]}/{trossos[1]}', trossos[2].replace('refs/heads/', '')
        return l[0], None

    def foto(self):
        aqui = self.sh('pwd')[0]
        if self.sh('git rev-parse --is-inside-work-tree 2>/dev/null') != ['true']:
            return {'aqui': aqui, 'repo': None}
        branca = self.sh('git symbolic-ref -q --short HEAD')
        cap = self.sh('git rev-parse -q --verify --short HEAD')
        operacio, branca_rebase = self.operacio()
        commits = self.historia('git', '--branches --remotes --tags HEAD')
        stage, conflictes = {}, set()
        for l in self.sh('git ls-files -s'):
            info, nom = l.split('\t', 1)
            if info.split()[2] != '0':
                conflictes.add(nom)
            stage[nom] = info.split()[1]
        repo = {l.split('\t', 1)[1]: l.split()[2] for l in self.sh('git ls-tree -r HEAD 2>/dev/null')}
        noms = self.sh('git ls-files -co --exclude-standard')
        carpeta = {n: self.sh(f'git hash-object -- {shlex.quote(n)}')[0]
                   for n in sorted(set(noms)) if self.sh(f'test -f {shlex.quote(n)} && echo si')}
        fitxers = []
        for nom in sorted(set(carpeta) | set(stage) | set(repo)):
            versions = self.c.versions.setdefault(nom, {})
            fila = {'nom': nom}
            for clau, taula in (('repo', repo), ('stage', stage), ('carpeta', carpeta)):
                if nom in taula:
                    fila[clau] = versions.setdefault(taula[nom], f'v{len(versions) + 1}')
            if nom in conflictes:
                fila['conflicte'] = True
            fitxers.append(fila)
        foto = {'branca': branca[0] if branca else branca_rebase, 'cap': cap[0] if cap else None,
                'operacio': operacio, 'commits': commits, 'fitxers': fitxers,
                'stash': self.sh('git stash list --format=%gs')}
        adreca = self.sh('git config remote.origin.url')
        if adreca:
            ruta = self.sh('git ls-remote --get-url origin')[0].replace('file://', '')
            if ruta.startswith('~'):
                ruta = f'/home/{self.nom}' + ruta[1:]
            elif not ruta.startswith('/'):
                ruta = str(Path(aqui)/ruta)
            foto['remot'] = {'adreca': adreca[0], 'commits': self.historia(f'git -C {shlex.quote(ruta)}', '--branches --tags')}
        return {'aqui': aqui, 'repo': foto}


class Contenidor:
    def __init__(self, config=True):
        self.nom, self.minut, self.versions, self.config = f'git-lab-{uuid.uuid4().hex[:8]}', 0, {}, config
        subprocess.run(['docker', 'run', '-d', '--rm', '--name', self.nom, 'git-lab', 'sleep', '3600'], check=True,
                       capture_output=True)
        self.sessions, self.actual = {}, 'ermessenda'

    def sessio(self, qui=None):
        self.actual = qui or self.actual
        if self.actual not in self.sessions:
            nom = self.actual
            self.sessions[nom] = Sessio(self, nom, [f'user.name {NOMS[nom]}', f'user.email {nom}@example.com',
                                                    'init.defaultBranch main'])
        return self.sessions[self.actual]

    def tanca(self):
        subprocess.run(['docker', 'rm', '-f', self.nom], capture_output=True)


EDITOR = r'''#!/bin/sh
n=$(cat /tmp/ed/n); n=$((n + 1)); echo $n > /tmp/ed/n
cp "$1" /tmp/ed/abans$n; basename "$1" > /tmp/ed/nom$n; cp /tmp/ed/$n "$1"
'''


def edita(s, nom, linies):
    abans = s.sh(f'cat {shlex.quote(nom)} 2>/dev/null')
    cos = '\n'.join(linies)
    s.sh(f'mkdir -p "$(dirname {shlex.quote(nom)})"; printf %s\\\\n {shlex.quote(cos)} > {shlex.quote(nom)}')
    # Les línies noves, per pintar-les de verd a l’editor.
    canvis = difflib.SequenceMatcher(None, abans, linies).get_opcodes()
    return [i + 1 for op, _, _, j1, j2 in canvis if op in ('replace', 'insert') for i in range(j1, j2)]


def amb_editor(s, a):
    s.sh('mkdir -p /tmp/ed; echo 0 > /tmp/ed/n')
    s.sh(f'printf %s {shlex.quote(EDITOR)} > /tmp/ed/editor; chmod +x /tmp/ed/editor')
    for n, ed in enumerate(a['editor'], 1):
        cos = '\n'.join(ed['linies'])
        s.sh(f'printf %s\\\\n {shlex.quote(cos)} > /tmp/ed/{n}')
    sortida = s.executa(f'GIT_EDITOR=/tmp/ed/editor {a["ordre"]}')
    return sortida, [{'nom': s.sh(f'cat /tmp/ed/nom{n}')[0], 'abans': s.sh(f'cat /tmp/ed/abans{n}')}
                     for n in range(1, len(a['editor']) + 1)]


def captura(carpeta):
    ll = yaml.safe_load((carpeta/'llico.yaml').read_text(encoding='utf-8'))
    c = Contenidor(not ll.get('sense_config'))
    try:
        for ordre in ll.get('preparacio', []):
            if isinstance(ordre, dict):
                c.sessio(ordre['qui']).executa(ordre['ordre'])
            else:
                c.sessio().executa(ordre)
        c.actual = 'ermessenda'
        inici, accions = c.sessio().foto(), []
        for pas in ll['passos']:
            for a in pas['accions']:
                if 'fora' in a:
                    # Passa fora de càmera: la terminal que es veu continua sent la mateixa.
                    actual = c.actual
                    c.sessio(a.get('qui')).executa(a['fora'])
                    c.actual = actual
                    accions.append({'accio': f'fora {a["fora"]}', **c.sessio().foto()})
                    continue
                if a.get('qui') and a['qui'] != c.actual:
                    accions.append({'accio': f'qui {a["qui"]}', **c.sessio(a['qui']).foto()})
                s = c.sessio()
                if 'mira' in a:
                    accions.append({'accio': f'mira {a["mira"]}', 'linies': s.sh(f'cat {shlex.quote(a["mira"])}'),
                                    **s.foto()})
                elif 'edita' in a:
                    noves = edita(s, a['edita'], a['linies'])
                    accions.append({'accio': f'edita {a["edita"]}', 'noves': noves, **s.foto()})
                elif a.get('ordre') and 'editor' in a:
                    sortida, editors = amb_editor(s, a)
                    accions.append({'accio': a['ordre'], 'sortida': [linia(l) for l in sortida], 'editors': editors,
                                    **s.foto()})
                elif a.get('ordre'):
                    # `git remote -v` escriu l’adreça sencera, amb l’usuari.
                    sortida = a['sortida'] if 'sortida' in a else [
                        linia(l.replace('file:///srv/github/', 'git@github.com:') if a['ordre'].startswith('git remote') else l)
                        for l in s.executa(a['ordre'])]
                    accions.append({'accio': a['ordre'], 'sortida': sortida, **s.foto()})
    finally:
        c.tanca()
    text = json.dumps({'inici': inici, 'accions': accions}, ensure_ascii=False, indent=1) + '\n'
    # Els missatges que Git escriu sol (`Merge branch 'main' of ...`) també porten l’adreça.
    text = text.replace('file:///srv/github/', 'github.com:').replace('/srv/github/', 'github.com:')
    (carpeta/'captura.json').write_text(text, encoding='utf-8')
    print(f'{carpeta.name}: {len(accions)} accions')


def main():
    cami = Path(sys.argv[1])
    for fitxer in sorted(cami.glob('[0-9][0-9]-*/llico.yaml')) if (cami/'serie.yaml').exists() else [cami/'llico.yaml']:
        captura(fitxer.parent)


if __name__ == '__main__':
    main()
