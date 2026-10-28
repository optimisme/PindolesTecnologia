# YouTube · lliçó 12

Generat per `python SSH/eines/youtube.py SSH`. No l’editeu a mà: canvieu el `llico.yaml` o `serie.yaml`.

**Títol** (66/100 caràcters)

```text
Copiar la clau a mà: quan no tenim ssh-copy-id · Píndoles d’SSH 12
```

**Descripció**

```text
Hi ha sistemes que no porten ssh-copy-id. Llavors copiem la clau nosaltres, amb una sola ordre. Així també veiem què fa ssh-copy-id per dins.

Ordres que surten al vídeo:
  ssh ermessenda@server rm -r .ssh
  ssh \
  -o PreferredAuthentications=publickey \
  -o PasswordAuthentication=no \
  ermessenda@server
  cat ~/.ssh/id_ed25519.pub | ssh ermessenda@server \
  'umask 077; mkdir -p ~/.ssh; cat >> ~/.ssh/authorized_keys'
  ls -la ~/.ssh
  exit

Practica-ho: Esborra la clau del servidor i torna-la a copiar a mà.

Idees clau:
  - cat llegeix la clau i ssh l’envia al servidor.
  - Al servidor, umask, mkdir i cat afegeixen la clau a authorized_keys.
  - Els dos signes de més gran afegeixen sense esborrar.

Capítols:
0:00 Capçalera i presentació
0:23 Tornem a començar
0:56 La copiem amb una ordre
2:06 Comprovem
2:46 Resum i pràctica

Lliçó anterior: 11 · ssh-copy-id
Lliçó següent: 13 · Els permisos de .ssh

Llista: Píndoles d’SSH. Subtítols en català dins del vídeo.
```

**Etiquetes:** ssh, claus ssh, openssh, linux, servidors, seguretat, català, tutorial, copiar la clau a mà  
**Llista:** Píndoles d’SSH, posició 13  
**Idioma del vídeo:** català  
**Vídeo:** `SSH/output/12-copiar-a-ma.mp4`  
**Miniatura:** `SSH/12-copiar-a-ma/output/miniatura.jpg`
