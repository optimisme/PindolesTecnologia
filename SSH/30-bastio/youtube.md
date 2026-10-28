# YouTube · lliçó 30

Generat per `python SSH/eines/youtube.py SSH`. No l’editeu a mà: canvieu el `llico.yaml` o `serie.yaml`.

**Títol** (51/100 caràcters)

```text
Saltar per un bastió: ProxyJump · Píndoles d’SSH 30
```

**Descripció**

```text
Sovint, els servidors no es poden veure des de fora. Només hi arriba una màquina, el bastió, que fa de porta d’entrada.

Ordres que surten al vídeo:
  ssh lab hostname
  ssh -J bastion lab hostname
  cat >> ~/.ssh/config << EOF
  Host lab
    ProxyJump bastion
  EOF

Practica-ho: Entra al servidor amb ssh -J, i després posa ProxyJump al config.

Idees clau:
  - Un bastió és la porta d’entrada a una xarxa interna.
  - ssh -J bastion salta pel bastió.
  - ProxyJump al config ho fa sempre.

Capítols:
0:00 Capçalera i presentació
0:18 El servidor s’amaga
0:50 Saltem pel bastió
1:29 ProxyJump al config
2:11 Resum i pràctica

Lliçó anterior: 29 · Limitar una clau
Lliçó següent: 31 · Reenviar l’agent

Llista: Píndoles d’SSH. Subtítols en català dins del vídeo.
```

**Etiquetes:** ssh, claus ssh, openssh, linux, servidors, seguretat, català, tutorial, saltar per un bastió  
**Llista:** Píndoles d’SSH, posició 31  
**Idioma del vídeo:** català  
**Vídeo:** `SSH/output/30-bastio.mp4`  
**Miniatura:** `SSH/30-bastio/output/miniatura.jpg`
