# Píndoles de Terminal

Lliçons curtes de la terminal en català (Linux, macOS i WSL), amb el mateix motor, la
mateixa veu i la mateixa estructura de **guia pas a pas** que la sèrie de
[Docker](../Docker/README.md), però amb un **aspecte fosc** propi («Grafit»).
L’ordre de les lliçons és a [serie.yaml](serie.yaml).

## Estat

- **Pla de 34 lliçons**, numerades del 0 al 33.
- **Lliçons 0 a 4 produïdes amb veu**, amb sortides reals de bash 5.2 (`ubuntu:24.04`) i
  zsh 5.9 (macOS). Les lliçons noves es revisen primer **sense veu**, amb subtítols, i la
  locució es genera quan s’aproven. La lliçó 4 és el model per a la resta, com la lliçó 5
  a Docker.

| Lliçó | Tema | Guió |
| ---: | --- | --- |
| 0 | Introducció a la terminal | [llico.yaml](00-introduccio/llico.yaml) |
| 1 | Obrir la terminal | [llico.yaml](01-obrir-terminal/llico.yaml) |
| 2 | Anatomia d’una ordre | [llico.yaml](02-anatomia-ordre/llico.yaml) |
| 3 | On sóc | [llico.yaml](03-on-soc/llico.yaml) |
| 4 | Moure’s (model de la guia d’estil) | [llico.yaml](04-moure-se/llico.yaml) |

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
Git i Docker.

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
| Permisos | 19 | Permisos | `ls -l`, rwx, `chmod +x` i `chmod 644` |
| | 20 | Usuaris i sudo | `id`, `sudo` i `chown`; per què no tot amb `sudo` |
| Processos | 21 | Processos | `ps`, `top` i `kill`; Ctrl+C i Ctrl+Z |
| | 22 | Segon pla | `&`, `jobs`, `fg` i `bg` |
| | 23 | Encadenar ordres | `$?`, `&&`, `\|\|` i `;` |
| Entorn | 24 | Variables d’entorn | `env`, `export`, `$HOME` i `$PATH`; «command not found» |
| | 25 | Configurar la shell | `.zshrc` i `.bashrc`, `alias` i `source` |
| Scripts | 26 | El primer script | Shebang, `chmod +x`, `./` i `$1` |
| | 27 | Condicions i bucles | `if`, `[ ]` i `for` |
| Xarxa | 28 | La xarxa | `ping` i `curl` |
| | 29 | SSH | `ssh-keygen`, `ssh` i `scp` |
| Eines | 30 | Instal·lar programes | `apt` (Linux i WSL) i `brew` (macOS) |
| | 31 | Comprimir | `tar -czf`, `zip` i `unzip` |
| Plataformes | 32 | Tres sistemes | WSL: `/mnt/c` i `explorer.exe`; macOS: `open` i `pbcopy`; Linux: `xdg-open` |
| Repàs | 33 | Quan alguna cosa falla | Sense ordres noves: «command not found», «permission denied», «no such file» i espais als noms |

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
- **Diferències entre sistemes:** una targeta sota l’arbre amb una fila per sistema
  (Linux, macOS, WSL), que entren a mesura que la veu les nomena. Mai una demostració
  sencera per a cada sistema.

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
- Els noms de fitxers i carpetes de l’exemple són en anglès i són a `termes_angles`.
  Les rutes no es llegeixen senceres: «barra Users, barra ermessenda» com a molt.
- Els missatges d’error es llegeixen en anglès entre `[[ ]]`: «[[No such file or directory]]».

## Fonts del contingut

- [Manual de GNU Bash](https://www.gnu.org/software/bash/manual/)
- [Documentació de WSL](https://learn.microsoft.com/windows/wsl/)
- [Guia d’usuari de Terminal per a macOS](https://support.apple.com/guide/terminal/welcome/mac)
