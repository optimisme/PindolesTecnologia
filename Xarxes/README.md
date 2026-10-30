# Píndoles de Xarxes

Lliçons curtes de xarxes en català: adreces, rutes, ports, DNS, NAT, HTTP i tallafocs, vistos
de veritat en un laboratori de Docker amb dues xarxes i un router. Fan servir el mateix motor,
la mateixa veu i la mateixa estructura de **guia pas a pas** que les sèries de
[SSH](../SSH/README.md), [Docker](../Docker/README.md) i [Terminal](../Terminal/README.md).

## Estat

- **Pla de 32 lliçons**, numerades del 0 al 31. L’ordre és a [serie.yaml](serie.yaml).
- **Lliçons 0 a 31 produïdes amb veu**, amb el seu full de contacte i el mapa nou, amb un port
  per interfície. Sortides reals del laboratori (`recursos/captures/01.txt` a `31.txt`; la 0 fa
  servir el `ping` de la 4). La 8 ([08-dues-xarxes](08-dues-xarxes/llico.yaml)) va ser el prototip
  que fixa l’aspecte; la 30 és l’única fora del laboratori, amb sortides `etiqueta: exemple`.
- **Com són les lliçons:** cada una entra a la màquina amb `docker compose exec` abans de la
  primera ordre (acció `entra`; la terminal gris de l’ordinador passa a la del color de la màquina).
  La 0 ensenya paquets de dades diferents i la part comuna de les adreces (`comu`); la 1 construeix
  el laboratori pas a pas, amb cada fitxer creat i escrit en un editor de text (`editor`), explica
  els tretze paquets en tres taules i separa `docker compose build` (s’instal·len a la imatge) de
  `docker compose up -d` (es creen les màquines); per això té sis passos, un més que el màxim; la 3
  calcula la mida de les xarxes en una taula a tota la pantalla (`quadre`). TCP i UDP fan servir els
  ports 5000 i 5001 (`tcpdump` llegeix el 7000 com a AFS).
- **El laboratori creix amb les lliçons:** la 1 escriu els tres fitxers bàsics; la 15 hi afegeix
  `dns.conf` i `router.conf` i reinicia aquestes dues màquines (`start.sh` ja els fa servir des de
  la 1); la 18 hi torna a mirar els registres; la 22 afegeix el DHCP a `router.conf` i només torna
  a engegar `dnsmasq`, perquè reiniciar el router esborraria la regla del NAT. La 11 ja no mira el
  port 53 del `dns`, perquè a l’alumne encara no hi escolta res.
- **El laboratori funciona** (Ubuntu 24.04, Docker 20.10): encaminament, DNS a través del router,
  `traceroute`, `curl`, NAT, `dnat`, DHCP, tallafocs i IPv6 (`compose.ipv6.yaml`, que la lliçó 28
  escriu a l’editor; el prefix `2001:db8::` és el reservat per a exemples). Docker no pot
  fer el seu propi NAT a les xarxes del laboratori (`enable_ip_masquerade: "false"`): reescriuria
  l’origen a la `.254` i la lliçó 21 no veuria l’adreça de veritat. Sense límit d’ICMP (`icmp_ratelimit: 0`), perquè `traceroute` no perdi salts; `www` és un
  `host-record` perquè el CNAME `web` el pugui seguir; `estat.sh` treu el `shop` de la lliçó 17.
- **Per decidir:** el tema («Alba», el primer clar), la sintonia, i si les lliçons 25 (HTTP a la
  vista) i 29 (IPv6 a la xarxa) entren o s’ajunten amb l’anterior.

### Produir un vídeo

[eines/llico.py](eines/llico.py) és el compilador d’SSH amb el prompt de cada màquina, la barra
per passos i els paquets. Les vistes són a [eines/vistes.py](eines/vistes.py), i la capçalera i
la sintonia, a [eines/capcalera.py](eines/capcalera.py).

```bash
.venv/bin/python Xarxes/eines/llico.py Xarxes/08-dues-xarxes          # revisió: subtítols, sense veu
.venv/bin/python Xarxes/eines/llico.py Xarxes/08-dues-xarxes --fotos  # només el full de contacte
.venv/bin/python Xarxes/eines/llico.py Xarxes/08-dues-xarxes --revisio  # sense veu, a output/revisio
.venv/bin/python Xarxes/eines/llico.py Xarxes/08-dues-xarxes --veu    # versió final, quan s’aprovi
```

Abans de qualsevol `--veu`, [eines/revisa.py](eines/revisa.py) revisa totes les frases: trossos
catalans curts entre termes anglesos (`Language.trossos_curts`), preguntes, adreces o hores
dins de la narració, i textos de l’estat tallats per una coma sense cometes:

```bash
.venv/bin/python Xarxes/eines/revisa.py Xarxes
```

### Capturar les sortides

Totes les ordres i sortides dels vídeos són reals. [eines/captura.py](eines/captura.py) escriu
a la bash de cada màquina amb una PTY, i pot fer servir dues màquines alhora (per exemple,
`tcpdump` al `server` mentre el `laptop` fa `ping`):

```bash
.venv/bin/python Xarxes/eines/captura.py Xarxes/recursos/captures/08.txt > Xarxes/build/captura/08.out
```

Cada guió comença posant el laboratori com a l’inici de la lliçó (`$ ../estat.sh NN`: les
ordres `$` s’executen a `network-lab`). `@ordinador` és una bash a l’ordinador, a la carpeta del
laboratori (lliçó 1). Els guions de captura
(`recursos/captures/NN.txt`) van a Git; les sortides (`build/`), no. El que no es pugui
capturar (la lliçó 30, fora del laboratori) porta `etiqueta: exemple`.

## Exemple comú: el laboratori

Tot passa en un **laboratori de quatre màquines Linux dins de Docker**, el mateix a macOS,
Windows i Linux. Cal haver fet la sèrie de Docker fins a Compose. L’alumne el construeix a
la lliçó 1, i és a [recursos/network-lab](recursos/network-lab): `Dockerfile`, `start.sh`,
`compose.yaml` i, des de la 15, `dns.conf` i `router.conf`. La carpeta es munta a `/lab` de
cada màquina, i per això un fitxer nou només demana reiniciar la màquina, no refer la imatge.
S’engega amb una sola ordre:

```bash
docker compose up -d --build
docker compose exec laptop bash
```

```text
  ┌─ home  192.168.10.0/24 ────────────┐
  │        laptop  eth0 .10            │       la xarxa de casa (privada)
  │           │                        │
  └───────────┼────────────────────────┘
          router  eth0 192.168.10.1  ·  eth1 203.0.113.2
  ┌───────────┼─ internet  203.0.113.0/24 ┐
  │     ┌─────┴──────┐                    │    «internet» (adreces públiques
  │    dns .53     server .80             │     de documentació, RFC 5737)
  └───────────────────────────────────────┘
```

| Màquina | Què és | Interfícies | Hi escrivim com a |
| --- | --- | --- | --- |
| `laptop` | L’ordinador de l’`ermessenda`, a casa | `eth0` 192.168.10.10 | `ermessenda` (amb `sudo`) |
| `router` | El router de casa: uneix les dues xarxes, fa de DNS de casa (`dnsmasq`, des de la lliçó 15) i farà de DHCP (22) | `eth0` 192.168.10.1, `eth1` 203.0.113.2 | `root` |
| `dns` | Un servidor de noms d’internet: respon per `example.com` (`dnsmasq`, des de la lliçó 15) | `eth0` 203.0.113.53 | `root` |
| `server` | Un servidor web d’internet (`nginx`, «Hello network») | `eth0` 203.0.113.80 | `root` |

- **Una sola imatge** per a totes quatre ([Dockerfile](recursos/network-lab/Dockerfile), set
  línies), amb `iproute2`, `ping`, `traceroute`, `nc`, `dig`, `curl`, `tcpdump`, `nftables`,
  `dnsmasq`, `nginx`, `ipcalc` i `dhclient`, i la pàgina «Hello network».
  [start.sh](recursos/network-lab/start.sh) diu què fa cadascuna en arrencar.
- **Les adreces són de documentació i privades:** `192.168.10.0/24` per a casa i
  `203.0.113.0/24` (TEST-NET-3) per a internet, que no xoquen amb cap adreça de veritat. Docker
  es queda la `.254` de cada xarxa perquè el router pugui ser la `.1`.
- **El laboratori està tancat:** `start.sh` esborra la ruta per defecte que hi posa Docker. Les
  xarxes no poden ser `internal: true`, perquè Docker hi descarta els paquets que venen d’una
  altra xarxa i el router no podria encaminar.
- **El DNS és el de casa:** el `laptop` pregunta al router (`/etc/resolv.conf` amb
  `nameserver 192.168.10.1`), i el router reenvia al `dns`. El DNS de Docker (`127.0.0.11`) no
  es fa servir.
- **El `server` no sap tornar a casa** fins a la lliçó 8: només coneix la seva xarxa. És el
  que mostra el prototip, i el que torna a passar a la 20, on la solució és el NAT.
- **Noms de màquines, usuaris, fitxers i dominis, sempre en anglès**, perquè la veu anglesa els
  llegeixi sencers. Les ordres són curtes, perquè l’alumne les pugui tornar a escriure.
- A `ip addr` surten també `tunl0` i `ip6tnl0`, apagades: són del nucli de Docker Desktop. Es
  diu una vegada (lliçó 2) i després es fa servir `ip -br addr show eth0`.

### Què canvia al laboratori al llarg de la sèrie

Una ruta o una regla posada a mà es perd si es torna a crear el contenidor.
[recursos/estat.sh](recursos/estat.sh) posa el laboratori com a l’inici de la lliçó NN, amb el
que hi han deixat les anteriors. Serveix per capturar i perquè l’alumne s’hi pugui posar:

```bash
./estat.sh 9      # el laboratori engegat, amb la ruta de tornada de la lliçó 8
```

Sap posar els estats de les lliçons 0 a 8, 9 a 20 i 21 en endavant, i torna el `laptop` a
l’adreça fixa si el DHCP li ha canviat, oblidant-ne la concessió. Les regles que es posen i es
treuen dins d’una mateixa lliçó (21, 22, 26 i 27) no passen a la següent. `./estat.sh 29` refà
les xarxes amb IPv6; qualsevol altre número, sense. També esborra la carpeta `docs` de la 24 i
torna a engegar el que la 31 atura.

| Lliçó | Canvi | On |
| ---: | --- | --- |
| 0 | El laboratori acabat d’engegar: `laptop` → router per defecte; `server` i `dns` sense ruta cap a `home` | tots |
| 8 | `ip route add 192.168.10.0/24 via 203.0.113.2` (al `dns`, fora de càmera) | `server`, `dns` |
| 20 | Sense la ruta de tornada; `masquerade` a `nftables` (queda per a les següents) | `server`, `dns`, `router` |
| 21 | `dnat` del port 8080 del router cap al `laptop` (`nc -lvn 8080`); es treu en acabar | `router`, `laptop` |
| 22 | El `laptop` demana l’adreça per DHCP (`.192`) i després torna a la `.10` reiniciant-lo | `laptop` |
| 26 | Taula `inet filter` amb el port 80 tancat i després obert; es treu en acabar | `server` |
| 27 | Cadena `forward` amb `ct state established,related accept`; es treu en acabar | `router` |
| 24 | Carpeta `docs` a la web; es queda fins que `estat.sh` l’esborra | `server` |
| 28 | Xarxes amb IPv6 (`2001:db8:10::/64`, `2001:db8:113::/64`), amb `compose.ipv6.yaml`; la 29 torna a `compose.yaml` en acabar | tots |

## Lliçons

Cada lliçó parteix de `./estat.sh NN`.

| Bloc | NN | Títol | Objectiu | Ordres |
| --- | ---: | --- | --- | --- |
| Preparació | 0 | Què és una xarxa | Màquines, enllaços i paquets; cada màquina té una adreça; una xarxa petita (casa) i una de gran (internet), unides per un router. Sense ordres | — |
| | 1 | El laboratori | Escriure els fitxers; què són els paquets i els tretze que fem servir; construir la imatge (aquí s’instal·len), engegar-lo i entrar al `laptop`; `hostname` per saber on som | `docker compose build --progress=plain`, `docker compose up -d`, `docker compose exec`, `hostname` |
| Adreces | 2 | Les adreces IP | Quatre números de 0 a 255; `lo` i `eth0`; cada interfície té la seva adreça | `ip addr`, `ip -br addr` |
| | 3 | Les màscares | `/24`: quina part és la xarxa i quina la màquina; qui és a la meva xarxa i qui no | `ipcalc -b 192.168.10.10/24` |
| | 4 | `ping` i ICMP | *echo request* i *echo reply*; `icmp_seq`, `ttl` i `time`; Control C i `-c` | `ping 192.168.10.1`, `ping -c 3` |
| | 5 | Mirar paquets amb `tcpdump` | Dues terminals: `tcpdump` al router mentre el `laptop` fa `ping`; `-n` i el filtre `icmp`; Control C | `tcpdump -n icmp` |
| Encaminament | 6 | La taula de rutes | Les dues línies d’`ip route`: la xarxa on som (directe) i `default` | `ip route` |
| | 7 | La porta d’enllaç | Per què el `laptop` envia al router el que no és de casa; quina ruta farà servir un paquet; sense ruta per defecte, *Network is unreachable* | `ip route get`, `ip route del default`, `ip route add default via` |
| | 8 | Dues xarxes | El paquet arriba al `server`, però la resposta no torna; la taula del `server`; la ruta de tornada; el `ttl` baixa a cada router (**prototip**) | `ping`, `tcpdump`, `ip route add` |
| | 9 | `traceroute` | Els salts fins al `server`; com fa servir el `ttl` | `traceroute -n 203.0.113.80` |
| | 10 | Quan el `ping` falla | *Destination Host Unreachable* (no hi és, a la meva xarxa), *Network is unreachable* (cap ruta) i silenci (no torna) | `ping`, `ip route` |
| Ports i transport | 11 | Els ports | Una adreça és la màquina; el port, el programa; qui escolta al `server` | `ss -tln`, `ss -tlnp` |
| | 12 | TCP amb `nc` | Una connexió: es parla en totes dues direccions; *Connection refused* quan ningú escolta | `nc -l 5000`, `nc -v 203.0.113.80 5000` |
| | 13 | UDP | Sense connexió: s’envia i prou; no hi ha *refused* | `nc -u -l 5000`, `nc -u` |
| | 14 | Els tres passos de TCP | SYN, SYN-ACK i ACK a `tcpdump`; i el tancament, amb FIN | `tcpdump -n tcp port 80`, `curl` |
| Noms | 15 | DNS amb `dig` | La pregunta i la resposta; el registre A; qui ha respost | `dig www.example.com` |
| | 16 | Qui respon: `resolv.conf` | El DNS de casa és el router; preguntar directament al `dns` | `cat /etc/resolv.conf`, `dig @203.0.113.53` |
| | 17 | `/etc/hosts` | Un nom que no passa pel DNS; `getent` mira on miren els programes | `getent hosts`, `/etc/hosts` |
| | 18 | Tipus de registres | A, CNAME i MX; `+short` | `dig web.example.com`, `dig MX example.com` |
| Casa i internet | 19 | Adreces privades | `10.`, `172.16.` i `192.168.` no surten a internet; la de casa i la del router a internet | `ip -br addr`, `ipcalc` |
| | 20 | NAT | Treiem la ruta de tornada: com a internet; el router canvia l’adreça d’origen; `tcpdump` al `server` veu el router | `nft add rule … masquerade`, `tcpdump` |
| | 21 | Obrir un port | Algú d’internet vol arribar al `laptop`: `dnat` al router | `nft add rule … dnat`, `nc` |
| | 22 | DHCP | El `laptop` demana una adreça: DISCOVER, OFFER, REQUEST i ACK; la concessió | `dhclient -v eth0`, `ip addr` |
| Aplicacions | 23 | HTTP amb `curl` | Petició i resposta: el mètode, la ruta, el codi i el cos | `curl -v www.example.com` |
| | 24 | Codis i capçaleres | 200, 404 i 301; `Host`, `Content-Type`, `Server` | `curl -I`, `curl -i` |
| | 25 | HTTP a la vista | Amb `tcpdump -A` es llegeix tot: per això HTTPS | `tcpdump -n -A port 80` |
| Tallafocs | 26 | Un tallafoc amb `nftables` | Una taula, una cadena i una regla al `server`; `drop` (timeout) i `reject` (refused) | `nft list ruleset`, `nft add rule` |
| | 27 | El tallafoc del router | La cadena `forward`: de casa cap a fora sí, de fora cap a casa només les respostes | `nft`, `ct state` |
| IPv6 | 28 | IPv6 | Adreces de 128 bits en hexadecimal; `fe80::` (enllaç local) i les globals; `ping -6` | `ip -6 addr`, `ping -6` |
| | 29 | IPv6 a la xarxa | Rutes IPv6, sense NAT: cada màquina té la seva adreça | `ip -6 route`, `traceroute -6` |
| Tancament | 30 | La xarxa de casa | La caixa del router de casa = router, switch, Wi-Fi, DHCP, DNS, NAT i tallafoc; les mateixes ordres a macOS i Windows (`ipconfig`, `netstat -rn`) | `etiqueta: exemple` |
| | 31 | Quan alguna cosa falla (repàs) | Per capes, de baix a dalt: tinc adreça? arribo al router? hi ha ruta? el nom es resol? el port respon? Amb errors capturats a les lliçons anteriors | repàs |

## Guia d’estil

Es manté la [guia d’SSH](../SSH/README.md#guia-destil) i el que la de
[Docker](../Docker/README.md#guia-destil) hi diu: un sol objectiu per vídeo, 3 a 5 passos
numerats amb la seva pantalla, ordres que s’escriuen, s’expliquen per parts (subratllat i
bafarada) i s’executen, cada canvi es comprova, els errors habituals són passos normals, cada
moment dura el que dura la frase i el resum té tres idees i una acció de pràctica. El que és
propi de Xarxes:

### 1. Estructura

- **Capçalera amb sintonia (4 s)** → la veu anuncia la lliçó amb la targeta encara a la
  pantalla → frase del punt de partida → passos → resum de tres idees (una per frase) → pràctica.
- **Pantalla de pas:** el mapa i les terminals s’esvaeixen i apareixen, centrats, «PAS N DE M»,
  el títol i una frase que diu què farem. La línia de dalt, amb la barra de progrés, no se’n va.
  Després el mapa i les terminals tornen tal com eren.

### 2. Pantalla

```text
 Xarxes: Lliçó 8 · Dues xarxes                       Pas 2 de 4  ▬▬▬ ▭▭▭ ─── ───
┌ LA XARXA ─────────────────────┐ ┌ ● ● ● [laptop] 192.168.10.10 ─────────────────┐
│ ┌ home 192.168.10.0/24 ─────┐ │ │ ermessenda@laptop:~$ ping -c 2 203.0.113.80   │
│ │  ● laptop  [eth0 .10]     │ │ │ 2 packets transmitted, 0 received, ▒100%▒…    │
│ └──────────┬────────────────┘ │ ├ ● ● ● [server] 203.0.113.80 ──────────────────┤
│  ● router [eth0 .1][eth1 .2]  │ │ root@server:~# tcpdump -n icmp                │
│ ┌──────────┴─ internet ─────┐ │ │ … ▒IP 192.168.10.10 > 203.0.113.80▒: ICMP echo │
│ │  ● dns          ● server ✕│ │ │                                               │
│ └───────────────────────────┘ │ │                                               │
│ ┌ TAULA DE RUTES  server ───┐ │ │                                               │
│ │ 203.0.113.0/24  dev eth0  │ │ │                                               │
└───────────────────────────────┘ └───────────────────────────────────────────────┘
                     (franja reservada als subtítols)
```

- **Dues zones**: a l’esquerra, **La xarxa** (el mapa); a la dreta, la **terminal**. Línia
  superior sense panell: «Xarxes: Lliçó N · Títol» a l’esquerra; a la dreta, «Pas N de M» i una
  **barra per passos**: un tros per pas, el del pas actual amb la vora encesa, i cada tros
  s’omple quan el pas s’acaba.
- **Subtítols** a la franja inferior, sempre visibles i mai tapats.

### 3. El mapa de la xarxa

- **Zones:** cada xarxa és una zona arrodonida del seu color, amb el nom i l’adreça de xarxa
  (`home 192.168.10.0/24` a dalt, `internet 203.0.113.0/24` a baix). La zona d’internet és
  grisa; la de casa, verda.
- **Màquines:** una targeta per màquina, en un lloc fix (el `laptop` a casa, el router entre les
  dues zones, el `dns` i el `server` a internet). Porta el nom, el color, què és, i **un port
  per interfície**: una pastilla a la vora de la targeta amb el nom i l’adreça, del color de la
  seva xarxa. El router en té dos, `eth0` a dalt i `eth1` a baix. La màquina on escrivim té la
  vora més gruixuda. Una insígnia a la cantonada diu ✔ (ha anat bé) o ✕ (hi ha un problema), i
  la frase curta del costat del nom pot canviar («no sap tornar»). Els ports que escolten
  (`:80 nginx`) són a la vora de baix.
- **Enllaços:** el cable surt del port de cada màquina i va al «cable» de la seva xarxa, del
  color de la xarxa.
- **Paquets:** un punt del color de la màquina que l’envia, amb una etiqueta («echo request»)
  i, a sota, l’origen i el destí (`192.168.10.10 → 203.0.113.80`). Fa el camí salt a salt i
  s’atura un moment a cada router. La resposta surt quan toca (`retard`). Un paquet que es
  perd s’atura amb una ✕ vermella allà on es perd.
- **Taula de rutes:** quan es mira `ip route`, la taula de la màquina apareix a sota del mapa,
  en dues columnes («per anar a», «envia-ho»), amb la fila que es fa servir en groc i la que és
  nova en verd.
- **Notes** en forma de pastilla, a sota de la zona d’internet («la resposta no sap on anar»),
  i un **apropament de càmera** quan la idea és en un sol lloc (les dues interfícies del router).

### 4. Terminals

- **Cada màquina té la seva terminal**, amb la barra del seu color: la pastilla amb el nom de la
  màquina i, al costat, les seves adreces. El prompt és el de bash a Ubuntu:
  `ermessenda@laptop:~$` al `laptop` i `root@server:~#` a la resta.
- **Dues terminals, una sobre l’altra**, quan la lliçó fa servir dues màquines alhora (`tcpdump`
  al `server` i `ping` al `laptop`). La que fem servir té la vora encesa; l’altra queda una mica
  apagada, però s’hi llegeix tot.
- **El ressaltat groc** marca el tros exacte de la sortida del qual parla la frase, amb una nota
  a sota («ve del laptop»).
- **Les sortides llargues** (`tcpdump`) es fan una mica més petites, fins a 16 px, abans de
  partir-se en dues línies.

### 5. Tema «Alba»

El primer tema clar de les sèries: fons gris molt clar (`#F3F5F9`), panells i terminals blancs,
text gairebé negre.

| Què | Color | Fons suau |
| --- | --- | --- |
| `laptop` | blau `#2563EB` | `#E6EEFE` |
| `router` | violeta `#7C3AED` | `#F0EAFE` |
| `dns` | blau verdós `#0E7490` | `#E0F2F6` |
| `server` | taronja `#EA580C` | `#FDEDE3` |
| xarxa `home` | verd `#15803D` | `#EAF6EE` |
| xarxa `internet` | gris blavós `#64748B` | `#EDF0F5` |
| Accent (pas actiu, subratllat, bafarades, barra) | magenta `#DB2777` | `#FCE7F1` |
| Ressaltat de la sortida | groc `#E5A50A` | `#FFF4CC` |
| Correcte / error | `#16A34A` / `#DC2626` | |

### 6. Capçalera

4 s. Tres màquines (`laptop`, `router`, `server`) entren una darrere l’altra, unides per dos
enllaços, i un paquet magenta hi fa l’anada i la tornada. Després entren «PÍNDOLES DE
XARXES», el número i el títol, que s’escriu amb un cursor de bloc. Sintonia original: Re major,
120 pulsacions, un *ping* de sonar a cada salt del paquet (amb eco), un baix que camina i un
arpegi de marimba que puja, i un acord obert al final. La veu anuncia la lliçó amb la targeta
encara a la pantalla. La miniatura de YouTube és el fotograma de la targeta completa.

### 7. Veu

Com a SSH: **en-US-AndrewMultilingualNeural**, català +5 %, anglès +0 % i 250 ms en cada canvi
d’idioma, **sense trossos catalans curts** («a», «i», «o», «el») entre dos termes anglesos.

- **Les adreces no es llegeixen mai:** es diuen pel que són («l’adreça del router», «la xarxa
  de casa») i surten a la pantalla.
- **`home` sempre entre `[[ ]]`** a la narració, perquè en català és una altra paraula.
- Sigles lletrejades a `formes_parlades`: «I P», «T C P», «U D P», «D N S», «I C M P», «T T L»;
  `eth0` és «[[eth]] zero».
- **Opcions de les ordres:** al text s’escriuen com es teclegen (`-n`, `-c`) i la veu les diu en
  català (`opcions_parlades: true`): «guionet ena».
- Vocabulari: en català adreça, màscara, xarxa, porta d’enllaç, taula de rutes, paquet, port,
  tallafoc; en anglès `ping`, `echo request`, `echo reply`, `default`, router.

## Vistes noves de `vistes.py`

| Vista | Lliçons | Estat |
| --- | --- | --- |
| Zones de xarxa amb nom i adreça de xarxa | totes | fet |
| Targetes de màquina amb un port per interfície a la vora (color de la xarxa) i insígnia ✔/✕ | totes | fet |
| Enllaços que surten del port de cada màquina cap al «cable» de la xarxa | totes | fet |
| Paquet que salta de màquina en màquina, amb etiqueta i origen → destí; ✕ si es perd | 4–10, 12–25 | fet |
| Taula de rutes amb fila ressaltada i fila nova | 6–10, 20 | fet |
| Barra de progrés per passos | totes | fet |
| Terminal de cada màquina (nom i adreces a la barra), partida en dues | totes | fet |
| Sortida que s’encongeix abans de partir-se (`tcpdump`) | 5, 8, 14, 20, 25 | fet |
| El paquet canvia l’origen en passar pel router (NAT): s’hi atura més, un anell groc i «NAT», i l’etiqueta es reescriu (`cap2`) | 20, 21 | fet |
| Ports a la targeta (`:80 nginx`, `:53`) i un paquet que hi entra o rebota (*refused*) | 11–14, 26 | fet |
| Entrada a la màquina (`entra`): `docker compose exec` des de la terminal de l’ordinador | totes | fet |
| Part comuna de les adreces d’una xarxa ressaltada (`comu`) | 0 | fet |
| Editor de text al lloc de la terminal (`editor`): pestanya amb el nom, números de línia, línies ressaltades i nota; es desplaça si el fitxer no hi cap | 1, 15, 18 | fet |
| Capçaleres del paquet obertes en capes (Ethernet, IP, TCP/UDP, dades) | 5, 25 | per fer |
| Diagrama de seqüència a tota la pantalla (`sequencia`): una línia per màquina i fletxes que surten amb la narració; una o dues parts | 13, 14, 16, 22 | fet |
| Taula a tota la pantalla (`quadre`): les màscares, amb el càlcul; també els rangs privats, el paquet abans i després del NAT, i els tipus de registre | 3, 18–21 | fet |
| Màscara en binari: 32 bits partits en xarxa i màquina | 3, 19 | per fer |
| Comptador de `ttl` al paquet, que mor al router | 9 | per fer |
| Difusió (`difusio`, a `paquets`): ones que omplen la zona de la xarxa | 22 | fet |
| Adreça d’una màquina que canvia (`ip`, al mapa i a la barra de la terminal) | 22 | fet |
| Taula del NAT a sota del mapa (`taula` amb `titol` i `cap`) | 20 | fet |
| Mur del tallafoc que talla el cable de la màquina (`mur`), amb la regla al costat | 26, 27 | fet |
| Adreces IPv6 llargues a les pastilles (`ipv6`), al mapa i a la barra de la terminal | 28, 29 | fet |
| La caixa del router de casa amb les seves funcions (`rajoles`) | 30 | fet |
| Escala de cinc preguntes per al repàs (`quadre`) | 31 | fet |

## Reptes de producció

1. ~~**Estat del laboratori per lliçó**~~ (fet: [recursos/estat.sh](recursos/estat.sh)).
2. ~~**DHCP dins de Docker**~~ (fet, lliçó 22): es buida `eth0` del `laptop` i se’n demana una
   al `dnsmasq` del router amb `dhclient`. Amb una concessió guardada, `dhclient` només fa
   REQUEST i ACK: per això `estat.sh` l’esborra.
3. ~~**IPv6**~~ (fet, lliçons 28 i 29): Docker 20.10 necessita `enable_ipv6` a les xarxes, i
   apaga IPv6 dins dels contenidors; `compose.ipv6.yaml` ho activa només per a aquestes dues
   lliçons, perquè les sortides d’`ip addr` de la resta no canviïn.
4. **Font de codi:** JetBrains Mono no és instal·lada en aquest ordinador i el tema fa servir
   SF Mono, com a SSH.

## Fonts del contingut

- Pàgines de manual d’`ip`, `ip-route`, `ping`, `tcpdump`, `traceroute`, `ss`, `nc`, `dig`,
  `nft` i `dhclient` (Ubuntu 24.04)
- [RFC 1918](https://www.rfc-editor.org/rfc/rfc1918) (adreces privades),
  [RFC 5737](https://www.rfc-editor.org/rfc/rfc5737) (adreces de documentació)
- [Wiki de nftables](https://wiki.nftables.org/)
- [Xarxes de Docker Compose](https://docs.docker.com/compose/how-tos/networking/)
