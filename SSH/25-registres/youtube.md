# YouTube · lliçó 25

Generat per `python SSH/eines/youtube.py SSH`. No l’editeu a mà: canvieu el `llico.yaml` o `serie.yaml`.

**Títol** (57/100 caràcters)

```text
Els registres: qui ha provat d’entrar · Píndoles d’SSH 25
```

**Descripció**

```text
El servidor apunta cada intent d’entrar, bo o dolent. Mirant el registre, sabem qui hi ha entrat i qui ho ha provat.

Ordres que surten al vídeo:
  ssh lab
  tail -n 0 -f /var/log/auth.log
  ssh lab hostname
  ssh hacker@server
  ssh guest@server
  grep -c "Invalid user" /var/log/auth.log
  grep "Invalid user" /var/log/auth.log
  grep -c "Accepted publickey" /var/log/auth.log
  exit

Practica-ho: Segueix el registre amb tail -f i prova d’entrar amb un usuari que no existeix.

Idees clau:
  - Els intents d’entrar es guarden a /var/log/auth.log.
  - tail -f mostra les línies noves quan arriben.
  - Invalid user és un usuari que no existeix.
  - grep -c compta les línies que coincideixen.

Capítols:
0:00 Capçalera i presentació
0:18 Mirem el registre
0:59 Provem d’entrar
1:48 Busquem al registre
2:34 Resum i pràctica

Lliçó anterior: 24 · Qui pot entrar
Lliçó següent: 26 · Bloquejar qui insisteix

Llista: Píndoles d’SSH. Subtítols en català dins del vídeo.
```

**Etiquetes:** ssh, claus ssh, openssh, linux, servidors, seguretat, català, tutorial, els registres  
**Llista:** Píndoles d’SSH, posició 26  
**Idioma del vídeo:** català  
**Vídeo:** `SSH/output/25-registres.mp4`  
**Miniatura:** `SSH/25-registres/output/miniatura.jpg`
