/* VentourKids TDM2421 tracker: ESP32-C3 + Quectel EG800K + GNSS + MQTT. */
#include <HardwareSerial.h>
#include <Preferences.h>
#include <LittleFS.h>
#include "mbedtls/md.h"
#include "mbedtls/base64.h"

#define BAT_ADC_PIN 4
#define simSerial Serial0
#define MCU_SIM_BAUDRATE 115200
#define MCU_SIM_TX_PIN 21
#define MCU_SIM_RX_PIN 20
#define MCU_SIM_EN_PIN 2
#define MCU_LED 10

// Cấu hình test backend local (Sửa thông số phù hợp với database và máy tính của bạn)
// Thiết bị sẽ ưu tiên đọc thông số từ NVS, nên nếu dùng ESP32 cũ, bạn có thể cần clear NVS.
#define MQTT_HOST "0.tcp.ap.ngrok.io"
#define MQTT_PORT 28337 // Cổng TCP được cấp bởi Ngrok
#define DEVICE_CODE "VTK-GPS-03"
#define DEVICE_SECRET "IaB1XxD9qqvGTKfwXHMSlODe_QA2eK1xzunZU-KFhuI"
#define MQTT_CLIENT_ID "client_vtk-gps-03"
#define MQTT_USERNAME "device_vtk-gps-03"
#define MQTT_PASSWORD "4Gtcba0zlIOc4dlUrSewcY-QJCnJy9N-C_Kq7yaq63U"
#define MQTT_TOPIC "ventourkids/v1/devices/device_vtk-gps-03/telemetry"
#define MQTT_TLS_ENABLED 0
#define MQTT_CA_CERT_PATH "UFS:ventourkids-ca.pem"
#define CELLULAR_APN "v-internet"

#define FIRMWARE_VERSION "gps-mqtt-battery-2.0.0"
#define PUBLISH_INTERVAL_MS 15000UL
#define RETRY_1_MS 5000UL
#define RETRY_2_MS 15000UL
#define RETRY_3_MS 60000UL
#define SEQUENCE_CHECKPOINT 32UL
#define MAX_QUEUE_EVENTS 50
#define MIN_GPS_SATELLITES 4
#define MAX_GPS_HDOP 5.0
#define BUF_SIZE 768
#define PAYLOAD_SIZE 900

const float R1 = 220000.0;
const float R2 = 100000.0;
const char *QUEUE_FILE = "/telemetry.queue";
const char *QUEUE_TMP_FILE = "/telemetry.queue.tmp";

Preferences prefs;
char modemData[BUF_SIZE];
char payload[PAYLOAD_SIZE];
bool publishing = false;
bool storageReady = false;
bool mqttConnected = false;
bool hasFix = false;
double latitude = 0.0, longitude = 0.0, accuracyMeters = 0.0;
double altitudeMeters = 0.0, headingDegrees = 0.0;
uint32_t sequenceNo = 0;
unsigned long nextAttemptAt = 0;
uint8_t consecutiveFailures = 0;
String recordedAtUtc;
String sourceType = "GPS";
int cellMcc = 0, cellMnc = 0;
uint32_t cellTac = 0, cellId = 0;

bool atCommand(const String &command, unsigned long timeoutMs);

bool readCellContext() {
  if (!atCommand("AT+CEREG=2", 1500) || !atCommand("AT+CEREG?", 1500)) return false;
  const char *cereg = strstr(modemData, "+CEREG:");
  if (!cereg) return false;
  unsigned long tac = 0, cid = 0;
  if (sscanf(cereg, "+CEREG: %*d,%*d,\"%lx\",\"%lx\"", &tac, &cid) != 2) return false;
  cellTac = (uint32_t)tac; cellId = (uint32_t)cid;
  if (!atCommand("AT+QNWINFO", 1500)) return false;
  const char *network = strstr(modemData, "+QNWINFO:");
  if (!network) return false;
  char plmn[8] = {0};
  if (sscanf(network, "+QNWINFO: %*[^,],\"%6[0-9]\"", plmn) != 1 || strlen(plmn) < 5) return false;
  char mccText[4] = {plmn[0], plmn[1], plmn[2], '\0'};
  cellMcc = atoi(mccText); cellMnc = atoi(plmn + 3);
  return cellMcc > 0 && cellMnc >= 0;
}

String readSetting(const char *key, const char *fallback) {
  String value = prefs.getString(key, "");
  return value.length() ? value : String(fallback);
}

float readBatteryVoltage() {
  uint32_t mvSum = 0;
  for (int i = 0; i < 20; i++) { mvSum += analogReadMilliVolts(BAT_ADC_PIN); delay(5); }
  return (mvSum / 20.0f / 1000.0f) * ((R1 + R2) / R2);
}

int batteryPercentFromVoltage(float v) {
  if (v >= 4.20) return 100; if (v >= 4.10) return 90; if (v >= 4.00) return 80;
  if (v >= 3.92) return 70; if (v >= 3.85) return 60; if (v >= 3.80) return 50;
  if (v >= 3.75) return 40; if (v >= 3.70) return 30; if (v >= 3.60) return 20;
  if (v >= 3.50) return 10; if (v >= 3.30) return 5; return 0;
}

void drainModem() { while (simSerial.available()) simSerial.read(); }

void readModem(unsigned long timeoutMs) {
  memset(modemData, 0, sizeof(modemData)); size_t length = 0; unsigned long startedAt = millis();
  while (millis() - startedAt < timeoutMs) {
    while (simSerial.available()) { char c = (char)simSerial.read(); if (length < sizeof(modemData) - 1) modemData[length++] = c; }
    delay(5); yield();
  }
  modemData[length] = '\0';
  if (length) { Serial.print("[MODEM] "); Serial.println(modemData); }
}

bool atCommand(const String &command, unsigned long timeoutMs = 2000) {
  drainModem(); Serial.print("[AT] "); Serial.println(command); simSerial.println(command); readModem(timeoutMs);
  return strstr(modemData, "OK") != nullptr || strstr(modemData, ">") != nullptr;
}

bool waitForPrompt(unsigned long timeoutMs) {
  unsigned long startedAt = millis();
  while (millis() - startedAt < timeoutMs) { if (simSerial.available() && simSerial.read() == '>') return true; delay(5); yield(); }
  return false;
}

void canonicalDecimal(double value, char *out, size_t outSize) {
  snprintf(out, outSize, "%.6f", value); char *end = out + strlen(out) - 1;
  while (end > out && *end == '0') *end-- = '\0'; if (*end == '.') *end = '\0';
}

void randomHex(char *out, size_t bytes) {
  static const char hex[] = "0123456789abcdef";
  for (size_t i = 0; i < bytes; i++) { uint8_t value = (uint8_t)esp_random(); out[i * 2] = hex[value >> 4]; out[i * 2 + 1] = hex[value & 15]; }
  out[bytes * 2] = '\0';
}

bool hmacBase64(const char *message, char *out, size_t outSize) {
  String secret = readSetting("secret", DEVICE_SECRET); unsigned char digest[32];
  const mbedtls_md_info_t *info = mbedtls_md_info_from_type(MBEDTLS_MD_SHA256);
  if (!info || mbedtls_md_hmac(info, (const unsigned char *)secret.c_str(), secret.length(),
      (const unsigned char *)message, strlen(message), digest) != 0) return false;
  size_t encodedLength = 0;
  return mbedtls_base64_encode((unsigned char *)out, outSize, &encodedLength, digest, sizeof(digest)) == 0;
}

bool formatGpsUtc(const char *timeValue, const char *dateValue, String &out) {
  // Quectel QGPSLOC uses hhmmss.sss and ddmmyy. Keep timestamp absent if malformed.
  if (!timeValue || !dateValue || strlen(timeValue) < 6 || strlen(dateValue) != 6) return false;
  for (int i = 0; i < 6; i++) if (!isdigit(timeValue[i]) || !isdigit(dateValue[i])) return false;
  int day = atoi(String(dateValue).substring(0, 2).c_str()); int month = atoi(String(dateValue).substring(2, 4).c_str());
  int year = 2000 + atoi(String(dateValue).substring(4, 6).c_str());
  if (day < 1 || day > 31 || month < 1 || month > 12) return false;
  char iso[32]; snprintf(iso, sizeof(iso), "%04d-%02d-%02dT%c%c:%c%c:%c%cZ", year, month, day,
      timeValue[0], timeValue[1], timeValue[2], timeValue[3], timeValue[4], timeValue[5]);
  out = iso; return true;
}

bool parseQgpsloc() {
  const char *prefix = strstr(modemData, "+QGPSLOC:"); if (!prefix) return false;
  char line[BUF_SIZE]; strncpy(line, prefix + strlen("+QGPSLOC:"), sizeof(line) - 1); line[sizeof(line) - 1] = '\0';
  char *lineEnd = strpbrk(line, "\r\n"); if (lineEnd) *lineEnd = '\0';
  char *fields[12] = { nullptr }; size_t count = 0; char *token = strtok(line, ",");
  while (token && count < 12) { fields[count++] = token; token = strtok(nullptr, ","); }
  // utc,lat,lon,hdop,altitude,fix,cog,speed,spkm,date,nsat (module variants may omit tail fields).
  if (count < 10 || atoi(fields[5]) <= 0) return false;
  double lat = atof(fields[1]), lon = atof(fields[2]), hdop = atof(fields[3]);
  int satellites = count > 10 ? atoi(fields[10]) : MIN_GPS_SATELLITES;
  if (lat < -90 || lat > 90 || lon < -180 || lon > 180 || (lat == 0.0 && lon == 0.0) ||
      hdop <= 0.0 || hdop > MAX_GPS_HDOP || satellites < MIN_GPS_SATELLITES) return false;
  latitude = lat; longitude = lon; accuracyMeters = hdop * 5.0; altitudeMeters = atof(fields[4]);
  headingDegrees = atof(fields[6]); sourceType = "GPS";
  recordedAtUtc = ""; formatGpsUtc(fields[0], fields[9], recordedAtUtc); return true;
}

void readLocation() {
  // EG800K mode 2 returns signed decimal degrees. Modes 0/1 return NMEA-style
  // degrees/minutes, which must not be passed directly to the backend as decimals.
  hasFix = atCommand("AT+QGPSLOC=2", 3000) && parseQgpsloc();
  if (hasFix) Serial.printf("[LOCATION] GPS %.6f, %.6f | accuracy %.1fm\n", latitude, longitude, accuracyMeters);
  else {
    if (readCellContext()) Serial.printf("[CELL] mcc=%d mnc=%d tac=%lu cid=%lu\n", cellMcc, cellMnc, (unsigned long)cellTac, (unsigned long)cellId);
    else { cellMcc = cellMnc = 0; cellTac = cellId = 0; }
    Serial.println("[LOCATION] No valid GPS fix; publishing HEARTBEAT with cell context.");
  }
}

int readSignalQuality() {
  if (!atCommand("AT+CSQ", 1500)) return 0; const char *value = strstr(modemData, "+CSQ:");
  if (!value) return 0; int rssi = atoi(value + strlen("+CSQ:")); return rssi == 99 ? 0 : constrain(rssi, 0, 31);
}

bool networkReady() {
  if (!atCommand("AT+CGREG?", 1500)) return false;
  return strstr(modemData, "+CGREG: 0,1") || strstr(modemData, "+CGREG: 0,5");
}

bool configureMqttTls() {
  if (!MQTT_TLS_ENABLED) return true;
  return atCommand("AT+QSSLCFG=\"sslversion\",1,4", 1500) && atCommand("AT+QSSLCFG=\"seclevel\",1,1", 1500) &&
      atCommand("AT+QSSLCFG=\"cacert\",1,\"" + String(MQTT_CA_CERT_PATH) + "\"", 2000) && atCommand("AT+QMTCFG=\"SSL\",0,1", 1500);
}

void closeMqtt() {
  // Both commands are deliberately attempted: after a failed publish the module
  // may be connected, disconnected, or only have its network socket open.
  atCommand("AT+QMTDISC=0", 1500);
  atCommand("AT+QMTCLOSE=0", 3000);
  mqttConnected = false;
}

bool ensureMqttConnected() {
  if (mqttConnected) return true;
  if (!networkReady()) return false;
  String host = readSetting("host", MQTT_HOST), clientId = readSetting("client", MQTT_CLIENT_ID);
  String username = readSetting("user", MQTT_USERNAME), password = readSetting("pass", MQTT_PASSWORD);
  if (!atCommand("AT+QMTOPEN=0,\"" + host + "\"," + String(MQTT_PORT), 30000) || !strstr(modemData, "+QMTOPEN: 0,0")) { closeMqtt(); return false; }
  if (!atCommand("AT+QMTCONN=0,\"" + clientId + "\",\"" + username + "\",\"" + password + "\"", 15000) || !strstr(modemData, "+QMTCONN: 0,0,0")) { closeMqtt(); return false; }
  mqttConnected = true; return true;
}

uint32_t nextSequence() { sequenceNo++; if (sequenceNo % SEQUENCE_CHECKPOINT == 0) prefs.putULong("seq", sequenceNo); return sequenceNo; }

bool buildPayload() {
  int batteryLevel = batteryPercentFromVoltage(readBatteryVoltage());
  int signalQuality = readSignalQuality();
  char nonce[33]; randomHex(nonce, 16);
  uint32_t sequence = nextSequence();
  String deviceCode = readSetting("code", DEVICE_CODE);

  char signatureInput[600];
  char signature[80];

  if (hasFix) {
    char lat[24], lon[24], accuracy[24], heading[24], altitude[24];
    canonicalDecimal(latitude, lat, sizeof(lat));
    canonicalDecimal(longitude, lon, sizeof(lon));
    canonicalDecimal(accuracyMeters, accuracy, sizeof(accuracy));
    canonicalDecimal(headingDegrees, heading, sizeof(heading));
    canonicalDecimal(altitudeMeters, altitude, sizeof(altitude));

    // Protocol v1 canonical form
    snprintf(signatureInput, sizeof(signatureInput), "%s||%lu|%s|%s|%s|%s|%s|%d|%d", 
        deviceCode.c_str(), (unsigned long)sequence, nonce, lat, lon, recordedAtUtc.c_str(), accuracy, batteryLevel, signalQuality);
    
    if (!hmacBase64(signatureInput, signature, sizeof(signature))) return false;

    snprintf(payload, sizeof(payload),
        "{\"deviceCode\":\"%s\",\"eventType\":\"POSITION\",\"sourceType\":\"GPS\",\"latitude\":%s,\"longitude\":%s,\"accuracyMeters\":%s,\"headingDegrees\":%s,\"altitudeMeters\":%s,\"batteryLevel\":%d,\"signalQuality\":%d,\"sequenceNo\":%lu,\"firmwareVersion\":\"%s\",\"buffered\":false%s%s,\"nonce\":\"%s\",\"signature\":\"%s\"}",
        deviceCode.c_str(), lat, lon, accuracy, heading, altitude,
        batteryLevel, signalQuality, (unsigned long)sequence, FIRMWARE_VERSION,
        recordedAtUtc.length() ? ",\"recordedAt\":\"" : "",
        recordedAtUtc.length() ? (recordedAtUtc + "\"").c_str() : "",
        nonce, signature);
  } else {
    // LBS Fallback: Khi không có GPS, đẩy cell info vào payload để backend tự lấy toạ độ Unwired Labs
    // Canonical form bỏ trống lat/lon/accuracy/recordedAt 
    snprintf(signatureInput, sizeof(signatureInput), "%s||%lu|%s|||||%s|%d|%d",
        deviceCode.c_str(), (unsigned long)sequence, nonce, "LBS", batteryLevel, signalQuality);
    
    if (!hmacBase64(signatureInput, signature, sizeof(signature))) return false;

    if (cellMcc > 0) {
      snprintf(payload, sizeof(payload),
          "{\"deviceCode\":\"%s\",\"eventType\":\"HEARTBEAT\",\"sourceType\":\"LBS\",\"batteryLevel\":%d,\"signalQuality\":%d,\"sequenceNo\":%lu,\"firmwareVersion\":\"%s\",\"buffered\":false,\"cellMcc\":%d,\"cellMnc\":%d,\"cellTac\":%lu,\"cellId\":%lu,\"nonce\":\"%s\",\"signature\":\"%s\"}",
          deviceCode.c_str(), batteryLevel, signalQuality, (unsigned long)sequence, FIRMWARE_VERSION,
          cellMcc, cellMnc, (unsigned long)cellTac, (unsigned long)cellId, nonce, signature);
    } else {
      snprintf(payload, sizeof(payload),
          "{\"deviceCode\":\"%s\",\"eventType\":\"HEARTBEAT\",\"sourceType\":\"GPS\",\"batteryLevel\":%d,\"signalQuality\":%d,\"sequenceNo\":%lu,\"firmwareVersion\":\"%s\",\"buffered\":false,\"nonce\":\"%s\",\"signature\":\"%s\"}",
          deviceCode.c_str(), batteryLevel, signalQuality, (unsigned long)sequence, FIRMWARE_VERSION,
          nonce, signature);
    }
  }

  return strlen(payload) < PAYLOAD_SIZE - 1;
}

bool waitUrc(const char* expected, unsigned long timeoutMs) {
  unsigned long started = millis();
  String buffer = "";
  while (millis() - started < timeoutMs) {
    while (simSerial.available()) {
      char c = simSerial.read();
      buffer += c;
      Serial.write(c); // In trực tiếp ra console để debug
      if (buffer.indexOf(expected) >= 0) return true;
    }
    delay(5); yield();
  }
  return false;
}

bool publishRaw(const String &message) {
  if (!ensureMqttConnected()) return false; String topic = readSetting("topic", MQTT_TOPIC); publishing = true; drainModem();
  String pubCmd = "AT+QMTPUBEX=0,1,1,0,\"" + topic + "\"," + String(message.length());
  Serial.print("[AT] "); Serial.println(pubCmd);
  simSerial.println(pubCmd);
  if (!waitForPrompt(3000)) { 
    Serial.print("[ERR] No prompt received. Modem replied: ");
    while (simSerial.available()) Serial.write(simSerial.read());
    Serial.println();
    publishing = false; closeMqtt(); return false; 
  }
  simSerial.print(message); simSerial.write(0x1A); 
  
  Serial.print("[MODEM] ");
  bool acknowledged = waitUrc("+QMTPUBEX: 0,1,0", 15000);
  publishing = false;
  
  if (!acknowledged) {
      Serial.println("\n[ERR] Publish not acknowledged in time.");
      closeMqtt();
  } else {
      Serial.println("\n[INFO] Publish SUCCESS!");
  }
  return acknowledged;
}

int queuedCount() {
  if (!storageReady) return 0; File file = LittleFS.open(QUEUE_FILE, FILE_READ); if (!file) return 0; int count = 0;
  while (file.available()) { file.readStringUntil('\n'); count++; } file.close(); return count;
}

bool readQueued(String &line) {
  if (!storageReady) return false; File file = LittleFS.open(QUEUE_FILE, FILE_READ); if (!file) return false;
  line = file.readStringUntil('\n'); file.close(); line.trim(); return line.length() > 0;
}

bool removeQueuedHead() {
  File in = LittleFS.open(QUEUE_FILE, FILE_READ); if (!in) return false; File out = LittleFS.open(QUEUE_TMP_FILE, FILE_WRITE); if (!out) { in.close(); return false; }
  in.readStringUntil('\n'); while (in.available()) { String line = in.readStringUntil('\n'); line.trim(); if (line.length()) out.println(line); }
  in.close(); out.close(); LittleFS.remove(QUEUE_FILE); return LittleFS.rename(QUEUE_TMP_FILE, QUEUE_FILE);
}

String markBuffered(String message) { message.replace("\"buffered\":false", "\"buffered\":true"); return message; }

bool queuePayload(const String &message) {
  if (!storageReady) return false;
  while (queuedCount() >= MAX_QUEUE_EVENTS && !removeQueuedHead()) return false;
  File file = LittleFS.open(QUEUE_FILE, FILE_APPEND); if (!file) return false; file.println(markBuffered(message)); file.close(); return true;
}

void flushOneQueued() { String queued; if (readQueued(queued) && publishRaw(queued)) removeQueuedHead(); }

void recoverModem() {
  closeMqtt(); digitalWrite(MCU_SIM_EN_PIN, LOW); delay(1000); digitalWrite(MCU_SIM_EN_PIN, HIGH); delay(2000);
  atCommand("AT"); atCommand("AT+QIACT=1", 5000); atCommand("AT+QGPS=1", 3000); configureMqttTls();
}

void scheduleRetry() {
  consecutiveFailures++; unsigned long delayMs = consecutiveFailures == 1 ? RETRY_1_MS : (consecutiveFailures == 2 ? RETRY_2_MS : RETRY_3_MS);
  nextAttemptAt = millis() + delayMs; if (consecutiveFailures >= 3) { recoverModem(); consecutiveFailures = 0; }
}

void setup() {
  pinMode(BAT_ADC_PIN, INPUT); analogSetPinAttenuation(BAT_ADC_PIN, ADC_11db); pinMode(MCU_SIM_EN_PIN, OUTPUT); digitalWrite(MCU_SIM_EN_PIN, HIGH); pinMode(MCU_LED, OUTPUT); digitalWrite(MCU_LED, HIGH);
  Serial.begin(115200); delay(1000); prefs.begin("tracker", false); sequenceNo = prefs.getULong("seq", 0);
  storageReady = LittleFS.begin(false); if (!storageReady) Serial.println("[WARN] LittleFS unavailable: failed events cannot be persisted.");
  // Arduino already owns the task watchdog. Do not register loopTask here:
  // setup() intentionally performs long AT operations before loop() can feed it.
  simSerial.begin(MCU_SIM_BAUDRATE, SERIAL_8N1, MCU_SIM_RX_PIN, MCU_SIM_TX_PIN); delay(1000); atCommand("AT");
  atCommand("AT+QICSGP=1,1,\"" + String(CELLULAR_APN) + "\",\"\",\"\",1", 2000); atCommand("AT+QIACT=1", 5000); atCommand("AT+QGPS=1", 3000);
  if (!configureMqttTls()) Serial.println("[WARN] MQTT TLS is not configured. Check CA file and Quectel SSL AT support.");
  Serial.println("VentourKids TDM2421/EG800K tracker started: GNSS + queued MQTT telemetry.");
}

void loop() {
  if (Serial.available()) simSerial.write(Serial.read()); if (simSerial.available()) Serial.write(simSerial.read());
  static unsigned long lastSampleAt = 0;
  if (!publishing && millis() >= nextAttemptAt && millis() - lastSampleAt >= PUBLISH_INTERVAL_MS) {
    lastSampleAt = millis(); readLocation();
    if (!buildPayload()) { scheduleRetry(); return; }
    // Preserve a new observation first when backlog exists, then release one queued item in FIFO order.
    if (queuedCount() > 0) { queuePayload(payload); flushOneQueued(); nextAttemptAt = millis() + 1000; return; }
    if (publishRaw(payload)) { consecutiveFailures = 0; nextAttemptAt = 0; }
    else { queuePayload(payload); scheduleRetry(); }
  }
  yield();
}
