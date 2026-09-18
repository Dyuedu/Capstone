# ENGINEERING DOCUMENTATION STANDARD (EDS) v2.0

# Quy chuẩn Tài liệu Kỹ thuật và Đặc tả Hiện thực hóa

| Field                    | Value                                              |
| ------------------------ | -------------------------------------------------- |
| **Document ID**    | `KTBMS-CONTACT-IMP-001`                          |
| **Version**        | `1.1`                                            |
| **Date**           | `2026-08-05`                                     |
| **Status**         | `Implemented (Phase 1)`                          |
| **Document Owner** | `Chien`                                          |
| **Author**         | `Chien — Engineering`                            |
| **Reviewed by**    | `[Tech Lead] — Pending`                          |
| **DPO Sign-off**   | `N/A — Phase 1 không persist PII inquiry`        |
| **Approved by**    | `[Principal Architect] — Pending`                |
| **Last Review**    | `2026-08-05`                                     |
| **Based on EDS**   | `v2.0 / CASE 2.0`                                |

---

## CHANGELOG

> **Policy 4.4 — Immutable History:** Không bao giờ xóa thông tin cũ. Mọi thay đổi phải ghi vào bảng này.

| Ngày      | Người thực hiện | Nội dung thay đổi                                                                 |
| ---------- | ------------------- | ------------------------------------------------------------------------------------ |
| 2026-08-05 | Chien               | Tạo EDS — Public Contact page + Admin-configurable CONTACT_SITE via system_policies |
| 2026-08-05 | Chien               | Implement Phase 1: API public/admin, seed V85, ContactPage, Admin UI, landing links |

---

## MỤC LỤC

1. [Tổng quan Module](#1-tổng-quan-module)
2. [Ma trận Truy vết (Traceability Matrix)](#2-ma-trận-truy-vết-traceability-matrix)
3. [Architecture Decision Records (ADR)](#3-architecture-decision-records-adr)
4. [Non-Functional Requirements & SLA](#4-non-functional-requirements--sla)
5. [Static Modeling (Mô hình Tĩnh)](#5-static-modeling-mô-hình-tĩnh)
6. [Dynamic Modeling (Mô hình Động)](#6-dynamic-modeling-mô-hình-động)
7. [Domain Event Catalog](#7-domain-event-catalog)
8. [Interface Specification (Đặc tả Giao diện)](#8-interface-specification-đặc-tả-giao-diện)
9. [API Specification](#9-api-specification)
10. [Bảng mã lỗi (Error Codes)](#10-bảng-mã-lỗi-error-codes)
11. [Quy trình Triển khai (Step-by-Step)](#11-quy-trình-triển-khai-step-by-step)
12. [Rollback & Incident Runbook](#12-rollback--incident-runbook)
13. [Kịch bản Kiểm thử Chi tiết](#13-kịch-bản-kiểm-thử-chi-tiết)
14. [Phương pháp Xác minh](#14-phương-pháp-xác-minh)
15. [Mẫu thử thực tế (API Verification Samples)](#15-mẫu-thử-thực-tế-api-verification-samples)
16. [Bảng tổng hợp phân quyền (Authorization Matrix)](#16-bảng-tổng-hợp-phân-quyền-authorization-matrix)
17. [AI Prompt Constraints (CASE 2.0)](#17-ai-prompt-constraints-case-20)

---

## 1. Tổng quan Module

Module cung cấp **trang Liên hệ công khai** cho VentourKids (nhà trường / School Rep / phụ huynh hỏi hợp tác) và cho phép **Admin cấu hình** email, hotline, địa chỉ, giờ làm việc mà không redeploy.

| Field                         | Value                                                                 |
| ----------------------------- | --------------------------------------------------------------------- |
| **Module Name**         | Public Contact & Site Contact Config                                  |
| **Bounded Context**     | Public Website / Admin Site Config                                    |
| **Data Classification** | Public (display fields); Internal (admin update audit)                |
| **Compliance Scope**    | N/A Phase 1 (no inquiry persistence); PDPD nếu Phase 2 lưu form PII |
| **Upstream Dependencies** | IAM/RBAC, `SystemPolicyJsonService`, `system_policies`             |
| **Downstream Consumers**  | Landing Footer, `/contact` page, (optional) Privacy contact block   |

### 1.1 Phạm vi (In-scope) — Phase 1

- Public route `/contact` (style landing, tiếng Việt ưu tiên).
- Public `GET` contact config.
- Admin UI + `GET/PUT` cập nhật `CONTACT_SITE`.
- Footer / nav “Liên hệ” trỏ `/contact`.
- Form liên hệ: validate FE; submit Phase 1 = `mailto:` tới email config **hoặc** acknowledge không gửi server (theo feature flag `formEnabled`).

### 1.2 Ngoài phạm vi (Out-of-scope) Phase 1

- Bảng `contact_inquiries` / CRM lead (→ ADR-CONTACT-002).
- Captcha / Zalo OA / Google Maps embed bắt buộc.
- Mobile app Contact screen riêng.
- SMTP server credentials trong policy JSON.

### 1.3 Nguồn yêu cầu & ADR

- Landing hiện tại: `shared/landing` (`#contact` footer placeholder).
- Pattern tham chiếu: `AiChatbotConfigService` + `CHATBOT` policy.
- ADR: [`KTBMS-CONTACT-ADR-001_public_contact_config.md`](./KTBMS-CONTACT-ADR-001_public_contact_config.md).

---

## 2. Ma trận Truy vết (Traceability Matrix)

| Requirement ID   | Loại          | Mô tả yêu cầu                                              | Thành phần Code (target)                               | Compliance Target      | ADR liên quan     |
| ---------------- | ------------- | ------------------------------------------------------------- | ------------------------------------------------------ | ---------------------- | ----------------- |
| UC-PUB-CONTACT   | Use Case      | Guest xem trang Liên hệ + thông tin chính thức          | `ContactPage`, `PublicContactController`             | Public access          | ADR-CONTACT-001   |
| CONTACT-BR-001   | Business Rule | Thông tin liên hệ công khai Admin sửa được, không hard-code prod | `ContactSiteConfigService`, Admin page               | Operability            | ADR-CONTACT-001   |
| CONTACT-BR-002   | Business Rule | Public API chỉ trả field hiển thị; không lộ secret        | `ContactSitePublicResponse`                            | Confidentiality        | ADR-CONTACT-001   |
| CONTACT-BR-003   | Business Rule | Phase 1 không persist nội dung form inquiry lên DB        | FE form / mailto                                       | Data minimization      | ADR-CONTACT-001   |
| CONTACT-BR-004   | Business Rule | CTA phụ: gói tour + đăng ký School Rep                    | `ContactPage` links                                    | B2B funnel             | —                 |
| BR-109           | Business Rule | Tên hệ thống VentourKids thống nhất                       | Copy UI                                                | Naming                 | —                 |
| ADR-CONTACT-001  | Decision      | Dùng `system_policies` code `CONTACT_SITE`              | `SystemPolicyJsonService`                              | Storage reuse          | —                 |

---

## 3. Architecture Decision Records (ADR)

> Chi tiết đầy đủ: `KTBMS-CONTACT-ADR-001_public_contact_config.md`. Tóm tắt dưới đây.

### ADR-CONTACT-001 — Public Contact Site Config via `system_policies`

| Field          | Value        |
| -------------- | ------------ |
| **Status**   | `Accepted` |
| **Deciders** | Backend · Web · Product |
| **Date**     | `2026-08-05` |

#### Bối cảnh

Cần trang Liên hệ + Admin sửa email/SĐT/địa chỉ; tránh bảng settings mới.

#### Các phương án

| Phương án | Mô tả | Kết quả |
|-----------|-------|---------|
| A | Hard-code FE | Rejected |
| B | Bảng `contact_settings` | Rejected (thừa) |
| C | `system_policies` JSON `CONTACT_SITE` | **Selected** |
| D | Persist inquiries Phase 1 | Deferred → ADR-CONTACT-002 |

#### Quyết định

Option **C**. Không DDL mới. Form Phase 1 không lưu DB.

#### Hệ quả

+ Một nguồn sự thật cho Footer + Contact page.  
− JSON schema cần default khi thiếu field.  
Compliance: Phase 1 không PII inquiry store.

---

## 4. Non-Functional Requirements & SLA

### 4.1. Performance & Availability

| Category     | Requirement            | Target SLA | Measurement     |
| ------------ | ---------------------- | ---------- | --------------- |
| Latency      | Public GET config p99  | `< 300ms`  | k6 / actuator   |
| Availability | Public contact page    | `99.5%`    | Uptime          |
| Caching      | Optional short TTL     | `≤ 60s` FE | client memo     |

### 4.2. Data Integrity & Retention

| Category   | Requirement                         | Target        | Notes                          |
| ---------- | ----------------------------------- | ------------- | ------------------------------ |
| Durability | Policy row không mất khi update     | RPO ≈ 0       | DB transaction                 |
| Audit      | `updated_by` + `updated_at`       | Always        | system_policies                |
| Retention  | Inquiry body                       | N/A Phase 1   | Không lưu                      |

### 4.3. Security

| Category           | Requirement                         | Target              |
| ------------------ | ----------------------------------- | ------------------- |
| Public endpoint    | No secrets in response              | DTO whitelist       |
| Admin update       | Permission-gated                    | §16                 |
| Input validation   | Email/phone format on PUT           | Bean Validation     |
| Abuse (form)       | Phase 1 mailto — limited server abuse | N/A server POST   |

### 4.4. Scalability

Tải thấp (ít request hơn blog). Horizontal scale API gateway đủ. Không cần cache phân tán Phase 1.

---

## 5. Static Modeling (Mô hình Tĩnh)

### 5.1. Class Diagram (PlantUML)

```plantuml
@startuml Contact_ClassDiagram
skinparam classAttributeIconSize 0
skinparam backgroundColor #FAFAFA
skinparam ClassBorderColor #2E75B6
skinparam ClassHeaderBackgroundColor #D5E8F0

class PublicContactController <<Controller>> {
  + getPublicConfig(): ContactSitePublicResponse
}

class AdminContactConfigController <<Controller>> {
  + getAdminConfig(): ContactSiteAdminResponse
  + updateConfig(req, actorId): ContactSiteAdminResponse
}

class ContactSiteConfigService {
  + getPublicConfig(): ContactSitePublicResponse
  + getAdminConfig(): ContactSiteAdminResponse
  + updateConfig(actorId, req): ContactSiteAdminResponse
  - defaults(): ContactSiteConfigJson
}

class SystemPolicyJsonService {
  + readAs(code, type)
  + writeJson(...)
}

class SystemPolicy <<Entity>> {
  + id: UUID
  + code: String
  + name: String
  + category: String
  + valueText: String
  + valueJsonb: JsonNode
  + updatedBy: UUID
  + updatedAt: Instant
}

class ContactSiteConfigJson <<record>> {
  + email: String
  + phone: String
  + address: String
  + workingHours: String
  + supportEmail: String
  + privacyEmail: String
  + introText: String
  + formEnabled: boolean
}

class ContactSitePublicResponse <<record>> {
  + email: String
  + phone: String
  + address: String
  + workingHours: String
  + supportEmail: String
  + privacyEmail: String
  + introText: String
  + formEnabled: boolean
}

class UpdateContactSiteRequest <<record>> {
  + email: String
  + phone: String
  + address: String
  + workingHours: String
  + supportEmail: String
  + privacyEmail: String
  + introText: String
  + formEnabled: Boolean
}

PublicContactController --> ContactSiteConfigService
AdminContactConfigController --> ContactSiteConfigService
ContactSiteConfigService --> SystemPolicyJsonService
SystemPolicyJsonService --> SystemPolicy : persist CONTACT_SITE
ContactSiteConfigService ..> ContactSiteConfigJson
ContactSiteConfigService ..> ContactSitePublicResponse : produces
AdminContactConfigController ..> UpdateContactSiteRequest : consumes

note right of SystemPolicy
  Table: system_policies
  code = CONTACT_SITE
  NO new table
end note

@enduml
```

### 5.2. Data Structure

> **Không tạo bảng mới.** Tái sử dụng `system_policies`.

```sql
-- Existing table (no DDL change required for Phase 1)
-- INSERT / UPSERT one row:
-- code       = 'CONTACT_SITE'
-- category   = 'PUBLIC_SITE'
-- name       = 'Public Contact Site Config'
-- value_text = primary email (denormalized for listing)
-- value_jsonb = {
--   "email": "hello@ventourkids.vn",
--   "phone": "+84 ...",
--   "address": "Hà Nội, Việt Nam",
--   "workingHours": "T2–T6, 08:00–17:30",
--   "supportEmail": "support@ventourkids.vn",
--   "privacyEmail": "privacy@ventourkids.vn",
--   "introText": "Liên hệ đội ngũ VentourKids để tư vấn tour trải nghiệm cho nhà trường.",
--   "formEnabled": true
-- }
```

Optional seed migration (data-only): `Vxx__seed_contact_site_policy.sql`.

---

## 6. Dynamic Modeling (Mô hình Động)

### 6.1. Sequence — Guest load Contact page

```plantuml
@startuml Contact_Public_Load
skinparam sequenceArrowThickness 2
skinparam backgroundColor #FAFAFA
autonumber

actor       "Guest (Browser)" as Guest
participant "ContactPage (FE)" as FE
participant "PublicContactController" as API
participant "ContactSiteConfigService" as Svc
participant "SystemPolicyJsonService" as Policy
database    "PostgreSQL\nsystem_policies" as DB

Guest -> FE : GET /contact
FE -> API : GET /api/v1/public/contact-site
API -> Svc : getPublicConfig()
Svc -> Policy : readAs("CONTACT_SITE", ContactSiteConfigJson)
Policy -> DB : SELECT by code
alt Row missing
  Svc -> Svc : apply defaults()
else Row present
  DB --> Policy : value_jsonb
  Policy --> Svc : ContactSiteConfigJson
end
Svc --> API : ContactSitePublicResponse
API --> FE : 200 OK
FE --> Guest : Render info + form (if formEnabled)

@enduml
```

### 6.2. Sequence — Admin update config

```plantuml
@startuml Contact_Admin_Update
skinparam sequenceArrowThickness 2
skinparam backgroundColor #FAFAFA
autonumber

actor       "Admin" as Admin
participant "ContactConfigAdminPage" as FE
participant "AdminContactConfigController" as API
participant "ContactSiteConfigService" as Svc
participant "SystemPolicyJsonService" as Policy
database    "PostgreSQL" as DB

Admin -> FE : Edit email / phone / address
FE -> API : PUT /api/v1/admin/contact-site\nAuthorization Bearer JWT
API -> API : Check SYSTEM_POLICY_MANAGE (or CONTACT_SITE_MANAGE)
API -> Svc : updateConfig(actorId, request)
Svc -> Svc : Validate email/phone formats
Svc -> Policy : writeJson(PUBLIC_SITE, CONTACT_SITE, json, actorId)
Policy -> DB : UPSERT system_policies
DB --> Policy : saved
Svc --> API : ContactSiteAdminResponse
API --> FE : 200 OK
FE --> Admin : Toast success

@enduml
```

### 6.3. Sequence — Form submit (Phase 1)

```plantuml
@startuml Contact_Form_Phase1
skinparam sequenceArrowThickness 2
skinparam backgroundColor #FAFAFA
autonumber

actor "Guest" as Guest
participant "ContactPage" as FE

Guest -> FE : Fill name, email/phone, role, message
FE -> FE : Client validation
alt formEnabled = false
  FE --> Guest : Hide form / show phone+email only
else mailto mode
  FE -> FE : window.location = mailto:{config.email}?subject=...&body=...
else acknowledge-only mode
  FE --> Guest : Toast: đã ghi nhận (không gửi server — Phase 1)
end

note right of FE
  No POST to backend in Phase 1
  (ADR-CONTACT-001)
end note

@enduml
```

---

## 7. Domain Event Catalog

### 7.1. Events Published

| Event Name               | Trigger                    | Publisher                   | Subscriber(s) | Async? |
| ------------------------ | -------------------------- | --------------------------- | ------------- | ------ |
| `ContactSiteConfigUpdated` | Admin PUT thành công     | `ContactSiteConfigService` | Audit log (optional) | No (sync audit via `updated_by`) |

Phase 1: **không bắt buộc** message broker — cập nhật `system_policies.updated_by` là đủ.

### 7.2. Events Consumed

Không có.

### 7.3. Payload Schema (nếu emit audit sau này)

```typescript
interface ContactSiteConfigUpdated {
  eventType: 'ContactSiteConfigUpdated';
  occurredAt: string;
  payload: {
    code: 'CONTACT_SITE';
    updatedBy: string; // account UUID
  };
}
```

---

## 8. Interface Specification (Đặc tả Giao diện)

### 8.1. Service (Java)

```java
public interface ContactSiteConfigService {
    ContactSitePublicResponse getPublicConfig();
    ContactSiteAdminResponse getAdminConfig();
    ContactSiteAdminResponse updateConfig(UUID actorId, UpdateContactSiteRequest request);
}
```

### 8.2. Frontend surfaces

| Surface | Path / location | Behavior |
|---------|-----------------|----------|
| Contact page | `/contact` | Hero ngắn + info từ API + form + CTA packages/register |
| Footer | Landing `#contact` / links | Đọc cùng public API; link “Liên hệ” → `/contact` |
| Admin | `/admin/contact-site` (proposed) | Form edit + Save; permission-gated |
| Nav | `BromoHero` | `Liên hệ` → `/contact` |

UI phải theo style `shared/landing` (không dùng MUI dashboard trên trang public).

---

## 9. API Specification

### 9.1. Endpoints

| Method | Path | Auth | Permission | Mô tả |
|--------|------|------|------------|-------|
| `GET` | `/api/v1/public/contact-site` | None | — | Config hiển thị công khai |
| `GET` | `/api/v1/admin/contact-site` | JWT | `SYSTEM_POLICY_MANAGE`* | Đọc config (admin) |
| `PUT` | `/api/v1/admin/contact-site` | JWT | `SYSTEM_POLICY_MANAGE`* | Cập nhật config |

\* Có thể seed permission riêng `CONTACT_SITE_MANAGE` nếu muốn tách khỏi policy chung — mặc định Phase 1 reuse `SYSTEM_POLICY_MANAGE`.

### 9.2. Response shape (public)

```json
{
  "success": true,
  "message": "OK",
  "data": {
    "email": "hello@ventourkids.vn",
    "phone": "+84 24 xxxx xxxx",
    "address": "Hà Nội, Việt Nam",
    "workingHours": "T2–T6, 08:00–17:30",
    "supportEmail": "support@ventourkids.vn",
    "privacyEmail": "privacy@ventourkids.vn",
    "introText": "…",
    "formEnabled": true
  }
}
```

### 9.3. Update request (admin)

```json
{
  "email": "hello@ventourkids.vn",
  "phone": "+84 24 xxxx xxxx",
  "address": "Hà Nội, Việt Nam",
  "workingHours": "T2–T6, 08:00–17:30",
  "supportEmail": "support@ventourkids.vn",
  "privacyEmail": "privacy@ventourkids.vn",
  "introText": "Liên hệ đội ngũ VentourKids…",
  "formEnabled": true
}
```

---

## 10. Bảng mã lỗi (Error Codes)

| Code | HTTP | Message (EN) | Trigger |
|------|------|--------------|---------|
| `CONTACT_VALIDATION` | 400 | Invalid contact fields | Email/phone/address invalid on PUT |
| `CONTACT_FORBIDDEN` | 403 | Insufficient permission | Missing admin permission |
| `ADM_POLICY_NOT_FOUND` | 404 | System policy not found | Chỉ nếu update bắt buộc row tồn tại và chưa seed (ưu tiên upsert) |

Public GET: **không 404** khi chưa seed — trả defaults.

---

## 11. Quy trình Triển khai (Step-by-Step)

1. **Backend**
   - DTO JSON `ContactSiteConfigJson` + public/admin responses.
   - `ContactSiteConfigService` (mirror chatbot pattern).
   - `PublicContactController`, `AdminContactConfigController`.
   - SecurityConfig: permitAll `GET /api/v1/public/contact-site`.
   - Optional SQL seed `CONTACT_SITE`.
2. **Frontend public**
   - `ContactPage` + route `/contact`.
   - Update `BromoHero` / `FooterSection` links & data binding.
3. **Frontend admin**
   - Page cấu hình liên hệ + menu Admin.
4. **Verify** §15 samples + smoke landing/contact.

---

## 12. Rollback & Incident Runbook

| Scenario | Action |
|----------|--------|
| Config sai (email/phone) | Admin PUT lại giá trị đúng; không cần redeploy |
| Public API down | FE fallback defaults (hardcoded safe placeholders) |
| Cần rollback code | Revert PR; policy row giữ nguyên |
| Lỡ lộ field không public | Chỉ whitelist DTO public; không trả `updatedBy` ra public |

---

## 13. Kịch bản Kiểm thử Chi tiết

| ID | Case | Steps | Expected |
|----|------|-------|----------|
| CT-01 | Public GET no seed | Call public API on empty DB | 200 + defaults |
| CT-02 | Admin PUT | Auth admin, update phone | 200; public GET reflects new phone |
| CT-03 | Guest page | Open `/contact` | Shows email/phone/address from API |
| CT-04 | Nav | Click Liên hệ trên landing | Navigates to `/contact` |
| CT-05 | Forbidden | PUT without permission | 403 |
| CT-06 | Validation | PUT email invalid | 400 `CONTACT_VALIDATION` |
| CT-07 | Form Phase 1 | Submit form | mailto or toast; **no** new DB row |
| CT-08 | Footer | Landing footer shows same email as `/contact` | Consistent |

---

## 14. Phương pháp Xác minh

- Manual: Admin UI → Save → hard refresh `/contact` + landing footer.
- API: curl/httpie samples §15.
- Unit: `ContactSiteConfigServiceTest` (defaults, upsert, validation).
- No E2E bắt buộc Phase 1; Playwright optional.

---

## 15. Mẫu thử thực tế (API Verification Samples)

```bash
# Public
curl -s https://{host}/api/v1/public/contact-site | jq

# Admin update
curl -s -X PUT https://{host}/api/v1/admin/contact-site \
  -H "Authorization: Bearer {JWT}" \
  -H "Content-Type: application/json" \
  -d '{"email":"hello@ventourkids.vn","phone":"+84...","address":"Hà Nội","workingHours":"T2-T6 8:00-17:30","supportEmail":"support@ventourkids.vn","privacyEmail":"privacy@ventourkids.vn","introText":"Tư vấn tour nhà trường","formEnabled":true}'
```

---

## 16. Bảng tổng hợp phân quyền (Authorization Matrix)

| Action | Guest | Parent | School Rep | Sales | Tour Manager | Admin (`SYSTEM_POLICY_MANAGE`) |
|--------|-------|--------|------------|-------|--------------|--------------------------------|
| View `/contact` | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| GET public config | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| GET/PUT admin config | ❌ | ❌ | ❌ | ❌ | ❌ | ✅ |
| Submit form Phase 1 | ✅ (client) | ✅ | ✅ | ✅ | ✅ | ✅ |

---

## 17. AI Prompt Constraints (CASE 2.0)

```
Theo KTBMS-CONTACT-IMP-001 / ADR-CONTACT-001:
1. PHẢI dùng system_policies code CONTACT_SITE + SystemPolicyJsonService — KHÔNG tạo bảng contact_settings / contact_site.
2. PHẢI expose GET /api/v1/public/contact-site (permitAll) và GET/PUT /api/v1/admin/contact-site (permission-gated).
3. Public DTO CHỈ gồm field hiển thị (email, phone, address, workingHours, supportEmail, privacyEmail, introText, formEnabled).
4. KHÔNG lưu SMTP secret trong CONTACT_SITE JSON.
5. Phase 1 form: KHÔNG POST inquiry vào DB; mailto hoặc client acknowledge only.
6. FE public trang /contact + Footer/Nav phải đọc API (fallback defaults nếu lỗi).
7. UI public theo shared/landing style; Admin page riêng trong management/admin.
8. Identity actorId lấy từ JWT principal khi PUT; ghi updated_by trên SystemPolicy.
9. Khi thiếu policy row: public GET trả defaults — không 404.
10. Persist contact_inquiries chỉ khi có ADR-CONTACT-002 được Accepted.
```

---

## Phụ lục A — Defaults đề xuất (seed)

| Field | Default (placeholder — Admin phải sửa production) |
|-------|-----------------------------------------------------|
| email | `hello@ventourkids.vn` |
| phone | *(empty or TBD)* |
| address | `Hà Nội, Việt Nam` |
| workingHours | `T2–T6, 08:00–17:30` |
| privacyEmail | `privacy@ventourkids.vn` |
| formEnabled | `true` |

---

## Phụ lục B — Tài liệu liên quan

| Doc | Path |
|-----|------|
| ADR | `04-Implement/contact/KTBMS-CONTACT-ADR-001_public_contact_config.md` |
| Policy templates | `00-Policy/PHASE-2_ADR.md`, `00-Policy/PHASE-3_EDS.md` |
| Pattern ref | `features/aiassistant` chatbot config + `SystemPolicyJsonService` |
| Landing | `05-Development/ventourkid-web/src/shared/landing/` |
