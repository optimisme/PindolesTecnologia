# YouTube · lliçó 21

Generat per `python SSH/eines/youtube.py SSH`. No l’editeu a mà: canvieu el `llico.yaml` o `serie.yaml`.

**Títol** (76/100 caràcters)

```text
Connexions penjades: quan el servidor deixa de respondre · Píndoles d’SSH 21
```

**Descripció**

```text
De vegades la xarxa cau i la connexió es queda penjada. El terminal no respon a res. Veurem com sortir-ne i com evitar-ho.

Ordres que surten al vídeo:
  ssh lab
  hostname
  ~?
  echo "  ServerAliveInterval 15" >> ~/.ssh/config
  cat ~/.ssh/config

Practica-ho: Entra a lab, congela el servidor i surt amb ~.

Idees clau:
  - Una connexió penjada no respon ni a Control C.
  - Retorn, titlla i punt la talla des del laptop.
  - ServerAliveInterval fa que ssh detecti el tall sol.

Capítols:
0:00 Capçalera i presentació
0:19 El servidor deixa de respondre
0:52 Les seqüències d’escapament
1:27 Que ssh ho detecti sol
2:17 Resum i pràctica

Lliçó anterior: 20 · Sincronitzar amb rsync
Lliçó següent: 22 · La configuració del servidor

Llista: Píndoles d’SSH. Subtítols en català dins del vídeo.
```

**Etiquetes:** ssh, claus ssh, openssh, linux, servidors, seguretat, català, tutorial, connexions penjades  
**Llista:** Píndoles d’SSH, posició 22  
**Idioma del vídeo:** català  
**Vídeo:** `SSH/output/21-connexions-penjades.mp4`  
**Miniatura:** `SSH/21-connexions-penjades/output/miniatura.jpg`
