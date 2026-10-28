# YouTube · lliçó 18

Generat per `python SSH/eines/youtube.py SSH`. No l’editeu a mà: canvieu el `llico.yaml` o `serie.yaml`.

**Títol** (67/100 caràcters)

```text
Copiar fitxers amb scp: d’una màquina a l’altra · Píndoles d’SSH 18
```

**Descripció**

```text
scp copia fitxers entre màquines, per dins d’SSH. S’escriu com cp, però un dels dos llocs és al servidor.

Ordres que surten al vídeo:
  cd HelloSSH
  ls
  scp notes.txt lab:
  ssh lab ls
  scp lab:notes.txt notes-copy.txt
  scp -r site lab:
  ssh lab ls site

Practica-ho: Copia un fitxer al servidor i torna’l a portar amb un altre nom.

Idees clau:
  - scp origen destí, com cp.
  - Els dos punts, com a lab:, volen dir al servidor.
  - scp -r copia carpetes senceres.

Capítols:
0:00 Capçalera i presentació
0:19 Del laptop al servidor
1:00 Del servidor al laptop
1:23 Una carpeta sencera
1:47 Resum i pràctica

Lliçó anterior: 17 · El fitxer config
Lliçó següent: 19 · Treballar amb sftp

Llista: Píndoles d’SSH. Subtítols en català dins del vídeo.
```

**Etiquetes:** ssh, claus ssh, openssh, linux, servidors, seguretat, català, tutorial, copiar fitxers amb scp  
**Llista:** Píndoles d’SSH, posició 19  
**Idioma del vídeo:** català  
**Vídeo:** `SSH/output/18-scp.mp4`  
**Miniatura:** `SSH/18-scp/output/miniatura.jpg`
