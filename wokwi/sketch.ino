#include "DHTesp.h"

const int DHT_PIN = 15;
const int LED_PIN = 2;
const float BATAS_SUHU = 35.0;

DHTesp dhtSensor;

void setup() {
  Serial.begin(115200);
  pinMode(LED_PIN, OUTPUT);
  dhtSensor.setup(DHT_PIN, DHTesp::DHT22);
  Serial.println("ESP32 Smart Room Monitor siap...");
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
  }

  delay(5000);
}