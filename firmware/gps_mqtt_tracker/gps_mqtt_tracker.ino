/*
 * VentourKids GPS tracker: Quectel cellular + GPS + MQTT + battery monitor.
 *
 * GPIO declarations below are intentionally kept from GPS_MQTT.ino and
 * battery_percent.ino. Change only the provisioning values in the CONFIG block.
 *
 * Required provisioning values come from the backend device provisioning bundle:
 * DEVICE_CODE, DEVICE_SECRET, MQTT_HOST, MQTT_PORT, MQTT_CLIENT_ID,
 * MQTT_USERNAME, MQTT_PASSWORD and MQTT_TOPIC.
 *
 * Dependencies: ESP32 Arduino core (mbedTLS is included with the core).
 */
#include <HardwareSerial.h>
#include "mbedtls/md.h"
#include "mbedtls/base64.h"

// ---- GPIO: retained unchanged from the supplied sketches -------------------
#define BAT_ADC_PIN 4
#define simSerial                 Serial0
#define MCU_SIM_BAUDRATE          115200
#define MCU_SIM_TX_PIN            21
#define MCU_SIM_RX_PIN            20
#define MCU_SIM_EN_PIN            2 // Module_V2 IO2
#define MCU_LED                   10

// ---- Device provisioning config ---------------------------------------------
#define MQTT_HOST       "YOUR_MQTT_HOST"
#define MQTT_PORT       8883
#define DEVICE_CODE     "YOUR_TRACKER_CODE"
#define DEVICE_SECRET   "PASTE_DEVICE_CREDENTIAL_SECRET"
#define MQTT_CLIENT_ID  "PASTE_MQTT_CLIENT_ID"
#define MQTT_USERNAME   "PASTE_MQTT_USERNAME"
#define MQTT_PASSWORD   "PASTE_MQTT_PASSWORD"
// Copy mqttTopic exactly from the provisioning bundle. Its device segment is
// the MQTT username; the backend resolves that credential to DEVICE_CODE.
#define MQTT_TOPIC      "ventourkids/v1/devices/PASTE_MQTT_USERNAME/telemetry"
#define MQTT_TLS_ENABLED 1
// Upload the Mosquitto CA certificate to the Quectel module's UFS first.
#define MQTT_CA_CERT_PATH "UFS:ventourkids-ca.pem"
#define CELLULAR_APN "v-internet"

#define FIRMWARE_VERSION "gps-mqtt-battery-1.0.0"
#define PUBLISH_INTERVAL_MS 15000UL
#define BUF_SIZE 512
#define PAYLOAD_SIZE 768

// Battery divider values retained unchanged from battery_percent.ino.
const float R1 = 220000.0;
const float R2 = 100000.0;

char modemData[BUF_SIZE];
char payload[PAYLOAD_SIZE];
bool publishing = false;
bool hasFix = false;
double latitude = 0.0;
double longitude = 0.0;
double accuracyMeters = 0.0;
double altitudeMeters = 0.0;
double speedKph = 0.0;
double headingDegrees = 0.0;
uint32_t sequenceNo = 0;

float readBatteryVoltage() {
  const int samples = 20;
  uint32_t mvSum = 0;
  for (int i = 0; i < samples; i++) {
    mvSum += analogReadMilliVolts(BAT_ADC_PIN);
    delay(5);
  }
  const float vAdc = (mvSum / (float)samples) / 1000.0f;
  return vAdc * ((R1 + R2) / R2);
}

int batteryPercentFromVoltage(float v) {
  if (v >= 4.20) return 100;
  if (v >= 4.10) return 90;
  if (v >= 4.00) return 80;
  if (v >= 3.92) return 70;
  if (v >= 3.85) return 60;
  if (v >= 3.80) return 50;
  if (v >= 3.75) return 40;
  if (v >= 3.70) return 30;
  if (v >= 3.60) return 20;
  if (v >= 3.50) return 10;
  if (v >= 3.30) return 5;
  return 0;
}

void drainModem() {
  while (simSerial.available()) simSerial.read();
}

void readModem(unsigned long timeoutMs) {
  memset(modemData, 0, sizeof(modemData));
  size_t length = 0;
  const unsigned long startedAt = millis();
  while (millis() - startedAt < timeoutMs) {
    while (simSerial.available()) {
      const char c = (char)simSerial.read();
      if (length < sizeof(modemData) - 1) modemData[length++] = c;
    }
    delay(5);
    yield();
  }
  modemData[length] = '\0';
  if (length) {
    Serial.print("[MODEM] ");
    Serial.println(modemData);
  }
}

bool atCommand(const String &command, unsigned long timeoutMs = 2000) {
  drainModem();
  Serial.print("[AT] ");
  Serial.println(command);
  simSerial.println(command);
  readModem(timeoutMs);
  return strstr(modemData, "OK") != nullptr || strstr(modemData, ">") != nullptr;
}

bool waitForPrompt(unsigned long timeoutMs) {
  const unsigned long startedAt = millis();
  while (millis() - startedAt < timeoutMs) {
    if (simSerial.available() && simSerial.read() == '>') return true;
    delay(5);
    yield();
  }
  return false;
}

void canonicalDecimal(double value, char *out, size_t outSize) {
  snprintf(out, outSize, "%.6f", value);
  char *end = out + strlen(out) - 1;
  while (end > out && *end == '0') *end-- = '\0';
  if (*end == '.') *end = '\0';
}

void randomHex(char *out, size_t bytes) {
  static const char hex[] = "0123456789abcdef";
  for (size_t i = 0; i < bytes; i++) {
    const uint8_t value = (uint8_t)esp_random();
    out[i * 2] = hex[value >> 4];
    out[i * 2 + 1] = hex[value & 0x0F];
  }
  out[bytes * 2] = '\0';
}

bool hmacBase64(const char *message, char *out, size_t outSize) {
  unsigned char digest[32];
  const mbedtls_md_info_t *info = mbedtls_md_info_from_type(MBEDTLS_MD_SHA256);
  if (info == nullptr || mbedtls_md_hmac(info,
          (const unsigned char *)DEVICE_SECRET, strlen(DEVICE_SECRET),
          (const unsigned char *)message, strlen(message), digest) != 0) {
    return false;
  }
  size_t encodedLength = 0;
  return mbedtls_base64_encode((unsigned char *)out, outSize, &encodedLength,
          digest, sizeof(digest)) == 0;
}

bool parseQgpsloc() {
  const char *prefix = strstr(modemData, "+QGPSLOC:");
  if (prefix == nullptr) return false;

  char line[BUF_SIZE];
  strncpy(line, prefix + strlen("+QGPSLOC:"), sizeof(line) - 1);
  line[sizeof(line) - 1] = '\0';
  char *lineEnd = strpbrk(line, "\r\n");
  if (lineEnd) *lineEnd = '\0';

  // Quectel QGPSLOC: utc,latitude,longitude,hdop,altitude,fix,cog,speed,...
  char *fields[10] = { nullptr };
  size_t count = 0;
  char *token = strtok(line, ",");
  while (token != nullptr && count < 10) {
    fields[count++] = token;
    token = strtok(nullptr, ",");
  }
  if (count < 8 || atof(fields[1]) == 0.0 || atof(fields[2]) == 0.0) return false;

  latitude = atof(fields[1]);
  longitude = atof(fields[2]);
  const double hdop = atof(fields[3]);
  accuracyMeters = hdop > 0.0 ? hdop * 5.0 : 0.0;
  altitudeMeters = atof(fields[4]);
  headingDegrees = atof(fields[6]);
  speedKph = atof(fields[7]);
  return true;
}

void readGps() {
  hasFix = atCommand("AT+QGPSLOC=0", 2500) && parseQgpsloc();
  if (hasFix) {
    Serial.printf("[GPS] %.6f, %.6f | accuracy %.1fm\n", latitude, longitude, accuracyMeters);
  } else {
    Serial.println("[GPS] No fix; publishing a HEARTBEAT without coordinates.");
  }
}

int readSignalQuality() {
  if (!atCommand("AT+CSQ", 1500)) return 0;
  const char *value = strstr(modemData, "+CSQ:");
  if (value == nullptr) return 0;
  const int rssi = atoi(value + strlen("+CSQ:"));
  return rssi == 99 ? 0 : constrain(rssi, 0, 31);
}

bool networkReady() {
  if (!atCommand("AT+CGREG?", 1500)) return false;
  return strstr(modemData, "+CGREG: 0,1") != nullptr || strstr(modemData, "+CGREG: 0,5") != nullptr;
}

bool configureMqttTls() {
  if (!MQTT_TLS_ENABLED) return true;
  // Quectel SSL context 1, TLS 1.2, server certificate validation enabled.
  // The CA file must be uploaded to UFS before flashing this sketch.
  return atCommand("AT+QSSLCFG=\"sslversion\",1,4", 1500)
      && atCommand("AT+QSSLCFG=\"seclevel\",1,1", 1500)
      && atCommand("AT+QSSLCFG=\"cacert\",1,\"" + String(MQTT_CA_CERT_PATH) + "\"", 2000)
      && atCommand("AT+QMTCFG=\"SSL\",0,1", 1500);
}

bool buildPayload() {
  const int batteryLevel = batteryPercentFromVoltage(readBatteryVoltage());
  const int signalQuality = readSignalQuality();
  char nonce[33], lat[24] = "", lon[24] = "", accuracy[24] = "", speed[24] = "", heading[24] = "", altitude[24] = "";
  char signatureInput[512], signature[80];
  randomHex(nonce, 16);
  sequenceNo++;

  if (hasFix) {
    canonicalDecimal(latitude, lat, sizeof(lat));
    canonicalDecimal(longitude, lon, sizeof(lon));
    canonicalDecimal(accuracyMeters, accuracy, sizeof(accuracy));
    canonicalDecimal(speedKph, speed, sizeof(speed));
    canonicalDecimal(headingDegrees, heading, sizeof(heading));
    canonicalDecimal(altitudeMeters, altitude, sizeof(altitude));
  }

  // Protocol v1 canonical form: do not set protocolVersion, credentialRef or bootId.
  snprintf(signatureInput, sizeof(signatureInput), "%s||%lu|%s|%s|%s||%s|GPS|%d|%d",
      DEVICE_CODE, (unsigned long)sequenceNo, nonce, lat, lon, accuracy, batteryLevel, signalQuality);
  if (!hmacBase64(signatureInput, signature, sizeof(signature))) return false;

  if (hasFix) {
    snprintf(payload, sizeof(payload),
        "{\"deviceCode\":\"%s\",\"eventType\":\"POSITION\",\"sourceType\":\"GPS\","
        "\"latitude\":%s,\"longitude\":%s,\"accuracyMeters\":%s,\"speedKph\":%s,"
        "\"headingDegrees\":%s,\"altitudeMeters\":%s,\"batteryLevel\":%d,\"signalQuality\":%d,"
        "\"sequenceNo\":%lu,\"firmwareVersion\":\"%s\",\"buffered\":false,"
        "\"nonce\":\"%s\",\"signature\":\"%s\"}",
        DEVICE_CODE, lat, lon, accuracy, speed, heading, altitude, batteryLevel, signalQuality,
        (unsigned long)sequenceNo, FIRMWARE_VERSION, nonce, signature);
  } else {
    snprintf(payload, sizeof(payload),
        "{\"deviceCode\":\"%s\",\"eventType\":\"HEARTBEAT\",\"sourceType\":\"GPS\","
        "\"batteryLevel\":%d,\"signalQuality\":%d,\"sequenceNo\":%lu,"
        "\"firmwareVersion\":\"%s\",\"buffered\":false,\"nonce\":\"%s\",\"signature\":\"%s\"}",
        DEVICE_CODE, batteryLevel, signalQuality, (unsigned long)sequenceNo,
        FIRMWARE_VERSION, nonce, signature);
  }
  Serial.print("[TELEMETRY] ");
  Serial.println(payload);
  return strlen(payload) < PAYLOAD_SIZE - 1;
}

bool publishTelemetry() {
  if (!networkReady() || !buildPayload()) return false;
  publishing = true;
  atCommand("AT+QMTCLOSE=0", 1000); // harmless when no previous session exists

  if (!atCommand("AT+QMTOPEN=0,\"" + String(MQTT_HOST) + "\"," + String(MQTT_PORT), 7000)) goto failed;
  if (!atCommand("AT+QMTCONN=0,\"" + String(MQTT_CLIENT_ID) + "\",\"" + String(MQTT_USERNAME)
          + "\",\"" + String(MQTT_PASSWORD) + "\"", 6000)) goto failed;

  drainModem();
  simSerial.println("AT+QMTPUBEX=0,0,1,0,\"" + String(MQTT_TOPIC) + "\"," + String(strlen(payload)));
  if (!waitForPrompt(2500)) goto failed;
  simSerial.print(payload);
  simSerial.write(0x1A);
  readModem(5000);
  atCommand("AT+QMTDISC=0", 1500);
  publishing = false;
  return strstr(modemData, "+QMTPUBEX: 0,0,0") != nullptr || strstr(modemData, "OK") != nullptr;

failed:
  atCommand("AT+QMTDISC=0", 1000);
  publishing = false;
  return false;
}

void setup() {
  pinMode(BAT_ADC_PIN, INPUT);
  analogSetPinAttenuation(BAT_ADC_PIN, ADC_11db);
  pinMode(MCU_SIM_EN_PIN, OUTPUT);
  digitalWrite(MCU_SIM_EN_PIN, HIGH);
  pinMode(MCU_LED, OUTPUT);
  digitalWrite(MCU_LED, HIGH);

  Serial.begin(115200);
  delay(1000);
  simSerial.begin(MCU_SIM_BAUDRATE, SERIAL_8N1, MCU_SIM_RX_PIN, MCU_SIM_TX_PIN);
  delay(1000);
  atCommand("AT");
  atCommand("AT+QICSGP=1,1,\"" + String(CELLULAR_APN) + "\",\"\",\"\",1", 2000);
  atCommand("AT+QIACT=1", 4000);
  atCommand("AT+QGPS=1", 2500);
  if (!configureMqttTls()) {
    Serial.println("[WARN] MQTT TLS is not configured. Check CA file and Quectel SSL AT support.");
  }
  Serial.println("VentourKids GPS + MQTT + battery tracker started.");
}

void loop() {
  if (Serial.available()) simSerial.write(Serial.read()); // manual AT passthrough
  if (simSerial.available()) Serial.write(simSerial.read());

  static unsigned long lastPublishAt = 0;
  if (!publishing && millis() - lastPublishAt >= PUBLISH_INTERVAL_MS) {
    readGps();
    publishTelemetry();
    lastPublishAt = millis();
  }
  yield();
}
