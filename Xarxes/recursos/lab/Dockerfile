# Una sola imatge per a les quatre màquines del laboratori: les eines de xarxa de qualsevol
# Linux. Què fa cada màquina ho decideix start.sh.
FROM ubuntu:24.04
RUN apt-get update \
    && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
       iproute2 iputils-ping traceroute netcat-openbsd bind9-dnsutils curl tcpdump nftables \
       dnsmasq nginx ipcalc isc-dhcp-client sudo less nano procps \
    && rm -rf /var/lib/apt/lists/* \
    && userdel -r ubuntu \
    && useradd -m -s /bin/bash ermessenda \
    && echo 'ermessenda ALL=(ALL) NOPASSWD:ALL' > /etc/sudoers.d/ermessenda
COPY dnsmasq-router.conf dnsmasq-dns.conf /etc/lab/
COPY site /var/www/html
COPY start.sh /start.sh
WORKDIR /root
