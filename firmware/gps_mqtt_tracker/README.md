# GPS MQTT tracker firmware

Sketch [gps_mqtt_tracker.ino](gps_mqtt_tracker.ino) combines the supplied Quectel GPS/MQTT sketch with the battery-voltage divider measurement. GPIO declarations are unchanged:

- Battery ADC: GPIO 4
- Quectel UART TX/RX: GPIO 21 / GPIO 20
- Quectel enable: GPIO 2
- LED: GPIO 10

Before flashing, replace every `PASTE_...` / `YOUR_...` value using the device provisioning result from the backend. The sketch sends signed MQTT telemetry every 15 seconds: `POSITION` when GPS is fixed and `HEARTBEAT` otherwise. It includes battery level, CSQ signal quality, speed, heading, altitude, nonce, sequence number, and an HMAC-SHA256 signature.

The local Mosquitto broker only exposes TLS on port 8883. Upload its CA certificate into the Quectel module as `UFS:ventourkids-ca.pem` before setting `MQTT_TLS_ENABLED` to `1`; the sketch then configures TLS 1.2 and certificate validation. Set it to `0` only for an explicitly non-production plaintext broker.

Use `mqttTopic` exactly as returned by provisioning. Its topic segment contains the MQTT username (for example `device_vtk-0001`), and the backend resolves that active credential to the real `deviceCode` before ingesting telemetry.
