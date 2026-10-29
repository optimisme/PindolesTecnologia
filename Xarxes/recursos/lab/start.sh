#!/bin/sh
# Què fa cada màquina del laboratori. El laptop arrenca com a ermessenda i fa servir sudo.
set -e
# Docker posa una ruta per defecte cap a l’ordinador (.254): fora, el laboratori queda tancat.
[ "$1" = laptop ] || ip route del default 2>/dev/null || true
case "$1" in
  laptop)
    # Com a casa: la porta d’enllaç i el DNS són el router.
    sudo ip route replace default via 192.168.10.1
    echo 'nameserver 192.168.10.1' | sudo tee /etc/resolv.conf > /dev/null
    ;;
  router)
    # DNS de casa (reenvia al servidor dns) i DHCP de la xarxa home.
    echo 'nameserver 203.0.113.53' > /etc/resolv.conf
    dnsmasq --conf-file=/etc/lab/dnsmasq-router.conf
    ;;
  dns)
    echo 'nameserver 127.0.0.1' > /etc/resolv.conf
    dnsmasq --conf-file=/etc/lab/dnsmasq-dns.conf
    ;;
  server)
    # Un servidor d’internet no sap res de la xarxa home: només coneix la seva.
    echo 'nameserver 203.0.113.53' > /etc/resolv.conf
    nginx
    ;;
esac
exec sleep infinity
