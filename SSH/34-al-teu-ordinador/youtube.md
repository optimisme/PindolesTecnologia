# YouTube · lliçó 34

Generat per `python SSH/eines/youtube.py SSH`. No l’editeu a mà: canvieu el `llico.yaml` o `serie.yaml`.

**Títol** (57/100 caràcters)

```text
Al teu ordinador: fora del laboratori · Píndoles d’SSH 34
```

**Descripció**

```text
Ja ho tenim tot per fer servir SSH de debò. Avui ho portem al teu ordinador, a un servidor de veritat, i a GitHub.

Ordres que surten al vídeo:
  ssh-keygen -t ed25519 -C "ermessenda@laptop"
  ssh-copy-id ermessenda@server.example.com
  type $env:USERPROFILE\.ssh\id_ed25519.pub | \
  ssh ermessenda@server.example.com \
  "umask 077; mkdir -p ~/.ssh; cat >> ~/.ssh/authorized_keys"
  cat ~/.ssh/id_ed25519.pub
  ssh -T git@github.com

Practica-ho: Crea una clau al teu ordinador i afegeix-la al teu compte de GitHub.

Idees clau:
  - ssh-keygen funciona igual a macOS, Linux i Windows.
  - A Windows, la clau es copia amb type i ssh.
  - A GitHub, la clau pública va a Settings, i ssh -T ho comprova.

Capítols:
0:00 Capçalera i presentació
0:18 La clau al teu ordinador
0:56 Al servidor de veritat
1:57 GitHub
2:57 Resum i pràctica

Lliçó anterior: 33 · Certificats SSH
Lliçó següent: 35 · Quan alguna cosa falla

Llista: Píndoles d’SSH. Subtítols en català dins del vídeo.
```

**Etiquetes:** ssh, claus ssh, openssh, linux, servidors, seguretat, català, tutorial, al teu ordinador  
**Llista:** Píndoles d’SSH, posició 35  
**Idioma del vídeo:** català  
**Vídeo:** `SSH/output/34-al-teu-ordinador.mp4`  
**Miniatura:** `SSH/34-al-teu-ordinador/output/miniatura.jpg`
