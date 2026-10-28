# YouTube · lliçó 10

Generat per `python SSH/eines/youtube.py SSH`. No l’editeu a mà: canvieu el `llico.yaml` o `serie.yaml`.

**Títol** (75/100 caràcters)

```text
Comprovar si la clau funciona: entrar només amb la clau · Píndoles d’SSH 10
```

**Descripció**

```text
Quan ssh entra, no sempre és amb la clau. Si la clau falla, prova la contrasenya sense dir res. Necessitem una manera de saber-ho.

Ordres que surten al vídeo:
  ssh ermessenda@server
  exit
  ssh \
  -o PreferredAuthentications=publickey \
  -o PasswordAuthentication=no \
  ermessenda@server

Practica-ho: Prova la comprovació. Ara ha de dir Permission denied.

Idees clau:
  - Si la clau falla, ssh prova la contrasenya sense avisar.
  - Les opcions amb -o canvien ssh per a una sola connexió.
  - Amb PasswordAuthentication=no, si entrem, és amb la clau.

Capítols:
0:00 Capçalera i presentació
0:21 Una connexió normal
0:49 Només amb la clau
1:35 Resum i pràctica

Lliçó anterior: 09 · La contrasenya de la clau
Lliçó següent: 11 · ssh-copy-id

Llista: Píndoles d’SSH. Subtítols en català dins del vídeo.
```

**Etiquetes:** ssh, claus ssh, openssh, linux, servidors, seguretat, català, tutorial, comprovar si la clau funciona  
**Llista:** Píndoles d’SSH, posició 11  
**Idioma del vídeo:** català  
**Vídeo:** `SSH/output/10-comprovar-clau.mp4`  
**Miniatura:** `SSH/10-comprovar-clau/output/miniatura.jpg`
