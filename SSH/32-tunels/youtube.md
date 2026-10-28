# YouTube · lliçó 32

Generat per `python SSH/eines/youtube.py SSH`. No l’editeu a mà: canvieu el `llico.yaml` o `serie.yaml`.

**Títol** (58/100 caràcters)

```text
Túnels: un port del servidor al laptop · Píndoles d’SSH 32
```

**Descripció**

```text
Al servidor hi ha una web que només escolta a localhost. Des de fora no s’hi arriba. Amb un túnel d’SSH, la podem veure des del laptop.

Ordres que surten al vídeo:
  curl localhost:8000
  ssh -N -L 8080:localhost:8000 lab
  curl localhost:8080

Practica-ho: Obre un túnel amb ssh -N -L i prova’l amb curl.

Idees clau:
  - ssh -L obre un port al laptop que va a un port del servidor.
  - -N obre només el túnel, sense terminal.
  - El túnel dura mentre la connexió és oberta.

Capítols:
0:00 Capçalera i presentació
0:20 Una web amagada
0:51 El túnel
1:34 Tanquem el túnel
2:04 Resum i pràctica

Lliçó anterior: 31 · Reenviar l’agent
Lliçó següent: 33 · Certificats SSH

Llista: Píndoles d’SSH. Subtítols en català dins del vídeo.
```

**Etiquetes:** ssh, claus ssh, openssh, linux, servidors, seguretat, català, tutorial, túnels  
**Llista:** Píndoles d’SSH, posició 33  
**Idioma del vídeo:** català  
**Vídeo:** `SSH/output/32-tunels.mp4`  
**Miniatura:** `SSH/32-tunels/output/miniatura.jpg`
