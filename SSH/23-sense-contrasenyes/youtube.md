# YouTube · lliçó 23

Generat per `python SSH/eines/youtube.py SSH`. No l’editeu a mà: canvieu el `llico.yaml` o `serie.yaml`.

**Títol** (70/100 caràcters)

```text
Adeu a les contrasenyes: només s’hi entra amb clau · Píndoles d’SSH 23
```

**Descripció**

```text
Si el servidor accepta contrasenyes, qualsevol pot provar d’endevinar-les. Si ja entrem amb clau, les podem desactivar.

Ordres que surten al vídeo:
  ssh lab
  ssh -o PasswordAuthentication=no lab hostname
  echo "PasswordAuthentication no" | \
  sudo tee -a /etc/ssh/sshd_config.d/10-hardening.conf
  cat /etc/ssh/sshd_config.d/10-hardening.conf
  sudo sshd -t
  sudo service ssh reload
  exit
  ssh -o PubkeyAuthentication=no lab
  ssh -v lab exit 2>&1 | grep "can continue"
  ssh lab hostname

Practica-ho: Desactiva les contrasenyes i comprova-ho amb ssh -o PubkeyAuthentication=no.

Idees clau:
  - Abans de treure les contrasenyes, comprovem que la clau funciona.
  - PasswordAuthentication no desactiva les contrasenyes.
  - Sense clau, el servidor respon Permission denied (publickey).

Capítols:
0:00 Capçalera i presentació
0:19 Primer, la clau
1:02 Desactivem les contrasenyes
2:14 Ho comprovem
3:11 Resum i pràctica

Lliçó anterior: 22 · La configuració del servidor
Lliçó següent: 24 · Qui pot entrar

Llista: Píndoles d’SSH. Subtítols en català dins del vídeo.
```

**Etiquetes:** ssh, claus ssh, openssh, linux, servidors, seguretat, català, tutorial, adeu a les contrasenyes  
**Llista:** Píndoles d’SSH, posició 24  
**Idioma del vídeo:** català  
**Vídeo:** `SSH/output/23-sense-contrasenyes.mp4`  
**Miniatura:** `SSH/23-sense-contrasenyes/output/miniatura.jpg`
