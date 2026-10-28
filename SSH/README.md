# Píndoles d’SSH

Lliçons curtes d’SSH en català: connectar-se a una altra màquina Linux, autenticar-se amb
claus i protegir el servidor. Fan servir el mateix motor, la mateixa veu i la mateixa
estructura de **guia pas a pas** que les sèries de [Docker](../Docker/README.md) i
[Terminal](../Terminal/README.md).

La lliçó 31 de Terminal n’és el tast (una connexió amb contrasenya). Aquesta sèrie no la
dona per vista i va molt més enllà.

## Estat

- **Pla de 36 lliçons**, numerades del 0 al 35. L’ordre és a [serie.yaml](serie.yaml).
- **Les 36 lliçons, de la 0 a la 35, produïdes amb veu.** La 11 (`ssh-copy-id`) va ser el prototip que fixa l’aspecte de la resta.
  Sortides reals d’OpenSSH 9.6p1 al laboratori (`ubuntu:24.04`), en tres captures seguides:
  la 0 a la 21, la 22 a la 26 i la 27 a la 33. La 34 (fora del laboratori) mostra ordres
  sense sortida i la resposta de GitHub de la seva documentació, marcada com a exemple; la 35
  és un repàs amb errors capturats a les lliçons anteriors.
- **Per decidir:** el nom i els colors del tema («Nit», provisional), la sintonia i si la
  lliçó 33 (certificats) entra a la sèrie o queda per a una ampliació.

### Produir un vídeo

[eines/llico.py](eines/llico.py) és el compilador de Terminal amb el prompt de cada màquina,
les ordres en diverses línies i els missatges entre màquines. Les vistes són a
[eines/vistes.py](eines/vistes.py), i la capçalera i la sintonia, a
[eines/capcalera.py](eines/capcalera.py).

```bash
.venv/bin/python SSH/eines/llico.py SSH/11-ssh-copy-id          # revisió: subtítols, sense veu
.venv/bin/python SSH/eines/llico.py SSH/11-ssh-copy-id --fotos  # només el full de contacte
.venv/bin/python SSH/eines/llico.py SSH/11-ssh-copy-id --veu    # versió final amb la veu d’Azure
.venv/bin/python SSH/eines/youtube.py SSH                       # fitxes de YouTube i la llista
```

[eines/youtube.py](eines/youtube.py) escriu `NN-nom/youtube.md` (títol, descripció amb les
ordres, les idees clau i els capítols, etiquetes, vídeo i miniatura) i
[YOUTUBE.md](YOUTUBE.md), l’ordre de la llista. Els capítols són els passos de la lliçó: es
calculen amb la veu desada a `audio/`, sense demanar res a Azure, i la durada ha de coincidir
amb la del vídeo. Si una frase ha canviat i no té veu, la fitxa avisa que cal tornar a
produir el vídeo. Amb `--comprova` falla si alguna fitxa no és al dia.

## Exemple comú: el laboratori

Tot passa en un **laboratori de màquines Linux dins de Docker**, el mateix a macOS, Windows i
Linux. Cal haver fet la sèrie de Docker fins a Compose (lliçó 23). El laboratori és a
`recursos/compose.yaml` i s’engega amb una sola ordre:

```bash
docker compose up -d --build
```

El bastió no s’engega amb la resta (té el perfil `bastio`); es crea amb
`docker compose up -d bastion` abans de la lliçó 30.

Hi ha tres màquines `ubuntu:24.04` amb OpenSSH 9.6:

| Màquina | Què és | Usuaris | Des de |
| --- | --- | --- | ---: |
| `laptop` | L’ordinador de l’`ermessenda`, des d’on treballa. Només té el client `ssh` | `ermessenda` | 1 |
| `server` | El servidor que l’`ermessenda` administra, amb `sshd` | `ermessenda` (contrasenya de prova), `deploy` (des de la 29) | 1 |
| `bastion` | La porta d’entrada a la xarxa interna | `ermessenda` | 30 |

- L’alumne entra a `laptop` amb `docker compose exec laptop bash` i, des d’allà, tot és SSH
  de veritat. **Les claus de l’alumne no es toquen mai:** el laboratori fa servir claus de
  prova que es poden trencar, i si l’alumne es queda fora del servidor (lliçons 22 a 27), el
  torna a crear en uns segons.
- Fins a la lliçó 29, `laptop` i `server` comparteixen la xarxa `lan`. A la 30, `server`
  passa a una xarxa `internal` on només arriba `bastion`. Es fa a l’ordinador, fora de
  càmera, sense tornar a crear el servidor:

  ```bash
  docker network connect --alias server ssh-lab_internal ssh-lab-server-1
  docker network disconnect ssh-lab_lan ssh-lab-server-1
  ```
- Fora de càmera també: l’usuari `deploy` i el seu `backup.sh` (lliçó 29), la clau del
  `laptop` al bastió (30) i la web de la lliçó 32 (`python3 -m http.server 8000 --bind
  127.0.0.1 --directory site`, engegada com a `ermessenda`). El `laptop` té `curl` i el
  `localhost` en IPv6, com un ordinador de veritat, perquè el túnel no avisi.
- A `laptop`, la carpeta `~/HelloSSH` té els fitxers que es copien a les lliçons 18 a 20
  (`notes.txt` i la carpeta `site/`).
- **Els noms de màquines, usuaris, fitxers i carpetes són sempre en anglès**, perquè la veu
  anglesa els llegeixi sencers.
- La contrasenya de prova és a `recursos/test-passwords.txt`. La veu no la diu mai, i a la
  terminal no es veu, com a la de veritat.
- **Ara mateix el laboratori té `laptop` i `server`**; `bastion` s’hi afegirà amb la lliçó 30.
  `server` crea unes claus de servidor noves cada vegada que es crea el contenidor
  (`ssh-keygen -A` a [recursos/server/start.sh](recursos/server/start.sh)), que és el que
  necessita la lliçó 4.

Què hi ha a cada màquina al llarg de la sèrie:

| Des de | `laptop` (`~/.ssh`) | `server` |
| ---: | --- | --- |
| 3 | `known_hosts` | |
| 8 | `id_ed25519`, `id_ed25519.pub` | |
| 11 | | `~/.ssh/authorized_keys` amb la clau del `laptop` |
| 15 | `id_ed25519_work`, `id_ed25519_work.pub` | la segona clau a `authorized_keys` |
| 16 | | `authorized_keys` sense la clau perduda |
| 17 | `config` (`Host lab`) | |
| 23 | | `/etc/ssh/sshd_config.d/10-hardening.conf` (sense contrasenyes) |
| 24 | | el mateix fitxer, amb `PermitRootLogin no` i `AllowUsers` |
| 27 | `Port 2222` al bloc `Host lab` | `Port 2222` |
| 29 | `id_ed25519_backup` i el bloc `Host backup` | `/home/deploy/.ssh/authorized_keys` amb `restrict,command=` |
| 30 | un segon bloc `Host lab` amb `ProxyJump bastion` | només a la xarxa `internal` |
| 33 | `id_ed25519-cert.pub` (un dia) | `TrustedUserCAKeys /etc/ssh/ca.pub`; `authorized_keys` sense la clau del `laptop` |

## Lliçons

| Bloc | Lliçó | Tema | Objectiu |
| --- | ---: | --- | --- |
| Preparació | 0 | Introducció a SSH | Treballar en una màquina que no tens al davant; client i servidor, port 22 i canal xifrat; per què no `telnet`; les tres màquines del laboratori |
| | 1 | El laboratori | `docker compose up -d` i `docker compose exec laptop bash`; `hostname` i `whoami` per saber on som; la terminal local i la remota. El client `ssh` ja ve amb macOS, Windows i Linux (targeta dels tres sistemes, en una frase) |
| Connectar-se | 2 | La primera connexió | `ssh ermessenda@server`, la contrasenya (que no es veu), el prompt que canvia, `hostname` i `exit` per tornar al `laptop` |
| | 3 | L’empremta del servidor | «[[authenticity of host can't be established]]», l’empremta i el `yes`; `known_hosts`; la segona connexió ja no pregunta; comprovar l’empremta al servidor amb `ssh-keygen -lf` |
| | 4 | Quan l’empremta canvia | Es recrea `server` i surt «[[REMOTE HOST IDENTIFICATION HAS CHANGED]]»; atac o reinstal·lació; `ssh-keygen -R server` només quan sabem per què ha canviat |
| | 5 | Ordres a distància | `ssh ermessenda@server hostname`; cometes: què s’expandeix al `laptop` i què al servidor (`echo $HOSTNAME`); una canonada que barreja les dues màquines (`ssh … cat /etc/os-release \| grep PRETTY`) |
| | 6 | Veure què passa amb `ssh -v` | Les línies que importen: connexió, intercanvi de claus, clau del servidor, mètodes d’autenticació que s’ofereixen i el que s’accepta |
| Claus | 7 | Per què claus | Les contrasenyes s’endevinen i cal escriure-les; la parella de claus, pública i privada; el servidor envia un repte, el client el signa amb la privada i el servidor ho comprova amb la pública. Sense matemàtiques. **La clau privada no surt mai del `laptop`** |
| | 8 | Crear una clau | `ssh-keygen -t ed25519 -C "ermessenda@laptop"`; els dos fitxers, `ls -l ~/.ssh` i els seus permisos; `cat id_ed25519.pub`; l’empremta i el dibuix aleatori. La privada no es mostra mai sencera |
| | 9 | La contrasenya de la clau | Què protegeix (un fitxer robat no serveix); `ssh-keygen -p` per canviar-la; una clau sense contrasenya, només per a scripts (lliçó 29) |
| | 10 | Comprovar si la clau funciona | `ssh -o PreferredAuthentications=publickey -o PasswordAuthentication=no ermessenda@server`: què fa cada opció; ara surt «[[Permission denied (publickey)]]» perquè el servidor encara no coneix la clau |
| | 11 | `ssh-copy-id` | `ssh-copy-id ermessenda@server`: les línies de la sortida; `cat ~/.ssh/authorized_keys` al servidor; la comprovació de la lliçó 10 ara entra sense contrasenya (**prototip**) |
| | 12 | Copiar la clau a mà | Esborrem `authorized_keys` i ho fem sense `ssh-copy-id`: `cat ~/.ssh/id_ed25519.pub \| ssh ermessenda@server 'umask 077; mkdir -p ~/.ssh; cat >> ~/.ssh/authorized_keys'`. Cada part: la canonada cap a `ssh`, l’ordre remota entre cometes, `umask 077` (carpeta 700 i fitxer 600), `mkdir -p` i `>>` i no `>`. Tornem a comprovar-ho. És com es fa des de Windows, on no hi ha `ssh-copy-id` (lliçó 34) |
| | 13 | Els permisos de `~/.ssh` | Un `authorized_keys` que pot escriure tothom: la clau no s’accepta i torna a demanar la contrasenya; el perquè a `ssh -v` i al registre del servidor («[[bad ownership or modes]]»); 700 i 600 |
| | 14 | `ssh-agent` | Escriure la contrasenya de la clau cada vegada cansa; `eval "$(ssh-agent)"`, `ssh-add`, `ssh-add -l` i `ssh-add -D`. El clauer de macOS i el servei de Windows, en una frase |
| | 15 | Una clau per ordinador | Una segona clau (`id_ed25519_work`) i `-i`; el comentari diu de quin ordinador és cada línia d’`authorized_keys` |
| | 16 | Retirar una clau | L’ordinador de la feina s’ha perdut: esborrem la seva línia d’`authorized_keys` i la comprovació falla. Canviar una clau: crear-ne una de nova, copiar-la, comprovar-la i esborrar la vella |
| Treballar còmodament | 17 | El fitxer `~/.ssh/config` | `Host lab`, `HostName` i `User`; `ssh lab` sense res més; `scp`, `sftp` i `rsync` el fan servir |
| | 18 | `scp` | Copiar `notes.txt` al servidor i tornar-lo a portar; `-r` per a carpetes; els dos punts que separen màquina i ruta |
| | 19 | `sftp` | Una sessió interactiva: `ls` i `lls`, `put`, `get` i `bye` |
| | 20 | `rsync` per SSH | `rsync -av site/ lab:backup/`: la segona vegada només viatja el que ha canviat; la barra final; `-n` abans de `--delete` |
| | 21 | Connexions que es pengen | `docker compose pause server` congela el servidor; `~?` i `~.` per tallar la sessió; `ServerAliveInterval` al `config` |
| Protegir el servidor | 22 | `sshd_config` | On és la configuració, `sshd -t` per comprovar-la i recarregar el servei; la regla d’or: **una segona sessió oberta** mentre canviem res, per no quedar-nos fora |
| | 23 | Adeu a les contrasenyes | `PasswordAuthentication no` i `KbdInteractiveAuthentication no` en un fitxer de `sshd_config.d`; comprovar-ho amb `ssh -o PubkeyAuthentication=no`: «[[Permission denied (publickey)]]» |
| | 24 | Qui pot entrar | `PermitRootLogin no` i `AllowUsers`; un usuari que ja no pot entrar |
| | 25 | Els registres | `/var/log/auth.log`: entrades acceptades, contrasenyes errònies i usuaris que no existeixen; `tail -f` mentre algú prova d’entrar. `journalctl -u ssh` als servidors de veritat, en una frase |
| | 26 | `fail2ban` | Massa intents fallits i l’adreça queda bloquejada; `fail2ban-client status sshd` i `unbanip` |
| | 27 | Canviar el port | `Port 2222`, `ssh -p 2222` i `Port` al `config`; menys soroll als registres, però no és seguretat de veritat |
| | 28 | Les claus del servidor | `/etc/ssh/ssh_host_*`: per què hi són, què passa si es regeneren (lliçó 4) i com publicar-ne l’empremta |
| Més enllà | 29 | Limitar una clau | Una clau sense contrasenya per a còpies de seguretat, a l’usuari `deploy`; `restrict` i `command=` a `authorized_keys`: amb aquesta clau només s’executa `backup.sh`; `from=` |
| | 30 | Saltar per un bastió | `server` passa a la xarxa interna i ja no s’hi arriba; `ssh -J bastion server` i `ProxyJump` al `config` |
| | 31 | Reenviar l’agent | `ssh -A`: qui és root al bastió pot fer servir el nostre agent; per què `ProxyJump` és millor |
| | 32 | Túnels | Una web del servidor que només escolta a `localhost`; `ssh -L 8080:localhost:80 server` i `curl localhost:8080` al `laptop`; `-R` i `-D`, en una frase cadascun |
| | 33 | Certificats SSH | Una autoritat pròpia: `ssh-keygen -s` signa la clau de l’`ermessenda` per un dia; `TrustedUserCAKeys` al servidor; accés que caduca sol |
| Tancament | 34 | Al teu ordinador | Fora del laboratori: crear la clau a macOS, Linux i Windows (PowerShell); copiar-la a un servidor de veritat amb el mètode de la lliçó 12 (a Windows, `type` en lloc de `cat`); afegir-la a GitHub i `ssh -T git@github.com`. Les claus de maquinari (`ed25519-sk`), en una frase |
| | 35 | Quan alguna cosa falla (repàs) | Sense ordres noves: esquema de decisió per capes. Arribem al servidor (`Connection refused`, `timed out`)? L’empremta és bona? L’autenticació funciona (clau, permisos, agent, `AllowUsers`)? I, a cada pregunta, l’ordre que ho diu (`ssh -v`, el registre) |

## Guia d’estil

Es manté la [guia de Docker](../Docker/README.md#guia-destil) i el que la de
[Terminal](../Terminal/README.md#guia-destil) hi canvia: un sol objectiu per vídeo, 3 a 7
passos numerats amb la seva pantalla, ordres que s’escriuen, s’expliquen per parts
(subratllat i bafarada) i s’executen, cada canvi es comprova, els errors habituals són
passos normals, cada moment dura el que dura la frase i el resum té tres idees i una acció
de pràctica. El que és propi d’SSH:

### 1. Estructura

- **Capçalera amb sintonia** → frase del punt de partida → passos → resum de tres idees.
- **Pantalla de pas** com a Docker: tot s’esvaeix i apareixen, centrats, «PAS N DE M», el
  títol en imperatiu de primera persona del plural («Copiem la clau al servidor») i una
  frase que diu què farem. Després l’esquema i les terminals tornen a entrar tal com eren.
- Cada lliçó de claus acaba **comprovant** que l’autenticació és la que esperem, amb la
  línia de la lliçó 10. Ha de quedar clar que una connexió que entra no vol dir que hagi
  entrat amb la clau.

### 2. Pantalla

```text
 SSH: Lliçó 11 · ssh-copy-id                            Pas 3 de 5  ━━━━━━━━━──────
┌────────────────────────────────┐ ┌─────────────────────────────────────────────┐
│ QUÈ PASSA                      │ │ ● ● ●  REMOT  ermessenda@server              │
│ ┌ ● laptop  el teu ordinador ┐ │ ├─────────────────────────────────────────────┤
│ │ 🔒 id_ed25519  ▢ .pub       │ │ ▌ermessenda@laptop:~$ ssh \                  │
│ │ ▢ known_hosts               │ │ ▌> -o PreferredAuthentications=publickey \   │
│ └─────────────────────────────┘ │ ▌> -o PasswordAuthentication=no \            │
│   ║  ● repte                    │ ▌> ermessenda@server                         │
│ 🔒║                             │ ▌Enter passphrase for key '…/id_ed25519':     │
│   ║  ● signatura                │ ▌ermessenda@server:~$ hostname               │
│ ┌ ● server  el servidor ─ ets aquí ┐ ▌server                                   │
│ │ ● sshd :22  ▢ authorized_keys ✔│ │                                             │
│ └─────────────────────────────┘ │ │                                             │
└────────────────────────────────┘ └─────────────────────────────────────────────┘
                     (franja reservada als subtítols)
```

- **Dues zones**, com a Docker i Terminal: a l’esquerra, **Què passa**; a la dreta, la
  **terminal**. Línia superior sense panell: «SSH: Lliçó N · Títol» a l’esquerra; a la
  dreta, «Pas N de M» i una sola barra de progrés contínua.
- **Subtítols** a la franja inferior, sempre visibles i mai tapats.

### 3. Terminal local i terminal remota

Que es vegi sempre **a quina màquina estem escrivint** és la idea central de la sèrie.

- **Barra de títol amb etiqueta:** cada terminal porta a la barra una pastilla amb el lloc,
  «LOCAL» o «REMOT», i l’usuari i la màquina (`ermessenda@laptop`). Cada màquina té el seu
  color, el mateix a la barra, a la vora esquerra de la terminal, al prompt i a la targeta
  de l’esquema: `laptop` en blau, `server` en ambre i `bastion` en violeta.
- **El prompt porta la màquina**, com a bash: `ermessenda@laptop:~$`. Si no hi cap, la barra
  ja ho diu i el prompt es pot escurçar a `~$`, però mai sense el color.
- **Una sola terminal que canvia:** `ssh` no obre cap finestra nova. Quan la connexió
  s’estableix, la barra i la vora passen del color del `laptop` al del `server`, amb una
  transició curta, i l’etiqueta canvia a «REMOT». Amb `exit`, torna a ser local. Les línies
  anteriors es queden amb el color de la màquina on es van escriure (una franja fina al
  marge), perquè l’historial es llegeixi bé.
- **Dues terminals, només quan cal:** la zona de la dreta es parteix en dues, una sobre
  l’altra, quan la lliçó necessita dues sessions a la vegada: la segona sessió de seguretat
  (lliçons 22 a 27), el registre del servidor amb `tail -f` mentre el `laptop` prova
  d’entrar (25, 26) o un túnel i el `curl` que el fa servir (32). La terminal activa té la
  vora encesa; l’altra queda una mica apagada.
- **Contrasenyes:** la pregunta surt i el text no es veu, com a la terminal de veritat.
  El `yes` de l’empremta s’escriu al costat de la pregunta, com a Terminal.

### 4. Què passa: màquines i missatges

**Què passa** dibuixa les màquines del laboratori i el que viatja entre elles.

- **Màquines:** una targeta per màquina, **una sota l’altra** (el `laptop` a dalt), perquè el
  camí entre elles sigui llarg i els missatges es vegin viatjar. Cada targeta porta el nom,
  el color i el que la lliçó ha presentat, en dues columnes: `sshd :22` al servidor, i els fitxers que importen (`id_ed25519` amb un
  cadenat, `id_ed25519.pub`, `known_hosts`, `config`, `authorized_keys`, `sshd_config`).
  Cada element entra quan la veu el nomena. La màquina on som té la vora encesa, la mateixa
  que la terminal.
- **Xarxes:** un requadre al voltant de les màquines que s’hi veuen (`lan`, `internal`). A
  la lliçó 30, el `server` canvia de requadre i el camí directe des del `laptop` es talla
  amb una ✕.
- **Missatges com a punts que viatgen:** cada missatge entre màquines és un punt que
  recorre el camí, del color de la màquina que l’envia i amb una etiqueta curta al costat
  («hola», «empremta», «repte», «signatura», «d’acord»). El que torna fa el camí invers.
  Un missatge rebutjat s’atura a l’altra banda amb una ✕ vermella.
- **El canal xifrat:** quan les dues màquines s’han posat d’acord en les claus de sessió,
  el camí es converteix en un tub amb un cadenat. Els punts que hi passen després van per
  dins del tub i les etiquetes es veuen com a «•••» per a qui mira de fora.
- **Seqüències que es repeteixen igual a tota la sèrie:**
  - *Connexió (lliçons 2, 3, 6):* `laptop` → «hola» → `server`; `server` → «empremta» →
    `laptop`; l’empremta es compara amb `known_hosts` (verd si hi és, ambre si és nova,
    vermell si ha canviat); el tub es tanca.
  - *Autenticació amb clau (7, 11 i les que la comproven):* `server` → «repte» → `laptop`; el
    repte entra a la targeta, toca `id_ed25519` i en surt «signatura»; `laptop` →
    «signatura» → `server`, que la compara amb `authorized_keys` i s’encén en verd.
  - *Copiar la clau (11, 12):* només viatja una còpia de `id_ed25519.pub`, que entra a
    `authorized_keys`. **La clau privada no es mou mai de la targeta del `laptop`**: és la
    regla visual de la sèrie.
  - *Contrasenya (2, 23):* la contrasenya viatja dins del tub; a la 23, el servidor la
    rebutja amb una ✕.
- **Fitxers:** amb `cat` o `ls -l` d’un fitxer de l’esquema, la seva targeta s’obre i en
  mostra les línies o els permisos (a les lliçons 8 i 13, amb les caselles de permisos de les lliçons 19 i 20 de
  Terminal). Les línies noves entren en verd; les que s’esborren, en vermell amb ✕.
- **Saltar i reenviar:** a la 30 els punts passen pel `bastion` sense obrir-se (el tub
  travessa el bastió). A la 31, l’agent dibuixa una línia del `bastion` cap a la clau del
  `laptop`, en ambre, per mostrar el risc.
- **Túnels (32):** un tub dins del tub, amb el port d’entrada (`:8080` al `laptop`) i el de
  sortida (`:80` al `server`).
- **Notes de l’esquema** en forma de pastilla, com a Docker («la privada no surt mai»), amb
  un apropament de càmera quan la idea és la clau del pas.

### 5. Ordres a la terminal

Com a Docker: l’ordre s’escriu, cada part se subratlla i s’explica amb una bafarada, i
després s’executa. A més:

- Les ordres llargues es parteixen en diverses línies acabades en ` \`, com la de la
  lliçó 10, i cada opció `-o` s’explica a part.
- A l’ordre de la lliçó 12, la part que s’executa al `laptop` es subratlla amb el color
  del `laptop`, i la que va entre cometes, amb el del `server`: són dues màquines en una
  sola línia.
- Les claus públiques es retallen al mig (`AAAAC3Nz…`); les empremtes surten senceres.
- Sortides reals capturades al laboratori. Les empremtes i les claus canvien a cada
  captura: es desen amb la captura i les lliçons següents fan servir les mateixes.

### 6. Capçalera

4,5 s. Dues màquines entren des dels costats; entre elles es dibuixa un camí i hi viatgen
uns quants punts d’anada i tornada; el camí es tanca en un tub i un cadenat fa clic al
mig. Després entren «PÍNDOLES D’SSH», el número i el títol. Sintonia original, diferent de
les de Docker (Fa major, marimba) i Terminal (La menor, sintetitzador): per exemple, Mi menor
a 110 pulsacions, un baix pulsant, notes curtes que salten d’un costat a l’altre de
l’estèreo (com els punts entre màquines) i el clic del cadenat com a cop final. Com a les
altres sèries, la veu anuncia «Onzena lliçó. [[ssh-copy-id]].» amb la targeta encara a la
pantalla. La miniatura de YouTube és el fotograma de la targeta completa.

### 7. Veu

Com a Docker: **en-US-AndrewMultilingualNeural**, català +5 %, anglès +0 % i 250 ms en cada
canvi d’idioma, sense trossos catalans curts entre dos termes anglesos.

- `ssh`, `scp`, `sftp` i `sshd` es lletregen («S S H»); `ssh-keygen` és «S S H keygen» i
  `ssh-copy-id`, «S S H copy I D» (`formes_parlades`).
- **Opcions de les ordres:** al text de la lliçó s’escriuen com es teclegen (`-v`, `-C`,
  `--build`, `-name`), i així surten als subtítols i a les pantalles de pas. La veu les diu en
  català: «guionet ve», «guionet ce majúscula», «doble guionet [[build]]», «guionet [[name]]».
  Ho fa el motor si `serie.yaml` porta `opcions_parlades: true`: fins a tres lletres es
  lletregen (`-czf`, «guionet ce zeta efa»), a partir de quatre és una paraula en anglès, i
  una xifra es diu en català (`-9`, «guionet nou»). Una lectura diferent va a
  `formes_parlades` (`--csv: "doble guionet [[C S V]]"`). No s’escriu mai «guionet ve» al
  text, perquè els subtítols el mostrarien així. El valor d’una opció es diu en anglès: «guionet o,
  [[PreferredAuthentications igual a publickey]]».
- `ed25519` es diu «E D 25519»; les empremtes i les claus no es llegeixen mai.
- Els missatges d’error, en anglès entre `[[ ]]`.
- Vocabulari: en català clau pública, clau privada, empremta, servidor, repte, signatura,
  canal xifrat, bastió, túnel; en anglès `known_hosts`, `authorized_keys`, agent, passphrase
  només la primera vegada («la contrasenya de la clau»).

## Reptes de producció

1. **Imatges del laboratori:** ~~`sshd` sense systemd~~ (fet: `sshd -D` a
   [recursos/server/start.sh](recursos/server/start.sh)). ~~Recarregar, registres i
   `fail2ban`~~ (fet): el servidor té `sudo` (l’ermessenda és als grups `sudo` i `adm`, com a
   Ubuntu, i pot llegir `/var/log/auth.log` sense `sudo`), `rsyslog` per als registres, i
   `fail2ban` amb `iptables` i `cap_add: NET_ADMIN`. Es recarrega amb `sudo service ssh
   reload`. Com que el contenidor no té systemd, `fail2ban` llegeix el fitxer de registre
   (`backend = auto`) i bloqueja amb `iptables-multiport`
   ([recursos/server/fail2ban/](recursos/server/fail2ban/)).
2. **Captures reals i estables:** ~~controlador amb PTY~~ (fet:
   [eines/captura.py](eines/captura.py)). Les claus i les empremtes canvien a cada captura.
   Les lliçons 0 a 21 surten d’una sola captura seguida, a `SSH/build/captura2/` (fora de
   Git): guions `NN.txt`, sortides `NN.out` i les claus que hi van sortir. Les lliçons 22 a 26
   són a `SSH/build/captura3/`: `server-state.tgz` i `laptop-state.tgz` guarden l’estat al
   final de la 21, i `restaura.sh` el torna a posar en un servidor nou. Les dues terminals
   es capturen en paral·lel, amb una segona captura (`NN-segura.out`, `25b.out`). La 26 s’ha
   de capturar més de 10 minuts després de la 25 (`findtime` de `fail2ban`); a la captura,
   `%` executa una ordre a l’ordinador.
   Les lliçons 27 a 33 són a `SSH/build/captura4/`, amb l’estat del `laptop` abans de cada
   pas delicat (`laptop-ssh-*.tgz`) i imatges del servidor (`ssh-lab-server:after26`,
   `ssh-lab-server:before33`). Al final de la 33, la clau del `laptop` ja no és a
   l’`authorized_keys` del servidor i s’hi entra amb un certificat que caduca l’endemà.
   A partir de la lliçó 15 l’agent ja té la clau carregada; la captura n’amaga la preparació.
   El controlador espera un prompt conegut: la pregunta de la contrasenya de la clau no ho
   és i esgota els 15 segons d’espera, cosa que cal tenir en compte quan dues captures van
   en paral·lel (lliçó 32).
3. **Vistes:** ~~targetes de màquina, missatges que viatgen, tub xifrat i terminal que canvia
   de màquina~~ (fet: [eines/vistes.py](eines/vistes.py)). ~~La terminal partida en
   dues~~ (fet: l’acció `sessio: 2` la parteix, `sessio: 1` torna a la de dalt i `sessio: 0`
   la torna a ajuntar; `divisio` diu quina part fa la de dalt). ~~Tres màquines~~ (fet: amb
   el `bastion`, les targetes són més baixes i les notes van a sota). Les xarxes no es
   dibuixen: l’ordre de les targetes ja diu que el bastió és al mig.

## Fonts del contingut

- [Manuals d’OpenSSH](https://www.openssh.com/manual.html): `ssh`, `ssh-keygen`,
  `ssh-copy-id`, `ssh-agent`, `ssh_config`, `sshd_config` i el format
  d’`authorized_keys` (`sshd(8)`)
- [Guia de servidors d’Ubuntu: OpenSSH](https://documentation.ubuntu.com/server/how-to/security/openssh-server/)
- [OpenSSH a Windows](https://learn.microsoft.com/windows-server/administration/openssh/openssh_overview)
- [Connectar-se a GitHub amb SSH](https://docs.github.com/authentication/connecting-to-github-with-ssh)
