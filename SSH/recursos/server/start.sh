#!/bin/sh
# Claus de servidor noves per a cada contenidor nou, la contrasenya, el registre i sshd.
# sshd escriu al registre del sistema (/var/log/auth.log), com en un servidor de veritat.
set -e
ssh-keygen -A
echo "ermessenda:${USER_PASSWORD:?Falta USER_PASSWORD}" | chpasswd
rsyslogd
exec /usr/sbin/sshd -D
