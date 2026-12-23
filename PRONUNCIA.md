# Pronúncia de les paraules difícils

Com diuen les paraules angleses l’Ona i en Pau, les veus catalanes locals dels vídeos en diàleg.
Les paraules surten de la narració de les 348 lliçons de les nou sèries, i es trien d’oïda.

- [Terminal/eines/lexic.yaml](Terminal/eines/lexic.yaml): els fonemes de cada paraula triada. És el que fa
  servir el motor.
- [Terminal/eines/pronuncia.txt](Terminal/eines/pronuncia.txt): les opcions de les paraules per triar (ara, cap). La
  pàgina per escoltar-les, `output/pronuncia.html`, es fa amb:

```bash
Terminal/eines/build/veu/venv/bin/python Terminal/eines/tria_pronuncia.py
```

La hac anglesa és muda, com la catalana. El model no sap fer la jota castellana, i ni afegir-l’hi ni dir la
paraula amb una veu castellana sonava bé.

## Triades

| Paraula | Es diu |
| --- | --- |
| echo | eco |
| server | sérver |
| commit | còmit |
| commits | còmits |
| docker | dòker |
| branch | brantx |
| reports | réports |
| shell | xel |
| bash | baix |
| router | rúter |
| routers | rúters |
| sql | essa-cu-ela |
| mysql | mai-essa-cu-ela |
| sqlite | essa-cu-ela-lait |
| postgresql | postgres |
| host | ost |
| hosts | osts |
| localhost | lòcal-ost |
| hash | aix |
| hashos | aixos |
| github | jit-ab |
| git | jit |
| laptop | portàtil |
| main | main |
| python | pàiton |
| java | java |
| javascript | javascrípt |
| linux | línux |
| macos | mac-o-essa |
| sudo | sudo |
| root | rut |
| nginx | ènjinecs |
| compose | compòus |
| null | nul |
| json | jéison |
| yaml | iàmel |
| curl | curl |
| rebase | ribéis |
| merge | mertx |
| update | apdéit |
| path | paz |
| zsh | zeta-xel |
| apt | a-pe-te |
| mkdir | ema-ca-dir |
| rmdir | erra-ema-dir |
| chmod | ce-hac-mod |
| chown | ce-hac-oun |
| id | i-de |
| push | puix |
| pull | pul |
| fetch | fetx |
| reset | réset |
| revert | rivert |
| stash | staix |
| switch | suitx |
| restore | restor |
| origin | òrijin |
| staged | esteidjd |
| upstream | àpstrim |
| blame | bleim |
| bisect | baiséct |
| squash | escuòix |
| fast-forward | fast-fóruard |
| reflog | ríflog |
| gitignore | jit-ignor |
| readme | rídmi |
| clone | clon |
| dockerfile | dòkerfail |
| build | bild |
| run | ran |
| up | ap |
| bind | baind |
| mount | maunt |
| alpine | alpàin |
| latest | léitest |
| slim | slim |
| digest | dàidjest |
| prune | prun |
| entrypoint | entri-pòint |
| override | óverraid |
| network | nètuerk |
| adminer | àdminer |
| find | faind |
| tail | teil |
| touch | tatx |
| sleep | eslip |
| kill | quil |
| alias | àlies |
| powershell | pàuer-xel |
| homebrew | òm-bru |
| backup | bàcap |
| tar | tar (amb erra) |
| exit | èxit |
| source | sours |
| span | espan |
| label | léibol |
| link | linc |
| header | èder |
| footer | fúter |
| title | tàitel |
| hover | òver |
| padding | pàding |
| display | displéi |
| width | uiz |
| height | eit |
| where | uer |
| join | join |
| insert | ínsert |
| delete | dilít |
| create | criéit |
| table | téibel |
| unique | iuníc |
| default | difòlt |
| group by | grup-bai |
| order by | órder-bai |
| having | àving |
| count | caunt |
| view | viu |
| explain | expléin |
| books | bucs |
| loans | louns |
| dig | dig (ge de guerra) |
| traceroute | treis-rut |
| tcpdump | te-ce-pe-damp |
| wi-fi | uifi |
| refused | rifiúsd |
| request | ricuést |
| known_hosts | noun-òsts |
| authorized_keys | auto[ɾ]éisd-quis |
| hostname | òst-neim |
| config | cónfig |
| login | lòguin |
| ssh-agent | éidjent |
| observer | obsèrver |
| singleton | sínguelton |
| strategy | estràtedji |
| factory | fàctori |
| builder | bílder |
| decorator | decoréitor |
| adapter | adàpter |
| iterator | iteréitor |
| composite | còmposit |
| mutex | miútex |
| pool | pul |
| head | èd |

«agent» només es diu «éidjent» a `ssh-agent`: en la resta de casos és la paraula catalana.

## No cal fer-hi res

Llegides en català ja s’acosten prou a com les diem:

- **Paraules:** abort, add, body, control, diff, div, docs, drop, exec, flask, flex, fork, from, grep, grid,
  input, left, log, logs, margin, nano, ping, prompt, script, select, sort, status, strong, tab, tag, Ubuntu,
  web, Windows, zip.
- **Sigles, que la veu ja lletreja sola en català:** cd, cp, CSS, CSV, DHCP, DNS, HTML, HTTP, HTTPS, IP, ln, ls, mv,
  npm, PDF, ps, psql, pwd, rm, sh, SSH, SVG, TCP, WSL.
- **Sigles que es llegeixen com una paraula:** DOM, NAT.

«mv», «SVG» i «CSV» surten amb «ve baixa».

## Normes generals (proposta)

1. **Missatges d’error i sortides en anglès** («permission denied», «not found»): es veuen a la pantalla, i la
   veu diu què volen dir en català.
2. **Ordres llargues** (`git commit -m`, `INSERT INTO books`): la veu en diu la paraula clau, no tota la línia.
3. **Noms de fitxers, taules i exemples** (`book-club`, `plan.txt`, «Neuromancer»): es veuen, i la veu en diu «el
   fitxer», «la taula» o «el llibre». Si cal dir-los, es decideixen en fer la lliçó.
4. **Signes:** `.` és «punt», `/` és «barra», `-` és «guionet» i `--` és «doble guionet», com fins ara.
