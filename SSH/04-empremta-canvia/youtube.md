# YouTube · lliçó 04

Generat per `python SSH/eines/youtube.py SSH`. No l’editeu a mà: canvieu el `llico.yaml` o `serie.yaml`.

**Títol** (78/100 caràcters)

```text
Quan l’empremta canvia: un atac o un servidor reinstal·lat · Píndoles d’SSH 04
```

**Descripció**

```text
Ara farem que el servidor canviï de claus, com si l’haguéssim reinstal·lat, i veurem què diu ssh.

Ordres que surten al vídeo:
  docker compose up -d --force-recreate server
  ssh ermessenda@server
  ssh-keygen -R server

Practica-ho: Recrea el server, mira l’avís i torna a entrar amb ssh-keygen -R.

Idees clau:
  - Si la clau del servidor canvia, ssh no hi entra.
  - Abans de fer res, cal saber per què ha canviat.
  - ssh-keygen -R oblida la clau vella.

Capítols:
0:00 Capçalera i presentació
0:16 Recreem el servidor
0:42 Ens connectem
1:17 Oblidem la clau vella
1:58 Resum i pràctica

Lliçó anterior: 03 · L’empremta del servidor
Lliçó següent: 05 · Ordres a distància

Llista: Píndoles d’SSH. Subtítols en català dins del vídeo.
```

**Etiquetes:** ssh, claus ssh, openssh, linux, servidors, seguretat, català, tutorial, quan l’empremta canvia  
**Llista:** Píndoles d’SSH, posició 5  
**Idioma del vídeo:** català  
**Vídeo:** `SSH/output/04-empremta-canvia.mp4`  
**Miniatura:** `SSH/04-empremta-canvia/output/miniatura.jpg`
