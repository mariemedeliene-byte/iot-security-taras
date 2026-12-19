#!/usr/bin/env bash
# Створення файлу паролів для трьох користувачів (завдання 2).
# За замовчуванням паролі запитує mosquitto_passwd інтерактивно.
# Для автоматичного запуску можна передати паролі змінними оточення
# PW_ADMIN, PW_SENSOR01, PW_ACTUATOR01 (у командному рядку вони не з'являються у виводі скрипта).
# Файл passwd виключено через .gitignore: не комітити.
set -euo pipefail
PASSWD_FILE="${1:-passwd}"
if [[ -n "${PW_ADMIN:-}" && -n "${PW_SENSOR01:-}" && -n "${PW_ACTUATOR01:-}" ]]; then
  mosquitto_passwd -b -c "$PASSWD_FILE" admin "$PW_ADMIN"        # -c створює файл (перезаписує наявний)
  mosquitto_passwd -b    "$PASSWD_FILE" sensor01 "$PW_SENSOR01"
  mosquitto_passwd -b    "$PASSWD_FILE" actuator01 "$PW_ACTUATOR01"
else
  mosquitto_passwd -c "$PASSWD_FILE" admin        # -c створює файл (перезаписує наявний)
  mosquitto_passwd    "$PASSWD_FILE" sensor01
  mosquitto_passwd    "$PASSWD_FILE" actuator01
fi
chmod 600 "$PASSWD_FILE"
echo "Створено $PASSWD_FILE: admin, sensor01, actuator01"
