# YouTube · lliçó 14

Generat per `python SSH/eines/youtube.py SSH`. No l’editeu a mà: canvieu el `llico.yaml` o `serie.yaml`.

**Títol** (77/100 caràcters)

```text
L’agent d’SSH: la contrasenya de la clau, una sola vegada · Píndoles d’SSH 14
```

**Descripció**

```text
La contrasenya de la clau protegeix, però escriure-la cada vegada cansa. L’agent la recorda mentre treballem.

Ordres que surten al vídeo:
  ssh ermessenda@server hostname
  eval "$(ssh-agent)"
  ssh-add
  ssh-add -l
  ssh-add -D

Practica-ho: Engega l’agent, afegeix-hi la clau i executa dues ordres al servidor.

Idees clau:
  - eval "$(ssh-agent)" engega l’agent.
  - ssh-add hi posa la clau, i ssh-add -l les llista.
  - ssh-add -D les esborra de l’agent.

Capítols:
0:00 Capçalera i presentació
0:17 Cada vegada, la contrasenya
0:35 Engeguem l’agent
1:30 Ara, sense preguntes
1:53 Buidem l’agent
2:22 Resum i pràctica

Lliçó anterior: 13 · Els permisos de .ssh
Lliçó següent: 15 · Diverses claus

Llista: Píndoles d’SSH. Subtítols en català dins del vídeo.
```

**Etiquetes:** ssh, claus ssh, openssh, linux, servidors, seguretat, català, tutorial, l’agent d’ssh  
**Llista:** Píndoles d’SSH, posició 15  
**Idioma del vídeo:** català  
**Vídeo:** `SSH/output/14-ssh-agent.mp4`  
**Miniatura:** `SSH/14-ssh-agent/output/miniatura.jpg`
