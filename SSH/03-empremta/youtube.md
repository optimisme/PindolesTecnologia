# YouTube · lliçó 03

Generat per `python SSH/eines/youtube.py SSH`. No l’editeu a mà: canvieu el `llico.yaml` o `serie.yaml`.

**Títol** (93/100 caràcters)

```text
L’empremta del servidor: com sap ssh que parlem amb el servidor de sempre · Píndoles d’SSH 03
```

**Descripció**

```text
A la lliçó anterior vam respondre que sí a una pregunta sobre una empremta. Mirem què vam acceptar.

Ordres que surten al vídeo:
  cat ~/.ssh/known_hosts
  ssh-keygen -l -F server
  ssh ermessenda@server
  ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub
  exit

Practica-ho: Busca el server a known_hosts amb ssh-keygen -l -F server.

Idees clau:
  - known_hosts guarda la clau de cada servidor on hem entrat.
  - Si la clau coincideix, ssh no pregunta res.
  - L’empremta es pot comprovar al servidor amb ssh-keygen -lf.

Capítols:
0:00 Capçalera i presentació
0:17 Mirem known_hosts
1:03 Ens tornem a connectar
1:28 Comprovem l’empremta al servidor
2:03 Resum i pràctica

Lliçó anterior: 02 · La primera connexió
Lliçó següent: 04 · Quan l’empremta canvia

Llista: Píndoles d’SSH. Subtítols en català dins del vídeo.
```

**Etiquetes:** ssh, claus ssh, openssh, linux, servidors, seguretat, català, tutorial, l’empremta del servidor  
**Llista:** Píndoles d’SSH, posició 4  
**Idioma del vídeo:** català  
**Vídeo:** `SSH/output/03-empremta.mp4`  
**Miniatura:** `SSH/03-empremta/output/miniatura.jpg`
