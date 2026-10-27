# L’ordinador de l’ermessenda: només el client d’SSH, i la carpeta HelloSSH amb els fitxers
# que es copien al servidor (lliçons 18 a 20). curl prova el túnel de la lliçó 32.
FROM ubuntu:24.04
RUN apt-get update \
    && apt-get install -y --no-install-recommends openssh-client rsync nano less curl \
    && rm -rf /var/lib/apt/lists/* \
    && userdel -r ubuntu \
    && useradd -m -s /bin/bash ermessenda
COPY --chown=ermessenda:ermessenda HelloSSH /home/ermessenda/HelloSSH
CMD ["sleep", "infinity"]
