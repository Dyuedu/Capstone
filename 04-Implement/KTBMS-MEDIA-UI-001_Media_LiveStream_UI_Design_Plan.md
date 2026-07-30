# UI DESIGN PLAN — LIVESTREAM MODULE

| Field                | Value                                         |
| -------------------- | --------------------------------------------- |
| **Document ID**      | `KTBMS-MEDIA-UI-001`                          |
| **Version**          | `1.2`                                         |
| **Date**             | `2026-07-29`                                  |
| **Status**           | `Reconciled to code`                          |

> ## ⚠ HIỆN TRẠNG CODE (2026-07-29)
> **Màn `NoConsentPlaceholder` + CTA "Đến Trung tâm Đồng ý" (§consent, LIV-002) đã LỖI THỜI** — commit `f99f132` BỎ consent gate `LIVESTREAM_ACCESS` cho phụ huynh xem livestream. Phụ huynh có **liên kết con ACTIVE + audience scope khớp** (VEHICLE/SELECTED_VEHICLES/TOUR) xem trực tiếp, không qua bước consent. `LIV-002` (403) nay là "không đủ quyền xem" chung (không phải "thiếu consent") — UI có thể hiển thị placeholder "không có quyền xem" thay vì luồng đồng ý. Phần multi-luồng theo xe (chọn `sessionId`) + VOD replay là hiện hành.
| **Module**           | `Media Livestream Management`                  |
| **Platform**         | `Mobile (Flutter) + Web (React/Vite)`         |
| **Document Owner**   | `Frontend Team`                               |
| **Author**           | `Antigravity`                                 |
| **Reviewed by**      | `[ ] Chien — Pending`                         |
| **Based on**         | `KTBMS-MEDIA-IMP-001`, `KTBMS-MEDIA-TDD-001`, `UI_UX_Design_Guidelines.md` |

---

## CHANGELOG

> **Policy 4.4 — Immutable History:** Không bao giờ xóa thông tin cũ.

| Ngày       | Người thực hiện | Nội dung                                                                                                                     |
| ---------- | --------------- | ---------------------------------------------------------------------------------------------------------------------------- |
| 2026-06-25 | Antigravity     | Khởi tạo tài liệu thiết kế UI cho Livestream Module                                                                        |
| 2026-06-26 | Antigravity     | Cập nhật v1.1 — Reflect code đã implement. Xác nhận Tour Guide = Mobile only. Cập nhật trạng thái W-LS-01, W-LS-02. Cập nhật components spec, API binding map. |

---

## MỤC LỤC

1. [Tổng quan Design Plan](#1-tổng-quan-design-plan)
2. [Design Tokens](#2-design-tokens)
3. [Screen Inventory](#3-screen-inventory)
4. [Screen Flow Diagram](#4-screen-flow-diagram)
5. [Chi tiết Màn hình Mobile (Flutter)](#5-chi-tiết-màn-hình-mobile-flutter)
6. [Chi tiết Màn hình Web (React)](#6-chi-tiết-màn-hình-web-react)
7. [Shared Components — Web](#7-shared-components--web)
8. [Error States & Edge Cases](#8-error-states--edge-cases)
9. [API Binding Map](#9-api-binding-map)
10. [Acceptance Criteria](#10-acceptance-criteria)

---

## 1. Tổng quan Design Plan

Module Livestream cần triển khai UI cho **2 nền tảng** với **2 luồng người dùng chính**:

| Luồng | Actor | Nền tảng | Mô tả |
|-------|-------|----------|-------|
| **Luồng 1 — Phát sóng** | Tour Guide | **Mobile (Flutter) — CHỈ MOBILE** | Guide bắt đầu/kết thúc stream, publish camera/mic lên LiveKit từ app di động |
| **Luồng 2 — Xem & Giám sát (Web)** | Admin / Tour Manager / Parent | **Web (React/Vite)** | Admin, Manager theo dõi và giám sát livestream từ dashboard web |

> **⚠️ Lưu ý quan trọng (v1.1):** Tour Guide **KHÔNG có màn hình web**. Toàn bộ luồng phát sóng của Tour Guide (setup, active stream, kết thúc) được thực hiện **100% trên Flutter mobile app**. Web chỉ phục vụ Viewer (Admin, Tour Manager).

**Ràng buộc từ Tài liệu Kỹ thuật (KTBMS-MEDIA-IMP-001):**
- Token được chia 2 loại: `canPublish: true` (Guide — từ Mobile) và `canSubscribe: true` (Viewer — từ Web)
- Chỉ user có quyền `LIVESTREAM_VIEW` permission mới được xem trên Web
- LIVE badge phải pulsing đỏ (CSS keyframe animation, per UI/UX §3.4 và §6.6)
- Màn hình không được hiển thị bất kỳ dữ liệu PII nhạy cảm nào (PDPA/GDPR)

---

## 2. Design Tokens

> Áp dụng từ UI_UX_Design_Guidelines.md, tích hợp vào MUI v9 theme

### Màu sắc cho Livestream

| Token | Value | Dùng trong Livestream |
|-------|-------|-----------------------|
| `--color-accent-red` | `#E53E3E` | LIVE badge nền, nút Stop Stream, Incident buttons |
| `--color-accent-red-light` | `#FED7D7` | Lock icon background (NoConsentPlaceholder) |
| `--color-primary-500` | `#2B6CB0` | Nút Xem, send chat, active controls, links |
| `--color-accent-green` | `#38A169` | Trạng thái CONNECTED, attendance PRESENT |
| `--color-neutral-900` | `#1A202C` | Video background overlay text |
| `--color-neutral-white` | `#FFFFFF` | Text trên video, controls overlay |
| `--color-bg-dark` | `#0F1C2C` | Sidebar header, panel headers, video player bg |
| `--color-bg-dark-2` | `#0A0E1A` | VideoPlayer dark background |

### Typography (Web React — MUI)
- **Heading**: MUI Typography variant `h5`/`h6`, fontWeight 800, letterSpacing -0.5px
- **Body**: MUI Typography variant `body2`, fontSize 13-14px
- **Caption/Meta**: MUI Typography, fontSize 11-12px, color `text.secondary`
- **Duration (monospace)**: `"Roboto Mono", "Courier New", monospace`, fontSize 13-14px, fontWeight 600

### Spacing & Elevation (MUI)
- Paper container: `border: 1px solid divider`, `borderRadius: 2` (= 8px)
- Gap giữa controls: `spacing(1)` — `spacing(2)`
- Video overlay padding: `p: 1.5`
- Chat bubble: `px: 1.5, py: 1`

---

## 3. Screen Inventory

### Mobile (Flutter) — 6 màn hình (CHỈ MOBILE, KHÔNG CÓ WEB)

| ID | Tên màn hình | Actor | Route | Trạng thái |
|----|-------------|-------|-------|------------|
| `M-LS-01` | Live Card on Tour Detail | Tour Guide | trong Tour Detail | Cần thêm |
| `M-LS-02` | Streamer Setup Screen | Tour Guide | `/livestream/setup` | Chưa code |
| `M-LS-03` | Streamer Active Screen | Tour Guide | `/livestream/active` | Chưa code |
| `M-LS-04` | Stream Ended Summary | Tour Guide | `/livestream/ended` | Chưa code |
| `M-LS-05` | Viewer Entry / Consent Check | Parent | `/tours/:id/watch` | Chưa code |
| `M-LS-06` | Viewer Watch Screen | Parent | `/livestream/watch/:id` | Chưa code |

> Tour Guide chỉ sử dụng Flutter mobile app. Không có màn hình web tương đương.

### Web (React/Vite) — 2 màn hình ✅ ĐÃ IMPLEMENT

| ID | Tên màn hình | Actor | Route | Trạng thái |
|----|-------------|-------|-------|------------|
| `W-LS-01` | Live Operations Panel | Admin, Tour Manager | `/operations/live` | ✅ **Đã code** |
| `W-LS-02` | Web Viewer Page | Admin, Tour Manager | `/tours/:tourId/livestream` | ✅ **Đã code** |

**Permission guard:** Cả 2 route đều yêu cầu `LIVESTREAM_VIEW` permission (xem `accessControl.js`).

---

## 4. Screen Flow Diagram

### Luồng 1: Tour Guide (Phát sóng) — MOBILE ONLY

```
[Tour Detail Screen — Flutter App]
        |
        |  Tap "Start Livestream" button
        v
[M-LS-02: Streamer Setup Screen — Flutter]
  - Preview camera truoc khi bat dau
  - Chon camera truoc/sau
  - Toggle mic / camera
  - Xem thong tin Tour
        |
        |  Tap "Go Live" → API: POST /api/v1/livestreams/start
        v
[M-LS-03: Streamer Active Screen — Flutter]  <------ Dang phat song
  - Camera feed (full screen)
  - Controls overlay: Viewer count, mic/camera toggle, flip
  - Chat panel (swipe up to expand)
  - Stop button
        |
        |  Confirm Stop → API: POST /api/v1/livestreams/stop
        v
[M-LS-04: Stream Ended Summary — Flutter]
  - Thong ke: thoi luong, peak viewers, messages, reactions
  - Thong bao ghi hinh dang xu ly
  - Nut quay ve Tour Detail
        |
        v
[Tour Detail Screen — Flutter App]
```

### Luồng 2: Admin / Tour Manager (Giám sát — Web)

```
[DashboardLayout — Nav item "Livestream"]
        |
        |  Click "Livestream" trong sidebar
        v
[W-LS-01: Live Operations Page — /operations/live]
  - Stats: Số phiên LIVE, Tổng người xem
  - Danh sách LivestreamRow cards (auto-refresh 15s)
  - Mỗi row: LIVE badge, tên tour, guide, viewer count, duration, nút "Xem"
        |
        |  Click "Xem" hoặc tên tour
        v
[W-LS-02: Livestream Viewer Page — /tours/:tourId/livestream]
  - Breadcrumb + Back button + Mute toggle
  - VideoPlayer (16:9, dark theme, LiveKit placeholder)
  - SessionInfoCard: thong tin phiên + Stop Stream (Admin/Manager only)
  - ChatPanel: chat bubbles + 5 reaction buttons + float animation
        |
        |  Admin bấm "Dừng Stream"
        v
[W-LS-01: Live Operations Page] (redirect sau stop)
```

### Luồng 3: Parent (Xem Livestream — Mobile Flutter — MOBILE ONLY)

```
[Parent Dashboard / Tour Detail — Flutter App]
  - Hien thi card "LIVE — Dang phat song"
        |
        |  Tap vao card LIVE
        v
[M-LS-05: Viewer Entry Point — Flutter]
  - Kiem tra consent LIVE_STREAM
  +-- Neu KHONG co consent --> Man hinh khoa, nut den Consent Center
  +-- Neu CO consent --> API: GET /api/v1/livestreams/:tourId/watch
        |
        v
[M-LS-06: Viewer Watch Screen — Flutter] <------ Dang xem stream
  - Video player (full screen)
  - LIVE badge + Viewer count
  - Chat panel
  - Send reaction (heart, wow, clap)
  - Nut roi khoi
```

---

## 5. Chi tiết Màn hình Mobile (Flutter)

> Các màn hình Mobile giữ nguyên spec ban đầu — chưa implement, pending Flutter team.

### 5.1 Tour Guide — Màn hình Streamer (MOBILE ONLY)

#### `M-LS-02` Streamer Setup Screen

**Mục đích:** Cho Guide preview camera trước khi bắt đầu stream.

**Layout:**

```
+------------------------------------------+
|  <-  |  Bat dau Livestream               |  <- AppBar
+------------------------------------------+
|                                          |
|  +----------------------------------+    |
|  |                                  |    |
|  |       [Camera Preview]           |    |  <- 16:9, chiem ~50% chieu cao
|  |                                  |    |
|  |  [Flip Camera]                   |    |  <- Overlay button
|  +----------------------------------+    |
|                                          |
|  Thong tin Tour                          |
|  +------------------------------------+  |
|  | Tour: Science Museum Discovery     |  |
|  | Ngay: 20/06/2026                   |  |
|  | Nhom: Alpha (22 hoc sinh)          |  |
|  +------------------------------------+  |
|                                          |
|  Cai dat                                 |
|  +------------------------------------+  |
|  |  Microphone   [Switch: BAT]        |  |
|  |  Camera       [Switch: BAT]        |  |
|  +------------------------------------+  |
|                                          |
|  +------------------------------------+  |
|  | Stream se duoc tu dong ghi lai     |  |  <- Notice box
|  | va luu tru sau khi ket thuc.       |  |
|  +------------------------------------+  |
|                                          |
|  +------------------------------------+  |
|  |      BAT DAU PHAT SONG (RED)       |  |  <- Primary button
|  +------------------------------------+  |
|                                          |
+------------------------------------------+
```

**States:**

| State | Visual |
|-------|--------|
| Camera permission denied | Icon X, text hướng dẫn mở settings, button disabled |
| Loading (gọi API start) | Button hiện spinner, màn hình dimmed |
| API Error | SnackBar đỏ: "Không thể bắt đầu stream. Vui lòng thử lại." |
| Tour chưa active (LIV-001) | Alert dialog: "Tour chưa bắt đầu. Không thể phát sóng." |
| Stream đã tồn tại (LIV-003) | Alert dialog: "Đã có stream đang chạy." |

---

#### `M-LS-03` Streamer Active Screen

**Mục đích:** Màn hình chính khi Guide đang live. Full-screen camera với controls overlay.

**Controls chi tiết:**

| Icon | Chức năng | Active | Inactive |
|------|-----------|--------|----------|
| Flip | Đổi camera | — | — |
| Mic | Toggle Mic | Xanh `#38A169`, filled | Đỏ `#E53E3E`, strikethrough |
| Camera | Toggle Cam | Xanh, filled | Đỏ, strikethrough |
| KET THUC | Stop Stream | — | Nền đỏ `#E53E3E`, text trắng |

---

#### `M-LS-04` Stream Ended Summary Screen

**Hiển thị:** Thời lượng, peak viewers, tin nhắn, reactions, thông báo ghi hình đang xử lý.

---

### 5.2 Parent — Màn hình Viewer (MOBILE ONLY)

#### `M-LS-05` Viewer Entry Point / Consent Check

**Layout khi CÓ consent:** Hiển thị thông tin stream, checkbox đồng ý, nút "Xem Ngay".

**Layout khi KHÔNG có consent (LIV-002):** Lock icon, mô tả cần consent, 2 nút CTA ("Đến Trung tâm Đồng ý" + "Quay lại").

---

#### `M-LS-06` Viewer Watch Screen

**Features:** Video 16:9, LIVE badge, viewer count, chat panel, 5 reaction buttons (❤️ 😮 👏 😄 👍) với float animation, fullscreen landscape mode.

---

## 6. Chi tiết Màn hình Web (React/Vite) ✅ ĐÃ IMPLEMENT

### 6.1 W-LS-01 — Live Operations Page

**Route:** `/operations/live`
**File:** `src/features/livestream/pages/LiveOperationsPage.jsx`
**Actor:** Admin, Tour Manager (permission: `LIVESTREAM_VIEW`)

**Layout thực tế đã implement:**

```
+--------------------------------------------------------------+
|  🔴 Live Operations                              [Làm mới]   |
|  "Theo dõi và giám sát tất cả phiên livestream..."          |
+--------------------------------------------------------------+
|                                                              |
|  [Phiên đang LIVE: 3]  [Tổng người xem: 67]  [15s auto]    |  <- Stats cards
|                                                              |
|  +- Active Livestreams (dark header) -----------------+     |
|  |  +- LivestreamRow ----------------------------+    |     |
|  |  |  [LIVE] Science Museum | Trần Văn B  [Xem]  |  |     |
|  |  |          👁 42 | 00:12:34 | bắt đầu 09:20  |  |     |
|  |  +------------------------------------------+    |     |
|  |  +- LivestreamRow ----------------------------+    |     |
|  |  |  [LIVE] Adventure Park | Lê Thị C    [Xem]  |  |     |
|  |  |          👁 18 | 00:05:22 | bắt đầu 09:27  |  |     |
|  |  +------------------------------------------+    |     |
|  +------------------------------------------------------+   |
|                                                              |
+--------------------------------------------------------------+
```

**Tính năng:**
- Stats cards: Số phiên LIVE (đỏ), Tổng người xem (xanh), Auto-refresh chip
- Danh sách `LivestreamRow` — hover effect, clickable tour name
- **Mock data**: Hiển thị 3 sessions mẫu khi API chưa sẵn sàng hoặc trả về empty
- Auto-refetch mỗi **15 giây** (React Query `refetchInterval`)
- Nút "Làm mới" manual + loading spinner
- Empty state khi không có sessions

---

### 6.2 W-LS-02 — Web Viewer Page

**Route:** `/tours/:tourId/livestream`
**File:** `src/features/livestream/pages/LivestreamViewerPage.jsx`
**Actor:** Admin, Tour Manager (permission: `LIVESTREAM_VIEW`)

**Layout thực tế đã implement:**

```
+--------------------------------------------------------------+
|  [<- Quay lại]  Dashboard > Tours > [Tour Name] > Livestream |  <- Breadcrumb
|                                                    [🔊/🔇]   |
+--------------------------------------------------------------+
|                                                              |
|  +- Video (8/12 grid) ----------------------------+  +- Info/Chat (4/12) --+  |
|  |                                                |  |                     |  |
|  |  [VideoPlayer 16:9 — dark #0A0E1A]            |  | +- SessionInfoCard -+|  |
|  |  ┌ LIVE  00:12:34              👁 42 ┐         |  | | Tour: ...          ||  |
|  |  |  Camera: Guide Trần Văn B         |         |  | | Guide: ...         ||  |
|  |  └ 🔒 PDPA notice ──────────────── ┘         |  | | Bắt đầu: ...       ||  |
|  |                                                |  | | Viewers: 42        ||  |
|  +------------------------------------------------+  | | [🛑 Dừng Stream]  ||  |
|                                                      | | (Admin only)       ||  |
|                                                      | +--------------------+|  |
|                                                      |                      |  |
|                                                      | +- ChatPanel --------+|  |
|                                                      | | 💬 Chat trực tiếp  ||  |
|                                                      | | [bubbles...]       ||  |
|                                                      | | [❤️ 😮 👏 😄 👍]  ||  |
|                                                      | | [Input...] [Send]  ||  |
|                                                      | +--------------------+|  |
|                                                      +----------------------+   |
+--------------------------------------------------------------+
```

**Role-based UI:**

| Element | Admin | Tour Manager |
|---------|-------|-------------|
| Xem video | ✅ | ✅ |
| Chat (gửi) | ✅ | ✅ |
| Stop Stream button | ✅ | ✅ |
| Session Info đầy đủ | ✅ | ✅ |

**Error Screens:**
- **LIV-002 (403):** `NoConsentPlaceholder` — Lock icon đỏ, 2 CTA buttons
- **Token loading:** VideoPlayer `status="connecting"` — spinner animation
- **Stream error:** VideoPlayer `status="error"` — warning message
- **Stream ended:** VideoPlayer `status="ended"` — thông báo video đang lưu

---

## 7. Shared Components — Web

> Toàn bộ components nằm trong `src/features/livestream/components/`

### 7.1 `LiveBadge.jsx` ✅

**Spec thực tế:**
- Background: `#E53E3E`
- Text: "LIVE", trắng, fontSize 12, fontWeight 700
- Outer glow: `box-shadow` keyframe pulse `rgba(229,62,62,0.55)` → transparent, **1.5s infinite**
- Inner dot: trắng, pulse opacity 1→0.5→1, **1.5s infinite**
- Shape: `borderRadius: '9999px'`
- Props: `size: 'sm' | 'md'`

```jsx
// Usage
<LiveBadge />           // md (default)
<LiveBadge size="sm" /> // trong VideoPlayer overlay, LivestreamRow
```

---

### 7.2 `ViewerCountBadge.jsx` ✅

```jsx
<ViewerCountBadge count={42} variant="dark" />  // trên nền trắng
<ViewerCountBadge count={42} variant="light" />  // trên video overlay
```

- Icon: MUI `VisibilityOutlined`, fontSize 16
- Count: format `toLocaleString('vi-VN')`
- Props: `count: number`, `variant: 'light' | 'dark'`

---

### 7.3 `StreamDuration.jsx` ✅

```jsx
<StreamDuration startedAt="2026-06-26T07:00:00Z" variant="light" fontSize="13px" />
```

- Tính elapsed từ `startedAt` ISO string (realtime, update mỗi giây)
- Font: `"Roboto Mono", "Courier New", monospace`
- Format: `HH:MM:SS`
- Props: `startedAt: string | null`, `variant: 'light' | 'dark'`, `fontSize: string`

---

### 7.4 `ChatPanel.jsx` ✅

**Chat bubbles:**

| Loại | Alignment | Background | BorderRadius |
|------|-----------|------------|--------------|
| Từ Tour Guide | Left | `#EDF2F7` (xám nhạt) | `4px 16px 16px 16px` |
| Từ Viewer (Parent/Admin) | Right | `#BEE3F8` (xanh nhạt) | `16px 4px 16px 16px` |

**Reaction buttons:** 5 icons — ❤️ 😮 👏 😄 👍
- Khi bấm: Float-up + fade-out animation (`@keyframes floatUp`)
- Random horizontal position trong container
- Tự cleanup sau 1.3s

**Props:** `messages[]`, `onSendChat(text)`, `onSendReaction(key)`, `canSend`, `showReactions`

---

### 7.5 `VideoPlayer.jsx` ✅

**Status states:**

| Status | Visual |
|--------|--------|
| `'connecting'` | Spinner animation xanh |
| `'live'` | Dark background + shimmer effect + overlays |
| `'ended'` | Text thông báo stream kết thúc |
| `'error'` | Warning icon + text |

**Overlays khi `status='live'`:**
- Top: LIVE badge + StreamDuration + ViewerCountBadge
- Bottom-left: Guide name + Tour name
- Bottom-center: Privacy notice (PDPA)

> **Để gắn LiveKit SDK thật:** Thay nội dung bên trong `VideoPlayer.jsx` bằng `<LiveKitRoom token={token} serverUrl={...}>`.

---

### 7.6 `SessionInfoCard.jsx` ✅

- Dark header `#0F1C2C` + LIVE badge / status chip
- Info rows: Tour, Guide, Bắt đầu lúc, Đang xem
- **Stop Stream button** (đỏ `#E53E3E`) — render khi `canStop={true}` (Admin, Tour Manager)
- Props: `session{}`, `canStop`, `onStop()`, `stopping`

---

### 7.7 `NoConsentPlaceholder.jsx` ✅

Hiển thị khi API trả về **403 LIV-002**:
- Lock icon trong circle đỏ `#FED7D7`
- Text giải thích cần consent `"Media & Live Stream Consent"`
- Nút "Đến Trung tâm Đồng ý" (xanh primary)
- Nút "Quay lại" (outlined)
- Props: `consentCenterPath: string` (default `/consent`)

---

### 7.8 `LivestreamRow.jsx` ✅

Card item trong danh sách W-LS-01:
- LIVE badge (sm) + Tour name (clickable) + Guide name
- ViewerCountBadge + StreamDuration + thời gian bắt đầu
- Nút "Xem" (xanh, icon OpenInNew) → navigate `/tours/:tourId/livestream`
- Hover: border highlight `#4299E1` + shadow glow

---

## 8. Error States & Edge Cases

| Tình huống | Platform | UI Response |
|------------|----------|-------------|
| LIV-001: Tour chưa active | Mobile | Alert dialog: "Tour chưa bắt đầu." |
| LIV-002: Viewer không có consent | Web | `NoConsentPlaceholder` component |
| LIV-002: Viewer không có consent | Mobile | `M-LS-05` no consent layout |
| LIV-003: Stream đã tồn tại | Mobile | Alert dialog: "Đã có stream đang chạy." |
| LIV-004: Stream không tìm thấy | Web | VideoPlayer `status="error"` |
| Token loading | Web | VideoPlayer `status="connecting"` + "Đang xác thực..." |
| Chat send fail | Web | `toast.error()` (Sonner) |
| Stop stream fail | Web | `toast.error()` (Sonner) |
| Stream bị kết thúc bởi Admin | Web | VideoPlayer `status="ended"` |
| Không có sessions nào LIVE | Web W-LS-01 | Empty state: icon + mô tả |
| API trả về rỗng / chưa có API | Web W-LS-01 | Hiển thị mock data 3 sessions |
| Mất kết nối mạng (Mobile) | Mobile | Toast cam: "Mất kết nối. Đang thử lại..." |

---

## 9. API Binding Map

### Web (React/Vite) — File: `src/features/livestream/api/livestreamApi.js`

| Màn hình | Function | API Endpoint | Method | Khi nào gọi |
|----------|----------|-------------|--------|-------------|
| W-LS-01 | `getActiveLivestreamSessions()` | `/api/v1/livestreams/active` | GET | Load page + auto-refetch 15s |
| W-LS-02 | `getViewerToken(tourId)` | `/api/v1/livestreams/:tourId/watch` | GET | Mount page (React Query) |
| W-LS-02 | `getLivestreamInteractions(tourId)` | `/api/v1/livestreams/:tourId/interactions` | GET | Poll mỗi **3 giây** |
| W-LS-02 | `sendInteraction(tourId, type, payload)` | `/api/v1/livestreams/interactions` | POST | Gửi chat hoặc reaction |
| W-LS-02 | `stopLivestream(tourId)` | `/api/v1/livestreams/stop` | POST | Admin bấm "Dừng Stream" |

### Hooks

| Hook | File | Dùng trong |
|------|------|-----------|
| `useLivestreamSessions()` | `hooks/useLivestreamSessions.js` | `LiveOperationsPage` |
| `useLivestreamViewer(tourId)` | `hooks/useLivestreamViewer.js` | `LivestreamViewerPage` |

### Mobile (Flutter) — Binding spec (chưa implement)

| Màn hình | API Endpoint | Method | Khi nào gọi |
|----------|-------------|--------|-------------|
| M-LS-02 | `/api/v1/livestreams/start` | POST | Tap "Bắt đầu Phát sóng" |
| M-LS-03 | `/api/v1/livestreams/:tourId/interactions` | GET | Poll mỗi 3s lấy chat mới |
| M-LS-03 | `/api/v1/livestreams/interactions` | POST | Gửi chat / reaction |
| M-LS-03 | `/api/v1/livestreams/stop` | POST | Confirm kết thúc stream |
| M-LS-05 | `/api/v1/livestreams/:tourId/watch` | GET | Vào màn hình xem (lấy token) |
| M-LS-06 | `/api/v1/livestreams/:tourId/interactions` | GET | Poll chat mỗi 3s |
| M-LS-06 | `/api/v1/livestreams/interactions` | POST | Gửi chat / reaction |

### LiveKit SDK Integration (Client-side)

| Action | Platform | LiveKit Method |
|--------|----------|----------------|
| Publish stream (Guide) | **Mobile Flutter** | `room.localParticipant.publishTrack(cameraTrack)` |
| Subscribe stream (Viewer) | Web + Mobile | Subscribe to `room.remoteParticipants` tracks |
| Toggle mic | Mobile Flutter | `room.localParticipant.setMicrophoneEnabled(bool)` |
| Toggle camera | Mobile Flutter | `room.localParticipant.setCameraEnabled(bool)` |
| Viewer token | Web (`VideoPlayer.jsx`) | `token` từ `getViewerToken()` → truyền vào `<LiveKitRoom>` |

---

## 10. Acceptance Criteria

> Liên kết trực tiếp với Test Cases trong `KTBMS-MEDIA-TDD-001`

### AC-01 — Tour Guide bắt đầu Livestream (MEDIA-TC-001) — Mobile
- [ ] Guide thấy Setup screen với preview camera trên Flutter app
- [ ] Tap "Bắt đầu" → Loading indicator hiện
- [ ] API trả về token → Chuyển sang Streamer Active Screen
- [ ] LIVE badge hiện với pulse animation
- [ ] Đồng hồ đếm giờ bắt đầu từ `00:00:00`

### AC-02 — Tour Guide kết thúc Livestream — Mobile
- [ ] Tap "Kết Thúc" → Confirmation Dialog xuất hiện
- [ ] Confirm → POST /stop được gọi
- [ ] Chuyển sang Stream Ended Summary Screen
- [ ] Summary hiện đúng thời lượng và peak viewers

### AC-03 — Admin/Manager xem Livestream trên Web — W-LS-01 ✅
- [x] `/operations/live` hiển thị danh sách Active Livestreams với mock data
- [x] Stats cards hiện đúng số phiên LIVE và tổng viewers
- [x] Auto-refresh mỗi 15 giây
- [x] Click "Xem" → navigate đến W-LS-02

### AC-04 — Admin/Manager xem Viewer Page — W-LS-02 ✅
- [x] VideoPlayer render với dark theme, overlays đúng spec
- [x] LIVE badge pulse animation hoạt động
- [x] StreamDuration đếm realtime từ `startedAt`
- [x] SessionInfoCard hiện thông tin tour, guide, viewers
- [x] ChatPanel render với mock messages (Guide trái / Viewer phải)
- [x] 5 reaction buttons với float animation
- [x] Stop Stream button chỉ hiện cho Admin/Tour Manager

### AC-05 — Chat và Reaction — Web ✅
- [x] Gửi chat → optimistic update (hiện ngay trong ChatPanel)
- [x] Tap reaction → Icon nổi lên với float animation, tự xóa sau 1.3s
- [x] Poll interactions mỗi 3 giây

### AC-06 — Error Handling — Web ✅
- [x] LIV-002 (403): `NoConsentPlaceholder` với Lock icon
- [x] Token loading: VideoPlayer `connecting` state
- [x] Chat/Stop fail: `toast.error()` Sonner

### AC-07 — Privacy & Compliance ✅
- [x] Privacy notice banner luôn hiện trên VideoPlayer
- [x] Không có PII trong overlay video
- [x] Permission guard (`LIVESTREAM_VIEW`) trên cả 2 routes

### AC-08 — Parent xem Livestream (MEDIA-TC-002) — Mobile
- [ ] Parent có consent: thấy Entry Point với nút "Xem Ngay"
- [ ] Parent không có consent: thấy NoConsent screen
- [ ] Sau khi tap xem → GET /watch lấy token thành công
- [ ] Video player kết nối và hiện stream trong <= 3 giây
- [ ] LIVE badge và Viewer count hiện đúng

---

> **Ghi chú:** Tài liệu này phản ánh trạng thái implementation thực tế tính đến ngày `2026-06-26`.
> - ✅ Web (React/Vite): W-LS-01, W-LS-02 **đã hoàn thành**.
> - 🔲 Mobile (Flutter): M-LS-01 đến M-LS-06 **chưa implement**, pending Flutter team.
> - Tour Guide **không có** màn hình web.
> - Mọi implementation phải tuân thủ `KTBMS-MEDIA-IMP-001` (Backend), `KTBMS-MEDIA-TDD-001` (Test) và tài liệu này (Design).
