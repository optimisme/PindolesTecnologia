# YouTube · lliçó 15

Generat per `python SSH/eines/youtube.py SSH`. No l’editeu a mà: canvieu el `llico.yaml` o `serie.yaml`.

**Títol** (60/100 caràcters)

```text
Diverses claus: una clau per a cada cosa · Píndoles d’SSH 15
```

**Descripció**

```text
Sovint convé tenir més d’una clau, per exemple una per a la feina. Així, si en perdem una, només cal canviar aquella.

Ordres que surten al vídeo:
  ssh-keygen -t ed25519 \
  -f ~/.ssh/id_ed25519_work -C "ermessenda@work"
  ssh-copy-id -i ~/.ssh/id_ed25519_work.pub \
  ermessenda@server
  ssh -i ~/.ssh/id_ed25519_work \
  -o IdentitiesOnly=yes \
  ermessenda@server hostname
  ssh ermessenda@server cat .ssh/authorized_keys

Practica-ho: Crea una segona clau, copia-la i entra amb ssh -i.

Idees clau:
  - ssh-keygen -f crea una clau amb un altre nom.
  - ssh-copy-id -i copia una clau concreta.
  - ssh -i, amb IdentitiesOnly=yes, entra només amb aquella clau.

Capítols:
0:00 Capçalera i presentació
0:18 Una clau nova amb un altre nom
0:55 La copiem
1:20 Entrem amb la de feina
2:03 Resum i pràctica

Lliçó anterior: 14 · L’agent d’SSH
Lliçó següent: 16 · Retirar una clau

Llista: Píndoles d’SSH. Subtítols en català dins del vídeo.
```

**Etiquetes:** ssh, claus ssh, openssh, linux, servidors, seguretat, català, tutorial, diverses claus  
**Llista:** Píndoles d’SSH, posició 16  
**Idioma del vídeo:** català  
**Vídeo:** `SSH/output/15-diverses-claus.mp4`  
**Miniatura:** `SSH/15-diverses-claus/output/miniatura.jpg`
