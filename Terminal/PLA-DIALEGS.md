# Pla de la sèrie de Terminal en diàleg

Pla aprovat el 23 de desembre de 2026. Les 36 lliçons actuals passen a ser 47 vídeos, amb un concepte cadascun.
Els 47 vídeos ja tenen veu, i substitueixen els 36 d’abans a YouTube i a la web. Els guions nous són a [dialegs/](dialegs).

**Com és cada vídeo:** benvinguda i música, «Què aprendràs», una situació concreta, la idea pas a pas, una regla
que l’alumne pot aplicar tot sol i un resum curt. S’entén sense haver-ne vist cap altre.

**Personatges:** l’Ona aprèn i prova; en Pau pregunta i dona pistes. La Berta i en Nil hi entren quan cal algú altre
de veritat, i la Shell, quan el que s’ha d’entendre és què fa ella amb l’ordre abans d’executar-la.

La columna **Ve de** és la lliçó actual d’on surt el contingut.

## 1. Primers passos

| Núm. | Vídeo | En acabar, l’alumne sap… | Personatges | Exemple | Ve de |
| --- | --- | --- | --- | --- | --- |
| 1 | Què és la terminal | Distingir la terminal, la shell i les ordres | Ona, Pau, Shell | L’Ona pregunta quin dia és amb `date` | 00 |
| 2 | Obrir la terminal a macOS | Obrir-la i reconèixer el prompt | Ona, Pau | L’Ona estrena un Mac | 01 |
| 3 | Obrir la terminal a Linux | Obrir-la i reconèixer el prompt | Ona, Pau | En Pau li deixa un portàtil amb Ubuntu | 01 |
| 4 | Obrir la terminal a Windows | Instal·lar WSL i obrir-hi Ubuntu | Ona, Pau | L’Ona té Windows a la feina | 01 |
| 5 | Anatomia d’una ordre | Separar ordre, opcions i arguments | Ona, Pau | `echo Hello`, `date -u` | 02 |
| 6 | Demanar ajuda | Trobar què fa una opció amb `--help` i `man` | Ona, Pau | Què vol dir la `-n` de `cat`? | 13 |
| 7 | Com es llegeix un error | Saber qui es queixa, de què i per què | Ona, Pau, Shell | `command not found` i `No such file or directory` | 35 |

## 2. Moure’s

| Núm. | Vídeo | En acabar, l’alumne sap… | Personatges | Exemple | Ve de |
| --- | --- | --- | --- | --- | --- |
| 8 | On soc i què hi ha | Fer servir `pwd` i `ls`, també amb `-l` i `-a` | Ona, Pau | L’Ona busca la carpeta `trip` | 03 |
| 9 | Entrar i sortir | Entrar en una carpeta i pujar amb `cd ..` | Ona, Pau | De `trip` a `photos`, i enrere | 04 |
| 10 | Rutes absolutes i relatives | Triar entre `/home/ona/trip`, `../photos` i `~` | Ona, Pau | Tots dos van a `photos` des de llocs diferents | 04 |
| 11 | La tecla Tab | Completar noms i veure les opcions | Ona, Pau | Un nom molt llarg que ningú vol escriure | 05 |
| 12 | L’historial | Recuperar i cercar ordres amb ↑ i Ctrl+R | Ona, Pau | Aquella ordre que va funcionar ahir | 05 |

## 3. Fitxers

| Núm. | Vídeo | En acabar, l’alumne sap… | Personatges | Exemple | Ve de |
| --- | --- | --- | --- | --- | --- |
| 13 | Crear carpetes i fitxers | Fer servir `mkdir`, `mkdir -p` i `touch` | Ona, Pau | Preparar les carpetes d’un viatge | 06 |
| 14 | Copiar i moure | Triar entre `cp`, `cp -r` i `mv`, i canviar noms | Ona, Pau | Una còpia del pla abans de tocar-lo | 07 |
| 15 | Esborrar | Fer servir `rm`, `rm -r` i `rm -i`, sabent que no hi ha paperera | Ona, Pau | Fotos repetides | 08 |
| 16 | Espais i cometes | Saber quants arguments rep una ordre | Ona, Pau, Shell | `mkdir My Trip` crea dues carpetes | 09 |
| 17 | Comodins | Triar fitxers amb `*` i `?`, i saber que els expandeix la shell | Ona, Pau, Shell | Els fitxers `.txt` de `reports` | 10 |
| 18 | Llegir fitxers | Triar entre `cat`, `head`, `tail` i `less` | Ona, Pau | Un fitxer curt i un de molt llarg | 11 |
| 19 | Editar amb nano | Obrir, escriure, desar i sortir | Ona, Pau | Afegir un hotel al pla | 12 |
| 20 | Enllaços | Crear un enllaç amb `ln -s` i saber què passa si l’original es mou | Ona, Pau | Una drecera cap a `plan.txt` | 21 |

## 4. Combinar ordres

| Núm. | Vídeo | En acabar, l’alumne sap… | Personatges | Exemple | Ve de |
| --- | --- | --- | --- | --- | --- |
| 21 | Desar la sortida | Triar entre `>`, que substitueix, i `>>`, que afegeix | Ona, Pau | La llista de la maleta | 14 |
| 22 | Desar els errors | Separar els errors amb `2>` i `/dev/null` | Ona, Pau | El fitxer és buit i l’error surt a la pantalla | 14 |
| 23 | La canonada | Passar la sortida d’una ordre a una altra amb <code>&#124;</code> | Ona, Pau | Quantes fotos hi ha, amb `ls` i `wc -l` | 15 |
| 24 | Ordenar i comptar | Combinar `sort`, `uniq -c` i `head` | Ona, Pau | La pàgina més visitada | 15 |

## 5. Cercar i transformar

| Núm. | Vídeo | En acabar, l’alumne sap… | Personatges | Exemple | Ve de |
| --- | --- | --- | --- | --- | --- |
| 25 | Cercar dins dels fitxers | Fer servir `grep` amb `-i`, `-n`, `-v` i `-r` | Ona, Pau | Els errors d’un registre | 16 |
| 26 | Cercar fitxers | Fer servir `find` per nom, tipus i data | Ona, Pau | On he desat el pla? | 17 |
| 27 | Triar columnes | Quedar-se una part de cada línia amb `cut` | Ona, Pau | Només els noms d’una llista | 18 |
| 28 | Substituir text | Canviar text amb `sed`, i caràcters amb `tr` | Ona, Pau | Han canviat d’hotel | 18 |

## 6. Usuaris i permisos

| Núm. | Vídeo | En acabar, l’alumne sap… | Personatges | Exemple | Ve de |
| --- | --- | --- | --- | --- | --- |
| 29 | Permisos (**fet**) | Llegir `-rw-r-----` i canviar-lo amb `chmod` | Ona, Berta, Nil | El pla de viatge compartit | 19 |
| 30 | Permisos d’una carpeta (**guió fet**) | Què volen dir *read*, *write* i *execute* en una carpeta | Ona, Berta, Nil | La carpeta de fotos | 19 |
| 31 | Permisos amb números | Llegir i escriure `644`, `600` i `755` | Ona, Pau | D’on surt el sis? | 20 |
| 32 | sudo | Quan cal `sudo`, quan no, i de qui són els fitxers que crea | Ona, Pau | Crear una carpeta a `/opt` | 22 |

## 7. Instal·lar i comprimir

| Núm. | Vídeo | En acabar, l’alumne sap… | Personatges | Exemple | Ve de |
| --- | --- | --- | --- | --- | --- |
| 33 | Instal·lar programes | Instal·lar i treure programes amb `apt` o `brew` | Ona, Pau | `tree` no hi és | 32 |
| 34 | Comprimir | Empaquetar i desempaquetar amb `tar` i `zip` | Ona, Nil | L’Ona envia les fotos a en Nil | 33 |

## 8. Processos

| Núm. | Vídeo | En acabar, l’alumne sap… | Personatges | Exemple | Ve de |
| --- | --- | --- | --- | --- | --- |
| 35 | Aturar una ordre | Fer servir Ctrl+C, i no confondre’l amb Ctrl+Z | Ona, Pau | Una ordre que no acaba mai | 23 |
| 36 | Veure i acabar processos | Trobar un procés amb `ps` i acabar-lo amb `kill` | Ona, Pau | Un programa que s’ha penjat | 23 |
| 37 | Segon pla | Continuar treballant amb `&`, `jobs` i `fg` | Ona, Pau | Una còpia llarga mentre fem una altra cosa | 24 |

## 9. Scripts

| Núm. | Vídeo | En acabar, l’alumne sap… | Personatges | Exemple | Ve de |
| --- | --- | --- | --- | --- | --- |
| 38 | Encadenar ordres | Triar entre `&&`, <code>&#124;&#124;</code> i `;` | Ona, Pau | Entrar en una carpeta només si existeix | 25 |
| 39 | Variables | Crear, llegir i exportar una variable | Ona, Pau, Shell | `$HOME` i una de pròpia | 26 |
| 40 | On troba les ordres | Què és `PATH` i com s’hi afegeix una carpeta | Ona, Pau, Shell | Per què cal `./` davant del nom? | 26 |
| 41 | Configurar la shell | Guardar un àlies a `~/.bashrc` | Ona, Pau | Una drecera que desapareix en tancar | 27 |
| 42 | El primer script | Escriure un script amb arguments i executar-lo | Ona, Pau | Un programa que saluda | 28 |
| 43 | Condicions | Decidir amb `if` si un fitxer hi és | Ona, Pau | Ja hi ha còpia? | 29 |
| 44 | Bucles | Repetir una ordre per a cada fitxer amb `for` | Ona, Pau | Una còpia de cada document | 29 |

## 10. Xarxa i sistemes

| Núm. | Vídeo | En acabar, l’alumne sap… | Personatges | Exemple | Ve de |
| --- | --- | --- | --- | --- | --- |
| 45 | La xarxa des de la terminal | Comprovar una connexió amb `ping` i baixar amb `curl` | Ona, Berta | El web no va, o no va la xarxa? | 30 |
| 46 | Entrar en un altre ordinador | Entrar amb `ssh` i copiar un fitxer amb `scp` | Ona, Berta | El servidor de la Berta | 31 |
| 47 | Tres sistemes | Què canvia entre Linux, macOS i WSL | Ona, Pau, Nil | Cadascú obre la carpeta al seu ordinador | 34 |

## Què surt de la sèrie, o s’hi redueix

- **Enllaços durs** (21): poc útils per començar. El vídeo 20 només explica els simbòlics.
- **Claus d’SSH** (31): tenen lloc a la sèrie de SSH. El vídeo 46 hi envia.
- **Repàs final** (35): els errors s’expliquen al vídeo 7 i on apareixen.
- **`vim`** (12) i **`type` i `which`** (13): el primer surt; els altres dos passen al vídeo 40.

## Ordre de producció i crèdits

«Permisos», sencer, són uns 1.350 crèdits a meitat de preu. En queden uns 36.800, i la meitat de preu s’acaba el
31 de desembre de 2026.

1. **Blocs 1 a 4**, que són la base: 24 vídeos, uns 32.400 crèdits.
2. **Permisos d’una carpeta** (30), uns 540, amb el guió ja escrit.
3. **La resta**, 21 vídeos i uns 28.000 crèdits, quan es renovin el 23 de gener de 2027. Sense l’oferta, el doble.

## Decisions pendents

- **Els vídeos actuals:** si es retiren quan surti la versió nova, o es conserven tots dos.
