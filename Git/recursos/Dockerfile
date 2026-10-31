# L’entorn de les captures: Ubuntu, com a les sèries de Terminal i SSH, amb Git i bash.
# ermessenda i guifre són dues persones; /srv/github fa de GitHub (vegeu eines/captura.py).
FROM ubuntu:24.04
RUN apt-get update && apt-get install -y --no-install-recommends git \
    && useradd -m -s /bin/bash ermessenda && useradd -m -s /bin/bash guifre \
    && mkdir -m 1777 /srv/github \
    && git config --system safe.directory '*'
