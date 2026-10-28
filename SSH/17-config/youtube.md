# YouTube · lliçó 17

Generat per `python SSH/eines/youtube.py SSH`. No l’editeu a mà: canvieu el `llico.yaml` o `serie.yaml`.

**Títol** (69/100 caràcters)

```text
El fitxer config: un nom curt per a cada servidor · Píndoles d’SSH 17
```

**Descripció**

```text
Escriure ermessenda arrova server cada vegada és llarg. Al fitxer config li donem un nom curt, i ssh hi posa la resta.

Ordres que surten al vídeo:
  cat > ~/.ssh/config << EOF
  Host lab
    HostName server
    User ermessenda
  EOF
  ssh lab hostname

Practica-ho: Crea el bloc lab al teu config i entra amb ssh lab.

Idees clau:
  - El fitxer ~/.ssh/config dona noms curts als servidors.
  - Host és el nom curt; HostName i User, on i amb qui entrem.
  - El nom curt serveix per a ssh, scp, sftp i rsync.

Capítols:
0:00 Capçalera i presentació
0:21 Escrivim el fitxer
0:59 Fem servir el nom curt
1:34 Resum i pràctica

Lliçó anterior: 16 · Retirar una clau
Lliçó següent: 18 · Copiar fitxers amb scp

Llista: Píndoles d’SSH. Subtítols en català dins del vídeo.
```

**Etiquetes:** ssh, claus ssh, openssh, linux, servidors, seguretat, català, tutorial, el fitxer config  
**Llista:** Píndoles d’SSH, posició 18  
**Idioma del vídeo:** català  
**Vídeo:** `SSH/output/17-config.mp4`  
**Miniatura:** `SSH/17-config/output/miniatura.jpg`
