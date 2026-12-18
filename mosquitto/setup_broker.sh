#!/usr/bin/env bash
# Установка кінцевої конфігурації (режим 3) у /etc/mosquitto. Виконувати з правами root.
# Спочатку створюються сертифікати та паролі в поточному каталозі, потім копіюються.
set -euo pipefail
CN="${1:-localhost}"
HERE="$(cd "$(dirname "$0")" && pwd)"
cd "$HERE"
./gen_certs.sh "$CN"
./setup_passwords.sh passwd
install -d /etc/mosquitto/certs
install -m 644 certs/ca.crt certs/server.crt /etc/mosquitto/certs/
install -m 640 -g mosquitto certs/server.key /etc/mosquitto/certs/
install -m 640 -g mosquitto passwd /etc/mosquitto/passwd
install -m 644 acl /etc/mosquitto/acl
install -m 644 mosquitto.conf /etc/mosquitto/conf.d/secure.conf
systemctl restart mosquitto
