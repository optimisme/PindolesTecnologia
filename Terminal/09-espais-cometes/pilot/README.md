# Terminal 09 · Espais i cometes

Pilot independent de la [lliçó original](../llico.yaml). El vídeo complet es desa a
`Terminal/output/09-espais-cometes-pilot.mp4`. La carpeta `output/` d'aquest pilot
conté la comparativa, la pista de diàleg sense efectes i els subtítols SRT.
El vídeo ja porta el diàleg en pantalla, de manera que no cal activar l'SRT.

## Com funciona

L'Ona vol desar les fotos d'un viatge. Abans que premi retorn, en Pau convida
l'alumne a predir quantes carpetes es crearan. Al final cal transferir el que
s'ha après a dos noms amb espais. La marca groga assenyala un espai normal.

L'exemple representa Bash 5.2, com la lliçó de la sèrie. Per repetir-lo, comença
en un directori buit cada vegada que es reinicia la demostració. Així `Fot`
només té una coincidència quan es prem Tab. El missatge de `cd` pot variar en
altres versions. El valor de `$USER` correspon al compte d'exemple `ona`.

Les dues veus de [StyleTTS2 del BSC](https://huggingface.co/BSC-LT/styletts2-catalan-multispeaker)
s'executen localment amb el [model ONNX de Phoonnx](https://huggingface.co/Phoonnx/styletts2-ca-bsc_lt-espeak).
Les ordres es llegeixen a la pantalla i les veus expliquen què fan en català.
El guió, a `guio.json`, indica per a cada intervenció l'identificador, la veu,
la velocitat, la pausa posterior i el text. Es pot afegir un sisè camp de
pronunciació per mantenir els subtítols intactes. Les pauses de `so.py` que
cauen dins d'una frase i els efectes de tecleig s'han ajustat a aquestes preses.
Si es canvia una frase cal revisar-ne la sincronització.

## Regeneració en macOS

Des d'aquesta carpeta, amb Python 3.12, Node.js, npm, FFmpeg i les fonts
Avenir Next, Arial Black i Menlo. La primera síntesi descarrega el model i els
perfils de veu a `build/`. El procés no necessita cap clau.

```sh
python3.12 -m venv build/venv
build/venv/bin/python -m pip install -r requirements.txt
npm install --prefix build @napi-rs/canvas@1.2.1
build/venv/bin/python veu.py
build/venv/bin/python so.py
node pilot.cjs fotos
node pilot.cjs video
sh compara.sh
```

El full de contacte es desa a `build/fotos.jpg`. Per fer la comparativa
també cal tenir el vídeo original a `Terminal/output/09-espais-cometes.mp4`.
Els fitxers audiovisuals i la memòria cau queden fora de Git.
