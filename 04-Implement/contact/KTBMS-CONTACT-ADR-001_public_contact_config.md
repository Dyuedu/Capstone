# ADR-CONTACT-001 — Public Contact Site Config via `system_policies`

**Status:** `Accepted`
**Date:** `2026-08-05`
**Deciders:** Backend Team · Web Frontend · Product (VentourKids)
**Context tags:** #public-website #admin-config #storage #system-policy
**US References:** `UC-PUB-0x Contact / Liên hệ` (derived — Public Website & Tour Discovery)
**BR References:** `BR-109` (tên hệ thống VentourKids), `CONTACT-BR-001`..`CONTACT-BR-004` (derived — xem EDS)

---

## Context — Bối cảnh

Landing VentourKids có anchor `#contact` trong footer nhưng **chưa có trang Liên hệ** và thông tin (email, SĐT, địa chỉ) đang **hard-code / placeholder**. Admin cần sửa được thông tin công khai khi đổi hotline/địa chỉ mà không redeploy FE.

Ràng buộc:

- Stack hiện tại: Spring Boot + PostgreSQL; config động kiểu chatbot đã dùng bảng `system_policies` + `SystemPolicyJsonService`.
- Trang Liên hệ là **public** (guest); form liên hệ hướng tới **nhà trường / School Rep**, không phải CRM đầy đủ.
- Tránh tạo bảng mới nếu chỉ lưu metadata hiển thị.

## Options Considered — Các lựa chọn đã xem xét

| Option | Mô tả | Pros | Cons |
|--------|-------|------|------|
| A | Hard-code trong FE / `.env` | Nhanh | Admin không sửa; sai lệch production |
| B | Bảng mới `contact_settings` (1 row) | Schema rõ | Thừa — trùng vai trò `system_policies` |
| C | **Reuse `system_policies` JSON** (code `CONTACT_SITE`, giống `CHATBOT`) | Không migration schema; pattern đã có; Admin UI quen | Query theo code; JSON schema cần validate |
| D | Lưu luôn mọi inquiry vào bảng `contact_inquiries` (Phase 1) | Có CRM lead | Scope lớn hơn; PII retention; chưa có backlog Sales |

## Decision — Quyết định

Chọn **Option C** cho cấu hình hiển thị công khai.

- Policy code: `CONTACT_SITE`
- Category: `PUBLIC_SITE` (hoặc `SITE_CONFIG`)
- JSON fields: email, phone, address, workingHours, supportEmail?, privacyEmail?, formEnabled, introText?
- Public API đọc config (no auth); Admin API ghi (permission).
- **Phase 1 form submit:** không tạo bảng inquiry — `mailto:` tới email config **hoặc** client-only success toast; ghi rõ trong UI nếu chưa gửi server.
- **Phase 2 (ADR tiếp theo nếu cần):** `contact_inquiries` + rate-limit + notify Sales.

## Rationale — Lý do

- Cùng pattern `AiChatbotConfigService` + `SystemPolicyJsonService` → ít rủi ro, không DDL mới.
- Tách rõ **public display config** (không secret) khỏi SMTP credentials (không lưu trong policy này).
- Đủ cho Report / demo / vận hành thật khi Admin cập nhật hotline.

## Consequences — Hệ quả

**Positive:**

- Admin sửa email/SĐT/địa chỉ không cần deploy.
- Landing Footer + `/contact` dùng một nguồn sự thật.
- Không migration bảng mới.

**Negative (trade-offs accepted):**

- JSON schema evolve bằng versioning mềm trong DTO (default khi field thiếu).
- Form Phase 1 không lưu lịch sử lead trên server.

**Risks:**

- Admin nhập email/SĐT sai → trang public hiển thị sai (giảm thiểu: validate format + preview).
- Public endpoint bị scrape (chấp nhận — đây là thông tin cố ý công khai).

**Compliance Impact:**

- Config hiển thị: **Public / Internal** — không phải Sensitive-PII.
- Nếu sau này lưu form inquiry: payload có thể chứa PII (tên, SĐT) → cần retention + DPO (ADR-CONTACT-002).

**Decisions unlocked (ADR tiếp theo có thể viết):**

- ADR-CONTACT-002: Persist contact inquiries + rate limit + Sales notify.
- ADR-CONTACT-003: Multi-language contact copy (VI/EN).

---

## §AI Prompt Constraint ⭐ CASE 2.0 — BẮT BUỘC

```
Theo ADR-CONTACT-001:
1. PHẢI lưu cấu hình liên hệ công khai trong bảng system_policies với code CONTACT_SITE (JSON value_jsonb) qua SystemPolicyJsonService — KHÔNG tạo bảng contact_settings.
2. KHÔNG hard-code email/SĐT/địa chỉ production trong FE; đọc từ GET public contact config (có fallback mặc định an toàn nếu policy chưa seed).
3. KHÔNG lưu SMTP secret / API key trong CONTACT_SITE JSON — chỉ field hiển thị công khai.
4. Public GET không yêu cầu JWT; Admin PUT yêu cầu permission SYSTEM_POLICY_MANAGE (hoặc CONTACT_SITE_MANAGE nếu seed riêng) + audit updated_by.
5. Phase 1: KHÔNG tạo bảng contact_inquiries; form chỉ mailto hoặc client acknowledge. Persist inquiry = ADR-CONTACT-002.
6. Layer: Controllers mỏng; ContactSiteConfigService chịu đọc/ghi JSON + defaults; FE landing/contact/footer cùng consume public DTO.
```

---
*Template version 2.0 — PrivacyOps Architecture Team — Tích hợp CASE 2.0*
*Section đánh dấu ⭐ là bổ sung mới từ CASE 2.0 methodology.*
