# Píndoles de Git

Lliçons curtes de Git i GitHub en català, escrites de nou amb el que han ensenyat les sèries
de [Terminal](../Terminal/README.md), [SQL](../SQL/README.md) i
[Desenvolupament web](../Desenvolupament%20Web/README.md): el mateix motor, la mateixa veu
i la mateixa estructura de **guia pas a pas**. L’idea que ho ordena tot és que **Git és fàcil
quan es veu**: a l’esquerra, sempre, el que Git té guardat; a la dreta, l’ordre que ho canvia.

## Estat

- **42 lliçons, de la 0 a la 41, escrites, capturades i amb veu** (2 h 52 min en total).
- La [4](04-tres-zones/llico.yaml) i la [21](21-branques/llico.yaml) són els models de les zones
  i de l’historial.
- La llista de reproducció, els vídeos i les fitxes de YouTube encara no existeixen.

### Produir una lliçó

```bash
docker build -t git-lab Git/recursos                     # una vegada
.venv/bin/python Git/eines/captura.py Git/04-tres-zones  # sortides reals i esquema
.venv/bin/python Git/eines/llico.py Git/04-tres-zones --fotos  # full de contacte
.venv/bin/python Git/eines/llico.py Git/04-tres-zones          # vídeo sense veu
.venv/bin/python Git/eines/llico.py Git/04-tres-zones --veu    # versió final
```

## Exemple comú

`book-club`, a la carpeta personal d’`ermessenda`: una llista de llibres (`books.txt`) i, més
endavant, ressenyes (`reviews.txt`) i una pàgina (`index.html`) que es publica a la lliçó 39.
Són fitxers de text amb una línia per llibre: un canvi es llegeix d’un cop d’ull, i un
conflicte es provoca amb dues persones que afegeixen un llibre a la mateixa línia. No cal saber
programar. `guifre` és la segona persona: els seus commits surten a les lliçons 10 i 13, i
treballa a la vista a partir de la 31.

Com a tota la col·lecció, els noms de fitxers i carpetes són en anglès, i els fitxers es creen
a la vista, a l’editor. Cada lliçó refà a `preparacio` un punt de partida semblant al que deixa l’anterior, simplificat perquè hi càpiga tot a l’esquema.

## Lliçons

| Bloc | Lliçó | Tema | Objectiu |
| --- | ---: | --- | --- |
| Començar | 0 | Introducció | Per què Git: `final_v2.txt`; Git i GitHub no són el mateix |
| | 1 | Instal·lar i configurar | Instal·lació a Linux, macOS i WSL; `git --version`, `user.name`, `user.email`, `init.defaultBranch`; la branca al prompt |
| | 2 | El primer repositori | `git init`, la carpeta `.git`, `git status` |
| Guardar | 3 | El primer commit | `git add`, `git commit -m`, `git log` |
| | 4 | Les tres zones (model) | Carpeta, preparació i repositori; un fitxer amb tres versions |
| | 5 | Veure els canvis | `git diff`, `git diff --staged` |
| | 6 | Commits petits | Separar dos canvis: `git add` per fitxers i `git add -p` |
| | 7 | Bons missatges | L’editor, títol i cos; `git config core.editor` |
| | 8 | Ignorar fitxers | `.gitignore`, `git check-ignore`, `git rm --cached` |
| | 9 | Moure i esborrar | `git mv`, `git rm`, com detecta Git els canvis de nom |
| Historial | 10 | Llegir l’historial | `git log --oneline --graph`, `git show`, `-p`, per fitxer i per autora |
| | 11 | Què és un commit | Una foto, no un canvi: `git cat-file -p`, commit, arbre i blob, el hash i el pare |
| | 12 | Tornar al passat | `git switch --detach`, `HEAD` separat |
| | 13 | Qui ho ha canviat | `git blame`, `git log -S` |
| | 14 | Etiquetes | `git tag`, `git tag -a`, versions |
| Desfer | 15 | Abans del commit | `git restore`, `git restore --staged`, `git clean -n` |
| | 16 | Corregir l’últim commit | `git commit --amend`, i per què no després de pujar-lo |
| | 17 | Desfer amb un commit | `git revert` |
| | 18 | Moure la branca enrere | `git reset --soft`, `--mixed` i `--hard`: quina zona toca cada una |
| | 19 | Recuperar el que s’ha perdut | `git reflog` |
| | 20 | Guardar per a més tard | `git stash` |
| Branques | 21 | Què és una branca (model) | Un nom que apunta a un commit; `git branch`, `git switch`, HEAD |
| | 22 | Treballar amb branques | `git switch -c`, `git branch -d`, canviar amb canvis a mitges |
| | 23 | Fusionar en línia recta | `git merge`, avançament ràpid |
| | 24 | Fusionar dos camins | El commit de fusió, amb dos pares |
| | 25 | Conflictes | Provocar-ne un, llegir les marques i resoldre’l |
| | 26 | Rebase | `git rebase`: refer commits; fusionar o reescriure |
| | 27 | Endreçar commits | `git rebase -i`: `squash`, `reword`, `drop` |
| | 28 | Portar un sol commit | `git cherry-pick` |
| Remots | 29 | Què és un remot | Un altre repositori: `git init --bare`, `git remote add`, `git push`, a la mateixa màquina |
| | 30 | Clonar | `git clone`, `origin`, `origin/main` |
| | 31 | Portar canvis | `git fetch`, `git pull`, per què `fetch` no toca la carpeta |
| | 32 | GitHub | Compte, repositori, clau SSH i primer `git push` |
| | 33 | Dues persones | `push` rebutjat; `git pull --rebase`; un conflicte entre dues persones |
| | 34 | Branques remotes | `git push -u`, seguiment, esborrar-les |
| Equip | 35 | Pull request | Branca, PR, revisió i fusió |
| | 36 | Revisar codi | Comentaris, canvis demanats i aprovar |
| | 37 | Contribuir a un projecte | Fork, `upstream`, PR |
| | 38 | Un flux de treball | Branques curtes, `main` protegida |
| | 39 | Publicar | GitHub Pages amb `book-club` |
| Eines | 40 | Trobar un error | `git bisect` |
| Repàs | 41 | Quan alguna cosa falla | Sense ordres noves: push rebutjat, HEAD separat, un secret pujat, commit a la branca equivocada |

## Guia d’estil

Es manté la [guia de Docker](../Docker/README.md#guia-destil): un sol objectiu per vídeo,
3 a 7 passos numerats amb la seva pantalla, ordres que s’escriuen, s’expliquen per parts i
s’executen, els errors habituals són passos normals i el resum té tres idees i una acció de
pràctica. El que canvia:

- **Tot és real.** `llico.yaml` no porta sortides ni esquemes. [captura.py](eines/captura.py)
  reprodueix la lliçó en un contenidor nou (`ubuntu:24.04`, Git 2.43) i desa la sortida de
  cada ordre i una foto del repositori. Les dates són fixes: els hashos no canvien mai.
- **Dues zones:** a l’esquerra, **Què passa** (760 px), dibuixat de la foto; a la dreta, la
  **terminal** (1000 px). El prompt mostra la carpeta i la branca (`~/book-club (main)$`).
- **Les tres zones (lliçons 3 a 20):** tres columnes, Carpeta, Preparació i Repositori, amb
  cada fitxer i la seva versió (`v1`, `v2`...). Una versió diferent de la de l’últim commit
  s’encén en ambre. A sota, l’historial. La preparació no es buida després d’un commit,
  perquè tampoc no ho fa a Git: quan les tres columnes coincideixen, no queda res per guardar.
- **L’historial (d’ençà de la lliçó 21):** `vista: grafic`, a tota l’alçada, del més nou al
  més antic, com `git log --graph`. Cada branca és una pastilla que llisca quan avança, i
  HEAD va al costat de la branca on som. A sota, els fitxers de la carpeta.
- **L’editor:** l’acció `edita` mostra el fitxer a l’esquerra, amb les línies noves en verd.
- **Colors de la terminal:** els de Git; el que és vermell o verd a `git status` i a `git diff`
  també ho és al vídeo.

- **GitHub:** a dins del contenidor, `git@github.com:` és un repositori de veritat a
  `/srv/github`, amb el protocol de Git de veritat. Només es torna a escriure l’adreça, com a la
  lliçó de publicar de Desenvolupament Web. El que passa a la pàgina de GitHub (pull requests,
  Settings, protecció de branques) no es pot capturar: és un esquema a l’esquerra (`pr`, `taula`),
  i l’efecte al repositori és real (`fora`, `gh_fusiona`).
- **Sortides escrites a mà:** només el que el contenidor no pot fer, amb un comentari a la lliçó
  (`apt` i `git --version` abans d’instal·lar a la 1, `git add -p` a la 6, d’una prova real).

Els hashos no es diuen mai a la veu. Els que surten escrits a un `llico.yaml` (lliçons 11, 26, 27
i 28) són els reals, i canvien si s’afegeix una ordre abans: les dates depenen del nombre d’ordres.
