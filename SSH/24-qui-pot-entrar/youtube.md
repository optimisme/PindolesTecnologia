# YouTube · lliçó 24

Generat per `python SSH/eines/youtube.py SSH`. No l’editeu a mà: canvieu el `llico.yaml` o `serie.yaml`.

**Títol** (64/100 caràcters)

```text
Qui pot entrar: PermitRootLogin i AllowUsers · Píndoles d’SSH 24
```

**Descripció**

```text
Ja només s’entra amb clau. Ara decidirem qui pot entrar. Primer, l’usuari root, que ho pot fer tot.

Ordres que surten al vídeo:
  ssh lab
  sudo sshd -T | \
  grep -E "permitrootlogin|allowusers"
  sudo useradd -m -s /bin/bash guest
  sudo install -d -m 700 \
  -o guest -g guest /home/guest/.ssh
  sudo install -m 600 -o guest -g guest \
  ~/.ssh/authorized_keys \
  /home/guest/.ssh/
  exit
  ssh guest@server hostname
  sudo tee -a \
  /etc/ssh/sshd_config.d/10-hardening.conf << EOF
  PermitRootLogin no
  AllowUsers ermessenda
  EOF
  sudo sshd -t
  sudo service ssh reload
  ssh lab hostname

Practica-ho: Crea un usuari, comprova que entra, i deixa’l fora amb AllowUsers.

Idees clau:
  - sshd -T diu la configuració que fa servir el servidor.
  - PermitRootLogin no tanca la porta a root.
  - AllowUsers diu els únics usuaris que poden entrar.

Capítols:
0:00 Capçalera i presentació
0:17 Què hi ha ara
1:09 Un altre usuari
1:55 Només qui diem
3:10 Resum i pràctica

Lliçó anterior: 23 · Adeu a les contrasenyes
Lliçó següent: 25 · Els registres

Llista: Píndoles d’SSH. Subtítols en català dins del vídeo.
```

**Etiquetes:** ssh, claus ssh, openssh, linux, servidors, seguretat, català, tutorial, qui pot entrar  
**Llista:** Píndoles d’SSH, posició 25  
**Idioma del vídeo:** català  
**Vídeo:** `SSH/output/24-qui-pot-entrar.mp4`  
**Miniatura:** `SSH/24-qui-pot-entrar/output/miniatura.jpg`
