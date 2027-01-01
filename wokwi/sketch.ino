#include <WiFi.h>
#include <WiFiClientSecure.h>
#include <HTTPClient.h>
#include "DHTesp.h"

const char* WIFI_SSID  = "Wokwi-GUEST";
const char* WIFI_PASS  = "";

const char* SERVER_URL = "https://GANTI-URL-TUNNEL-KAMU.trycloudflare.com/api/sensor";
const char* API_KEY    = "ANTI_DENGAN_IOT_API_KEY_DI_ENV";
const char* DEVICE_ID  = "esp32-lab-01";

const int DHT_PIN = 15;
const int LED_PIN = 2;
const float BATAS_SUHU = 35.0;

DHTesp dhtSensor;

void kirimKeServer(float suhu, float kelembapan) {
  if (WiFi.status() != WL_CONNECTED) {
    Serial.println("[WARN] WiFi terputus, gagal kirim data.");
    return;
  }

  WiFiClientSecure client;
  client.setInsecure(); // Khusus prototipe Wokwi (skip verifikasi sertifikat CA)

  HTTPClient http;
  http.begin(client, SERVER_URL);
  http.addHeader("Content-Type", "application/json");
  http.addHeader("X-API-Key", API_KEY);

  char payload[160];
  snprintf(payload, sizeof(payload),
           "{\"device_id\":\"%s\",\"temperature\":%.1f,\"humidity\":%.1f}",
           DEVICE_ID, suhu, kelembapan);

  int httpCode = http.POST(payload);
  if (httpCode > 0) {
    Serial.print("[HTTP ");
    Serial.print(httpCode);
    Serial.print("] ");
    Serial.println(http.getString());
  } else {
    Serial.print("[ERROR HTTP] Gagal kirim: ");
    Serial.println(http.errorToString(httpCode));
  }
  http.end();
}

void setup() {
  Serial.begin(115200);
  pinMode(LED_PIN, OUTPUT);
  dhtSensor.setup(DHT_PIN, DHTesp::DHT22);

  Serial.print("Menghubungkan ke WiFi");
  WiFi.begin(WIFI_SSID, WIFI_PASS, 6);
  while (WiFi.status() != WL_CONNECTED) {
    delay(250);
    Serial.print(".");
  }
  Serial.println("\nWiFi terhubung! ESP32 Smart Room Monitor siap...");
}

void loop() {
  TempAndHumidity data = dhtSensor.getTempAndHumidity();

  if (isnan(data.temperature) || isnan(data.humidity)) {
    Serial.println("[ERROR] Gagal membaca sensor DHT22!");
  } else {
    Serial.print("Suhu: ");
    Serial.print(data.temperature, 1);
    Serial.print(" C | Kelembapan: ");
    Serial.print(data.humidity, 1);
    Serial.println(" %");

    if (data.temperature > BATAS_SUHU) {
      digitalWrite(LED_PIN, HIGH);
      Serial.println("[PERINGATAN] Suhu melewati batas aman!");
    } else {
      digitalWrite(LED_PIN, LOW);
    }

    kirimKeServer(data.temperature, data.humidity);
  }

  delay(5000);
}