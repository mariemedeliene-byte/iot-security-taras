// Практична робота 6. Захищене підключення ESP32 до MQTT (TLS, порт 8883, автентифікація).
// Секрети беруться з secrets.h (не комітиться). Шаблон: secrets.example.h.
#include <WiFi.h>
#include <WiFiClientSecure.h>
#include <PubSubClient.h>
#include "secrets.h"

const char* T_TELEMETRY = "college/alk43/greenhouse/telemetry";
const char* T_STATUS    = "college/alk43/greenhouse/status";
const char* T_CMD_FAN   = "college/alk43/greenhouse/cmd/fan";
const char* T_STATE_FAN = "college/alk43/greenhouse/state/fan";
const uint16_t MQTT_TLS_PORT = 8883;
const int FAN_PIN = 2;

WiFiClientSecure secureClient;
PubSubClient mqtt(secureClient);
unsigned long lastSend = 0;

void onMessage(char* topic, byte* payload, unsigned int length) {
  String msg;
  for (unsigned int i = 0; i < length; i++) msg += (char)payload[i];
  if (String(topic) == T_CMD_FAN) {
    bool on = (msg == "ON");
    digitalWrite(FAN_PIN, on ? HIGH : LOW);
    mqtt.publish(T_STATE_FAN, on ? "ON" : "OFF", true);
  }
}

void setupSecureMqtt() {
  secureClient.setCACert(CA_CERT);
  mqtt.setServer(MQTT_HOST, MQTT_TLS_PORT);
  mqtt.setCallback(onMessage);
}

bool connectSecure() {
  if (!mqtt.connect("alk43-gh-01", MQTT_USER, MQTT_PASS, T_STATUS, 1, true, "offline")) {
    Serial.print("MQTT TLS: помилка, код ");
    Serial.println(mqtt.state());
    return false;
  }
  Serial.println("MQTT TLS: підключено (порт 8883)");
  mqtt.publish(T_STATUS, "online", true);
  mqtt.subscribe(T_CMD_FAN, 1);
  return true;
}

void setup() {
  Serial.begin(115200);
  pinMode(FAN_PIN, OUTPUT);
  WiFi.begin(WIFI_SSID, WIFI_PASS);
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println();
  Serial.println("Wi-Fi підключено");
  setupSecureMqtt();
}

void loop() {
  if (!mqtt.connected()) {
    if (!connectSecure()) {
      delay(3000);
      return;
    }
  }
  mqtt.loop();
  if (millis() - lastSend >= 10000) {
    lastSend = millis();
    mqtt.publish(T_TELEMETRY, "{\"temperature\":24.0,\"humidity\":50.0}");
  }
}
