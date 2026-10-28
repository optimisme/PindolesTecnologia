# YouTube · lliçó 29

Generat per `python SSH/eines/youtube.py SSH`. No l’editeu a mà: canvieu el `llico.yaml` o `serie.yaml`.

**Títol** (68/100 caràcters)

```text
Limitar una clau: una clau que només fa una cosa · Píndoles d’SSH 29
```

**Descripció**

```text
Un script que fa còpies de seguretat cada nit ha d’entrar sol, sense ningú que escrigui la contrasenya de la clau. Aquesta clau, la limitarem perquè només pugui fer la còpia.

Ordres que surten al vídeo:
  ssh-keygen -t ed25519 -f ~/.ssh/id_ed25519_backup \
  -N "" -C "backup@laptop"
  cat >> ~/.ssh/config << EOF
  Host backup
    HostName server
    Port 2222
    User deploy
    IdentityFile ~/.ssh/id_ed25519_backup
    IdentitiesOnly yes
  EOF
  ssh backup
  hostname
  exit
  ssh lab
  sudo sed -i \
  's|^|restrict,command="/home/deploy/backup.sh" |' \
  /home/deploy/.ssh/authorized_keys
  sudo cut -c 1-60 \
  /home/deploy/.ssh/authorized_keys
  ssh backup ls /

Practica-ho: Crea una clau per a un script i limita-la amb restrict i command=.

Idees clau:
  - Una clau sense contrasenya és per a scripts, i s’ha de limitar.
  - restrict treu terminal, túnels i agent.
  - command= diu l’única ordre que pot fer la clau.

Capítols:
0:00 Capçalera i presentació
0:20 Una clau per a un script
0:58 Un nom al config
1:48 Només la còpia
3:06 Resum i pràctica

Lliçó anterior: 28 · Les claus del servidor
Lliçó següent: 30 · Saltar per un bastió

Llista: Píndoles d’SSH. Subtítols en català dins del vídeo.
```

**Etiquetes:** ssh, claus ssh, openssh, linux, servidors, seguretat, català, tutorial, limitar una clau  
**Llista:** Píndoles d’SSH, posició 30  
**Idioma del vídeo:** català  
**Vídeo:** `SSH/output/29-limitar-clau.mp4`  
**Miniatura:** `SSH/29-limitar-clau/output/miniatura.jpg`
