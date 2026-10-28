# YouTube · lliçó 33

Generat per `python SSH/eines/youtube.py SSH`. No l’editeu a mà: canvieu el `llico.yaml` o `serie.yaml`.

**Títol** (60/100 caràcters)

```text
Certificats SSH: un accés que caduca sol · Píndoles d’SSH 33
```

**Descripció**

```text
Amb moltes persones i molts servidors, copiar claus a cada authorized_keys no s’acaba mai. Amb certificats, el servidor confia en una autoritat, i l’autoritat signa les claus.

Ordres que surten al vídeo:
  ssh lab
  ssh-keygen -t ed25519 -f ca -N "" -C "lab CA"
  sudo cp ca.pub /etc/ssh/ca.pub
  echo "TrustedUserCAKeys /etc/ssh/ca.pub" | \
  sudo tee -a /etc/ssh/sshd_config.d/10-hardening.conf
  sudo sshd -t
  sudo service ssh reload
  exit
  scp ~/.ssh/id_ed25519.pub lab:
  ssh lab ssh-keygen -s ca -I ermessenda \
  -n ermessenda -V +1d id_ed25519.pub
  scp lab:id_ed25519-cert.pub ~/.ssh/
  ssh-keygen -L -f ~/.ssh/id_ed25519-cert.pub
  ssh lab \
  "sed -i '/ermessenda@laptop/d' .ssh/authorized_keys"
  ssh lab hostname
  ssh -v lab exit 2>&1 | grep "accepts.*CERT"

Practica-ho: Crea una autoritat, signa la teva clau per un dia i entra amb el certificat.

Idees clau:
  - El servidor confia en una autoritat amb TrustedUserCAKeys.
  - ssh-keygen -s signa una clau i en fa un certificat.
  - -V diu fins quan val. Després, caduca sol.

Capítols:
0:00 Capçalera i presentació
0:24 Una autoritat
1:28 Signem la clau
2:27 Entrem amb el certificat
3:03 Resum i pràctica

Lliçó anterior: 32 · Túnels
Lliçó següent: 34 · Al teu ordinador

Llista: Píndoles d’SSH. Subtítols en català dins del vídeo.
```

**Etiquetes:** ssh, claus ssh, openssh, linux, servidors, seguretat, català, tutorial, certificats ssh  
**Llista:** Píndoles d’SSH, posició 34  
**Idioma del vídeo:** català  
**Vídeo:** `SSH/output/33-certificats.mp4`  
**Miniatura:** `SSH/33-certificats/output/miniatura.jpg`
