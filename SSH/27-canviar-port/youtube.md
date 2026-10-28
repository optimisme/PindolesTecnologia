# YouTube · lliçó 27

Generat per `python SSH/eines/youtube.py SSH`. No l’editeu a mà: canvieu el `llico.yaml` o `serie.yaml`.

**Títol** (46/100 caràcters)

```text
Canviar el port: port 2222 · Píndoles d’SSH 27
```

**Descripció**

```text
SSH escolta al port 22, i els robots que proven contrasenyes també hi van. Si el canviem, el registre queda més net.

Ordres que surten al vídeo:
  ssh lab
  echo "Port 2222" | \
  sudo tee -a /etc/ssh/sshd_config.d/10-hardening.conf
  sudo sshd -t
  sudo service ssh reload
  exit
  ssh lab hostname
  ssh -p 2222 lab hostname
  echo "  Port 2222" >> ~/.ssh/config
  cat ~/.ssh/config
  hostname

Practica-ho: Canvia el port del servidor i afegeix-lo al fitxer config.

Idees clau:
  - Port 2222 canvia on escolta el servidor.
  - ssh -p 2222 diu el port, i Port al config ho fa per sempre.
  - Treu soroll del registre, però no és seguretat de veritat.

Capítols:
0:00 Capçalera i presentació
0:19 Canviem el port
1:21 El port 22 ja no respon
1:43 El port al fitxer config
2:42 Resum i pràctica

Lliçó anterior: 26 · Bloquejar qui insisteix
Lliçó següent: 28 · Les claus del servidor

Llista: Píndoles d’SSH. Subtítols en català dins del vídeo.
```

**Etiquetes:** ssh, claus ssh, openssh, linux, servidors, seguretat, català, tutorial, canviar el port  
**Llista:** Píndoles d’SSH, posició 28  
**Idioma del vídeo:** català  
**Vídeo:** `SSH/output/27-canviar-port.mp4`  
**Miniatura:** `SSH/27-canviar-port/output/miniatura.jpg`
