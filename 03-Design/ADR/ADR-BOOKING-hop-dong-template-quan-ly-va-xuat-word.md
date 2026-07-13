# ADR-BOOKING — Quản lý template hợp đồng (Manager/Admin) + xuất Word thay vì xem bản web

**Status:** `Proposed — luồng phát triển RIÊNG, chưa implement (ghi nhận 2026-07-13)`
**Date:** 2026-07-13
**Deciders:** GiapPQ, Claude (AI-assisted)
**Context tags:** #booking #contract #template #export #word

---

## Tóm tắt vấn đề

Luồng hợp đồng hiện tại (ADR-ALT-02/03) đã chạy được nhưng **chưa hoàn chỉnh** ở 2 điểm mà người dùng nêu khi test:

1. **Chưa có UI cho Manager/Admin tạo & quản lý template.** Template mặc định đang **seed cứng** trong `ContractTemplateSeeder` (v1, 6 clause). Không ai sửa/thêm template qua giao diện được; muốn đổi điều khoản phải sửa code + restart. Cần màn quản lý template versioned (tạo version mới, sửa clause `editable`/`required`, activate/deprecate) cho vai Manager/Admin.
2. **Bản hợp đồng đang hiển thị dạng text trên web** (`contracts.content` render trong `<pre>` ở `UploadContractPage`), nhưng người dùng muốn **bỏ preview web, xuất thẳng file Word** để kiểm tra format chuẩn — vì chỉ khi mở đúng trong Word mới thấy được layout thật (quốc hiệu, canh lề, bảng, chữ ký), và đó mới là thứ cần "chuẩn" để giảm thời gian xử lý của sale.

## Hiện trạng (để không làm lại từ đầu khi implement)

- `ContractTemplate` (version, status ACTIVE) + `ContractTemplateClause` (sortOrder, heading, body chứa `{{placeholder}}`, editable, required) — schema versioned đã có (ADR-ALT-03).
- `ContractTemplateService`: `PLACEHOLDER_CATALOG` cố định + `assertPlaceholdersKnown()` (validate placeholder khi lưu — đã viết sẵn cho UI Phase 2 nhưng chưa có endpoint gọi), `resolveVariables()`, `snapshotClauses()`.
- `ContractExportService`: đã xuất `.doc` (HTML-in-Word + BOM UTF-8) — nút "Xuất file Word" đã có ở bước 3.
- `contracts.clauses`/`variables` (JSONB) snapshot để so sánh diff với template.

## Phạm vi luồng riêng (đề xuất khi làm)

- **Template management API + UI** (Manager/Admin): list/create version, sửa clause, activate/deprecate; dùng lại `assertPlaceholdersKnown()`; quy tắc bất biến template đã có Contract tham chiếu (ADR-ALT-03 BR-ALT-07). Permission mới (vd `CONTRACT_TEMPLATE_MANAGE`) cấp cho TOUR_MANAGER + ADMIN qua seeder.
- **Bỏ/ẩn preview text trên web**, thay bằng nút xuất Word ngay ở bước tạo/soạn (không chỉ sau khi duyệt) để sale/manager kiểm tra format sớm. Cân nhắc giữ một preview tối giản (danh sách heading clause) thay cho `<pre>` toàn văn.
- **Chuẩn hoá format Word**: rà lại `ContractExportService` (font, canh lề, khối quốc hiệu, bảng số liệu, 2 cột chữ ký) để bản `.doc` mở trong MS Word đúng chuẩn hợp đồng VN.

## Vì sao tách luồng riêng (không code chung đợt booking hiện tại)

Đây là một feature độc lập (quản trị template + chất lượng xuất bản), không chặn luồng đề xuất/booking đang test. Người dùng chủ động yêu cầu note lại để phát triển tách bạch, tránh phình phạm vi đợt hiện tại.
