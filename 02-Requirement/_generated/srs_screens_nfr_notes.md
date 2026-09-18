# Screens & NFR alignment notes (SRS §3 / §4.1)

## §3 Screens — map to UC (high level)

### Mobile (ventourkid-mobile)
| Area | Routes (examples) | Primary UCs |
|---|---|---|
| Auth | /login, register, OTP, invite | UC-01–UC-06, UC-43 |
| Parent | /parent/dashboard, consent, face enroll, history | UC-83, UC-95, UC-96, UC-44 |
| Guide/Teacher | dashboards, attendance, offline, closing | UC-47–UC-51, UC-77, UC-70, UC-78 |
| Tracking / SOS | tracking, SOS | UC-55, UC-58, UC-80 |
| Media / Live | timeline, livestream | UC-59–UC-63, UC-102–UC-103 |
| Incidents | incident/* | UC-64–UC-66 |
| Notifications / AI | /notifications, /ai-assistant | UC-67–UC-68, UC-71 |

### Web (ventourkid-web)
| Area | Routes (examples) | Primary UCs |
|---|---|---|
| Public | /home, packages, blog, contact | UC-74–UC-76, UC-106–UC-108 |
| School / Sales | bookings, proposals, contracts | UC-13–UC-23, UC-91–UC-93 |
| Ops / TM | operation plans, tracking, incidents, closing | UC-32–UC-41, UC-34–UC-37, UC-66, UC-70 |
| Admin | users, roles, retention, AI knowledge, analytics | UC-81–UC-82, UC-72–UC-73, UC-90 |
| **Placeholder (deferred)** | /schedule, /documents, /teachers, /messages | Out of scope for UC catalog |

## §4.1 External interfaces (implemented)
| Interface | Use |
|---|---|
| Google OAuth | UC-03 |
| LiveKit | UC-61–UC-63, UC-103 |
| MQTT + HMAC GPS | UC-54–UC-55, UC-86 |
| InsightFace service | UC-48, UC-52 |
| VietOCR | UC-22 |
| FCM | UC-105 |
| Object storage (S3/Supabase) | Media/contract files |
| Elasticsearch / search | UC-104 |
| Map4D | Place/route support |

**Out of scope:** payment gateway; document DMS; Facebook OAuth.
