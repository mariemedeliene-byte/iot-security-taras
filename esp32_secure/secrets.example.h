// Скопіюйте у secrets.h і заповніть. Файл secrets.h НЕ комітити (див. .gitignore).
#pragma once
#define WIFI_SSID "your-wifi-ssid"
#define WIFI_PASS "your-wifi-password"
#define MQTT_HOST "mqtt.example.local"
#define MQTT_USER "esp32_gh"
#define MQTT_PASS "CHANGE_ME"
// Сертифікат центру сертифікації (PEM) - вміст файлу ca.crt
static const char CA_CERT[] = R"EOF(
-----BEGIN CERTIFICATE-----
PASTE_CA_CERTIFICATE_HERE
-----END CERTIFICATE-----
)EOF";
