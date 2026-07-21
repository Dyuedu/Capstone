# ADR-OPPLAN — Gán Operation Plan cho Operator: self-claim (PULL), không round-robin

**Status:** `Proposed` (chờ review — hướng self-claim đã được stakeholder chọn 2026-07-19)
**Date:** 2026-07-19
**Deciders:** GiapPQ, Claude (AI-assisted)
**Context tags:** #operation-plan #assignment #operator #dispatch
**Nghiên cứu nền:** `businessflow.md` §8.1 (nghiên cứu mô hình phân công sales vs operations, kèm sources)

---

## Tóm tắt vấn đề

Sau khi booking CONFIRMED, hệ thống tạo `operation_plans` ở `PENDING_PLANNING` **vô chủ** — không field operator, không cơ chế nhận việc. Cần chốt: operation plan được giao cho Tour Operator Staff **kiểu gì**?

## Bối cảnh

- Hiện code: `OperationPlan` không có field operator; không endpoint gán; plan nằm `PENDING_PLANNING` không ai sở hữu.
- Thiết kế (SRS UC-TM-03, screenflow TM-09): Tour Manager gán tour cho Operator (PUSH).
- Booking phía Sales đã có sẵn pattern **claim** (hàng đợi chưa-ai-nhận + `nextSalesStaffAfter` round-robin khi decline).
- Nghiên cứu §8.1: gán operation plan là **dispatch công việc** (khác gán lead của sales) — round-robin sai bản chất vì bỏ qua lịch/tải/kỹ năng; thực tế field-service/tour-ops dùng dispatcher-assign (PUSH) hoặc self-claim (PULL).

## Quyết định

**Chọn PULL / self-claim** cho MVP:

1. Thêm `operation_plans.lead_operator_staff_profile_id uuid NULL` — operator sở hữu plan.
2. Tour Operator Staff xem **hàng đợi plan `PENDING_PLANNING` chưa ai nhận** (lead = NULL) → `PATCH /api/v1/operation-plans/{id}/claim`:
   - guard role `TOUR_OPERATOR_STAFF`; chặn nếu plan đã có lead khác (409 `OPPLAN_ALREADY_CLAIMED`);
   - set `lead_operator_staff_profile_id = actor`; transition `PENDING_PLANNING → PLANNING`.
3. **Tour Manager override**: TM được reassign lead (đổi người khi operator nghỉ/quá tải) — `PATCH /operation-plans/{id}/assign` (role `TOUR_MANAGER`), ghi history + lý do. Đây là van an toàn cho nhược điểm "không kiểm soát ai nhận cái nào" của PULL.
4. **Bê pattern có sẵn**: tái dùng logic hàng đợi/claim của booking (`findBy...OrUnclaimed`, `claim`) cho nhất quán codebase.

**Chưa làm ở MVP (ghi nhận):** cảnh báo/chặn **trùng ngày** cho cùng operator (capacity-aware) — cần khi 1 operator ôm nhiều chuyến cùng ngày; đưa vào backlog, không chặn go-live vì volume thấp.

## Hệ quả

**Tích cực:** ít thao tác cho TM; nhất quán pattern claim của Sales; tránh bẫy round-robin (không đè lịch/tải); van override cho TM khi cần.
**Trade-off:** không tự cân tải — dựa vào operator tự giác + TM override; chưa chặn trùng ngày (backlog).

## Phương án đã cân nhắc & loại

| PA | Mô tả | Vì sao (không) chọn |
|---|---|---|
| **PULL self-claim** ✅ | operator tự nhận từ pool | đơn giản, có mẫu code, đúng bản chất dispatch cho đội nhỏ |
| PUSH / TM-assign | TM gán từng plan | khớp UC-TM-03 nhưng TM thành nút cổ chai; **giữ lại làm van override** |
| Round-robin operator | rotation tự động | **loại** — dispatch cần lịch/tải/kỹ năng, rotation mù gán 2 tour cùng ngày cho 1 người (§8.1) |

## Liên quan
- `ADR-OPPLAN-state-machine-and-seed.md` (field `lead_operator_staff_profile_id`, transition PLANNING).
- `businessflow.md` §8.1 (nghiên cứu + sources), §3.4 (PENDING_PLANNING→PLANNING).
- Câu hỏi mở #6 (businessflow §9) — phần Sale account-sticky vẫn chờ stakeholder chốt riêng.
