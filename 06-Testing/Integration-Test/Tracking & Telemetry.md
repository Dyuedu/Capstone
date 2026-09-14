# Tracking & Telemetry — Integration Test Cases (chạy tay)

> Module: Theo dõi live / GPS điện thoại HDV / nhận điều phối / cảnh báo tín hiệu  
> UC: TRK-01, TRK-02, TRK-03, TRK-04, SYS-01 · hardware IMEI = OUT  
> IDs: TRK-01 → TRK-10

Đối chiếu Web Theo dõi Live / Bản đồ theo dõi và Mobile Theo dõi. Không theo bảng tham khảo cũ nếu sai (tracker IMEI, MQTT, QR, Parent Web N/A, TRACKER GRANT riêng).

## Hành vi hệ thống (tóm tắt)

- Vị trí live = GPS điện thoại HDV đang cầm (một tín hiệu theo xe). Không phải GPS xe, học sinh, hay IMEI phần cứng.
- LIVE khoảng fix trong ~90s; không thì Mất tín hiệu. Tour hoàn tất → Đã kết thúc theo dõi.
- Guide itinerary bị chặn nếu GPS tắt / từ chối quyền (Cần bật GPS / Cần quyền vị trí). GPS bật nhưng chưa lock: dialog GPS chưa lock được vị trí → lý do → Gửi và tiếp tục.
- Cảnh báo tự sinh (mất tín hiệu / gap override) trên panel Cảnh báo & sự kiện hành trình. Xác nhận khi còn mở. Giải quyết cần ghi chú Ghi chú xử lý.
- Nhận điều phối trên Web khi kế hoạch chưa có TM. Staff thứ hai không thấy nút claim cho cùng plan (không toast xung đột riêng).
- Parent/Teacher map theo xe của con / xe phụ trách. Staff thấy mọi xe trên plan.
- Không có GRANT TRACKER riêng. Không có màn IMEI / QR / broker / emulator.

| Kênh | Lối vào |
|------|---------|
| Web staff / School | Menu Theo dõi Live |
| Web Parent | Menu Bản đồ theo dõi |
| Mobile Guide / Teacher | Bottom Theo dõi |
| Mobile Parent | Theo dõi / Theo dõi hành trình |

Thứ tự gợi ý: board Web (01) → GPS Guide (02, 05–06) → claim (03) → cảnh báo (04) → parent/school (07–09) → N/A phần cứng (10).

---

## Bảng Excel (5 cột — copy)

| Test Case ID | Test Case Description | Test Case Procedure | Expected Results | Pre-conditions |
|--------------|----------------------|---------------------|------------------|----------------|
| Map | TRK-01: list running tours, snapshot, SSE, pick HDV/xe. | Test cases for this group are listed in the rows below. |  | See Pre-conditions on each test case. |
| TRK-01 | [Web] Staff tracking board | 1. Open Theo dõi Live.<br>2. Pick a running tour.<br>3. Confirm map, HDV list, checkpoints, Cảnh báo & sự kiện hành trình.<br>4. Confirm live chip Trực tiếp (or polling fallback). | - Title Theo dõi an toàn chuyến đi.<br>- Map follows guide-phone GPS, not IMEI.<br>- Snapshot / SSE updates (Có tín hiệu or Mất tín hiệu). | Running tour. Staff with tracking view. |
| Phone GPS | SYS-01: Guide grants phone GPS; deny means no ingest. | Test cases for this group are listed in the rows below. |  | See Pre-conditions on each test case. |
| TRK-02 | [Mobile] Guide grants GPS; telemetry on the board | 1. Guide allows OS location.<br>2. Stay on the running tour (map or itinerary).<br>3. Open Mobile Theo dõi; confirm Theo dõi an toàn.<br>4. On Web board, confirm freshness Có tín hiệu after heartbeats. | - Telemetry from the guide phone, not a hardware tracker.<br>- Mobile map shows own assignment.<br>- Web/parent freshness can turn Có tín hiệu. | Guide on a running tour. |
| Claim | TRK-02: Nhận điều phối; second TM does not see the unclaimed button. | Test cases for this group are listed in the rows below. |  | See Pre-conditions on each test case. |
| TRK-03 | [Web] Claim tracking shift | 1. TM opens a claimable plan on Theo dõi Live.<br>2. Click Nhận điều phối.<br>3. Another TM opens tracking: that plan is not in the unclaimed claim UI. | - Toast Đã nhận điều phối chuyến đi.<br>- Map unlocks for the claimant.<br>- No exclusive-lock crash / conflict toast required. | Claimable running tour. TM. |
| Alerts | TRK-03: ack then resolve GPS alerts on the tracking page. | Test cases for this group are listed in the rows below. |  | See Pre-conditions on each test case. |
| TRK-04 | [Web] Acknowledge / resolve GPS alert | 1. Open Cảnh báo & sự kiện hành trình on an open GPS alert.<br>2. Click Xác nhận.<br>3. Click Giải quyết → fill Ghi chú xử lý → Xác nhận giải quyết. | - OPEN → acknowledged then resolved.<br>- Note required to resolve.<br>- Empty Không có cảnh báo đang mở. is OK if none exist — raise one via TRK-05/06 or wait for lost-signal. | Tracking manage / plan approve. Open alert or can trigger one. |
| GPS gap | TRK-04: gap override when GPS is on but not locked; deny GPS blocks itinerary. | Test cases for this group are listed in the rows below. |  | See Pre-conditions on each test case. |
| TRK-05 | [Mobile] GPS gap override then continue | 1. GPS on but no lock (indoor / delay).<br>2. Try a gated itinerary action (checkpoint / attendance / headcount).<br>3. Dialog GPS chưa lock được vị trí → enter a reason → Gửi và tiếp tục. | - Action can continue after the report.<br>- Web may show a gap alert.<br>- Not a hardware-tracker gap. | Guide on a running tour. |
| TRK-06 | [Mobile] Deny location — no LIVE trail | 1. Deny OS location or turn GPS off.<br>2. Try a gated itinerary action.<br>3. Confirm Cần bật GPS or Cần quyền vị trí. | - Gated action blocked (Mở Cài đặt / Đóng).<br>- No false LIVE trail on the Web board. | Guide on a running tour. |
| Parent | Parent map is vehicle-scoped; Web parent tracking is exposed. | Test cases for this group are listed in the rows below. |  | See Pre-conditions on each test case. |
| TRK-07 | [Mobile] Parent tracking own child vehicle | 1. Parent → Theo dõi.<br>2. Confirm Điện thoại HDV nhóm của con.<br>3. Confirm no other family's tour. | - Own-child vehicle only.<br>- Empty Chưa có tín hiệu... is OK if HDV is offline.<br>- Without trip access: Không có chuyến đi trong phạm vi của bạn. | Parent with an active trip link. |
| TRK-08 | [Web] Parent tracking on Web | 1. Parent → Bản đồ theo dõi.<br>2. Pick the child's running tour. | - Same /tracking board; vehicle-scoped markers.<br>- Not N/A — Parent Web menu exists. | Parent with an active trip link. |
| School tracking | School / Teacher view-only live map. | Test cases for this group are listed in the rows below. |  | See Pre-conditions on each test case. |
| TRK-09 | [Web] School views own-tour tracking | 1. School Rep → Theo dõi Live.<br>2. Confirm school tours only.<br>3. Confirm no Nhận điều phối / Giải quyết (view-only). | - Own-school tours only.<br>- Teacher Mobile Theo dõi / Điện thoại HDV xe bạn phụ trách is the field equivalent (optional). | School Rep. |
| Removed hardware GPS | No IMEI / QR / broker / emulator screens. | Test cases for this group are listed in the rows below. |  | See Pre-conditions on each test case. |
| TRK-10 | [Both] No hardware tracker screens | 1. Look on Web and Mobile for IMEI assign/replace, QR provision, MQTT broker, tracking-policy screens. | - Not in the product → N/A. Do not fail the suite.<br>- Live map is guide-phone GPS only. | Staff. |

## Bảng Excel (bilingual đầy đủ)

| Test Case ID | Description (EN) | Description (VI) | Platform | Pre-conditions | Procedure (EN) | Procedure (VI) | Expected (EN) | Expected (VI) | Screenshot must show (EN) | Screenshot must show (VI) | # Screenshots |
|--------------|------------------|------------------|----------|----------------|----------------|----------------|---------------|---------------|---------------------------|---------------------------|---------------|
| TRK-01 | [Web] Staff tracking board | [Web] Bảng theo dõi staff | Web | Running tour; staff | 1. Theo dõi Live. 2. Pick tour. 3. Read map + alerts. | 1. Theo dõi Live. 2. Chọn tour. 3. Xem map + cảnh báo. | Guide-phone map + SSE. Not IMEI. | Map GPS điện thoại HDV + SSE. Không IMEI. | Title + map + list. | Title + map + list. | 1 |
| TRK-02 | [Mobile] Guide GPS telemetry | [Mobile] Guide bật GPS, board có tín hiệu | Mobile | Guide; running tour | 1. Allow location. 2. Open Theo dõi. 3. Check Web Có tín hiệu. | 1. Cho phép vị trí. 2. Mở Theo dõi. 3. Web Có tín hiệu. | Phone ingest; own map. | GPS điện thoại; map của mình. | Mobile map or Web Có tín hiệu. | Map Mobile hoặc Web Có tín hiệu. | 1 |
| TRK-03 | [Web] Claim shift | [Web] Nhận điều phối | Web | Claimable tour; TM | 1. Nhận điều phối. 2. Other TM: no claim button. | 1. Nhận điều phối. 2. TM khác không thấy nút claim. | Toast claimed. No crash. | Toast đã nhận. Không crash. | Button + toast or unlocked map. | Nút + toast hoặc map mở. | 1 |
| TRK-04 | [Web] Ack/resolve alert | [Web] Xác nhận / giải quyết cảnh báo | Web | Open alert | 1. Xác nhận. 2. Giải quyết + Ghi chú xử lý. | 1. Xác nhận. 2. Giải quyết + ghi chú. | Resolved; note required. | Đã giải quyết; bắt buộc ghi chú. | Alert panel + dialog. | Panel cảnh báo + dialog. | 1 |
| TRK-05 | [Mobile] GPS gap override | [Mobile] Gửi và tiếp tục khi chưa lock GPS | Mobile | Guide | 1. Gated action. 2. Gửi và tiếp tục. | 1. Thao tác bị chặn. 2. Gửi và tiếp tục. | Continues; gap alert OK. | Đi tiếp; cảnh báo gap OK. | Dialog + reason. | Dialog + lý do. | 1 |
| TRK-06 | [Mobile] Deny GPS blocks | [Mobile] Từ chối GPS thì không LIVE | Mobile | Guide | 1. Deny GPS. 2. Try gated action. | 1. Tắt/từ chối GPS. 2. Thao tác itinerary. | Cần bật GPS. No false trail. | Cần bật GPS. Không trail giả. | Gate dialog. | Dialog Cần bật GPS. | 1 |
| TRK-07 | [Mobile] Parent own-child map | [Mobile] Parent theo dõi xe của con | Mobile | Parent; active trip | 1. Theo dõi. 2. Confirm own vehicle. | 1. Theo dõi. 2. Chỉ xe của con. | Own vehicle. Empty OK. | Chỉ xe con. Trống vẫn pass. | Title + map or empty. | Title + map hoặc trống. | 1 |
| TRK-08 | [Web] Parent tracking | [Web] Parent Bản đồ theo dõi | Web | Parent; active trip | 1. Bản đồ theo dõi. 2. Pick child tour. | 1. Bản đồ theo dõi. 2. Chọn tour con. | Web menu exists; scoped. | Có menu Web; đúng scope. | Parent tracking page. | Trang theo dõi parent. | 1 |
| TRK-09 | [Web] School own-tour tracking | [Web] Trường xem tracking tour mình | Web | School Rep | 1. Theo dõi Live. 2. Confirm view-only. | 1. Theo dõi Live. 2. Chỉ xem. | Own school; no claim/resolve. | Chỉ tour trường; không claim/resolve. | School board, no TM buttons. | Board trường, không nút TM. | 1 |
| TRK-10 | [Both] No hardware tracker UI | [Both] Không màn tracker IMEI | Both | Staff | 1. Look for IMEI/QR/broker screens. | 1. Tìm màn IMEI/QR/broker. | N/A removed. | N/A đã gỡ. | N/A note. | Ghi N/A. | 1 |
