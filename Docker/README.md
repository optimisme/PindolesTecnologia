# Píndoles de Docker

Lliçons curtes de Docker en català, amb el mateix motor i la mateixa veu que la sèrie de
[Git](../Git/README.md), però amb format de **guia pas a pas** i un **aspecte clar** propi.
L’ordre de les lliçons és a [serie.yaml](serie.yaml).

## Estat

- **Pla de 34 lliçons**, numerades del 0 al 33. L’ordre és a [serie.yaml](serie.yaml).
- **Totes les lliçons produïdes, de la 0 a la 33** (`NN-nom/llico.yaml`), amb sortides reals de Docker i veu.
  Les lliçons noves es revisen primer **sense veu**, amb subtítols, i la locució es genera
  quan s’aproven.

| Lliçó | Tema | Guió |
| ---: | --- | --- |
| 0 | Introducció a Docker | [llico.yaml](00-introduccio/llico.yaml) |
| 1 | Instal·lació (inclou el grup docker a Linux) | [llico.yaml](01-installacio/llico.yaml) |
| 2 | Executar un contenidor | [llico.yaml](02-executar/llico.yaml) |
| 3 | Cicle de vida | [llico.yaml](03-cicle-vida/llico.yaml) |
| 4 | Segon pla i registres | [llico.yaml](04-segon-pla/llico.yaml) |
| 5 | Ports (model de la [guia d’estil](#guia-destil)) | [llico.yaml](05-ports/llico.yaml) |
| 6 | Variables d’entorn | [llico.yaml](06-variables-entorn/llico.yaml) |
| 7 | Quan un contenidor s’atura sol | [llico.yaml](07-aturada/llico.yaml) |
| 8 | Imatges i etiquetes | [llico.yaml](08-imatges/llico.yaml) |
| 9 | Capes | [llico.yaml](09-capes/llico.yaml) |
| 10 | El primer Dockerfile | [llico.yaml](10-dockerfile/llico.yaml) |
| 11 | Una aplicació web | [llico.yaml](11-aplicacio-web/llico.yaml) |
| 12 | Memòria cau de construcció | [llico.yaml](12-memoria-cau/llico.yaml) |
| 13 | .dockerignore | [llico.yaml](13-dockerignore/llico.yaml) |
| 14 | CMD i ENTRYPOINT | [llico.yaml](14-cmd-entrypoint/llico.yaml) |
| 15 | Imatges petites | [llico.yaml](15-imatges-petites/llico.yaml) |
| 16 | Publicar una imatge (registre local) | [llico.yaml](16-publicar/llico.yaml) |
| 17 | Volums | [llico.yaml](17-volums/llico.yaml) |
| 18 | Bind mounts per desenvolupar | [llico.yaml](18-bind-mounts/llico.yaml) |
| 19 | Quin emmagatzematge triar (repàs) | [llico.yaml](19-emmagatzematge/llico.yaml) |
| 20 | MySQL en un contenidor | [llico.yaml](20-mysql/llico.yaml) |
| 21 | Xarxes | [llico.yaml](21-xarxes/llico.yaml) |
| 22 | Tot a mà (aplicació, MySQL i Adminer) | [llico.yaml](22-aplicacio-a-ma/llico.yaml) |
| 23 | El primer compose.yaml | [llico.yaml](23-compose/llico.yaml) |
| 24 | Compose amb build i .env | [llico.yaml](24-compose-build/llico.yaml) |
| 25 | Volums i dependències | [llico.yaml](25-compose-volums/llico.yaml) |
| 26 | Compose per desenvolupar | [llico.yaml](26-compose-desenvolupar/llico.yaml) |
| 27 | Fitxers d’override i perfils | [llico.yaml](27-compose-perfils/llico.yaml) |
| 28 | Node.js i PostgreSQL (exemple) | [llico.yaml](28-node-postgres/llico.yaml) |
| 29 | Neteja | [llico.yaml](29-neteja/llico.yaml) |
| 30 | Reiniciar i comprovar la salut | [llico.yaml](30-reinici-salut/llico.yaml) |
| 31 | Seguretat bàsica | [llico.yaml](31-seguretat/llico.yaml) |
| 32 | Quan alguna cosa falla (repàs) | [llico.yaml](32-depurar/llico.yaml) |
| 33 | Construir amb GitHub Actions | [llico.yaml](33-github-actions/llico.yaml) |

### Produir un vídeo

[eines/llico.py](eines/llico.py) llegeix el `llico.yaml` (el format és al principi del
fitxer) i produeix `output/NN-nom.mp4`, `NN-nom/output/full-de-contacte.jpg` i
`NN-nom/output/miniatura.jpg`, la miniatura de YouTube. Les vistes
són a [eines/vistes.py](eines/vistes.py); el tema i la capa d’animació, a
[motor/tema.py](../motor/tema.py) i [motor/animacio.py](../motor/animacio.py).

```bash
.venv/bin/python Docker/eines/llico.py Docker/05-ports          # revisió: subtítols, sense veu
.venv/bin/python Docker/eines/llico.py Docker/05-ports --fotos  # només el full de contacte
.venv/bin/python Docker/eines/llico.py Docker/05-ports --veu    # versió final amb la veu d’Azure
.venv/bin/python Docker/eines/llico.py Docker                   # totes les lliçons
```

Flux de treball: escriure el `llico.yaml` amb sortides reals → revisar el full de contacte
→ revisar el vídeo sense veu → generar la veu (`--veu`). La veu es desa a `NN-nom/audio/`
i es reaprofita mentre el text de cada frase no canviï.

## Exemple comú

Una carpeta `HelloDocker`, amb autoria `Ermessenda Carcassona`, que creix al llarg de la sèrie:

1. `helloDocker.py` escriu una salutació (lliçó 10).
2. Es converteix en una petita aplicació web amb Flask (des de la lliçó 11).
3. Les salutacions es desen en una base de dades MySQL (lliçó 20) i, des de la lliçó 22,
   Adminer (`adminer:4`), una interfície web per a bases de dades, mostra la taula al
   navegador. No porta codi ni cap llenguatge nou, i dona a Compose un segon servei que
   depèn de MySQL.

L’única excepció és la lliçó 28, un exemple amb una altra tecnologia (Node.js i PostgreSQL)
per comprovar que el que hem après serveix igual.

Qui vingui de la sèrie de Git reconeixerà el projecte, i els fitxers `.gitignore` i `.env`
enllacen amb `.dockerignore` i amb les variables d’entorn.

## Lliçons

| Bloc | Lliçó | Tema | Objectiu |
| --- | ---: | --- | --- |
| Preparació | 0 | Introducció a Docker | «Al meu ordinador funciona»; contenidor i màquina virtual; imatge i contenidor |
| | 1 | Instal·lació i comprovació | Docker Desktop o Docker Engine, `docker --version`; a Linux, el grup docker per no haver de fer servir `sudo` (`usermod -aG docker $USER`, `newgrp`); `docker run hello-world` i què ha passat (descàrrega, creació, execució i sortida) |
| Contenidors | 2 | Executar un contenidor | `run -it --rm alpine sh`: un sistema de fitxers i uns processos separats |
| | 3 | Cicle de vida | `create --name`, `ps`, `ps -a`, `start`, `stop` i `rm`; estats creat, en marxa i aturat |
| | 4 | Segon pla i registres | `run -d`, `logs`, `logs --tail` i `exec -it`; en sortir d’`exec` el contenidor continua en marxa |
| | 5 | Ports | `-p 8080:80` amb nginx; host i contenidor; `docker ps` per veure els ports. `restart` no els canvia: es fixen en crear el contenidor, i per això cal esborrar-lo i crear-ne un de nou. Errors habituals: port ocupat i `localhost` dins del contenidor |
| | 6 | Variables d’entorn | `-e` i `--env-file`; el fitxer `.env` no entra mai a Git |
| | 7 | Quan un contenidor s’atura sol | Codi de sortida, `logs` i `inspect --format`; el contenidor viu mentre viu el seu procés principal (`sleep`) |
| Imatges | 8 | Imatges i etiquetes | `pull`, `images`, etiquetes, la trampa de `latest`, digests i `rmi` |
| | 9 | Capes | `history`, capes compartides (`Already exists`), la capa del contenidor amb `diff`; per què es perden els canvis fets dins d’un contenidor |
| | 10 | El primer Dockerfile | `FROM`, `WORKDIR`, `COPY`, `CMD` i `build -t`; empaquetar `helloDocker.py` |
| | 11 | Una aplicació web | Flask, `requirements.txt`, `RUN pip install`, `ENV`, `EXPOSE` i `--host 0.0.0.0`; `-p 8000:5000` (el port 5000 de macOS és d’AirPlay) |
| | 12 | Memòria cau de construcció | L’ordre de les instruccions; una construcció que perd la memòria cau |
| | 13 | .dockerignore | El context de construcció; deixar `.env` i `.git` fora de la imatge |
| | 14 | CMD i ENTRYPOINT | `saluda.py` amb arguments: substituir `CMD` (i l’error en passar només un nom), i `ENTRYPOINT` + `CMD` com a arguments per defecte |
| | 15 | Imatges petites | `python:3.12` (1,14 GB) i `-slim` (159 MB); construcció multietapa amb `AS` i `COPY --from` |
| | 16 | Publicar una imatge | Un registre local (`registry:2` a `localhost:5001`), `tag`, `push` i `pull` com des d’una altra màquina; `login` per a Docker Hub, en una frase |
| Dades | 17 | Volums | Dades perdudes amb `rm`; `volume create`, `-v nom:/ruta`, `volume ls` i `volume rm` |
| | 18 | Bind mounts per desenvolupar | Els canvis no apareixen (la imatge té una còpia); `-v "$(pwd)":/app` i `FLASK_DEBUG=1` per editar el codi sense reconstruir la imatge |
| | 19 | Quin emmagatzematge triar | Repàs sense ordres noves: esquema de decisió |
| | 20 | MySQL en un contenidor | Engegar `mysql:8.4` amb contrasenya i base de dades per variables d’entorn, un volum per a les dades i el port 3306; esperar «ready for connections» als registres; entrar-hi amb `exec` i el client `mysql`; crear la taula de salutacions; esborrar i recrear el contenidor amb el mateix volum i veure que les dades hi són; scripts d’inici a `/docker-entrypoint-initdb.d`; el port 3306 ja ocupat per un altre contenidor i `-p 3307:3306` |
| Xarxes | 21 | Xarxes | L’aplicació llegeix MySQL (PyMySQL i `DB_HOST`); `localhost` és el mateix contenidor; a la xarxa per defecte el nom `bd` no resol el contenidor (`getent hosts`); `network create`, `network connect` i `--network` |
| | 22 | Tot a mà | L’aplicació, MySQL i Adminer amb `docker run`: l’aplicació desa salutacions (`curl -d`) i Adminer mostra la taula; funciona, però amb moltes ordres: motiva Compose |
| Compose | 23 | El primer compose.yaml | `services`, `image`, `env_file`, `environment` i `ports`; `up -d`, `ps`, `logs` i `down`; afegir un servei només crea el que falta |
| | 24 | Compose amb build i .env | `build`, `up -d --build` després de canviar el codi i substitució de variables del `.env` (`${PORT_WEB}`) |
| | 25 | Volums i dependències | Error 500 en arrencar i dades perdudes (volums sense nom); `volumes`, `healthcheck` amb `mysqladmin ping` i `depends_on` amb `service_healthy`; `down -v` |
| | 26 | Compose per desenvolupar | Bind mount del codi i `FLASK_DEBUG` (`compose watch`, en una frase: Compose 2.22 o posterior), `exec` i `run --rm` |
| | 27 | Fitxers d’override i perfils | `compose.override.yaml` per desenvolupar i `-f compose.yaml` com en producció; `profiles` i `--profile`; error habitual: `down` sense el perfil deixa el servei en marxa |
| Exemple | 28 | Node.js i PostgreSQL | La mateixa recepta amb una altra tecnologia, amb Compose: Dockerfile de Node (`node:22-slim`, `COPY package*.json` i `npm ci` abans del codi, `node_modules` al `.dockerignore`), `postgres` amb `POSTGRES_PASSWORD` al `.env`, un volum a `/var/lib/postgresql/data` i `healthcheck` amb `pg_isready`; en una frase, Bun (`oven/bun:1` i `bun install`) |
| Manteniment | 29 | Neteja | `system df`; `container`, `image`, `volume` i `builder prune`; `system prune -a`; els volums, amb compte |
| | 30 | Reiniciar i comprovar la salut | `--restart on-failure:3` i `unless-stopped`; `HEALTHCHECK` amb una ruta `/salut` que consulta la base de dades (`healthy` i `unhealthy`) |
| | 31 | Seguretat bàsica | `whoami` i `id`: root per defecte; `useradd` i `USER`; una contrasenya a `ENV` visible a `history`; versions fixades amb el digest (`images --digests`) |
| | 32 | Quan alguna cosa falla | Repàs sense ordres noves: està en marxa (`logs`, `inspect`), respon des de fora (ports, `--host`), troba els altres serveis (xarxa i noms) i, si tot sembla bé, `exec` |
| Pont amb Git | 33 | Construir amb GitHub Actions | `.github/workflows/imatge.yml`: `on: push`, `runs-on`, `permissions`, `checkout`, `login-action` amb `GITHUB_TOKEN` i `build-push-action` cap a `ghcr.io`, amb el commit com a etiqueta; commit i construcció local |

## Guia d’estil

Guia acordada per a totes les lliçons de Docker. El model de referència és la lliçó 5
([05-ports/llico.yaml](05-ports/llico.yaml)): una lliçó nova ha de semblar-hi en
estructura, aspecte i ritme. Del [Git](../Git/README.md#guia-destil) es
mantenen un sol objectiu per vídeo, sortides reals, cap pregunta a la locució, tres
idees finals i una acció de pràctica.

### 1. Què ensenyem: Docker des de la línia d’ordres

- Tot passa a la **terminal**. No s’imita cap aplicació d’escriptori (ni taules de
  recursos, ni barres laterals, ni navegadors falsos).
- Cada ordre ha de deixar clar **què canvia** i **com es comprova**. Després de crear,
  aturar, reiniciar o esborrar contenidors, `docker ps` (o l’ordre de consulta que toqui:
  `images`, `volume ls`, `network ls`) mostra l’estat real.
- Quan una idea raonable no funciona, **es demostra i s’explica el perquè** abans de la
  solució bona. Exemple de Ports: `docker restart` no canvia els ports perquè es fixen en
  crear el contenidor; per això cal `docker rm -f` i un `docker run` nou.

### 2. Estructura: guia pas a pas

- Cada lliçó té **3 a 7 passos numerats**. Un pas és una fita que es pot fer i comprovar
  pel propi compte, no una ordre aïllada.
- Ordre d’una lliçó: capçalera → frase del punt de partida → passos → resum de tres idees.
- **Pantalla de pas:** tot el que hi ha a la pantalla s’esvaeix; amb el fons net apareixen,
  centrats, «PAS N DE M», el títol (curt, en imperatiu de primera persona del plural:
  «Publiquem el port») i una frase que diu què farem o què passarà. Després l’esquema i la
  terminal tornen a entrar tal com eren. Mai una finestra emergent damunt del contingut.
- **Quan alguna cosa falla** (error habitual), és un pas normal, amb la mateixa pantalla i
  el mateix color que els altres. El títol diu què fem («Connectem amb el servidor») i la
  frase, què passarà («No podem connectar amb el servidor que hi ha dins del contenidor.»).
  El vermell i la ✕ només surten on es veu el problema: la sortida de la terminal i l’esquema.
- Els passos són també els capítols de YouTube i, més endavant, `NN-nom/guia.md`.

### 3. Pantalla

```text
 Docker: Lliçó 5 · Ports                                Pas 2 de 3  ━━━━━━━──────
┌───────────────────────────────┐ ┌──────────────────────────────────────────────┐
│ QUÈ PASSA                     │ │ ● ● ●          Terminal · HelloDocker        │
│ ┌ El teu ordinador ─────────┐ │ │ $ docker run -d --name web nginx:1.27        │
│ │ curl        imatge nginx  │ │ │ 3f2a9c1d8e7b                                 │
│ │   ┊            ┊          │ │ │ $ docker ps                                  │
│ │   ✕   ┌ Docker ┊────────┐ │ │ │ NAMES   IMAGE        STATUS        PORTS     │
│ │ :8080 │ ┌ contenidor ┐  │ │ │ │ web     nginx:1.27   Up 9 seconds            │
│ │       │ │ :80  nginx │  │ │ │ │ $ curl localhost:8080                        │
│ │       │ └────────────┘  │ │ │ │   ‾‾‾‾‾‾‾‾‾                                  │
│ │       └─────────────────┘ │ │ │   [ el teu ordinador ]                       │
│ └───────────────────────────┘ │ │                                              │
└───────────────────────────────┘ └──────────────────────────────────────────────┘
                    (franja reservada als subtítols)
```

- **Només dues zones.** A l’esquerra, **Què passa**; a la dreta, la **terminal** amb tota
  l’alçada. Res més.
- **Línia superior** sense panell: «Docker: Lliçó N · Títol» a l’esquerra; a la dreta,
  «Pas N de M» i una sola barra de progrés contínua de tota la lliçó (sense segments).
- **Què passa** dibuixa l’arquitectura de l’exemple: el teu ordinador; a dins, les imatges,
  els clients (`curl`), els ports de l’ordinador i la zona **Docker**; dins de Docker, els
  contenidors amb el seu nom, què hi corre, els seus ports i l’estat (● en marxa, gris
  aturat o creat). Hi apareix només el que la lliçó ha presentat, i cada element entra
  quan la veu el nomena. Fletxes discontínues per a «es crea a partir de» (imatge →
  contenidor) i paquets que circulen per a les peticions.
- **Xarxes pròpies:** un requadre blau al voltant dels contenidors que hi són, amb el nom de
  la xarxa a sota. La xarxa per defecte (`bridge`) no es dibuixa.
- **Volums i bind mounts** es dibuixen fora de la zona Docker, en una fila a sota: un
  cilindre per a un volum i una carpeta per a un bind mount, amb la ruta on es munten i una
  fletxa cap al contenidor. Es queden a l’esquema quan s’esborra el contenidor.
- **Notes de l’esquema:** etiquetes curtes en forma de pastilla (per exemple, taronja
  «els ports es fixen en crear-lo») damunt de l’element que expliquen, amb un apropament
  de càmera quan la idea és la clau del pas.
- **Subtítols** a la franja inferior, sempre visibles i mai tapats; quan la càmera
  s’apropa, la franja tapa el contingut que hi entraria.
- **Tema clar** de [serie.yaml](serie.yaml) (`tema`): fons gris molt clar, targetes blanques
  amb ombra suau, blau per a l’acció i les notes, verd per a «en marxa» i «correcte»,
  vermell només per als errors reals, taronja per a les notes d’atenció. Sense logotips,
  balenes ni noms de producte. 1920×1080 a 30 fps.

### 4. Ordres a la terminal

Cada ordre segueix sempre el mateix patró:

1. La veu presenta què farem mentre l’ordre **s’escriu** amb el cursor (16 caràcters per
   segon).
2. **S’explica cada part** abans d’executar: la part se subratlla en blau i a sota apareix
   una nota curta en una pastilla blava («en segon pla», «ordinador : contenidor») mentre
   la veu ho explica. Una part per frase.
3. **S’executa** i apareix la sortida; la veu en diu el sentit. Els errors de la sortida
   es veuen en vermell; les respostes correctes, en verd.

- Cada opció s’explica la primera vegada que apareix a la sèrie; després, només la frase
  de presentació (per exemple, `docker ps` o el segon `curl`).
- Formes curtes i coherents (`docker ps`, `docker images`); la forma llarga
  (`docker container ls`) s’esmenta una sola vegada. `docker compose`, mai `docker-compose`.
- Imatges sempre amb versió (`nginx:1.27`, `mysql:8.4`). Contenidors sempre amb `--name`.
- Les contrasenyes són de prova i es llegeixen d’un fitxer `.env`; la veu no les diu mai.
- Les ordres han de tenir menys de 50 caràcters. Si una ordre real no hi cap, s’escriu en
  diverses línies acabades en ` \`, com a la terminal (`ordre: [línia 1, línia 2]`); les
  línies següents comencen amb `>` (o `->` dins del client de MySQL).
- La sortida ha de cabre en unes 60 columnes. Si una sortida real no hi cap (`docker ps`,
  `docker images`, `history`, `build`), es mostren només les columnes o les línies que la
  lliçó comenta, i la primera línia porta l’etiqueta «columnes retallades» o «sortida
  resumida». Les línies llargues d’un error es parteixen com ho faria la terminal.

### 5. Veu i ritme

- Veu **en-US-AndrewMultilingualNeural** amb SSML: català +5 %, anglès +0 % i una pausa de
  **250 ms** en cada canvi d’idioma (a Git és de 500 ms).
- Es llegeixen en anglès les ordres i els termes de `termes_angles` (`docker run`, `curl`,
  `localhost`…) i el que va entre `[[ ]]` (per exemple, `[[PORTS]]`). Les paraules catalanes que coincideixen amb un terme anglès (com «ports») no
  s’afegeixen a la llista: es marquen a mà. `nginx` es llegeix «engine x» (`formes_parlades`).
- Les opcions s’escriuen al text com es teclegen (`-d`, `-p`, `--name`), i així surten als
  subtítols; la veu les diu en català: «guionet de», «guionet pe», «doble guionet [[name]]».
  Ho fa el motor amb `opcions_parlades: true` (vegeu la
  [guia comuna](../README.md#guia-destil-comuna)); les excepcions van a `formes_parlades`
  (`--tail 3`, «doble guionet [[tail]] tres»). Els números de port es llegeixen tal com
  s’escriuen.
- Les imatges s’anomenen tal com s’escriuen (`mysql:8.4`) i les versions es llegeixen amb
  «dos punts» i «punt» («mysql dos punts vuit punt quatre»), no com una hora
  (`versions_parlades` a [serie.yaml](serie.yaml)). Els subtítols mostren el nom escrit.
  A la locució, cap guió just després d’una versió (`python:3.12-slim`): la veu catalana el
  podria llegir «menys». Es diu «la versió [[slim]] de python:3.12».
- **Cap paraula catalana curta sola entre dos trossos en anglès.** Cada canvi d’idioma és un
  tros de veu a part, i un tros d’una o dues lletres («A», «I», «és») sona estrany: «A MySQL,
  [[AUTO_INCREMENT]]» es llegeix «aghhh». Es reescriu la frase perquè el tros català tingui
  més paraules, o perquè la frase comenci pel terme: «MySQL fa servir [[AUTO_INCREMENT]]»,
  «L’última columna, [[year]], és l’any». Les llistes de termes van en un sol tros anglès
  (`[[I D, name, year]]`), no amb «i» catalanes entremig. Compte també amb les paraules
  catalanes que coincideixen amb un terme sense distingir majúscules («text» i `TEXT`):
  es canvia la frase («és de tipus [[TEXT]]»). Les eines de la sèrie d’SQL avisen d’aquests
  trossos en produir el vídeo (`Language.trossos_curts` a [motor/guions.py](../motor/guions.py)).
- **Cada moment dura el que dura la frase real** més 0,8 s de silenci. Les pantalles de pas
  duren com a mínim 3,6 s. Mai dues frases a la vegada.
- Català correcte i natural: «contenidor» (no «contenedor»), «l’ordinador», frases curtes
  i en primera persona del plural.

### 6. Capçalera

4,5 segons sobre fons blau: tres contenidors cauen i s’apilen amb un petit rebot; entren
«PÍNDOLES DE DOCKER», el número, el títol i el subtítol de la lliçó. Sintonia original,
alegre i diferent de la de Git (Fa major a 140 pulsacions, marimba, acords en contratemps,
palmes i acord final de campanes; [eines/capcalera.py](eines/capcalera.py)). Després la
veu anuncia «Cinquena lliçó. Ports.» amb la targeta encara a la pantalla, i la targeta es
dissol cap a la primera escena.

**Miniatura de YouTube:** és el fotograma de la targeta completa, just abans que comenci la
veu (sense subtítols), a 1280×720. `llico.py` la desa a `NN-nom/output/miniatura.jpg` cada
vegada que produeix el vídeo o el full de contacte, i es puja a YouTube amb el vídeo.

### 7. Animació

Es fa amb [motor/animacio.py](../motor/animacio.py): cada element té un identificador
estable i el motor anima sol el que entra, canvia o surt. Regles:

- **Moviment amb significat:** un contenidor nou entra amb un rebot; en esborrar-lo s’encongeix
  i s’esvaeix; en canviar d’estat el punt canvia de color amb un pols; les peticions són
  paquets que recorren el camí i s’aturen amb una ✕ si no hi ha res a l’altra banda.
- **Transicions suaus i curtes** (0,5–0,9 s) i entrades escalonades quan entren diversos
  elements. Res no apareix de cop.
- **Càmera:** com a màxim un o dos apropaments per pas, a l’esquema, quan la idea és la clau.
- Els temps venen de la veu: cada canvi comença quan comença la frase que l’explica.

### 8. Contingut de la sèrie

- **Una sola metàfora:** el Dockerfile és la recepta, la imatge és el motlle i el
  contenidor és el que en surt. Es presenta a la lliçó 0 i no se’n fa servir cap altra.
- **Resultats que es veuen:** sempre que hi ha un port, la resposta de `curl` apareix a la
  terminal i a l’esquema.
- **Errors habituals de la sèrie:** el contenidor s’atura de seguida, el port ja és ocupat,
  `localhost` no arriba a la base de dades, MySQL encara no accepta connexions, els canvis
  no apareixen i les dades desapareixen en esborrar el contenidor.
- **Lliçons de repàs** (19 i 32): sense ordres noves, amb un esquema de decisió. Si la veu
  esmenta una ordre, s’escriu a la línia d’ordres de sota l’esquema (`concepte: {…, ordre: …}`):
  el que es diu també es veu.
- **Vocabulari:** en català contenidor, imatge, volum, xarxa, etiqueta, capa; en anglès
  Dockerfile, Compose, bind mount, build, tag, push, pull, digest i les instruccions del
  Dockerfile.
- **Plataformes:** Docker Desktop, Docker Engine i Apple Silicon (`--platform`) s’esmenten
  en una frase on calgui, no en una lliçó pròpia.

## Reptes de producció

1. **Repetició reproduïble.** La sèrie de Git es basa en sortides reproduïbles; Docker no
   ho és per defecte. `Docker/eines/repeticio.py` haurà de:
   - donar sempre `--name` als contenidors i fixar les imatges per etiqueta i digest;
   - fer servir un registre local (`registry:2`) en lloc de Docker Hub, perquè la
     repetició no depengui de la xarxa;
   - construir amb `--progress=plain` i desactivar els suggeriments de la línia d’ordres;
   - normalitzar identificadors, dates i barres de progrés, o marcar la sortida com a
     «sortida de mostra»;
   - esperar que els serveis estiguin a punt (MySQL triga uns segons);
   - comprovar noves afirmacions (`comprova`): estat dels contenidors, imatges, volums,
     resposta HTTP, registres, files d’una consulta SQL i fitxers dins d’un contenidor.

   Mentrestant, les sortides de les lliçons 0 a 33 s’han capturat a mà amb Docker Desktop
   4.16 (Engine 20.10.22, arm64). Si s’actualitza Docker, cal tornar-les a capturar
   (sobretot `docker --version`). Les ordres de neteja de la lliçó 29 es van capturar en un Docker
   aïllat (docker-in-docker, Engine 20.10.24) per no esborrar res de l’ordinador. La lliçó 33
   mostra el fitxer del flux, el commit i la construcció a l’ordinador, però no cap execució
   real a GitHub: per capturar-ne una cal un repositori on fer push.
2. ~~Tema configurable al motor~~ i ~~capa d’animació~~: fets
   ([motor/tema.py](../motor/tema.py), [motor/animacio.py](../motor/animacio.py)).
3. **Passos a `llico.yaml`:** ~~el compilador entén els `passos`, amb la seva pantalla i la
   seva frase~~ (fet a [eines/llico.py](eines/llico.py)). Queda generar `NN-nom/guia.md` i
   fer-los servir com a capítols de YouTube.
4. ~~Guions a partir de `llico.yaml`~~: fet ([eines/llico.py](eines/llico.py)). Queda
   ancorar cada canvi a la paraula exacta de la veu, no només a l’inici de la frase.

## Fonts del contingut

- [Documentació de Docker](https://docs.docker.com/):
  [conceptes](https://docs.docker.com/get-started/docker-concepts/the-basics/what-is-a-container/),
  [referència de la línia d’ordres](https://docs.docker.com/reference/cli/docker/),
  [referència del Dockerfile](https://docs.docker.com/reference/dockerfile/),
  [memòria cau de construcció](https://docs.docker.com/build/cache/),
  [construcció multietapa](https://docs.docker.com/build/building/multi-stage/),
  [emmagatzematge](https://docs.docker.com/engine/storage/),
  [xarxes](https://docs.docker.com/engine/network/),
  [Compose](https://docs.docker.com/compose/) i
  [GitHub Actions](https://docs.docker.com/build/ci/github-actions/)
- Imatges oficials: [MySQL](https://hub.docker.com/_/mysql) i
  [PostgreSQL](https://hub.docker.com/_/postgres) (variables d’entorn, volum de dades i
  scripts d’inici), [Node.js](https://hub.docker.com/_/node),
  [Python](https://hub.docker.com/_/python), [Adminer](https://hub.docker.com/_/adminer) i
  [registry](https://hub.docker.com/_/registry)
