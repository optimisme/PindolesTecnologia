# Guia d’estil i producció dels vídeos de Terminal

Per fer o refer una lliçó amb l’estil de l’Ona i en Pau, pren com a referència
el [pilot 09 · Espais i cometes](09-espais-cometes/pilot/README.md).
L’objectiu és que l’alumne pugui **predir què farà l’ordre i explicar per què**.
La prioritat és una conversa natural en català, també quan a la pantalla hi ha anglès.

El pilot és una versió independent. La sèrie publicada conserva el tema Grafit,
la veu d’Azure i el motor descrit al [README de Terminal](README.md).
Les ordres habituals de producció de la sèrie generen aquell format.
Per reproduir el pilot, fes servir les eines d’aquesta guia.

## Referències ràpides

Si els fitxers generats són al disc, mira primer la comparativa i escolta la veu sola.
Els camins següents són relatius a `Terminal/`. Els mitjans no es desen a Git.

| Fitxer local | Què cal observar |
| --- | --- |
| `09-espais-cometes/pilot/output/comparativa.mp4` | 40 segons. Cap al segon 20 comença el diàleg nou. |
| `output/09-espais-cometes-pilot.mp4` | 2 min 09 s. El mateix exemple connecta l’explicació, l’error i el repte. |
| `09-espais-cometes/pilot/output/dialeg.wav` | Ritme, pronunciació, pauses i contrast entre els dos personatges. |
| `09-espais-cometes/pilot/build/fotos.jpg` | Full de contacte per revisar composició i llegibilitat. |

## Del contingut al guió

1. Llegeix el `llico.yaml` de la lliçó, l’estat inicial, les sortides comprovades,
   la pràctica i la lliçó següent. Identifica què ha de saber fer l’alumne al final.
2. Dona a l’Ona una tasca concreta. Tria noms curts que tinguin sentit per a la
   tasca. Al pilot, `Fotos Roma` conté precisament l’espai que volem explicar.
   Les postals presenten els noms de les carpetes. Cada tema pot tenir la seva pròpia situació.
3. Ensenya l’ordre abans d’executar-la. En Pau fa una pregunta breu. Deixa temps
   per pensar, sense avançar la solució amb el títol, els colors, el so o els subtítols.
4. Mostra el resultat i aïlla la causa. Canvia una sola cosa i repeteix la prova.
   Al pilot, `mkdir Fotos Roma` rep dos noms i `mkdir "Fotos Roma"` en rep un.
   L’espai continua al mateix lloc. El que canvia és com s’interpreta.
5. Fes que l’Ona expliqui la regla amb paraules seves o l’apliqui a una altra
   ordre. Acaba amb una situació nova, una pausa i la solució raonada.

**Ritme del pilot.** Al segon 10 es fa la primera predicció, al 17 apareixen les
dues carpetes, al 20 s’assenyala l’espai i al 34 es repeteix la prova. Després
venen `cd`, Tab i les variables. El repte comença a 1:47. Adapta la durada al
contingut. Si hi ha massa conceptes, divideix-los en blocs i conserva el temps de lectura.

**Exemple per a [10 · Comodins](10-comodins/llico.yaml).** Mostra `echo *` i
els noms de la carpeta. L’Ona pregunta «Sortirà un asterisc o sortiran els noms?».
Després de la pausa, transforma visualment l’asterisc en els arguments abans
que actuï `echo`. En Pau explica que l’intèrpret ha fet la substitució. Mantén
`My Docs` com una sola peça si parteixes de l’estat original de la lliçó 10.
El pilot 09 usa una carpeta de prova independent i no ha canviat aquest estat.

## Direcció de les veus

- **Ona** (`ona`) prova, dubta, s’equivoca i descobreix. També resol problemes.
- **Pau** (`pau`) pregunta, dona una pista i posa nom al que acabem de veure.
  Evita fer-li llegir encapçalaments o enumerar passos que ja es veuen.
- Escriu català oral, frases curtes i una intenció per intervenció. Mantén
  les ordres, opcions, camins i errors literals a la pantalla. Explica’n el
  significat en català. Davant de `bash: cd: too many arguments`, en Pau diu
  «El missatge diu que hi ha massa arguments».
- Mantén la mateixa veu i la fonetització catalana durant tota la frase.
  Si cal dir un símbol, digues «barra invertida», «asterisc» o «guionet ela».
  Evita els salts d’idioma, les etiquetes SSML i les marques `[[...]]` del motor antic.
  Si una paraula sona estranya, reformula la frase o ajusta només el text parlat.

El [guió del pilot](09-espais-cometes/pilot/guio.json) conté 33 intervencions.
Cada fila té un identificador únic i estable, veu, velocitat de síntesi, pausa
posterior en segons i text visible. El sisè camp opcional substitueix el text
que es pronuncia. Exemple de format amb una fila real i una d’il·lustrativa.

```json
[
  ["tria", "pau", 0.95, 1.9, "Una, o dues?"],
  ["tecla", "ona", 1.02, 0.25, "I si premo Tab?", "I si premo el tabulador?"]
]
```

Comença amb velocitat `1.0`. Al pilot varia entre `0.95` i `1.05`.
Les pauses normals solen durar de 0,2 a 0,5 s. Les tres pauses per respondre
duren 1,9, 2,4 i 3,3 s. Escolta cada pregunta amb la resposta següent.

## Com s’ha produït el so

1. [veu.py](09-espais-cometes/pilot/veu.py) descarrega a `build/` el model
   [StyleTTS2 del BSC](https://huggingface.co/BSC-LT/styletts2-catalan-multispeaker)
   en la [distribució ONNX de Phoonnx](https://huggingface.co/Phoonnx/styletts2-ca-bsc_lt-espeak).
   Són `model.onnx`, `config.json`, `ona.bin` i `pau.bin`. eSpeak NG transforma el
   català en fonemes amb accents i puntuació. ONNX Runtime genera la veu a la CPU.
   Cada presa és un WAV mono a 24 kHz. El procés funciona sense claus d’Azure.
2. La memòria cau distingeix identificador, veu, velocitat i fonemes. Canviar
   només la pausa reutilitza el WAV. Si canvies el model o els perfils, fes
   servir una memòria cau nova perquè la signatura no inclou aquests fitxers.
3. [so.py](09-espais-cometes/pilot/so.py) aplica amb Praat les corbes d’entonació
   de `curves`. Els valors són semitons distribuïts al llarg de la presa.
   Escolta primer la frase sense intervenció. Ajusta només els accents que ho
   necessitin. A «Una, o dues?» la veu puja a la primera opció i cau a la segona.
   Les pauses internes de `pauses` indiquen posició i durada en segons. El codi
   retalla la cua per compensar el silenci afegit. Comprova que no talli cap so.
4. Després del retoc de velocitat, el filtratge i l’ajust de nivell, es calculen
   els inicis i finals reals a `build/pla.json`. La pista `output/dialeg.wav`
   permet escoltar la interpretació abans dels efectes. El tecleig, els avisos
   i les notes breus es generen amb NumPy i SciPy i es mesclen a `build/mix.wav`.
   Reserva els sons per a accions concretes i deixa les veus en primer pla.

## Dibuix, moviment i subtítols

[pilot.cjs](09-espais-cometes/pilot/pilot.cjs) dibuixa cada fotograma amb
Node.js i Canvas. El vídeo és de 1920 × 1080 a 30 fps. Les il·lustracions
són formes vectorials dibuixades amb codi. La marca, els personatges i els
colors donen continuïtat entre lliçons.

| Element | Tractament del pilot |
| --- | --- |
| Fons | Paper `#FFF9EB`, quadrícula fina cada 54 px i tinta `#16203B`. |
| Jerarquia | Capçalera de sèrie i número, títol breu, ordre central, resultat i franja inferior de diàleg. |
| Tipografia | Arial Black per als títols, Menlo per al codi i Avenir Next per al diàleg. Comença amb 82, 85 i 46 px respectivament. |
| Terminal | Fons tinta, indicador `$` blau clar, ordre verd menta `#79EFC6` i arguments blancs. Distingeix què es tecleja de la sortida. |
| Atenció | Groc `#FFCC40` per al detall actiu, blau `#254DDC` per a fletxes i claus, corall `#FF704E` amb una creu per als errors. |
| Diàleg | Retrat i nom de qui parla, text d’una o dues línies i espai per llegir-lo. El vídeo porta subtítols integrats. També es genera un SRT separat. |

Fes que el moviment expliqui la causa. Si dos arguments generen dues carpetes,
connecta cada argument amb la seva carpeta. Empra `terminal()`, `bracket()`,
`label()`, `tick()` i `timer()` segons el cas. Recalcula els índexs de `focus`
quan canviï l’ordre. Un espai ressaltat és una ajuda visual, no un símbol per copiar.
Sincronitza les escenes amb `S.nomDeLaIntervencio` i els finals de `clips`.

## Reproduir el pilot en macOS

Des de l’arrel del repositori, amb Python 3.12, Node.js, npm, curl, FFmpeg i
les tres fonts anteriors. Si l’entorn ja està preparat, salta les tres ordres
d’instal·lació. La primera síntesi descarrega uns 545 MiB de model.

```sh
cd Terminal/09-espais-cometes/pilot
python3.12 -m venv build/venv
build/venv/bin/python -m pip install -r requirements.txt
npm install --prefix build @napi-rs/canvas@1.2.1

build/venv/bin/python veu.py
build/venv/bin/python so.py
node pilot.cjs fotos
node pilot.cjs 22 39.5 124
node pilot.cjs video
```

Les xifres seleccionen fotogrames en segons i generen `build/frame*.png`.
La darrera ordre escriu `Terminal/output/09-espais-cometes-pilot.mp4`.
FFmpeg codifica H.264, CRF 16, YUV 4:2:0 i AAC estèreo a 48 kHz i 192 kb/s.
La normalització apunta a −16 LUFS i −1,6 dBTP. Per regenerar la comparativa,
executa `sh compara.sh` amb el vídeo original disponible.

## Adaptar-lo a una altra lliçó

**Canviar només el JSON és insuficient.** Les marques de temps, les escenes,
els efectes i alguns noms de fitxer estan lligats a la lliçó 09.

1. Treballa dins de la carpeta de la nova lliçó. Conserva a part l’original i
   el pilot 09. Reutilitza les dependències i els quatre fitxers del model
   mitjançant enllaços locals o una ubicació comuna. Cada lliçó necessita el
   seu propi espai per a preses, plans, mescles i resultats.
2. Escriu el guió nou. A `so.py`, revisa les claus de `curves`, `pauses`,
   `speed`, els accessos a `S`, els temporitzadors i el nom de l’SRT.
   Comença amb la veu sola i afegeix els efectes un cop fixat el ritme.
3. A `pilot.cjs`, adapta la capçalera, les escenes de `frame()`, les ordres,
   els temps de `fotos`, les metadades i la destinació de `render()`.
   El camí final del pilot està escrit directament al codi i es reemplaça en renderitzar.
   Si fas una comparativa, canvia també els camins i els talls de `compara.sh`.
4. Per iterar, si només canvia el dibuix, regenera els fotogrames afectats.
   Si canvia la interpretació a `so.py`, torna a executar aquest pas i els visuals.
   Si canvia el guió, comença per `veu.py`. Reutilitza les preses vàlides.

### Revisió abans del lliurament

- [ ] Reprodueix les ordres en un entorn de prova. Verifica directori inicial,
      noms, sortides, errors i versió de l’intèrpret. Bash 3.2 i Bash 5.2 poden
      donar missatges diferents. Amb Tab, comprova les coincidències disponibles.
- [ ] Escolta el diàleg seguit. Revisa accents, símbols, finals de frase,
      canvis de torn i pauses per pensar. Escolta també la mescla de l’MP4.
- [ ] Mira el full de contacte i revisa els canvis d’escena a mida de mòbil.
      L’ordre ha de ser copiable i la resposta ha d’arribar després de la pausa.
- [ ] Comprova que l’MP4 i l’SRT corresponen a la lliçó nova, que la imatge
      i el so acaben junts i que els originals es conserven.
