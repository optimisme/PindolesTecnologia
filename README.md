# Píndoles de Tecnologia

Vídeos educatius curts en català per publicar a YouTube. Cada sèrie té les lliçons
escrites com a dades, unes eines que en comproven el contingut i un motor comú
que en produeix la veu, les animacions i els subtítols.

| Sèrie | Estat |
| --- | --- |
| [Git](Git/README.md) | 38 lliçons produïdes amb veu (0 a 37) |
| [Docker](Docker/README.md) | 34 lliçons, de la 0 a la 33, produïdes amb veu |
| [Terminal](Terminal/README.md) | 36 lliçons, de la 0 a la 35, produïdes amb veu |
| [Web](Desenvolupament%20Web/README.md) | 72 lliçons d’HTML, CSS i JavaScript, de la 0 a la 71, produïdes amb veu |
| [SQL](SQL/README.md) | Pla de 61 lliçons: SQL amb SQLite i blocs de MySQL i PostgreSQL; de la 0 a la 60 produïdes (la 3 amb veu, les altres sense) |
| [SSH](SSH/README.md) | Pla de 36 lliçons: connexió, claus i protecció del servidor en un laboratori de Docker; 0 a 35 produïdes amb veu |
| [Xarxes](Xarxes/README.md) | Pla de 32 lliçons: adreces, rutes, DNS, NAT i tallafocs en un laboratori de Docker amb dues xarxes; de la 0 a la 31 produïdes amb veu |

## Guia d’estil comuna

Cada sèrie té la seva guia d’estil al seu README, a partir de la de
[Docker](Docker/README.md#guia-destil). Això val per a totes:

- **Opcions de les ordres:** al text de la lliçó s’escriuen com es teclegen (`-v`, `-C`,
  `--build`, `-name`), i així surten als subtítols i a les pantalles de pas. La veu les diu en
  català: «guionet ve», «guionet ce majúscula», «doble guionet [[build]]», «guionet [[name]]».
  Ho fa el motor si `serie.yaml` porta `opcions_parlades: true`: fins a tres lletres es
  lletregen (`-czf`, «guionet ce zeta efa»), a partir de quatre és una paraula en anglès, i
  una xifra es diu en català (`-9`, «guionet nou»). Una lectura diferent va a
  `formes_parlades` (`--csv: "doble guionet [[C S V]]"`). No s’escriu mai «guionet ve» al
  text, perquè els subtítols el mostrarien així.

## Organització

```text
motor/                 Motor comú de totes les sèries
  serie.py             Ordre de la sèrie, numeració i renumeració de carpetes
  guions.py            llico.yaml → guio.json + guio.md, amb revisió del text
  veu.py, credencials.py, alineacio.py   Veu Azure amb SSML, marques temporals
  subtitols.py, dibuix.py, capcalera.py, obertura.py, muntatge.py
  tema.py              Tema de cada sèrie (mida, paleta i fonts); per defecte, el fosc de Git
  animacio.py          Escenes d’objectes amb transicions automàtiques entre moments
  youtube.py           Fitxes de publicació (títol, descripció, capítols)
  proves/              Proves unitàries
Git/                   Sèrie de Git (contingut, eines pròpies i arxiu)
  output/              Vídeos finals del tema Git
Docker/                Sèrie de Docker: serie.yaml, guia d’estil (README.md) i NN-nom/llico.yaml
  eines/               llico.py (llico.yaml → vídeo), vistes.py (esquema «Què passa»), capcalera.py
  output/              Vídeos finals del tema Docker
Terminal/              Sèrie de Terminal, amb la mateixa estructura que Docker
SSH/                   Sèrie d’SSH: pla de lliçons i guia d’estil a README.md
Xarxes/                Sèrie de Xarxes: pla, laboratori de dues xarxes i guia d’estil a README.md
Desenvolupament Web/   Sèrie de Web (HTML, CSS i JavaScript): pla de lliçons a README.md
Summary/               Resum d’introducció a Docker (README.md) i les seves imatges (assets/)
assets/                Imatges de marca
web/                   Web de les lliçons escrites (genera.py) per a GitHub Pages
.github/workflows/     Comprovacions automàtiques i publicació de la web
```

El que és comú a qualsevol sèrie viu a `motor/`. El que depèn del tema (per exemple,
executar ordres de Git en repositoris temporals o dibuixar un graf de commits) viu a
`<sèrie>/eines/`.

## Web

Les sèries amb un `web.yaml` (ara, [Terminal](Terminal/web.yaml), [Git](Git/web.yaml), [SSH](SSH/web.yaml), [Docker](Docker/web.yaml), [Desenvolupament web](Desenvolupament%20Web/web.yaml), [SQL](SQL/web.yaml) i [Xarxes](Xarxes/web.yaml)) es publiquen també com a lliçons
escrites, generades dels mateixos `llico.yaml` que els vídeos. El `web.yaml` porta la
presentació, els identificadors de YouTube i el que la veu diu d’una manera i s’escriu d’una
altra. `python web/genera.py` escriu la web a `web/output/` i falla si queda llengua parlada al
text. En arribar a `main`, [web.yml](.github/workflows/web.yml) la publica a GitHub Pages.

## Preparar l’entorn

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

Cal Python 3.11 o posterior, Git i, per produir vídeos, FFmpeg i una clau d’Azure
Speech. Per a les comprovacions n’hi ha prou amb `requirements-comprovacions.txt`.
Copieu `.env.example` a `.env` i ompliu-hi la clau; `.env` no entra mai a Git.

## Flux de treball d’una sèrie

1. Editar el contingut a `<sèrie>/<NN-nom>/llico.yaml` (o l’ordre a `serie.yaml`).
2. Comprovar l’exemple i obtenir sortides reals: `python Git/eines/repeticio.py Git`.
3. Compilar i revisar els guions: `python -m motor.guions Git`.
4. Actualitzar els punts de partida de pràctica: `python Git/eines/practiques.py Git`.
5. Actualitzar les fitxes de YouTube: `python -m motor.youtube Git`.
6. Produir un vídeo quan es decideixi: `python Git/eines/render.py Git/08-branques`
   (el MP4 queda a `Git/output/`).

Els passos 2 a 5 no generen àudio ni vídeo i no necessiten credencials. Les mateixes
comprovacions s’executen a cada `push` amb GitHub Actions.

La sèrie de Docker té un flux més curt, descrit a [Docker/README.md](Docker/README.md):
s’escriu el `llico.yaml` amb sortides reals, es revisa el full de contacte
(`python Docker/eines/llico.py Docker/05-ports --fotos`), després el vídeo sense veu i,
quan s’aprova, la versió final amb `--veu`.

## Vídeos i mitjans

Cada tema (Git, Docker, Terminal, Web...) té la seva carpeta de vídeos finals: `<tema>/output/` (per exemple,
`Git/output/08-branques.mp4`). Es pot canviar amb `videos` a `serie.yaml`. La resta del que
es produeix per a cada lliçó (subtítols, narració, portada, informes) queda a
`<tema>/NN-nom/output/`.

Els fitxers d’àudio i vídeo no es versionen: `audio/`, `build/` i el contingut de les
carpetes `output/` estan exclosos de Git perquè es poden regenerar i ocupen massa. Els
vídeos es publiquen a YouTube; si cal conservar-ne una còpia versionada, feu servir Git LFS
o un emmagatzematge extern.
