# Track 12 — Embedded, NFC & IoT

- **Phase 1 (MVP):** NTAG215 NFC cards written with opaque URL (`https://<domain>/e/<token>`) + write-locked after provisioning, scanned via Flutter mobile app.
- **Upgrade Path:** NTAG 424 DNA (dynamic cryptographic signature per tap) + ESP32/PN532 dedicated hospital/ambulance reader posting to `POST /readers/scan`.
