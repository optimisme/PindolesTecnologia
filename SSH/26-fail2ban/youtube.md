# YouTube · lliçó 26

Generat per `python SSH/eines/youtube.py SSH`. No l’editeu a mà: canvieu el `llico.yaml` o `serie.yaml`.

**Títol** (53/100 caràcters)

```text
Bloquejar qui insisteix: fail2ban · Píndoles d’SSH 26
```

**Descripció**

```text
Al registre hem vist que algú pot provar d’entrar una vegada i una altra. fail2ban llegeix el registre, i bloqueja l’adreça que falla massa vegades.

Ordres que surten al vídeo:
  ssh lab
  sudo tee /etc/fail2ban/jail.local << EOF
  [sshd]
  maxretry = 3
  bantime = 10m
  EOF
  sudo service fail2ban start
  sudo fail2ban-client status sshd
  exit
  ssh hacker@server
  ssh lab hostname
  docker compose exec server fail2ban-client status sshd
  docker compose exec server \
  fail2ban-client set sshd unbanip 172.22.0.2

Practica-ho: Activa fail2ban, falla tres vegades i desbloqueja la teva adreça.

Idees clau:
  - fail2ban llegeix el registre i bloqueja les adreces que fallen massa.
  - maxretry diu quants intents, i bantime quanta estona.
  - fail2ban-client status sshd mostra les adreces bloquejades.
  - unbanip en treu una de la llista.

Capítols:
0:00 Capçalera i presentació
0:21 Configurem fail2ban
1:26 Massa intents
2:07 Desbloquejar una adreça
2:57 Resum i pràctica

Lliçó anterior: 25 · Els registres
Lliçó següent: 27 · Canviar el port

Llista: Píndoles d’SSH. Subtítols en català dins del vídeo.
```

**Etiquetes:** ssh, claus ssh, openssh, linux, servidors, seguretat, català, tutorial, bloquejar qui insisteix  
**Llista:** Píndoles d’SSH, posició 27  
**Idioma del vídeo:** català  
**Vídeo:** `SSH/output/26-fail2ban.mp4`  
**Miniatura:** `SSH/26-fail2ban/output/miniatura.jpg`
