# GPS MQTT tracker firmware

Sketch [gps_mqtt_tracker.ino](gps_mqtt_tracker.ino) combines the supplied Quectel GPS/MQTT sketch with the battery-voltage divider measurement. GPIO declarations are unchanged:

- Battery ADC: GPIO 4
- Quectel UART TX/RX: GPIO 21 / GPIO 20
- Quectel enable: GPIO 2
- LED: GPIO 10

Before flashing, replace every `PASTE_...` / `YOUR_...` value using the device provisioning result from the backend. Those values are bootstrap defaults only: if the corresponding NVS values (`code`, `secret`, `host`, `client`, `user`, `pass`, `topic`) were provisioned beforehand, the firmware uses NVS instead. Do not commit live bootstrap credentials.

The sketch sends signed MQTT telemetry every 15 seconds. It sends `POSITION` with `sourceType: GPS` only for a valid GPS fix (fix status, HDOP <= 5, and at least four satellites); GPS UTC is emitted as `recordedAt`. If GPS has no valid fix, it asks the Quectel module for `AT+QCELLLOC=1` and sends a coarse `POSITION` with `sourceType: LBS` and `accuracyMeters: 1500`. If neither works, it sends a `HEARTBEAT`.

Failed telemetry is kept in a FIFO LittleFS queue (maximum 50 messages), marked `buffered: true`, and released in order after reconnecting. MQTT is held open between publishes, QoS 1 completion must return `+QMTPUBEX: 0,0,0`, and retry uses 5s, 15s, then 60s backoff with modem recovery. The sequence counter is checkpointed in NVS every 32 events to reduce flash wear; nonce still provides event uniqueness across a power failure.

The local Mosquitto broker only exposes TLS on port 8883. Upload its CA certificate into the Quectel module as `UFS:ventourkids-ca.pem` before setting `MQTT_TLS_ENABLED` to `1`; the sketch then configures TLS 1.2 and certificate validation. Set it to `0` only for an explicitly non-production plaintext broker.

Use `mqttTopic` exactly as returned by provisioning. Its topic segment contains the MQTT username (for example `device_vtk-0001`), and the backend resolves that active credential to the real `deviceCode` before ingesting telemetry.

`AT+QCELLLOC` availability and its response format are module/firmware dependent. Verify it on the installed Quectel model with manual AT commands before field deployment. The parser accepts both common forms: `latitude,longitude,...` and `result,latitude,longitude,...`.
