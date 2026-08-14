#!/bin/sh
set -eu

: "${MQTT_DYNSEC_ADMIN_USERNAME:=ventourkids-api}"
: "${MQTT_DYNSEC_ADMIN_PASSWORD:?MQTT_DYNSEC_ADMIN_PASSWORD is required}"
: "${MQTT_TLS_TRUSTSTORE_PASSWORD:?MQTT_TLS_TRUSTSTORE_PASSWORD is required}"

CERT_DIR=/mosquitto/certs
DYNSEC_DIR=/mosquitto/dynamic-security
mkdir -p "$CERT_DIR" "$DYNSEC_DIR" /mosquitto/data

if [ ! -s "$CERT_DIR/ca.crt" ] || [ ! -s "$CERT_DIR/ca.key" ]; then
  openssl req -x509 -newkey rsa:4096 -sha256 -days 3650 -nodes \
    -subj "/CN=VentourKids MQTT Local CA" \
    -keyout "$CERT_DIR/ca.key" -out "$CERT_DIR/ca.crt"
fi

if [ ! -s "$CERT_DIR/server.crt" ] || [ ! -s "$CERT_DIR/server.key" ]; then
  openssl req -newkey rsa:3072 -sha256 -nodes \
    -subj "/CN=mqtt" \
    -keyout "$CERT_DIR/server.key" -out "$CERT_DIR/server.csr"
  openssl x509 -req -sha256 -days 825 \
    -in "$CERT_DIR/server.csr" \
    -CA "$CERT_DIR/ca.crt" -CAkey "$CERT_DIR/ca.key" -CAcreateserial \
    -extfile /init/server-ext.cnf \
    -out "$CERT_DIR/server.crt"
  rm -f "$CERT_DIR/server.csr"
fi

# Java KeyStore must contain the CA as a trustedCertEntry. `openssl pkcs12 -nokeys`
# often produces a PKCS#12 that OpenJDK loads with 0 aliases, breaking MQTT TLS.
rm -f "$CERT_DIR/truststore.p12"
keytool -importcert -noprompt \
  -alias ventourkids-mqtt-ca \
  -file "$CERT_DIR/ca.crt" \
  -keystore "$CERT_DIR/truststore.p12" \
  -storetype PKCS12 \
  -storepass "$MQTT_TLS_TRUSTSTORE_PASSWORD"

if [ ! -s "$DYNSEC_DIR/dynamic-security.json" ]; then
  mosquitto_ctrl dynsec init \
    "$DYNSEC_DIR/dynamic-security.json" \
    "$MQTT_DYNSEC_ADMIN_USERNAME" \
    "$MQTT_DYNSEC_ADMIN_PASSWORD"
fi

chown -R 1883:1883 "$CERT_DIR" "$DYNSEC_DIR" /mosquitto/data
chmod 0644 "$CERT_DIR/ca.crt" "$CERT_DIR/server.crt" "$CERT_DIR/truststore.p12"
chmod 0640 "$CERT_DIR/ca.key" "$CERT_DIR/server.key" "$DYNSEC_DIR/dynamic-security.json"
