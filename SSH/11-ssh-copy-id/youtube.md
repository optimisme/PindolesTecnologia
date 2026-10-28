# YouTube · lliçó 11

Generat per `python SSH/eines/youtube.py SSH`. No l’editeu a mà: canvieu el `llico.yaml` o `serie.yaml`.

**Títol** (67/100 caràcters)

```text
ssh-copy-id: copiem la clau pública al servidor · Píndoles d’SSH 11
```

**Descripció**

```text
L’ermessenda ja té una clau al laptop. Ara la copiarem al servidor, per entrar-hi amb la clau i no amb la contrasenya.

Ordres que surten al vídeo:
  ssh \
  -o PreferredAuthentications=publickey \
  -o PasswordAuthentication=no \
  ermessenda@server
  ssh-copy-id ermessenda@server
  hostname
  cat ~/.ssh/authorized_keys
  exit
  cat ~/.ssh/id_ed25519.pub

Practica-ho: Copia la teva clau al server amb ssh-copy-id i comprova-ho.

Idees clau:
  - ssh-copy-id afegeix la clau pública a authorized_keys, al servidor.
  - Només viatja la clau pública. La privada no surt mai del laptop.
  - La comprovació amb PasswordAuthentication=no diu si entrem amb la clau.

Capítols:
0:00 Capçalera i presentació
0:19 Comprovem que encara no entra
0:56 Copiem la clau
2:17 Entrem amb la clau
3:11 Mirem què s’ha copiat
3:53 Tornem a copiar-la
4:17 Resum i pràctica

Lliçó anterior: 10 · Comprovar si la clau funciona
Lliçó següent: 12 · Copiar la clau a mà

Llista: Píndoles d’SSH. Subtítols en català dins del vídeo.
```

**Etiquetes:** ssh, claus ssh, openssh, linux, servidors, seguretat, català, tutorial, ssh-copy-id  
**Llista:** Píndoles d’SSH, posició 12  
**Idioma del vídeo:** català  
**Vídeo:** `SSH/output/11-ssh-copy-id.mp4`  
**Miniatura:** `SSH/11-ssh-copy-id/output/miniatura.jpg`
