# GPS MQTT tracker firmware

> **DEPRECATED (2026-08):** Hardware GPS + MQTT ingest has been removed from VentourKids.
> Live location now comes from the tour guide phone (`POST /api/v1/tracking/telemetry`).
> This firmware is retained for historical reference only.

Sketch [gps_mqtt_tracker.ino](gps_mqtt_tracker.ino) combines the supplied Quectel GPS/MQTT sketch with the battery-voltage divider measurement. GPIO declarations are unchanged:

- Battery ADC: GPIO 4
- Quectel UART TX/RX: GPIO 21 / GPIO 20
- Quectel enable: GPIO 2
- LED: GPIO 10

Before flashing, replace every `PASTE_...` / `YOUR_...` value using the device provisioning result from the backend. Those values are bootstrap defaults only: if the corresponding NVS values (`code`, `secret`, `host`, `client`, `user`, `pass`, `topic`) were provisioned beforehand, the firmware uses NVS instead. Do not commit live bootstrap credentials.

This firmware targets the TD-MAKER TDM2421: ESP32-C3 plus Quectel EG800K. It sends signed MQTT telemetry every 15 seconds. It uses `AT+QGPSLOC=2`, which is the EG800K decimal-degree format; never use `QGPSLOC=0` coordinates directly as JSON decimals because that format is NMEA degrees/minutes. A `POSITION` is sent only for a valid GPS fix (fix status, HDOP <= 5, and at least four satellites); GPS UTC is emitted as `recordedAt`. Otherwise it sends a `HEARTBEAT`.

Failed telemetry is kept in a FIFO LittleFS queue (maximum 50 messages), marked `buffered: true`, and released in order after reconnecting. MQTT is held open between publishes, QoS 1 completion must return `+QMTPUBEX: 0,0,0`, and retry uses 5s, 15s, then 60s backoff with modem recovery. The sequence counter is checkpointed in NVS every 32 events to reduce flash wear; nonce still provides event uniqueness across a power failure.

The TDM2421 must be compiled with an ESP32-C3 partition scheme that includes a `spiffs` data partition for LittleFS (the exact menu label varies by Arduino ESP32 package, for example one containing `... with SPIFFS`). After changing the scheme, erase flash and upload again. If the selected partition scheme has no SPIFFS partition, the tracker still publishes live telemetry, but prints a LittleFS warning and cannot persist offline events.

The local Mosquitto broker only exposes TLS on port 8883. Upload its CA certificate into the Quectel module as `UFS:ventourkids-ca.pem` before setting `MQTT_TLS_ENABLED` to `1`; the sketch then configures TLS 1.2 and certificate validation. Set it to `0` only for an explicitly non-production plaintext broker.

Use `mqttTopic` exactly as returned by provisioning. Its topic segment contains the MQTT username (for example `device_vtk-0001`), and the backend resolves that active credential to the real `deviceCode` before ingesting telemetry.

`AT+QCELLLOC` is not documented for EG800K, so it is intentionally not used as an LBS fallback. Implementing real LBS on this kit requires a separate cell-location provider: read serving-cell identifiers from a confirmed EG800K-supported command, send them to a backend endpoint/provider, and return latitude, longitude, and an accuracy value. Do not emit guessed coordinates as `LBS` telemetry.
