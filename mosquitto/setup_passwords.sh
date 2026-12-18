#!/usr/bin/env bash
# Створення файлу паролів для трьох користувачів (завдання 2).
# Паролі запитує mosquitto_passwd інтерактивно; у репозиторій вони не потрапляють.
# Файл passwd виключено через .gitignore: не комітити.
set -euo pipefail
PASSWD_FILE="${1:-passwd}"
mosquitto_passwd -c "$PASSWD_FILE" admin        # -c створює файл (перезаписує наявний)
mosquitto_passwd    "$PASSWD_FILE" sensor01
mosquitto_passwd    "$PASSWD_FILE" actuator01
chmod 600 "$PASSWD_FILE"
echo "Створено $PASSWD_FILE: admin, sensor01, actuator01"
