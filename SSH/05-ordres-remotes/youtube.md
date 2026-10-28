# YouTube · lliçó 05

Generat per `python SSH/eines/youtube.py SSH`. No l’editeu a mà: canvieu el `llico.yaml` o `serie.yaml`.

**Títol** (89/100 caràcters)

```text
Ordres a distància: una ordre al servidor sense obrir-hi una terminal · Píndoles d’SSH 05
```

**Descripció**

```text
Per a una sola ordre no cal entrar al servidor. ssh la pot executar allà i tornar-nos el resultat.

Ordres que surten al vídeo:
  ssh ermessenda@server hostname
  ssh ermessenda@server echo $HOSTNAME
  ssh ermessenda@server 'echo $HOSTNAME'
  ssh ermessenda@server cat /etc/os-release | grep PRETTY

Practica-ho: Prova ssh ermessenda@server 'echo $HOSTNAME', amb cometes i sense.

Idees clau:
  - El que va després del servidor s’executa allà.
  - Sense cometes, les variables les canvia la bash del laptop.
  - Una canonada pot començar al servidor i acabar al laptop.

Capítols:
0:00 Capçalera i presentació
0:18 Una ordre al servidor
0:41 On s’expandeixen les variables
1:19 Les dues màquines en una línia
1:58 Resum i pràctica

Lliçó anterior: 04 · Quan l’empremta canvia
Lliçó següent: 06 · Veure què passa amb ssh -v

Llista: Píndoles d’SSH. Subtítols en català dins del vídeo.
```

**Etiquetes:** ssh, claus ssh, openssh, linux, servidors, seguretat, català, tutorial, ordres a distància  
**Llista:** Píndoles d’SSH, posició 6  
**Idioma del vídeo:** català  
**Vídeo:** `SSH/output/05-ordres-remotes.mp4`  
**Miniatura:** `SSH/05-ordres-remotes/output/miniatura.jpg`
