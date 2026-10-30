#!/bin/sh
if [ "$1" = laptop ]; then
  sudo ip route replace default via 192.168.10.1
  echo 'nameserver 192.168.10.1' | sudo tee /etc/resolv.conf
else
  ip route del default
fi
[ "$1" = server ] && nginx
[ "$1" = router ] && dnsmasq -C /lab/router.conf
[ "$1" = dns ] && dnsmasq -C /lab/dns.conf
exec sleep infinity
