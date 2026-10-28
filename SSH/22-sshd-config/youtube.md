# YouTube · lliçó 22

Generat per `python SSH/eines/youtube.py SSH`. No l’editeu a mà: canvieu el `llico.yaml` o `serie.yaml`.

**Títol** (83/100 caràcters)

```text
La configuració del servidor: sshd_config sense quedar-nos fora · Píndoles d’SSH 22
```

**Descripció**

```text
El servidor SSH té la seva pròpia configuració. Si la canviem malament, ens podem quedar fora. Avui la canviarem sense córrer riscos.

Ordres que surten al vídeo:
  ssh lab
  ls /etc/ssh
  grep Include /etc/ssh/sshd_config
  echo "MaxAuthTrys 3" | \
  sudo tee /etc/ssh/sshd_config.d/10-hardening.conf
  sudo sshd -t
  echo "MaxAuthTries 3" | \
  sudo tee /etc/ssh/sshd_config.d/10-hardening.conf
  sudo service ssh reload
  sudo sshd -T | grep maxauthtries
  exit
  ssh lab hostname

Practica-ho: Obre una sessió de seguretat, canvia MaxAuthTries i comprova-ho amb sshd -t.

Idees clau:
  - La configuració del servidor és a /etc/ssh/sshd_config.
  - Els canvis van en un fitxer de sshd_config.d.
  - Primer sudo sshd -t, després reload.
  - Sempre amb una segona sessió oberta.

Capítols:
0:00 Capçalera i presentació
0:21 Una sessió de seguretat
0:48 On és la configuració
1:37 Comprovem abans de recarregar
2:45 Recarreguem el servei
3:40 Resum i pràctica

Lliçó anterior: 21 · Connexions penjades
Lliçó següent: 23 · Adeu a les contrasenyes

Llista: Píndoles d’SSH. Subtítols en català dins del vídeo.
```

**Etiquetes:** ssh, claus ssh, openssh, linux, servidors, seguretat, català, tutorial, la configuració del servidor  
**Llista:** Píndoles d’SSH, posició 23  
**Idioma del vídeo:** català  
**Vídeo:** `SSH/output/22-sshd-config.mp4`  
**Miniatura:** `SSH/22-sshd-config/output/miniatura.jpg`
