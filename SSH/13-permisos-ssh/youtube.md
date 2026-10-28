# YouTube · lliçó 13

Generat per `python SSH/eines/youtube.py SSH`. No l’editeu a mà: canvieu el `llico.yaml` o `serie.yaml`.

**Títol** (87/100 caràcters)

```text
Els permisos de .ssh: si tothom hi pot escriure, la clau no serveix · Píndoles d’SSH 13
```

**Descripció**

```text
Si algú altre pot escriure a authorized_keys, s’hi pot afegir la seva clau. Per això sshd és molt estricte amb els permisos.

Ordres que surten al vídeo:
  ssh ermessenda@server chmod 666 .ssh/authorized_keys
  ssh \
  -o PreferredAuthentications=publickey \
  -o PasswordAuthentication=no \
  ermessenda@server
  ssh ermessenda@server
  ls -l ~/.ssh
  chmod 600 ~/.ssh/authorized_keys
  exit

Practica-ho: Canvia els permisos a 666, prova la clau i torna-los a 600.

Idees clau:
  - sshd no fa servir un authorized_keys que altres poden canviar.
  - El missatge de l’error és al registre del servidor.
  - chmod 600 per al fitxer i chmod 700 per a la carpeta.

Capítols:
0:00 Capçalera i presentació
0:21 Ho fem malament
0:41 La clau ja no serveix
1:19 Ho arreglem
2:18 Resum i pràctica

Lliçó anterior: 12 · Copiar la clau a mà
Lliçó següent: 14 · L’agent d’SSH

Llista: Píndoles d’SSH. Subtítols en català dins del vídeo.
```

**Etiquetes:** ssh, claus ssh, openssh, linux, servidors, seguretat, català, tutorial, els permisos de .ssh  
**Llista:** Píndoles d’SSH, posició 14  
**Idioma del vídeo:** català  
**Vídeo:** `SSH/output/13-permisos-ssh.mp4`  
**Miniatura:** `SSH/13-permisos-ssh/output/miniatura.jpg`
