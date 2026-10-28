# YouTube · lliçó 20

Generat per `python SSH/eines/youtube.py SSH`. No l’editeu a mà: canvieu el `llico.yaml` o `serie.yaml`.

**Títol** (67/100 caràcters)

```text
Sincronitzar amb rsync: només el que ha canviat · Píndoles d’SSH 20
```

**Descripció**

```text
Si copiem una carpeta sovint, scp ho torna a enviar tot. rsync només envia el que ha canviat.

Ordres que surten al vídeo:
  rsync -av site/ lab:backup/
  echo "<p>New line</p>" >> site/index.html
  rm site/old.html
  rsync -avn --delete site/ lab:backup/
  rsync -av --delete site/ lab:backup/

Practica-ho: Sincronitza una carpeta, canvia un fitxer i torna a sincronitzar.

Idees clau:
  - rsync -av envia només el que ha canviat.
  - La barra al final de site/ vol dir el contingut.
  - Amb --delete esborra el que sobra; -n primer, per provar.

Capítols:
0:00 Capçalera i presentació
0:18 La primera còpia
0:51 Només el que canvia
1:18 Esborrar el que sobra
2:04 Resum i pràctica

Lliçó anterior: 19 · Treballar amb sftp
Lliçó següent: 21 · Connexions penjades

Llista: Píndoles d’SSH. Subtítols en català dins del vídeo.
```

**Etiquetes:** ssh, claus ssh, openssh, linux, servidors, seguretat, català, tutorial, sincronitzar amb rsync  
**Llista:** Píndoles d’SSH, posició 21  
**Idioma del vídeo:** català  
**Vídeo:** `SSH/output/20-rsync.mp4`  
**Miniatura:** `SSH/20-rsync/output/miniatura.jpg`
