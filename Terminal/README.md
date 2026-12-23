# Píndoles de Terminal

Lliçons curtes de la terminal en català (Linux, macOS i WSL), amb el mateix motor, la
mateixa veu i la mateixa estructura de **guia pas a pas** que la sèrie de
[Docker](../Docker/README.md), però amb un **aspecte fosc** propi («Grafit»).
L’ordre de les lliçons és a [serie.yaml](serie.yaml).

Per refer vídeos amb el diàleg de l’Ona i en Pau, consulta la
[guia d’estil i producció del pilot 09](AGENTS.md). Hi trobaràs el guió,
la síntesi local de les veus catalanes, els grafismes i el muntatge.

La sèrie nova en diàleg és a [dialegs/](dialegs), amb la numeració del [pla de 47 vídeos](PLA-DIALEGS.md). Cada carpeta té
un `dialeg.yaml`, i [eines/dialeg.py](eines/dialeg.py) en genera el vídeo, a `output/dialegs/`. La
[lliçó 10 en diàleg](10-comodins/dialeg.yaml) n’és una prova anterior, amb normes més antigues.

```bash
.venv/bin/python Terminal/eines/dialeg.py Terminal/dialegs/29-permisos --veu
```

La web surt dels mateixos guions: [web.yaml](web.yaml) hi afegeix els grups, els vídeos de YouTube, el segon on comença cada
pas i les redireccions de les lliçons antigues. Una correcció al `dialeg.yaml` arriba a la pàgina amb `python web/genera.py`.

El format del guió és al principi del fitxer. `--veu` fa servir les veus d’ElevenLabs, que gasten
crèdits, i `--veu local`, les locals. Les locals es preparen un sol cop, com explica
[eines/requirements-dialeg.txt](eines/requirements-dialeg.txt). El vídeo original no canvia.
Per gastar la meitat de crèdits, les frases de cada personatge es graven en una sola presa amb el connector
d’ElevenLabs, i [presa.py](eines/presa.py) les talla: sense arguments n’escriu el text, i amb la presa desa cada frase
on la busca `--veu`, que ja no grava res.

Com diuen les veus locals cada paraula anglesa es tria a [PRONUNCIA.md](../PRONUNCIA.md).

El model és [Permisos](dialegs/29-permisos/dialeg.yaml), el primer amb tres personatges. Tots segueixen aquestes normes:

- **És una lliçó, i la història hi ajuda.** Després de la sintonia, «Què aprendràs» en diu l’objectiu; els personatges
  posen l’exemple, i de cada bloc en queda una regla que l’alumne pot aplicar tot sol.
- **Cada vídeo s’entén sol.** Comença amb una situació concreta i no pressuposa cap altra lliçó.
- **Les abreviatures s’expliquen per la paraula d’on venen:** r de *read*, llegir; w de *write*, escriure.
- **Predir, executar i explicar**, amb una pregunta senzilla per bloc com a molt. No hi ha repte
  final, ni exercicis, ni preguntes de lliçons anteriors.
- **Un resum curt** al final, amb una fitxa per aturar el vídeo i copiar-la si hi ha ordres o taules. La durada la marca el concepte: si és complex, s’explica amb més calma.
- **L’Ona i en Pau** surten a totes les sèries. La **Berta** (Docker, Xarxes i SSH), en **Nil** (Git),
  la **Laia** (Web i Disseny), en **Jordi** (SQL i Patrons) i **la Shell** (Terminal) hi entren quan
  ajuden a entendre la idea. La Laia i en Jordi encara no estan dibuixats.
- **Dos personatges per defecte, i tres** només si cadascun mostra un costat diferent del concepte.
- **Una terminal per personatge**, del seu color, quan són usuaris o ordinadors diferents. Si miren la mateixa
  pantalla, n’hi ha una de sola.
- **La veu diu el títol, i no el número**, que només surt a la pantalla. Així es poden reordenar sense tornar a gravar.

## Estat

- **Pla de 36 lliçons**, numerades del 0 al 35.
- **Lliçons 0 a 4 produïdes amb veu**, amb sortides reals de bash 5.2 (`ubuntu:24.04`) i
  zsh 5.9 (macOS). La lliçó 4 és el model per a la resta, com la lliçó 5 a Docker.
- **Lliçons 5 a 9 produïdes amb veu.** Les sortides són d’un bash interactiu de veritat
  (`ubuntu:24.04`), amb les tecles (Tab, fletxes, Ctrl+R, Ctrl+C) enviades per un
  pseudoterminal.
- **Lliçons 10 a 35 produïdes amb veu:** la sèrie és completa.
  Les pantalles de `less`, `nano` i `man` són les reals en una terminal de 62 columnes i
  13 files, la mida de la del vídeo. La imatge `ubuntu:24.04` hi afegeix `nano`, `less`, les
  pàgines del manual, `sudo`, `ping`, `curl` i el client d’`ssh`. A la lliçó 22, `ermessenda`
  és del grup `sudo`. A la 31, el servidor és un segon contenidor (`server`, amb
  `openssh-server`) a la mateixa xarxa de Docker. Les lliçons 32 i 33 fan servir una imatge
  `amd64` (amb `apt-utils`, `whiptail`, `zip` i `unzip`), perquè `apt` mostri el que veuria
  un PC o WSL. A la 32, `brew` és el d’un Mac real; a la 34, la part de WSL no s’ha
  capturat (les ordres que hi surten no escriuen res).
  Les lliçons noves es revisen primer sense veu, i la locució es genera quan s’aproven.

| Lliçó | Tema | Guió |
| ---: | --- | --- |
| 0 | Introducció a la terminal | [llico.yaml](00-introduccio/llico.yaml) |
| 1 | Obrir la terminal | [llico.yaml](01-obrir-terminal/llico.yaml) |
| 2 | Anatomia d’una ordre | [llico.yaml](02-anatomia-ordre/llico.yaml) |
| 3 | On sóc | [llico.yaml](03-on-soc/llico.yaml) |
| 4 | Moure’s (model de la guia d’estil) | [llico.yaml](04-moure-se/llico.yaml) |
| 5 | Tab i historial | [llico.yaml](05-tab-historial/llico.yaml) |
| 6 | Crear carpetes i fitxers | [llico.yaml](06-crear/llico.yaml) |
| 7 | Copiar i moure | [llico.yaml](07-copiar-moure/llico.yaml) |
| 8 | Esborrar | [llico.yaml](08-esborrar/llico.yaml) |
| 9 | Espais i cometes | [llico.yaml](09-espais-cometes/llico.yaml) |
| 10 | Comodins | [llico.yaml](10-comodins/llico.yaml) |
| 11 | Llegir fitxers | [llico.yaml](11-llegir-fitxers/llico.yaml) |
| 12 | Editar amb nano | [llico.yaml](12-nano/llico.yaml) |
| 13 | Demanar ajuda | [llico.yaml](13-ajuda/llico.yaml) |
| 14 | Redireccions | [llico.yaml](14-redireccions/llico.yaml) |
| 15 | Canonades | [llico.yaml](15-canonades/llico.yaml) |
| 16 | Cercar dins de fitxers | [llico.yaml](16-grep/llico.yaml) |
| 17 | Cercar fitxers | [llico.yaml](17-find/llico.yaml) |
| 18 | Transformar text | [llico.yaml](18-transformar-text/llico.yaml) |
| 19 | Permisos | [llico.yaml](19-permisos/llico.yaml) |
| 20 | Canviar permisos | [llico.yaml](20-canviar-permisos/llico.yaml) |
| 21 | Enllaços | [llico.yaml](21-enllacos/llico.yaml) |
| 22 | Usuaris i sudo | [llico.yaml](22-usuaris-sudo/llico.yaml) |
| 23 | Processos | [llico.yaml](23-processos/llico.yaml) |
| 24 | Segon pla | [llico.yaml](24-segon-pla/llico.yaml) |
| 25 | Encadenar ordres | [llico.yaml](25-encadenar/llico.yaml) |
| 26 | Variables d’entorn | [llico.yaml](26-variables-entorn/llico.yaml) |
| 27 | Configurar la shell | [llico.yaml](27-configurar-shell/llico.yaml) |
| 28 | El primer script | [llico.yaml](28-primer-script/llico.yaml) |
| 29 | Condicions i bucles | [llico.yaml](29-condicions-bucles/llico.yaml) |
| 30 | La xarxa | [llico.yaml](30-xarxa/llico.yaml) |
| 31 | SSH | [llico.yaml](31-ssh/llico.yaml) |
| 32 | Instal·lar programes | [llico.yaml](32-installar-programes/llico.yaml) |
| 33 | Comprimir | [llico.yaml](33-comprimir/llico.yaml) |
| 34 | Tres sistemes | [llico.yaml](34-tres-sistemes/llico.yaml) |
| 35 | Quan alguna cosa falla | [llico.yaml](35-depurar/llico.yaml) |

La sortida de `wsl --install` (lliçó 1) és la que documenta Microsoft, resumida: per
capturar-la cal un Windows.

### Produir un vídeo

```bash
.venv/bin/python Terminal/eines/llico.py Terminal/04-moure-se          # revisió: subtítols, sense veu
.venv/bin/python Terminal/eines/llico.py Terminal/04-moure-se --fotos  # només el full de contacte
.venv/bin/python Terminal/eines/llico.py Terminal/04-moure-se --veu    # versió final amb la veu d’Azure
```

[eines/llico.py](eines/llico.py) llegeix el `llico.yaml` i produeix `output/NN-nom.mp4`, el
full de contacte i la miniatura a `NN-nom/output/`. Les vistes són a
[eines/vistes.py](eines/vistes.py) i la capçalera, a [eines/capcalera.py](eines/capcalera.py).

## Exemple comú

Una carpeta `HelloTerminal` a la carpeta personal d’`ermessenda`, amb les carpetes `docs`
(`plan.txt`) i `logs` (`server.log`), que creix al llarg de la sèrie: fitxers nous,
registres per cercar amb `grep`, un primer script. Més endavant enllaça amb les sèries de
Git i Docker. Cada lliçó comença amb les carpetes que deixa l’anterior:

| Després de | `HelloTerminal` conté |
| ---: | --- |
| 6 | `archive/2026/`, `docs/` (`plan.txt`, `todo.txt`), `logs/` (`server.log`), `reports/` (`february.txt`, `january.txt`) |
| 7 | `archive/2026/` (`january.txt`, `logs/server.log`), `docs/` (`plan-backup.txt`, `plan.txt`, `tasks.txt`), `logs/`, `reports/` (`february.txt`, `todo.txt`) |
| 8 | `docs/` (`plan.txt`, `tasks.txt`), `logs/` (`server.log`), `reports/` (`february.txt`, `todo.txt`) |
| 9 | el mateix, i `My Docs/` |
| 10 | el mateix (els registres `app.log`, `db.log` i `web.log` es creen i s’esborren) |
| 11 | el mateix; `server.log` té dues línies noves (14) |
| 12 | el mateix; `plan.txt` té cinc línies |
| 14 | el mateix, i a `reports/`: `errors.txt`, `files.txt` i `todo.txt` amb dues tasques |
| 15 | el mateix, `logs/visits.log` (les pàgines visitades) i `reports/pages.txt` (el recompte) |
| 18 | el mateix; a `plan.txt`, «Learn» ara és «Master» |
| 19 | el mateix, i `backup.sh`, executable |
| 21 | el mateix (els enllaços `my-plan.txt`, `my-todo.txt` i `broken.txt` es creen i s’esborren) |
| 22 | el mateix, i `reports/admin.txt` («Check the backups»); fora, `/opt/tools/notes.txt` |
| 25 | el mateix, i `archive/pages.txt` |
| 27 | el mateix; al `~/.bashrc`, els àlies `lt` i `today` |
| 28 | el mateix, i `hello.sh`, executable |
| 29 | el mateix; `backup.sh` ara copia `docs/*.txt` a `backups/` |
| 30 | el mateix, i `example.html` |
| 31 | el mateix, `server-pages.txt` i les claus a `~/.ssh` |
| 33 | el mateix, `docs.tar.gz`, `logs.tar.gz`, `docs.zip`, `restore/docs/` i `copy/docs/` |

`tasks.txt`, `february.txt` i `.settings` són de fa dotze dies (per a `find -mtime`), i
les captures fan servir `umask 022`, com macOS, perquè els fitxers nous surtin `-rw-r--r--`.

**Els noms de fitxers i carpetes són sempre en anglès** (`server.py`, no `servidor.py`), perquè
la veu anglesa els llegeixi sencers. No es fan servir noms anglesos que també siguin
paraules catalanes de la locució (`notes`, `home` com a paraula).

## Lliçons

| Bloc | Lliçó | Tema | Objectiu |
| --- | ---: | --- | --- |
| Preparació | 0 | Introducció a la terminal | Terminal, shell i prompt; per què val la pena |
| | 1 | Obrir la terminal | macOS (zsh), Linux (bash) i `wsl --install`; a Windows, la terminal de WSL és l’app Ubuntu, no cmd ni PowerShell (`ls` i `ls -la` hi fallen); `echo $SHELL` |
| | 2 | Anatomia d’una ordre | Ordre, opcions i arguments; `echo`, `date`, `whoami` |
| Moure’s | 3 | On sóc | Fitxers i carpetes, l’arbre que comença a l’arrel (`ls /`: `bin`, `etc`, `home`, `tmp`); `pwd`, `ls`, `ls -la` i els fitxers ocults |
| | 4 | Moure’s | `cd`, rutes relatives i absolutes, `..`, `~` i `$HOME`, `cd -` |
| | 5 | Tab i historial | Completar amb Tab, fletxes, `history`, Ctrl+R, Ctrl+C i Ctrl+L |
| Fitxers | 6 | Crear | `mkdir -p` i `touch` |
| | 7 | Copiar i moure | `cp`, `cp -r` i `mv` per moure i canviar de nom |
| | 8 | Esborrar | `rm`, `rm -r` i `-i`; no hi ha paperera |
| | 9 | Espais i cometes | `My Docs` trenca l’ordre; cometes i `\` |
| | 10 | Comodins | `*`, `?` i `{a,b}`; els expandeix la shell (`echo *`) |
| | 11 | Llegir fitxers | `cat`, `less`, `head` i `tail -f` |
| | 12 | Editar amb nano | Obrir, desar i sortir; com sortir de vim, en una frase |
| Ajuda | 13 | Demanar ajuda | `man`, `--help`, `type` i `which` |
| Text i canonades | 14 | Redireccions | `>`, `>>`, `2>` i `/dev/null` |
| | 15 | Canonades | `\|`, `wc -l`, `sort` i `uniq -c` |
| | 16 | Cercar dins de fitxers | `grep -i -n -r` |
| | 17 | Cercar fitxers | `find -name -type -mtime` |
| | 18 | Transformar text | `cut`, `tr` i `sed 's///'`; `sed -i` és diferent a macOS |
| Permisos | 19 | Permisos | `ls -l`: tipus, propietària, grup i resta; rwx, també a les carpetes; «Permission denied» i `chmod +x` |
| | 20 | Canviar permisos | `chmod` amb `u`, `g`, `o`, `a` i `+`, `-`, `=`; els permisos en binari i en decimal (`755`, `600`, `644`) |
| | 21 | Enllaços | `ln -s` i `ln`: l’enllaç simbòlic, l’enllaç dur, `readlink` i l’enllaç trencat |
| | 22 | Usuaris i sudo | `id`, `sudo` i `chown`; per què no tot amb `sudo` |
| Processos | 23 | Processos | `ps`, `top` i `kill`; Ctrl+C i Ctrl+Z |
| | 24 | Segon pla | `&`, `jobs`, `fg` i `bg` |
| | 25 | Encadenar ordres | `$?`, `&&`, `\|\|` i `;` |
| Entorn | 26 | Variables d’entorn | `env`, `export`, `$HOME` i `$PATH`; «command not found» |
| | 27 | Configurar la shell | `.zshrc` i `.bashrc`, `alias` i `source` |
| Scripts | 28 | El primer script | Shebang, `chmod +x`, `./` i `$1` |
| | 29 | Condicions i bucles | `if`, `[ ]` i `for` |
| Xarxa | 30 | La xarxa | `ping` i `curl` |
| | 31 | SSH | `ssh-keygen`, `ssh` i `scp` |
| Eines | 32 | Instal·lar programes | `apt` (Ubuntu i WSL), `brew` (macOS) i, d’altres Linux, `dnf` i `pacman` |
| | 33 | Comprimir | `tar -czf`, `zip` i `unzip` |
| Plataformes | 34 | Tres sistemes | Linux: `xdg-open`; macOS: `open` i `pbcopy`; WSL: `/mnt/c` i `explorer.exe` |
| Repàs | 35 | Quan alguna cosa falla | Sense ordres noves: «command not found», «permission denied», «no such file» i espais als noms |

## Guia d’estil

Es manté la [guia de Docker](../Docker/README.md#guia-destil): un sol objectiu per vídeo,
3 a 7 passos numerats amb la seva pantalla, ordres que s’escriuen, s’expliquen per parts
(subratllat i bafarada) i s’executen, cada canvi es comprova (`pwd`, `ls`), els errors
habituals són passos normals, cada moment dura el que dura la frase i el resum té tres
idees i una acció de pràctica. El que canvia:

### Pantalla

- **Dues zones:** a l’esquerra, **Què passa** (760 px); a la dreta, la **terminal** (1000 px),
  més ampla que a Docker perquè el prompt mostra la carpeta.
- **Prompt de bash** amb la carpeta actual (`~/HelloTerminal$`). Canvia sol quan la lliçó
  canvia `aqui`, i és la primera prova que `cd` ha funcionat.
- **Què passa** dibuixa, a les primeres lliçons, l’arbre de carpetes: la fila on som es
  ressalta amb «ets aquí» i es desplaça; `cd` dibuixa una fletxa en colze de carpeta en
  carpeta; quan una ruta no existeix, hi apareix en vermell, amb ✕, la carpeta que l’ordre
  ha buscat; una ruta absoluta encén les carpetes una darrere l’altra des de l’arrel.
- **Altres esquemes de Què passa:** les tres capes (terminal, shell i sistema operatiu) amb
  el camí d’una ordre, que baixa, i de la resposta, que puja (lliçó 0); una targeta per
  sistema amb les tecles per obrir la terminal i la seva shell, i les tres terminals de
  Windows amb el seu prompt i si hi funcionen les ordres de Linux (lliçó 1); l’ordre partida
  en peces de colors, ordre, opcions i arguments, amb una llegenda que creix (lliçó 2).
- **Fitxers ocults:** l’arbre només mostra els noms que comencen amb punt després de
  `ls -a`, i creix a mesura que `ls` en mostra el contingut (lliçó 3).
- **Crear, copiar, moure i esborrar (lliçons 6 a 9):** l’arbre comença a `~/HelloTerminal`
  perquè hi càpiguen els fitxers. El que es crea s’encén en ambre; `cp` dibuixa una fletxa
  de l’original a la còpia; el que `rm` esborrarà es marca en vermell, amb ✕, mentre
  s’escriu l’ordre, i desapareix en executar-la.
- **Dreceres de teclat (lliçó 5):** a l’esquerra, una xuleta que creix amb cada drecera i
  encén la que fem servir; a la terminal, la tecla premuda surt al costat del cursor, i la
  línia canvia com a bash (Tab completa, les fletxes la substitueixen, Ctrl+R canvia el
  prompt, Ctrl+C hi afegeix `^C`, Ctrl+L deixa només el prompt).
- **Programes de pantalla completa (lliçons 11 a 13):** `less`, `nano` i `man` ocupen tota
  la terminal amb la seva pantalla real; la línia d’estat es dibuixa invertida, la tecla
  premuda surt a la dreta de la capçalera i, en sortir, la terminal torna a ser com era.
  Les línies que s’escriuen a `nano` (scripts de les lliçons 28 i 29) entren una darrere
  l’altra, amb el cursor a l’última.
- **Respostes (lliçó 31):** el «yes» d’`ssh` s’escriu al costat de la pregunta, amb
  `escriu` i `resposta: true`, no en un prompt nou. Les contrasenyes no es veuen mai.
- **Un fitxer com una pàgina (lliçons 11 i 12):** les línies numerades, amb el tros que
  llegeix cada ordre (`head`, `tail`, la finestra de `less`) ressaltat i les línies noves
  en verd; a `nano`, el que hi ha al disc, que només canvia en desar.
- **Els canals (lliçó 14):** l’ordre amb les seves dues sortides, la normal (1) i la dels
  errors (2), i una fletxa de cada una cap al seu destí (pantalla, fitxer o `/dev/null`); a
  sota, el fitxer tal com queda.
- **Canonades (lliçons 15 i 18):** cada ordre en una pastilla i, a sota, les línies que en
  surten; una fletxa amb `|` porta a la següent, i amb `>`, al fitxer final. Si no hi caben
  totes, se’n mostren les primeres i «… N més».
- **Coincidències de grep (lliçó 16):** a la vista del fitxer, `marca` ressalta les línies
  soltes que troba l’ordre.
- **Permisos (lliçons 19 i 20):** els deu caràcters de `ls -l` en caselles, per grups (tipus,
  propietària, grup i la resta), amb la llegenda r, w i x; amb `numeros`, el número de cada
  grup i la suma que el fa; amb `bits`, l’u o el zero de cada lletra i el que val la seva
  posició (×4, ×2, ×1), perquè cada grup es llegeixi com un número binari. Amb
  `propietari` i `grup`, els noms de veritat (`root`, `shadow`) en lloc de «la propietària».
- **Pràctica amb text diferent del que es diu:** `practica: {text, parlat}` quan el text de
  la pantalla porta símbols (`docs/*`) que la veu ha de dir amb paraules.
- **Sortides llargues:** continuen a la línia següent, com a la terminal, en lloc de tallar-se.
- **Diferències entre sistemes:** una targeta sota l’arbre amb una fila per sistema
  (Linux, macOS, WSL), que entren a mesura que la veu les nomena. Mai una demostració
  sencera per a cada sistema. La mateixa targeta serveix per a taules curtes (els processos,
  les feines, les variables), amb una tercera columna opcional per a l’estat («en pausa»).

### Aspecte «Grafit»

Tema fosc de [serie.yaml](serie.yaml): fons grafit `#101318`, terminal gairebé negra,
verd blavós `#2DD4A7` per a l’acció, el prompt, el subratllat i les bafarades (amb text
fosc a sobre: el blanc no s’hi llegeix), verd `#7EE787` per a les sortides correctes,
vermell `#F87171` només per als errors i ambre `#F5C26B` per a les notes i els salts. Sense
ombres ni resplendors.

### Capçalera

4,5 s, l’únic lloc amb els dos tocs de pantalla de fòsfor: ratlles d’escaneig i tres línies
d’arrencada (`[  OK  ] Carregant la shell…`) amb cops de tecla. Després entren «PÍNDOLES DE
TERMINAL», el número i el títol, que s’escriu amb un cursor de bloc. Sintonia original en
La menor a 120 pulsacions: arpegi de sintetitzador, pad greu i un bip final.

### Veu

Com a Docker: **en-US-AndrewMultilingualNeural**, català +5 %, anglès +0 % i 250 ms en cada
canvi d’idioma.

- Les ordres curtes es lletregen en anglès (`formes_parlades`): `cd` «C D», `ls` «L S»,
  `pwd` «P W D». Les ordres que són paraules (`grep`, `sudo`, `curl`) es llegeixen com a terme.
- Els símbols es diuen en català, perquè formen part de la frase: `..` «dos punts», `~`
  «titlla», `/` «barra», `-` «guionet», `|` «barra vertical».
- **Opcions de les ordres:** al text de la lliçó s’escriuen com es teclegen (`-v`, `-C`,
  `--build`, `-name`), i així surten als subtítols i a les pantalles de pas. La veu les diu en
  català: «guionet ve», «guionet ce majúscula», «doble guionet [[build]]», «guionet [[name]]».
  Ho fa el motor si `serie.yaml` porta `opcions_parlades: true`: fins a tres lletres es
  lletregen (`-czf`, «guionet ce zeta efa»), a partir de quatre és una paraula en anglès, i
  una xifra es diu en català (`-9`, «guionet nou»). Una lectura diferent va a
  `formes_parlades` (`--csv: "doble guionet [[C S V]]"`). No s’escriu mai «guionet ve» al
  text, perquè els subtítols el mostrarien així. Les lliçons ja produïdes encara diuen «guionet ela» al text; es passen a la forma
  escrita quan se’ls torni a fer la veu.
- Els noms de fitxers i carpetes de l’exemple són en anglès i són a `termes_angles`.
  Les rutes no es llegeixen senceres: «barra Users, barra ermessenda» com a molt.
- Els missatges d’error es llegeixen en anglès entre `[[ ]]`: «[[No such file or directory]]».

## Fonts del contingut

- [Manual de GNU Bash](https://www.gnu.org/software/bash/manual/)
- [Documentació de WSL](https://learn.microsoft.com/windows/wsl/)
- [Guia d’usuari de Terminal per a macOS](https://support.apple.com/guide/terminal/welcome/mac)
