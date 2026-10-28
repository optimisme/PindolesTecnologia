# YouTube · lliçó 28

Generat per `python SSH/eines/youtube.py SSH`. No l’editeu a mà: canvieu el `llico.yaml` o `serie.yaml`.

**Títol** (70/100 caràcters)

```text
Les claus del servidor: el que comprova l’empremta · Píndoles d’SSH 28
```

**Descripció**

```text
A la lliçó 3 vam acceptar l’empremta del servidor. Avui mirem d’on surt, les claus del servidor.

Ordres que surten al vídeo:
  ssh lab
  ls /etc/ssh/ssh_host_*
  ssh-keygen -lf \
  /etc/ssh/ssh_host_ed25519_key.pub
  exit
  ssh-keygen -lF server
  ssh-keyscan -p 2222 server 2> /dev/null | \
  ssh-keygen -lf -

Practica-ho: Compara l’empremta del servidor amb la que té el teu known_hosts.

Idees clau:
  - Les claus del servidor són a /etc/ssh/ssh_host_*.
  - ssh-keygen -lF busca un servidor a known_hosts.
  - L’empremta es publica per un altre camí, per comparar-la.

Capítols:
0:00 Capçalera i presentació
0:18 On són
0:59 La que coneix el laptop
1:35 Publicar l’empremta
2:28 Resum i pràctica

Lliçó anterior: 27 · Canviar el port
Lliçó següent: 29 · Limitar una clau

Llista: Píndoles d’SSH. Subtítols en català dins del vídeo.
```

**Etiquetes:** ssh, claus ssh, openssh, linux, servidors, seguretat, català, tutorial, les claus del servidor  
**Llista:** Píndoles d’SSH, posició 29  
**Idioma del vídeo:** català  
**Vídeo:** `SSH/output/28-claus-servidor.mp4`  
**Miniatura:** `SSH/28-claus-servidor/output/miniatura.jpg`
