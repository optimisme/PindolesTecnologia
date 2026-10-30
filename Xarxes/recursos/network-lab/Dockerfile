FROM ubuntu:24.04
RUN apt-get update && apt-get install -y --no-install-recommends \
    iproute2 iputils-ping traceroute netcat-openbsd bind9-dnsutils curl \
    tcpdump nftables ipcalc dnsmasq nginx isc-dhcp-client sudo
RUN useradd -m -s /bin/bash ermessenda \
    && echo 'ermessenda ALL=(ALL) NOPASSWD:ALL' > /etc/sudoers.d/ermessenda
RUN echo '<h1>Hello network</h1>' > /var/www/html/index.html
