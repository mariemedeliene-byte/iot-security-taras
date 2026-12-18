#!/usr/bin/env bash
# Генерація власного CA та серверного сертифіката для брокера (завдання 3).
# Приватні ключі (ca.key, server.key) створюються лише локально в каталозі certs/
# і НЕ додаються до репозиторію. Використання: ./gen_certs.sh [CN_сервера]
set -euo pipefail
CN="${1:-localhost}"
OUT="certs"
mkdir -p "$OUT"
umask 077

# 1. Центр сертифікації (CA): ключ + самопідписаний сертифікат
openssl genrsa -out "$OUT/ca.key" 2048
openssl req -new -x509 -days 365 -key "$OUT/ca.key" -subj "/CN=alk43-iot-ca" -out "$OUT/ca.crt"

# 2. Серверний ключ та запит на підпис (CSR)
openssl genrsa -out "$OUT/server.key" 2048
openssl req -new -key "$OUT/server.key" -subj "/CN=$CN" -out "$OUT/server.csr"

# 3. Підпис серверного сертифіката за допомогою CA (з SAN для перевірки імені хоста)
printf 'subjectAltName=DNS:%s,DNS:localhost,IP:127.0.0.1\n' "$CN" > "$OUT/san.ext"
openssl x509 -req -in "$OUT/server.csr" -CA "$OUT/ca.crt" -CAkey "$OUT/ca.key" \
  -CAcreateserial -days 365 -extfile "$OUT/san.ext" -out "$OUT/server.crt"

# 4. Перевірка ланцюжка довіри
openssl verify -CAfile "$OUT/ca.crt" "$OUT/server.crt"
echo "Клієнтам передається лише $OUT/ca.crt. Ключі *.key не публікувати."
