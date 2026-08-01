/*
 * TDM2421 / Quectel EG800K LBS capability test.
 *
 * This sketch does not send MQTT and does not write flash. It logs the
 * registration/cell responses and probes QuecLocator (AT+QCELLLOC).
 * Open Serial Monitor at 115200 baud. Any text typed there is forwarded to
 * the EG800K, so its exact AT response can be inspected.
 */
#include <HardwareSerial.h>

#define MODEM_SERIAL Serial0
#define MODEM_BAUD 115200
#define MODEM_TX_PIN 21
#define MODEM_RX_PIN 20
#define MODEM_POWER_PIN 2  // TDM2421: LOW = EG800K off
#define STATUS_LED_PIN 10

#define APN "v-internet"
#define COMMAND_TIMEOUT_MS 3000UL
#define LBS_TIMEOUT_MS 30000UL
#define TEST_INTERVAL_MS 60000UL
#define MODEM_BUFFER_SIZE 1024

char modemResponse[MODEM_BUFFER_SIZE];

void drainModem() {
  while (MODEM_SERIAL.available()) MODEM_SERIAL.read();
}

void readResponse(unsigned long timeoutMs) {
  memset(modemResponse, 0, sizeof(modemResponse));
  size_t length = 0;
  unsigned long startedAt = millis();
  while (millis() - startedAt < timeoutMs) {
    while (MODEM_SERIAL.available()) {
      char c = (char)MODEM_SERIAL.read();
      if (length < sizeof(modemResponse) - 1) modemResponse[length++] = c;
    }
    delay(5);
    yield();
  }
  modemResponse[length] = '\0';
  Serial.printf("[EG800K RESPONSE, %lu ms]\n%s\n", timeoutMs,
                length ? modemResponse : "<no response>");
}

bool sendAt(const String &command, unsigned long timeoutMs = COMMAND_TIMEOUT_MS) {
  drainModem();
  Serial.printf("\n>>> %s\n", command.c_str());
  MODEM_SERIAL.println(command);
  readResponse(timeoutMs);
  return strstr(modemResponse, "OK") != nullptr;
}

void printLbsResult() {
  if (strstr(modemResponse, "+QCELLLOC:") != nullptr) {
    Serial.println("[LBS] QCELLLOC returned a location. Copy the full response for parser integration.");
  } else if (strstr(modemResponse, "ERROR") != nullptr || strstr(modemResponse, "+CME ERROR:") != nullptr) {
    Serial.println("[LBS] QCELLLOC is unsupported, unavailable, or rejected by this EG800K/network.");
  } else {
    Serial.println("[LBS] No QCELLLOC result. Check SIM data, registration and the full response above.");
  }
}

void runTest() {
  Serial.println("\n========== TDM2421 EG800K LBS TEST ==========");
  sendAt("AT");
  sendAt("ATI");
  sendAt("AT+CPIN?");
  sendAt("AT+CSQ");
  sendAt("AT+CGREG=2");  // Include LAC/Cell ID in the following registration read.
  sendAt("AT+CEREG=2");  // LTE registration plus TAC/Cell ID where supported.
  sendAt("AT+CGREG?");
  sendAt("AT+CEREG?");
  sendAt("AT+QICSGP=1,1,\"" + String(APN) + "\",\"\",\"\",1");
  sendAt("AT+QIACT=1", 15000);
  sendAt("AT+QIACT?");

  // First query command support, then make the actual LBS request if accepted.
  bool supported = sendAt("AT+QCELLLOC=?", COMMAND_TIMEOUT_MS);
  if (supported) {
    sendAt("AT+QCELLLOC=1", LBS_TIMEOUT_MS);
    printLbsResult();
  } else {
    Serial.println("[LBS] EG800K did not accept AT+QCELLLOC=?; no modem-side LBS request was sent.");
  }
  Serial.println("================================================\n");
}

void setup() {
  pinMode(MODEM_POWER_PIN, OUTPUT);
  digitalWrite(MODEM_POWER_PIN, HIGH);
  pinMode(STATUS_LED_PIN, OUTPUT);
  digitalWrite(STATUS_LED_PIN, HIGH);

  Serial.begin(115200);
  delay(1000);
  MODEM_SERIAL.begin(MODEM_BAUD, SERIAL_8N1, MODEM_RX_PIN, MODEM_TX_PIN);
  delay(1500);
  Serial.println("TDM2421 EG800K LBS capability tester started.");
  runTest();
}

void loop() {
  // Manual AT passthrough. Use Serial Monitor line ending 'Newline' or 'Both NL & CR'.
  if (Serial.available()) MODEM_SERIAL.write(Serial.read());
  if (MODEM_SERIAL.available()) Serial.write(MODEM_SERIAL.read());

  static unsigned long lastTestAt = millis();
  if (millis() - lastTestAt >= TEST_INTERVAL_MS) {
    lastTestAt = millis();
    runTest();
  }
  yield();
}
