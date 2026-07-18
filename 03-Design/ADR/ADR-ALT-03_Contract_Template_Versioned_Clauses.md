# ADR-ALT-03 — Contract Template trong DB: versioned + cấu trúc theo điều khoản, sinh tài liệu Word chuẩn

**Status:** `Proposed`
**Date:** 2026-07-09
**Deciders:** GiapPQ (chờ review), Claude (AI-assisted)
**Context tags:** #contract #template #document-generation #word-export #clause-diff
**US References:** *(phát sinh từ câu hỏi stakeholder 2026-07-09: "template dang duoc xu ly nhu the nao... lam sao de format cua contract document duoc gen ra that chuan thi moi thuc su giam thieu duoc thoi gian xu ly contract cua sale")*
**BR References:** `BR-11` (file ký trước khi submit), `BR-61` (ràng buộc file PDF ≤10MB) — không đổi; BR mới xem §Consequences

---

## Context — Bối cảnh

**Hiện trạng template (đã xác minh trực tiếp trong code, 2026-07-09):**

1. Entity `ContractTemplate` (`id, name, content text`) + bảng `contract_templates` (V17) + tham số `contractTemplateId` trong `createDraft` **tồn tại nhưng chưa từng chạy**: không có endpoint/màn hình quản lý template, không có row seed nào, FE không bao giờ truyền `contractTemplateId`.
2. Template "thật" đang **hardcode trong Java** — text block trong `ContractServiceImpl.generateContentFromBooking()`, merge dữ liệu bằng `%s` theo vị trí. Sửa một điều khoản = sửa code, build, deploy.
3. Nội dung hợp đồng là **1 chuỗi text phẳng** → không thể biết *điều khoản nào* bị sale sửa tay so với chuẩn → cơ chế "duyệt có điều kiện khi lệch template" của ADR-ALT-02 **không thể tự động hoá** với cấu trúc này.
4. Xuất file hiện tại: FE tự build HTML-in-`.doc`, toàn bộ nội dung bọc trong `<pre>` — mở lên là khối chữ thô, sale vẫn phải tự căn giữa quốc hiệu, bôi đậm tên điều, kẻ bảng chữ ký (~15–20 phút "trang điểm" mỗi hợp đồng) → mục tiêu giảm thời gian xử lý chưa đạt.

## Options Considered — Các lựa chọn đã xem xét

| Option | Mô tả | Pros | Cons |
|---|---|---|---|
| A | Template = 1 blob text trong DB với `{{placeholder}}` | Ít bảng; sửa template không cần deploy | Diff "điều khoản nào lệch" = diff cả văn bản (nhiễu, khó highlight); không phân biệt được clause bắt buộc/được sửa |
| B | **Template versioned + cấu trúc theo điều khoản (clause):** bảng `contract_template_clauses` (heading, body chứa `{{placeholder}}`, sort_order, editable, required); template đã dùng là **bất biến** — sửa tạo version mới; Contract snapshot `clauses` + `variables` (JSONB), giữ nguyên placeholder trong DB, chỉ render lúc xuất | Diff = so sánh equality từng `clause.body` với template version gốc → máy phát hiện chính xác điều khoản lệch, phục vụ routing ADR-ALT-02; merge số liệu ≠ sửa điều khoản (tách bạch tuyệt đối); audit 6 tháng sau vẫn đối chiếu đúng bản template gốc | Nhiều bảng hơn; cần catalog placeholder + validation |
| C | Bỏ template DB, nhảy thẳng lên file `.docx` skeleton + thư viện merge (poi-tl) | Format Word hoàn hảo ngay | Nội dung nằm trong file binary → không diff được điều khoản (mất khả năng routing duyệt); phụ thuộc thư viện ngay từ đầu; admin sửa điều khoản phải sửa file docx |

**Về chất lượng format xuất file (độc lập với cách lưu):**

| Bước | Cách làm | Đặc điểm |
|---|---|---|
| F1 | Nâng cấp HTML-in-`.doc` hiện có: render từ clause ra HTML ngữ nghĩa (quốc hiệu căn giữa + đậm, heading điều khoản đậm, thông tin 2 bên + khối chữ ký là bảng 2 cột, Times New Roman 13pt, giãn dòng 1.5, lề trang qua mso CSS); chuyển việc build file từ FE về backend `GET /contracts/{id}/export` | **0 dependency mới**, làm được ngay; Word/Google Docs/LibreOffice mở tốt; một nguồn format duy nhất + log được ai xuất |
| F2 | `.docx` thật bằng skeleton: admin/TM thiết kế 1 file `.docx` trong Word (logo, header/footer, số trang, style) với `{{placeholder}}` + vòng lặp danh sách điều khoản; backend merge bằng **poi-tl** (Apache POI) | Chuẩn hình thức tuyệt đối theo brand công ty; đúng mô hình CLM: **DB giữ nội dung để diff/duyệt, docx skeleton giữ hình thức** — hai mối quan tâm tách hẳn |

## Decision — Quyết định

Chọn **Option B** cho lưu trữ, lộ trình format **F1 (Phase 1) → F2 (Phase 3)**. Cụ thể:

1. **Schema** (chi tiết EDS-001 §5): `contract_templates` thêm `version (int)`, `status (DRAFT/ACTIVE/RETIRED)`; unique `(name, version)`. Bảng mới `contract_template_clauses(id, template_id, sort_order, heading, body, editable, required)`. `contracts` thêm `template_version`, `clauses JSONB` (snapshot thân điều khoản còn nguyên placeholder), `variables JSONB` (giá trị merge từ booking/đề xuất).
2. **Bất biến:** template có ≥1 contract tham chiếu thì không sửa được — mọi chỉnh sửa tạo `version + 1`. Contract lưu cặp `(contract_template_id, template_version)` nó sinh ra từ đó.
3. **Placeholder catalog cố định** (khởi điểm): `{{ten_truong}} {{nguoi_lien_he}} {{khoi_lop}} {{so_hoc_sinh}} {{so_hdv}} {{so_tracker}} {{so_xe}} {{loai_xe}} {{ngay_tham_quan}} {{don_gia}} {{tong_gia_tri}} {{phan_tram_coc}} {{tien_coc}} {{danh_sach_hoat_dong}} {{thong_tin_khac}}` — validate khi lưu template, placeholder ngoài catalog → lỗi `BKG_PLACEHOLDER_UNKNOWN`.
4. **Diff phục vụ routing (ADR-ALT-02):** so sánh `contract.clauses[i].body` (chuỗi còn nguyên placeholder) với `template_clause.body` bằng equality sau normalize whitespace. Khớp hết → auto `APPROVED_FOR_SIGNING`; có clause `editable=false` bị sửa, clause bị thêm/xoá, hoặc clause `required=true` bị xoá → `PENDING_REVIEW`. Giá trị biến số (giá, cọc) kiểm soát bằng ngưỡng riêng, không dính diff văn bản.
5. **Seed:** nội dung `generateContentFromBooking()` hiện tại chuyển thành **row seed "Hợp đồng dịch vụ tổ chức chuyến tham quan — Mặc định" v1 (ACTIVE)** tách thành 6 điều khoản; sau đó **xoá nhánh sinh nội dung trong code** — `createDraft` luôn đi qua template (mặc định tự chọn template ACTIVE mới nhất), chỉ còn một code path.
6. **Xuất file:** chuyển từ FE về backend (`GET /api/v1/contracts/{id}/export` trả `.doc` Phase 1, `.docx` Phase 3); FE chỉ còn nút tải.

## Rationale — Lý do

- Giá trị cốt lõi không nằm ở "lưu DB thay vì hardcode" mà ở **cấu trúc clause** — nó biến câu hỏi "sale có sửa điều khoản không?" từ việc con người đọc-so-2-văn-bản thành một phép so sánh chuỗi, và là mảnh ghép bắt buộc để ADR-ALT-02 (duyệt có điều kiện) chạy tự động. Option A/C đều làm gãy mảnh này.
- Giữ placeholder trong DB (render lúc xuất) là quyết định nhỏ nhưng quyết định tính đúng của diff: nếu lưu bản đã merge, mọi hợp đồng đều "lệch template" vì số liệu khác nhau.
- F1 trước F2: 80% thời gian "trang điểm" của sale nằm ở căn giữa/đậm/bảng chữ ký — HTML ngữ nghĩa xử được ngay không cần dependency; poi-tl chỉ còn giải quyết 20% cuối (logo, header/footer chuẩn brand) nên xếp Phase 3.

## Consequences — Hệ quả

- Bảng mới + cột mới, seed data — migration reference V21 (xem EDS-001 §5; ddl-auto tạo được bảng/cột mới nhưng seed phải chạy tay).
- `ContractResponse` thêm `templateVersion`, `clauses`, `deviatesFromTemplate` (computed) — màn duyệt TM highlight đúng clause lệch.
- Màn hình mới Phase 2: quản lý template (TM/Admin) — danh sách version, editor clause, activate/retire.
- BR mới đề xuất: `BR-ALT-07` (hợp đồng luôn sinh từ 1 template version ACTIVE; template đã dùng bất biến); `BR-ALT-08` (placeholder ngoài catalog bị từ chối khi lưu template).
- Nhánh `generateContentFromBooking()` bị xoá → test `createDraft_withoutContentOrTemplate_shouldAutoGenerateFromBookingAndVersion` viết lại theo đường template-seed.
- **Phụ thuộc xuôi:** ADR-ALT-02 dùng kết quả diff của ADR này làm điều kiện routing.

**Confidence:** Cao cho cấu trúc clause + versioning (mô hình CLM phổ biến); Trung bình cho danh sách placeholder khởi điểm (sẽ nở theo nhu cầu thật).
