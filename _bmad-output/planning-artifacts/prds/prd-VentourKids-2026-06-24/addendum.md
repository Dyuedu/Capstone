# VentourKids PRD — Addendum

## Technical Architecture Decisions

### Dual-Embedding Face Recognition
- **Mobile (TFLite MobileFaceNet 192D):** On-device inference giảm tải server. Enrollment yêu cầu tối thiểu 5 samples (straight, left, right). ML Kit detect → validate landmarks/pose → align crop → TFLite embedding.
- **Server (InsightFace buffalo_l 512D):** Python worker chạy offline job. Dùng cho photo classification (ảnh tập thể), không dùng cho realtime attendance. ArcFace angular margin tối ưu phân tách identity.
- **Không cross-match:** 192D và 512D từ hai model khác nhau, khác embedding space. Match phải trong cùng dimension.
- **pgvector:** PostgreSQL extension cho vector similarity search cả 192D và 512D.

### Authentication Dual-Platform Strategy
- **Web:** HttpOnly Secure SameSite=Strict cookies. Frontend không bao giờ lưu JWT/refresh token trong Web Storage.
- **Mobile:** JSON body + Authorization header. Token lưu trong `flutter_secure_storage`.
- **Refresh rotation:** Opaque 256-bit random token, hash lưu PostgreSQL. Reuse detection → revoke toàn bộ session.

### SMS Gateway
- Hiện tại: Termux + Termux:API trên Android → Cloudflare Tunnel → HTTPS endpoint.
- Endpoint: `https://sms.ventourkidsms.io.vn/sms/send`
- Cần review cho production: có thể chuyển sang Twilio, Vonage, hoặc Vietnam SMS provider.

## Rejected Alternatives

| Decision | Rejected Alternative | Reason |
|---|---|---|
| School-managed paper authorization | Dynamic parent consent on app | Quá phức tạp cho MVP; trường đã có quy trình giấy ủy quyền |
| Vehicle-based GPS tracking | Group-level GPS tracking | Không thực tế gán tracker cho nhóm abstract; xe là đơn vị tracking tự nhiên |
| TFLite on-device attendance | Server-side face matching for attendance | Giảm latency, giảm tải server, hoạt động khi mạng yếu |
| Dual embedding (192D + 512D) | Single embedding model | MobileFaceNet nhẹ cho mobile nhưng thiếu accuracy cho ảnh tập thể; InsightFace mạnh nhưng quá nặng cho mobile |

## Epic-to-Feature Mapping

| PRD Feature | SRS Epics |
|---|---|
| 4.1 Public Website | Epic 01 |
| 4.2 Authentication | Epic 02 |
| 4.3 School Booking | Epic 08, 10, 12 |
| 4.4 Authorization | Epic 05 (partial) |
| 4.5 Face Recognition | Epic 09 (partial), 14 |
| 4.6 GPS Tracking | Epic 15 |
| 4.7 Parent Portal | Epic 05, 06, 07 |
| 4.8 Incident | Epic 17 |
| 4.9 Media & Livestream | Epic 18 |
| 4.10 Sales & Payment | Epic 10, 19 |
| 4.11 Notification | Epic 04 |
| 4.12 AI Assistant | Epic 03 |
| 4.13 Admin | Epic 20 |
| 4.14 Offline | Epic 16 |
