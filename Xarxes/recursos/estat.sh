#!/bin/sh
# Posa el laboratori com a l’inici de la lliçó NN: el que han deixat fet les lliçons anteriors.
# Una ruta o una regla posada a mà es perd si es torna a crear el contenidor; aquest script la
# torna a posar. Serveix per capturar les sortides i perquè l’alumne s’hi pugui posar.
#
#   ./estat.sh 9      # el laboratori engegat, amb la ruta de tornada de la lliçó 8
#
#   0–8    tal com arrenca: el laptop surt pel router; server i dns no saben tornar a home
#   9–20   server i dns tenen la ruta de tornada cap a home (lliçó 8)
#   21–    sense rutes de tornada: el router fa NAT (lliçó 20)
#   29     a més, les xarxes amb IPv6 (compose.ipv6.yaml, lliçó 28)
set -e
cd "$(dirname "$0")/network-lab"
n=${1:?Cal el número de la lliçó: ./estat.sh 9}
dc() { docker compose exec -T "$@"; }

# La lliçó 29 parteix de les xarxes amb IPv6 (les fa la 28); la resta, sense. Per canviar-ho, cal
# refer les xarxes.
volem=false
fitxers='-f compose.yaml'
if [ "$n" -eq 29 ]; then
  volem=true
  fitxers='-f compose.yaml -f compose.ipv6.yaml'
fi
if [ "$(docker network inspect -f '{{.EnableIPv6}}' network-lab_home 2> /dev/null)" != "$volem" ]; then
  docker compose down > /dev/null 2>&1
fi
docker compose $fitxers up -d > /dev/null 2>&1
# Primer, tot com en arrencar. Després del DHCP (lliçó 22), el laptop torna a la seva adreça i
# oblida la concessió: amb la concessió guardada, dhclient no faria els quatre passos.
dc -u root laptop rm -f /var/lib/dhcp/dhclient.leases
dc laptop ip -br addr show eth0 | grep -q 192.168.10.10/ || { docker compose restart laptop; sleep 1; }
for m in server dns; do
  dc "$m" ip route del 192.168.10.0/24 2> /dev/null || true
done
for m in laptop router dns server; do
  dc -u root "$m" nft flush ruleset
done
# El nom que la lliçó 17 afegeix a /etc/hosts. Docker hi té el fitxer muntat: no es pot
# reemplaçar (sed -i), només reescriure.
dc -u root laptop sh -c "grep -v ' shop\$' /etc/hosts > /tmp/hosts; cat /tmp/hosts > /etc/hosts"
# La carpeta que la lliçó 24 afegeix al web, i el nginx i el dnsmasq que la 31 atura.
dc server rm -rf /var/www/html/docs
dc server sh -c 'pgrep nginx > /dev/null || nginx'
dc router sh -c 'pgrep dnsmasq > /dev/null || dnsmasq -C /lab/router.conf'

if [ "$n" -ge 9 ] && [ "$n" -le 20 ]; then
  for m in server dns; do
    dc "$m" ip route add 192.168.10.0/24 via 203.0.113.2
  done
fi
if [ "$n" -ge 21 ]; then
  dc router nft add table ip nat
  dc router nft add chain ip nat postrouting '{ type nat hook postrouting priority srcnat; }'
  dc router nft add rule ip nat postrouting oifname eth1 masquerade
fi
echo "Laboratori a punt per a la lliçó $n."
