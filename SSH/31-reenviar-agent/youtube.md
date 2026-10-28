# YouTube · lliçó 31

Generat per `python SSH/eines/youtube.py SSH`. No l’editeu a mà: canvieu el `llico.yaml` o `serie.yaml`.

**Títol** (62/100 caràcters)

```text
Reenviar l’agent: ssh -A i els seus riscos · Píndoles d’SSH 31
```

**Descripció**

```text
Si treballem al bastió i d’allà volem saltar al servidor, ens cal la clau. Però la clau és al laptop. ssh -A ens deixa fer servir l’agent des del bastió.

Ordres que surten al vídeo:
  ssh -A bastion
  ssh-add -l
  ssh -p 2222 server hostname
  echo $SSH_AUTH_SOCK
  sudo SSH_AUTH_SOCK=$SSH_AUTH_SOCK ssh-add -l
  exit

Practica-ho: Entra al bastió amb ssh -A i mira les claus amb ssh-add -l.

Idees clau:
  - ssh -A reenvia l’agent a la màquina on entrem.
  - Des d’allà, podem saltar amb la clau del laptop.
  - root d’aquella màquina també pot fer servir l’agent.
  - ProxyJump és més segur.

Capítols:
0:00 Capçalera i presentació
0:23 L’agent viatja
0:50 Del bastió al servidor
1:14 El perill
2:00 Resum i pràctica

Lliçó anterior: 30 · Saltar per un bastió
Lliçó següent: 32 · Túnels

Llista: Píndoles d’SSH. Subtítols en català dins del vídeo.
```

**Etiquetes:** ssh, claus ssh, openssh, linux, servidors, seguretat, català, tutorial, reenviar l’agent  
**Llista:** Píndoles d’SSH, posició 32  
**Idioma del vídeo:** català  
**Vídeo:** `SSH/output/31-reenviar-agent.mp4`  
**Miniatura:** `SSH/31-reenviar-agent/output/miniatura.jpg`
