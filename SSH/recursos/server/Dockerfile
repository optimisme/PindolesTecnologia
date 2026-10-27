# El servidor: sshd i l’usuari ermessenda, amb la contrasenya de test-passwords.txt.
# sudo per administrar-lo (lliçons 22 a 28), rsyslog per a /var/log/auth.log, que el grup adm
# pot llegir com a Ubuntu (lliçó 25), i
# fail2ban amb iptables (lliçó 26), instal·lat però aturat.
FROM ubuntu:24.04
RUN apt-get update \
    && apt-get install -y --no-install-recommends openssh-server rsync nano less sudo rsyslog \
       fail2ban iptables \
    && rm -rf /var/lib/apt/lists/* \
    && userdel -r ubuntu \
    && useradd -m -s /bin/bash -G sudo,adm ermessenda \
    && rm -f /etc/ssh/ssh_host_* \
    && mkdir -p /run/sshd
COPY start.sh /usr/local/bin/start.sh
COPY fail2ban/zz-lab.conf /etc/fail2ban/jail.d/zz-lab.conf
COPY fail2ban/lab.local /etc/fail2ban/fail2ban.d/lab.local
EXPOSE 22
CMD ["start.sh"]
