# YouTube · lliçó 16

Generat per `python SSH/eines/youtube.py SSH`. No l’editeu a mà: canvieu el `llico.yaml` o `serie.yaml`.

**Títol** (71/100 caràcters)

```text
Retirar una clau: quan una clau es perd o ja no cal · Píndoles d’SSH 16
```

**Descripció**

```text
Si perdem un ordinador o deixem una feina, aquella clau no ha de poder entrar més. Per retirar-la, l’esborrem d’authorized_keys.

Ordres que surten al vídeo:
  ssh ermessenda@server \
  "sed -i '/ermessenda@work/d' .ssh/authorized_keys"
  ssh ermessenda@server cat .ssh/authorized_keys
  ssh -i ~/.ssh/id_ed25519_work \
  -o IdentitiesOnly=yes \
  ermessenda@server hostname
  rm ~/.ssh/id_ed25519_work ~/.ssh/id_ed25519_work.pub

Practica-ho: Crea una clau de prova, copia-la, retira-la i comprova que ja no entra.

Idees clau:
  - Per retirar una clau, se n’esborra la línia d’authorized_keys.
  - El comentari ajuda a trobar la línia.
  - Per canviar una clau, primer la nova i després fora la vella.

Capítols:
0:00 Capçalera i presentació
0:18 L’esborrem de la llista
0:57 La clau ja no entra
1:19 L’esborrem del laptop
1:51 Resum i pràctica

Lliçó anterior: 15 · Diverses claus
Lliçó següent: 17 · El fitxer config

Llista: Píndoles d’SSH. Subtítols en català dins del vídeo.
```

**Etiquetes:** ssh, claus ssh, openssh, linux, servidors, seguretat, català, tutorial, retirar una clau  
**Llista:** Píndoles d’SSH, posició 17  
**Idioma del vídeo:** català  
**Vídeo:** `SSH/output/16-retirar-clau.mp4`  
**Miniatura:** `SSH/16-retirar-clau/output/miniatura.jpg`
