#!/bin/sh
# Runs only inside the mounted image, never in the phone or directly on the host.
set -eu
test -f /.headless-image-build
[ "$(cat /etc/hostname)" = moto-g5-server ]
id victor >/dev/null
command -v rc-update >/dev/null
command -v NetworkManager >/dev/null
command -v ssh-keygen >/dev/null
test -s /home/victor/.ssh/authorized_keys
chown -R victor:victor /home/victor/.ssh
chmod 700 /home/victor/.ssh
chmod 600 /home/victor/.ssh/authorized_keys
chown root:root /etc/ssh/sshd_config.d/00-moto-headless.conf /etc/NetworkManager/conf.d/10-headless-network.conf
# First value wins in sshd: load policy before any pre-existing global settings.
tmp=$(mktemp /etc/ssh/.sshd_config.XXXXXX)
printf 'Include /etc/ssh/sshd_config.d/*.conf\n' > "$tmp"
cat /etc/ssh/sshd_config >> "$tmp"
chmod 600 "$tmp"
mv "$tmp" /etc/ssh/sshd_config
# sudo e uma senha local continuam necessarios para administracao.
apk add sudo postmarketos-base-sudo
if apk info -e doas >/dev/null 2>&1 || apk info -e postmarketos-base-doas >/dev/null 2>&1; then
    apk del doas postmarketos-base-doas
fi
mkdir -p /etc/sudoers.d
printf '%%wheel ALL=(ALL:ALL) ALL\n' > /etc/sudoers.d/10-wheel
chmod 0440 /etc/sudoers.d/10-wheel
/usr/sbin/visudo -cf /etc/sudoers
# Alpine OpenRC precisa executar o binario com PAM instalado.
test -x /usr/sbin/sshd.pam
sed -i '/^[[:space:]]*SSHD_BINARY=/d' /etc/conf.d/sshd
printf 'SSHD_BINARY="/usr/sbin/sshd.pam"\n' >> /etc/conf.d/sshd
addgroup victor wheel >/dev/null 2>&1 || id victor | grep -q wheel
printf 'America/Sao_Paulo\n' > /etc/timezone
cp /usr/share/zoneinfo/America/Sao_Paulo /etc/localtime
if ! grep -q '^127\.0\.1\.1[[:space:]].*moto-g5-server' /etc/hosts; then
    printf '127.0.1.1 moto-g5-server\n' >> /etc/hosts
fi
for service in dbus networkmanager sshd chronyd syslog moto-headless; do
    test -x "/etc/init.d/$service"
    rc-update add "$service" default
done
# Keep loopback/USB stanzas, but avoid two managers trying to control wlan0.
# These changes affect runlevel links only, not running daemons.
for level in boot default; do
    rc-update del networking "$level" >/dev/null 2>&1 || true
    rc-update del wpa_supplicant "$level" >/dev/null 2>&1 || true
done
# Base depends on the zram tools: retain the package but do not activate zram.
for link in /etc/runlevels/*/*zram*; do
    if [ -L "$link" ]; then rm "$link"; fi
done
grep -q SYSLOGD_OPTS /etc/init.d/syslog
printf 'SYSLOGD_OPTS="-t -s 256 -b 3 -O /var/log/messages"\n' > /etc/conf.d/syslog
mkdir -p /var/log
mkdir -p /run/headless-validate
chmod 755 /var/log
# Images never distribute reusable SSH host private keys.
rm -f /etc/ssh/ssh_host_*_key /etc/ssh/ssh_host_*_key.pub
rm /.headless-image-build
printf 'ROOTFS_CONFIGURED\n'
