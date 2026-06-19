# VentourKids – UI/UX Design Guidelines
## Kids' Tour Booking and Monitoring System (KTBMS)

– Hanoi, June 2026 –

---

## Mục lục

* [1. Tổng quan thiết kế (Design Overview)](#1-tổng-quan-thiết-kế)
  * [1.1 Mục tiêu thiết kế](#11-mục-tiêu-thiết-kế)
  * [1.2 Nguyên tắc thiết kế cốt lõi](#12-nguyên-tắc-thiết-kế-cốt-lõi)
  * [1.3 Nền tảng và đối tượng người dùng](#13-nền-tảng-và-đối-tượng-người-dùng)
* [2. Design System](#2-design-system)
  * [2.1 Bảng màu (Color Palette)](#21-bảng-màu)
  * [2.2 Typography](#22-typography)
  * [2.3 Spacing & Grid System](#23-spacing--grid-system)
  * [2.4 Elevation & Shadows](#24-elevation--shadows)
  * [2.5 Border Radius & Shape](#25-border-radius--shape)
  * [2.6 Iconography](#26-iconography)
* [3. UI Components Library](#3-ui-components-library)
  * [3.1 Buttons](#31-buttons)
  * [3.2 Input Fields](#32-input-fields)
  * [3.3 Cards](#33-cards)
  * [3.4 Status Badges](#34-status-badges)
  * [3.5 Navigation](#35-navigation)
  * [3.6 Modals & Dialogs](#36-modals--dialogs)
  * [3.7 Tables & Lists](#37-tables--lists)
  * [3.8 Map Components](#38-map-components)
  * [3.9 Notification Components](#39-notification-components)
  * [3.10 Consent Components](#310-consent-components)
  * [3.11 Media Components](#311-media-components)
  * [3.12 AI Chat Components](#312-ai-chat-components)
* [4. Mobile App Design (Flutter)](#4-mobile-app-design-flutter)
  * [4.1 Kiến trúc navigation](#41-kiến-trúc-navigation)
  * [4.2 Parent Mobile – Thiết kế chi tiết](#42-parent-mobile--thiết-kế-chi-tiết)
  * [4.3 Teacher Mobile – Thiết kế chi tiết](#43-teacher-mobile--thiết-kế-chi-tiết)
  * [4.4 Tour Guide Mobile – Thiết kế chi tiết](#44-tour-guide-mobile--thiết-kế-chi-tiết)
  * [4.5 Offline Mode Design](#45-offline-mode-design)
* [5. Web Portal Design (React/Vite)](#5-web-portal-design-reactvite)
  * [5.1 Layout & Navigation Architecture](#51-layout--navigation-architecture)
  * [5.2 Admin Module – Thiết kế chi tiết](#52-admin-module--thiết-kế-chi-tiết)
  * [5.3 Sales Management Module](#53-sales-management-module)
  * [5.4 School Management Module](#54-school-management-module)
  * [5.5 Tour Management Module](#55-tour-management-module)
  * [5.6 Operation Planning Module](#56-operation-planning-module)
  * [5.7 Live Operations Monitor](#57-live-operations-monitor)
* [6. Interaction Patterns](#6-interaction-patterns)
  * [6.1 Loading & Skeleton States](#61-loading--skeleton-states)
  * [6.2 Error Handling](#62-error-handling)
  * [6.3 Form Validation](#63-form-validation)
  * [6.4 Toast & Snackbar Notifications](#64-toast--snackbar-notifications)
  * [6.5 Pull-to-Refresh & Infinite Scroll](#65-pull-to-refresh--infinite-scroll)
  * [6.6 Micro-animations](#66-micro-animations)
* [7. Responsive Design](#7-responsive-design)
* [8. Accessibility (a11y)](#8-accessibility-a11y)
* [9. Consent & Privacy UX](#9-consent--privacy-ux)
* [10. Phụ lục – Screen Mapping Reference](#10-phụ-lục--screen-mapping-reference)

---

## 1. Tổng quan thiết kế

### 1.1 Mục tiêu thiết kế

VentourKids phục vụ nhiều nhóm đối tượng người dùng với các mức độ am hiểu công nghệ khác nhau. Mục tiêu thiết kế UI/UX bao gồm:

| # | Mục tiêu | Mô tả |
|:-:|---------|-------|
| 1 | **An toàn & Tin cậy** | Giao diện phải truyền tải cảm giác an toàn – đặc biệt quan trọng khi hệ thống xử lý dữ liệu trẻ em, sinh trắc học và vị trí thời gian thực. |
| 2 | **Dễ sử dụng** | Parent hoàn thành workflow cơ bản trong 15 phút; Teacher/Guide trong 60 phút; Sales/Manager trong 1 ngày làm việc (theo SRS NFR). |
| 3 | **Nhất quán đa nền tảng** | Giữ visual identity thống nhất giữa Mobile (Flutter) và Web (React), đồng thời tôn trọng platform conventions. |
| 4 | **Hiệu năng cảm nhận** | Skeleton loading, progressive disclosure, optimistic updates – người dùng không bao giờ cảm thấy hệ thống "đứng". |
| 5 | **Hỗ trợ offline** | Mobile UI phải hiển thị rõ ràng trạng thái offline/sync cho Teacher và Tour Guide. |
| 6 | **Privacy by Design** | Consent flows rõ ràng, dữ liệu nhạy cảm luôn được mask, cảnh báo khi thao tác ảnh hưởng quyền riêng tư. |

### 1.2 Nguyên tắc thiết kế cốt lõi

```
┌─────────────────────────────────────────────────────────┐
│                  DESIGN PRINCIPLES                       │
├─────────────────────────────────────────────────────────┤
│  1. Safety-First Visual Hierarchy                        │
│     → Thông tin an toàn (alerts, incidents, tracking)    │
│       luôn được ưu tiên hiển thị cao nhất.               │
│                                                          │
│  2. Progressive Disclosure                               │
│     → Chỉ hiển thị thông tin cần thiết cho context       │
│       hiện tại. Chi tiết nâng cao ẩn sau expand/tap.     │
│                                                          │
│  3. Consistent Feedback                                  │
│     → Mọi hành động đều có phản hồi trực quan:          │
│       loading, success, error, pending.                  │
│                                                          │
│  4. Role-Adaptive Interface                              │
│     → UI tự điều chỉnh dựa trên permission của user,    │
│       không hardcode theo role (theo SDD authorization). │
│                                                          │
│  5. Offline-Resilient                                    │
│     → Các thao tác field (headcount, incident, tracker)  │
│       hoạt động offline với visual indicator rõ ràng.    │
│                                                          │
│  6. Data Minimization in UI                              │
│     → CCCD/ID cá nhân luôn mask. Face samples không      │
│       hiển thị dạng downloadable. Location source rõ.    │
└─────────────────────────────────────────────────────────┘
```

### 1.3 Nền tảng và đối tượng người dùng

| Nền tảng | Công nghệ | Đối tượng chính | Ghi chú |
|----------|-----------|-----------------|---------|
| **Mobile App** | Flutter (Android/PWA) | Parent, Teacher, Tour Guide | Material Design 3. Không yêu cầu native iOS trong phạm vi hiện tại. |
| **Web Portal** | React + Vite | Admin, Sales Staff, School Rep, Teacher, Tour Manager, Tour Operator Staff | Responsive web. Hỗ trợ Chrome, Edge, Safari (latest stable). |

**User Persona Summary:**

| Persona | Thiết bị chính | Tần suất sử dụng | Kỹ năng IT | Ưu tiên UX |
|---------|---------------|-------------------|-----------|------------|
| Parent | Mobile | Hàng ngày (khi có tour) | Thấp-Trung bình | Đơn giản, nhanh, an toàn |
| Teacher | Mobile + Web | Hàng tuần | Trung bình | Hiệu quả, offline support |
| Tour Guide | Mobile | Hàng ngày (khi có tour) | Trung bình | Offline, một tay thao tác |
| School Rep | Web | Hàng tuần | Trung bình | Quản lý roster/documents |
| Sales Staff | Web | Hàng ngày | Cao | Dashboard, pipeline |
| Tour Operator | Web | Hàng ngày | Cao | Planning tools |
| Tour Manager | Web + Mobile | Hàng ngày | Cao | Monitoring, approval |
| Admin | Web | Theo nhu cầu | Cao | Configuration, audit |

---

## 2. Design System

### 2.1 Bảng màu

#### Primary Colors

| Token | Hex | Sử dụng |
|-------|-----|---------|
| `--color-primary-900` | `#0D1B2A` | Text chính, header backgrounds (dark theme) |
| `--color-primary-800` | `#1B2838` | Sidebar background, dark containers |
| `--color-primary-700` | `#1B3A4B` | Active navigation items |
| `--color-primary-600` | `#274C60` | Secondary dark elements |
| `--color-primary-500` | `#2B6CB0` | Primary action buttons, links |
| `--color-primary-400` | `#4299E1` | Hover states, active indicators |
| `--color-primary-300` | `#63B3ED` | Badges, subtle highlights |
| `--color-primary-200` | `#90CDF4` | Light backgrounds, borders |
| `--color-primary-100` | `#BEE3F8` | Very light backgrounds |
| `--color-primary-50`  | `#EBF8FF` | Container backgrounds |

#### Accent / Brand Colors

| Token | Hex | Sử dụng |
|-------|-----|---------|
| `--color-accent-green` | `#38A169` | Success states, "Safe" indicators, approved badges |
| `--color-accent-green-light` | `#C6F6D5` | Success backgrounds |
| `--color-accent-orange` | `#ED8936` | Warning states, "Delayed" status, low battery |
| `--color-accent-orange-light` | `#FEFCBF` | Warning backgrounds |
| `--color-accent-red` | `#E53E3E` | Error/Critical: incidents, missing child, emergency |
| `--color-accent-red-light` | `#FED7D7` | Error backgrounds |
| `--color-accent-purple` | `#805AD5` | AI Assistant theme, special features |
| `--color-accent-purple-light` | `#E9D8FD` | AI backgrounds |
| `--color-accent-teal` | `#319795` | Tracking/Map elements, GPS indicators |
| `--color-accent-teal-light` | `#B2F5EA` | Tracking backgrounds |

#### Neutral Colors

| Token | Hex | Sử dụng |
|-------|-----|---------|
| `--color-neutral-900` | `#1A202C` | Body text |
| `--color-neutral-700` | `#4A5568` | Secondary text |
| `--color-neutral-500` | `#A0AEC0` | Placeholder text, disabled |
| `--color-neutral-300` | `#CBD5E0` | Borders, dividers |
| `--color-neutral-200` | `#E2E8F0` | Light borders |
| `--color-neutral-100` | `#EDF2F7` | Page backgrounds |
| `--color-neutral-50`  | `#F7FAFC` | Card backgrounds |
| `--color-neutral-white` | `#FFFFFF` | Pure white |

#### Semantic Colors (Safety-Critical)

| Token | Semantic | Hex | Áp dụng |
|-------|----------|-----|---------|
| `--color-safety-safe` | ✅ Safe | `#38A169` | All children safe, tour on-time |
| `--color-safety-warning` | ⚠️ Warning | `#ED8936` | Delayed, low battery, headcount pending |
| `--color-safety-danger` | 🚨 Danger | `#E53E3E` | Missing child, critical incident, tracker offline |
| `--color-safety-info` | ℹ️ Info | `#4299E1` | System update, non-urgent notification |
| `--color-safety-pending` | ⏳ Pending | `#D69E2E` | Pending verification, awaiting approval |

### 2.2 Typography

#### Font Family

| Nền tảng | Font chính | Font phụ | Monospace |
|----------|-----------|---------|-----------|
| Web | **Inter** (Google Fonts) | Roboto | JetBrains Mono |
| Mobile (Flutter) | **Roboto** (Android default) | – | RobotoMono |

#### Type Scale

| Token | Size | Weight | Line Height | Sử dụng |
|-------|------|--------|-------------|---------|
| `display-lg` | 32px / 2rem | 700 (Bold) | 1.2 | Dashboard title, Hero text |
| `display-md` | 28px / 1.75rem | 700 | 1.25 | Section headings |
| `heading-lg` | 24px / 1.5rem | 600 (SemiBold) | 1.3 | Page titles |
| `heading-md` | 20px / 1.25rem | 600 | 1.35 | Card titles, modal headers |
| `heading-sm` | 18px / 1.125rem | 600 | 1.4 | Sub-section titles |
| `body-lg` | 16px / 1rem | 400 (Regular) | 1.5 | Body text, form labels |
| `body-md` | 14px / 0.875rem | 400 | 1.5 | Secondary text, table cells |
| `body-sm` | 12px / 0.75rem | 400 | 1.4 | Captions, timestamps, badges |
| `label` | 12px / 0.75rem | 500 (Medium) | 1.3 | Form labels, button text (uppercase) |
| `overline` | 10px / 0.625rem | 600 | 1.5 | Overline text, categories |

#### Mobile-Specific Adjustments

| Breakpoint | Điều chỉnh |
|-----------|------------|
| < 360px | `body-lg` giảm xuống 15px; `heading-lg` giảm xuống 22px |
| Touch targets | Minimum 48×48dp theo Material Design guidelines |

### 2.3 Spacing & Grid System

#### Spacing Scale (8px base unit)

| Token | Value | Sử dụng |
|-------|-------|---------|
| `--space-1` | 4px | Inline gaps nhỏ |
| `--space-2` | 8px | Icon-text gap, compact padding |
| `--space-3` | 12px | Input padding vertical |
| `--space-4` | 16px | Standard padding, card padding |
| `--space-5` | 20px | Section spacing nhỏ |
| `--space-6` | 24px | Section gap |
| `--space-8` | 32px | Between major sections |
| `--space-10` | 40px | Page padding top |
| `--space-12` | 48px | Large gaps |
| `--space-16` | 64px | Page section separators |

#### Grid System

**Web Portal:**
| Breakpoint | Columns | Gutter | Margin |
|-----------|---------|--------|--------|
| ≥ 1440px (Desktop Large) | 12 | 24px | 32px |
| ≥ 1024px (Desktop) | 12 | 24px | 24px |
| ≥ 768px (Tablet) | 8 | 16px | 16px |
| < 768px (Mobile fallback) | 4 | 16px | 16px |

**Mobile App (Flutter):**
| Breakpoint | Columns | Gutter | Margin |
|-----------|---------|--------|--------|
| ≥ 600dp (Tablet) | 8 | 16dp | 24dp |
| < 600dp (Phone) | 4 | 8dp | 16dp |

### 2.4 Elevation & Shadows

| Level | Shadow | Sử dụng |
|-------|--------|---------|
| `elevation-0` | none | Flat elements |
| `elevation-1` | `0 1px 3px rgba(0,0,0,0.12)` | Cards, input fields |
| `elevation-2` | `0 4px 6px rgba(0,0,0,0.10)` | Raised cards, dropdowns |
| `elevation-3` | `0 10px 20px rgba(0,0,0,0.10)` | Modals, popovers |
| `elevation-4` | `0 15px 30px rgba(0,0,0,0.15)` | Modal overlays |
| `elevation-5` | `0 20px 40px rgba(0,0,0,0.20)` | Full-screen dialogs |

### 2.5 Border Radius & Shape

| Token | Value | Sử dụng |
|-------|-------|---------|
| `--radius-sm` | 4px | Small badges, chips |
| `--radius-md` | 8px | Input fields, buttons |
| `--radius-lg` | 12px | Cards, containers |
| `--radius-xl` | 16px | Modal dialogs |
| `--radius-full` | 9999px | Avatars, circular buttons, pill badges |

### 2.6 Iconography

| Thuộc tính | Quy định |
|-----------|---------|
| **Bộ icon** | Material Icons (Outlined style) – nhất quán giữa Flutter và React |
| **Kích thước** | 20px (compact), 24px (default), 32px (prominent), 48px (feature icons) |
| **Stroke width** | 1.5px (outlined) |
| **Color** | Inherit text color hoặc semantic color tương ứng |
| **Touch target** | Minimum 48×48dp trên mobile, 36×36px trên web |

**Custom Icons cần thiết:**

| Icon | Mô tả | Dùng cho |
|------|-------|---------|
| `ventourkids-logo` | Brand logo | Header, splash screen |
| `tracker-device` | GPS device icon | Tracker planning, assignment |
| `face-scan` | Face enrollment icon | Face capture flow |
| `bus-group` | Bus with children | Group planning |
| `checkpoint-flag` | Checkpoint marker | Route progress |
| `emergency-bell` | Emergency alert | Missing child escalation |
| `offline-sync` | Cloud with sync arrows | Offline sync indicator |
| `consent-shield` | Shield with checkmark | Consent center |

---

## 3. UI Components Library

### 3.1 Buttons

#### Variants

| Variant | Mô tả | Sử dụng |
|---------|-------|---------|
| **Primary** | Background: `--color-primary-500`, Text: white | Hành động chính: Login, Submit, Save, Approve |
| **Secondary** | Background: white, Border: `--color-primary-500`, Text: `--color-primary-500` | Hành động phụ: Cancel, Back, View Details |
| **Danger** | Background: `--color-accent-red`, Text: white | Hành động nguy hiểm: Lock Account, Reject, Delete |
| **Ghost** | Background: transparent, Text: `--color-primary-500` | In-line actions, text links |
| **Icon Button** | Circular, icon-only | Navigation, map controls |

#### States

| State | Visual Change |
|-------|--------------|
| Default | Standard appearance |
| Hover | Darken 10%, subtle shadow (web only) |
| Pressed | Darken 15%, scale 0.98 |
| Disabled | Opacity 0.5, cursor not-allowed |
| Loading | Content replaced with spinner, button disabled |

#### Sizing

| Size | Height | Padding H | Font Size | Mobile Touch |
|------|--------|-----------|-----------|--------------|
| Small | 32px | 12px | 12px | 44px tap area |
| Medium | 40px | 16px | 14px | 48px tap area |
| Large | 48px | 24px | 16px | 48px tap area |

### 3.2 Input Fields

#### Text Input

```
┌─ Label ──────────────────────────────────────┐
│ ┌──────────────────────────────────────────┐  │
│ │ [icon]  Placeholder text...              │  │
│ └──────────────────────────────────────────┘  │
│   Helper text / Error message                 │
└───────────────────────────────────────────────┘
```

| Property | Specification |
|----------|--------------|
| Height | 44px (mobile), 40px (web) |
| Border | 1px solid `--color-neutral-300` |
| Border (Focus) | 2px solid `--color-primary-500` |
| Border (Error) | 2px solid `--color-accent-red` |
| Border Radius | `--radius-md` (8px) |
| Padding | 12px horizontal, 10px vertical |
| Label | `body-sm` weight 500, positioned above |
| Placeholder | `body-md`, color `--color-neutral-500` |
| Error text | `body-sm`, color `--color-accent-red` |

#### Specialized Inputs

| Input Type | Quy định đặc biệt |
|-----------|-------------------|
| **Password** | Mask mặc định, toggle visibility icon, strength indicator |
| **CCCD/ID** | Input mask `XXX-XXX-XXXX-XX`, auto-mask sau verification (chỉ hiện 4 ký tự cuối: `***-***-****-34`) |
| **Email** | Validate format realtime, show ✓ khi valid |
| **Phone** | Country code prefix, format `+84 XXX-XXX-XXXX` |
| **Search** | Leading search icon, debounce 300ms, clear button |
| **Date** | Date picker native (Flutter) / custom calendar (Web), format `DD/MM/YYYY` |

### 3.3 Cards

#### Standard Card

```
┌────────────────────────────────────────────┐
│ [Status Badge]                    [Action] │
│                                            │
│  Card Title                                │
│  Subtitle / Description text               │
│                                            │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐   │
│  │ Metric 1 │ │ Metric 2 │ │ Metric 3 │   │
│  │  Value    │ │  Value    │ │  Value    │  │
│  └──────────┘ └──────────┘ └──────────┘   │
│                                            │
│  [Primary Action]      [Secondary Action]  │
└────────────────────────────────────────────┘
```

| Property | Specification |
|----------|--------------|
| Background | `--color-neutral-white` |
| Border | 1px solid `--color-neutral-200` |
| Border Radius | `--radius-lg` (12px) |
| Padding | `--space-4` (16px) |
| Shadow | `elevation-1` |
| Hover (web) | `elevation-2`, border-color `--color-primary-200` |

#### Specialized Card Types

| Card Type | Mô tả | Dùng cho |
|----------|-------|---------|
| **Tour Card** | Hiển thị tour name, destination, date range, status badge, student count | Tour list, parent dashboard |
| **Student Card** | Avatar, name, class, consent status icons, linked parent | Student roster |
| **Alert Card** | Severity icon (color-coded), title, timestamp, action buttons | Alert center, notifications |
| **Metric Card** | Large number, label, trend indicator (↑↓), sparkline chart | Dashboards |
| **Guide/Staff Card** | Avatar, name, role, assigned tours count, availability status | Assignment board |
| **Device Card** | Device icon, ID, battery %, signal status, assigned target | Tracker planning |

### 3.4 Status Badges

| Status | Background | Text Color | Icon | Dùng cho |
|--------|-----------|------------|------|---------|
| Active | `--color-accent-green-light` | `--color-accent-green` | ● | Active tours, online devices |
| Pending | `#FEF3C7` | `#D69E2E` | ◐ | Pending approval, pending review |
| In Progress | `--color-primary-100` | `--color-primary-500` | ↻ | En Route, processing |
| Completed | `--color-neutral-200` | `--color-neutral-700` | ✓ | Completed tours, resolved incidents |
| Delayed | `--color-accent-orange-light` | `--color-accent-orange` | ⏱ | Delayed arrival, late |
| Critical | `--color-accent-red-light` | `--color-accent-red` | ⚠ | Missing child, critical incident |
| Inactive | `--color-neutral-200` | `--color-neutral-500` | – | Locked account, disabled device |
| Verified | `#C6F6D5` | `#276749` | ✓✓ | Verified documents, approved consent |
| Rejected | `--color-accent-red-light` | `--color-accent-red` | ✗ | Rejected documents, denied requests |
| Pending Verification | `#FEFCBF` | `#B7791F` | ⏳ | Tracker swap pending manager review (BR-94) |
| Draft | `--color-neutral-100` | `--color-neutral-700` | ✎ | Draft proposals, draft requests |
| LIVE | `--color-accent-red` | white | ● | Live stream active |

**Badge Sizing:**

| Size | Padding | Font Size | Border Radius |
|------|---------|-----------|---------------|
| Small | 2px 6px | 10px | `--radius-sm` |
| Medium | 4px 10px | 12px | `--radius-full` |
| Large | 6px 14px | 14px | `--radius-full` |

### 3.5 Navigation

#### Mobile Bottom Navigation Bar

```
┌──────────────────────────────────────────────────┐
│   🏠        ⭐          🧭          👤           │
│  Home    Activities    Explore     Profile        │
└──────────────────────────────────────────────────┘
```

| Property | Specification |
|----------|--------------|
| Height | 56dp |
| Background | White, `elevation-3` (top shadow) |
| Active indicator | `--color-primary-500` tint, filled icon, bold label |
| Inactive | `--color-neutral-500`, outlined icon, regular label |
| Icon size | 24dp |
| Label | `body-sm`, 12sp |
| Badge (unread count) | Red dot hoặc number badge trên icon |

**Role-specific tabs:**

| Role | Tab 1 | Tab 2 | Tab 3 | Tab 4 |
|------|-------|-------|-------|-------|
| Parent | Home (Dashboard) | Activities (Tours) | Explore (Track/AI) | Profile |
| Teacher | Tours | Students | Alerts | Profile |
| Tour Guide | Tours | Checklist | Alerts | Profile |

#### Mobile App Bar (Top)

```
┌──────────────────────────────────────────┐
│  ☰  │     VENTOURKIDS      │  🔔 [3]   │
└──────────────────────────────────────────┘
```

| Property | Specification |
|----------|--------------|
| Height | 56dp |
| Background | White (light) hoặc `--color-primary-900` (dark variant) |
| Title | `heading-sm`, centered, "VENTOURKIDS" |
| Left action | Hamburger menu (☰) hoặc Back arrow (←) |
| Right action | Notification bell with badge count |

#### Web Sidebar Navigation

```
┌──────────────┐
│  [Logo]      │
│  VENTOURKIDS │
├──────────────┤
│ 📊 Dashboard │  ← Active (highlighted)
│ 🏫 Schools   │
│ 👥 Users     │
│ 📋 Tours     │
│ 🗺️ Operations│
│ 📊 Reports   │
│ ⚙️ Settings  │
├──────────────┤
│ 👤 Profile   │
│ 🚪 Logout    │
└──────────────┘
```

| Property | Specification |
|----------|--------------|
| Width | 260px (expanded), 72px (collapsed) |
| Background | `--color-primary-900` |
| Active item | Background `--color-primary-700`, left border 3px `--color-primary-400` |
| Hover item | Background `rgba(255,255,255,0.08)` |
| Icon | 24px, white, opacity 0.7 (inactive), 1.0 (active) |
| Label | `body-md`, white, opacity 0.7 (inactive), 1.0 (active) |
| Divider | 1px solid `rgba(255,255,255,0.12)` |
| Collapse trigger | Hamburger icon tại header, hoặc responsive auto-collapse < 1024px |

**Dynamic menu items:** Sidebar items hiển thị dựa trên permissions thực tế của user (không hardcode theo role). Ví dụ: user có `ACCOUNT_VIEW` permission thì hiển thị menu "Users", không có thì ẩn.

### 3.6 Modals & Dialogs

#### Confirmation Dialog

```
┌─────────────────────────────────────────┐
│  ⚠️  Xác nhận hành động                 │
│                                          │
│  Bạn có chắc chắn muốn khóa tài khoản  │
│  "nguyenvanA@school.edu.vn"?            │
│                                          │
│  Hành động này sẽ ngăn người dùng đăng  │
│  nhập cho đến khi được mở khóa.         │
│                                          │
│        [Hủy]          [Khóa]            │
└─────────────────────────────────────────┘
```

| Property | Specification |
|----------|--------------|
| Max-width | 480px (web), 90% screen (mobile) |
| Padding | 24px |
| Border Radius | `--radius-xl` (16px) |
| Overlay | `rgba(0,0,0,0.5)` |
| Buttons | Right-aligned; destructive action = Danger variant |
| Animation | Fade in + scale up 150ms ease-out |

#### Critical Safety Dialog (Missing Child, etc.)

- Background overlay: `rgba(229, 62, 62, 0.1)` (red tint)
- Border: 2px solid `--color-accent-red`
- Icon: Large emergency icon (48px)
- Cannot be dismissed by clicking overlay
- Requires explicit action

### 3.7 Tables & Lists

#### Data Table (Web)

```
┌────────────────────────────────────────────────────────────┐
│ [Search] [Filter 1] [Filter 2]          [Export] [+ Create]│
├──────┬───────────┬──────────┬────────┬──────────┬──────────┤
│  ☐   │ Column A ▲│ Column B │ Status │ Date     │ Actions  │
├──────┼───────────┼──────────┼────────┼──────────┼──────────┤
│  ☐   │ Row data  │ Row data │ [Badge]│ DD/MM/YY │ ⋮        │
│  ☐   │ Row data  │ Row data │ [Badge]│ DD/MM/YY │ ⋮        │
│  ☐   │ Row data  │ Row data │ [Badge]│ DD/MM/YY │ ⋮        │
├──────┴───────────┴──────────┴────────┴──────────┴──────────┤
│ Showing 1-10 of 50                    [← 1 2 3 4 5 →]     │
└────────────────────────────────────────────────────────────┘
```

| Property | Specification |
|----------|--------------|
| Header | Background `--color-neutral-100`, font `label` uppercase, sticky on scroll |
| Row height | 52px minimum |
| Row hover | Background `--color-primary-50` |
| Row selected | Background `--color-primary-100` |
| Zebra striping | Optional, alternate rows `--color-neutral-50` |
| Borders | Bottom border `--color-neutral-200` |
| Pagination | 10/25/50 items per page; page buttons at bottom-right |
| Sort indicator | ▲ ascending, ▼ descending next to column header |
| Bulk actions | Appears when rows are selected; "X selected" + action buttons |
| Empty state | Illustration + "No data found" message + CTA |

#### Mobile List Item

```
┌────────────────────────────────────────────┐
│ [Avatar/Icon] Title               [Badge]  │
│               Subtitle / Detail    [→]     │
│               Timestamp                    │
└────────────────────────────────────────────┘
```

| Property | Specification |
|----------|--------------|
| Min height | 72dp |
| Padding | 16dp horizontal |
| Leading | 40dp avatar/icon |
| Trailing | Badge, chevron, or action icon |
| Divider | 1px inset divider |
| Swipe actions | Optional (e.g., mark as read, quick action) |

### 3.8 Map Components

**Dùng cho:** Live Operations Monitor, Parent Tracking Map, Route Progress

| Component | Mô tả |
|-----------|-------|
| **Map Container** | Full-width/height, TrackAsia tiles, dark/light mode support |
| **Vehicle Marker** | 🚌 icon, color by status (green=on-time, orange=delayed, red=incident) |
| **Group Marker** | 👥 numbered badge, tap to expand group info |
| **Student Marker** | 📍 with student avatar (only for selected tracker), consent-gated |
| **Checkpoint Marker** | 🚩 with sequence number and name label |
| **Incident Marker** | ⚠️ pulsing red marker with severity indicator |
| **Route Line** | Solid blue line (completed), dashed gray (upcoming) |
| **Zoom Controls** | + / - buttons, bottom-right, `elevation-2` |
| **Recenter Button** | ⊙ button, auto-centers on tracked entity |
| **Info Card (on tap)** | Floating card below marker: entity name, status, ETA, last update time |
| **Location Source Badge** | Overlay badge showing "GPS" / "LBS" / "Last Known" (BR-44, BR-45) |
| **Accuracy Indicator** | Circle radius around marker representing accuracy range |

### 3.9 Notification Components

#### Notification Item

```
┌────────────────────────────────────────────────┐
│ ●  [Icon]  Activity Update              2m ago │
│            "Your child's group has arrived      │
│             at Science Museum checkpoint."      │
│                                    [View Map]   │
└────────────────────────────────────────────────┘
```

| Priority | Visual Treatment |
|----------|-----------------|
| **Low** | No dot, gray icon, standard font | 
| **Medium** | Blue dot, blue icon |
| **High** | Orange dot, orange icon, bold title |
| **Critical** | Red pulsing dot, red icon, bold title, vibrate (mobile), sound, persistent banner |

#### Filter Tabs

```
[All] [Unread] [Activities] [Safety] [System]
```

Pill-shaped buttons, active = filled primary, inactive = outlined.

### 3.10 Consent Components

#### Consent Toggle Card

```
┌────────────────────────────────────────────────┐
│  🛡️ Face Attendance Consent                    │
│                                                │
│  Allow VentourKids to use facial recognition   │
│  for attendance verification during tours.     │
│                                                │
│  Status: ✅ Granted (15/06/2026)               │
│                                                │
│  ┌──────────────────────────────────────┐      │
│  │  [●═══════] Granted                  │      │
│  └──────────────────────────────────────┘      │
│                                                │
│  [View History]                [Revoke]         │
└────────────────────────────────────────────────┘
```

| Property | Specification |
|----------|--------------|
| Toggle | Material switch, green when ON, gray when OFF |
| Confirmation | Revoke requires confirmation dialog with impact explanation |
| History | Expandable timeline showing grant/revoke events with timestamps |
| Scope separation | Mỗi scope (FACE_ATTENDANCE, MEDIA_SHARING, LIVE_STREAM, SELECTED_TRACKER) là một card riêng (BR-93) |

#### Consent Status Matrix (Web - School/Admin view)

```
┌───────────────┬──────────┬──────────┬──────────┬──────────┐
│ Student       │ Face     │ Media    │ Live     │ Tracker  │
│               │ Attend.  │ Sharing  │ Stream   │ Consent  │
├───────────────┼──────────┼──────────┼──────────┼──────────┤
│ Nguyễn Văn A  │ ✅ Grant │ ✅ Grant │ ❌ Deny  │ N/A      │
│ Trần Thị B    │ ⏳ Pend  │ ✅ Grant │ ✅ Grant │ ✅ Grant │
│ Lê Văn C      │ 📄 Paper │ ❌ Deny  │ ❌ Deny  │ N/A      │
└───────────────┴──────────┴──────────┴──────────┴──────────┘
```

Icon legend: ✅ Electronic Consent, 📄 Paper Consent Imported, ⏳ Pending, ❌ Not Granted, N/A Not Required

### 3.11 Media Components

#### Media Timeline

```
┌────────────────────────────────────────────────┐
│  📸  10:30 AM - Science Lab Activity           │
│  ┌──────┐ ┌──────┐ ┌──────┐                    │
│  │ img1 │ │ img2 │ │ img3 │  +5 more           │
│  └──────┘ └──────┘ └──────┘                    │
├────────────────────────────────────────────────┤
│  🎥  11:15 AM - Group Activity Video           │
│  ┌─────────────────────────────────┐           │
│  │  ▶  Video Thumbnail              │           │
│  │     Duration: 2:30               │           │
│  └─────────────────────────────────┘           │
├────────────────────────────────────────────────┤
│  🔴 LIVE  11:45 AM - Outdoor Activity          │
│  ┌─────────────────────────────────┐           │
│  │  🔴 LIVE  Tap to Watch           │           │
│  │     Viewers: 42                   │           │
│  └─────────────────────────────────┘           │
└────────────────────────────────────────────────┘
```

#### Live Stream Player

| Component | Mô tả |
|-----------|-------|
| Video area | Full-width, 16:9 ratio, black background |
| LIVE badge | Top-left, pulsing red dot + "LIVE" text |
| Camera label | Bottom-left, semi-transparent background |
| Viewer count | Bottom-right, eye icon + count |
| Controls | Fullscreen, mute/unmute, stop viewing |
| Privacy notice | Bottom banner: "This stream is restricted to authorized parents only." |

### 3.12 AI Chat Components

#### Chat Interface

```
┌────────────────────────────────────────────────┐
│  ← AI Assistant                                │
│                                                │
│  🤖 Welcome! I can help with tour info,        │
│     safety protocols, and preparation tips.    │
│                                                │
│  ┌─ Suggested Questions ──────────────────┐    │
│  │ "What should my child pack?"           │    │
│  │ "What are the safety protocols?"       │    │
│  │ "Who is the tour guide?"               │    │
│  └────────────────────────────────────────┘    │
│                                                │
│                    You: What about food? ──┐   │
│                                            │   │
│  🤖 The tour includes lunch at...          │   │
│     ┌─────────────────────────────┐        │   │
│     │ ℹ️ This answer is based on  │        │   │
│     │ approved tour information.  │        │   │
│     │ Contact guide for details.  │        │   │
│     └─────────────────────────────┘        │   │
│                                                │
│ ┌──────────────────────────────────────┐[Send] │
│ │ Ask about safety, packing, etc...    │       │
│ └──────────────────────────────────────┘       │
└────────────────────────────────────────────────┘
```

| Component | Specification |
|-----------|--------------|
| Bot messages | Left-aligned, `--color-neutral-100` bubble, avatar |
| User messages | Right-aligned, `--color-primary-500` bubble, white text |
| Source disclaimer | Info card below AI response (BR-78, BR-47) |
| Suggested questions | Chip-style buttons, horizontally scrollable |
| Input | Sticky bottom, auto-growing textarea, send button |
| Loading | Typing animation (3 bouncing dots) |

---

## 4. Mobile App Design (Flutter)

### 4.1 Kiến trúc navigation

```mermaid
graph TD
    A[Splash Screen] --> B{Authenticated?}
    B -->|No| C[Login Screen]
    B -->|Yes| D{Role Check}
    
    C --> C1[Forgot Password]
    C --> C2[Third Party Login]
    C --> C3[Sign Up]
    
    D -->|Parent| E[Parent Shell]
    D -->|Teacher| F[Teacher Shell]
    D -->|Tour Guide| G[Guide Shell]
    
    E --> E1[Home/Dashboard]
    E --> E2[Activities/Tours]
    E --> E3[Explore]
    E --> E4[Profile]
    
    E1 --> E1a[Current Trip Summary]
    E1 --> E1b[Quick Access Cards]
    E1 --> E1c[Recent Alerts]
    
    E2 --> E2a[Child List]
    E2 --> E2b[Tour Information]
    E2 --> E2c[Tour History]
    
    E3 --> E3a[Tracking Map]
    E3 --> E3b[AI Assistant]
    E3 --> E3c[Media Timeline]
    E3 --> E3d[Live Stream]
    
    E4 --> E4a[Parent Profile]
    E4 --> E4b[Linked Children]
    E4 --> E4c[Consent Center]
    E4 --> E4d[Document Submission]
    E4 --> E4e[Student Verification]
```

### 4.1.1 Authentication & Onboarding (Login / Sign Up)

**Login Screen:**

```
┌──────────────────────────────────────────┐
│                                          │
│        [VentourKids Logo]                │
│                                          │
│  Welcome to VentourKids                  │
│  Secure access for your child's journey  │
│                                          │
│  Phone Number                            │
│  ┌────────────────────────────────────┐  │
│  │ 👤 Enter phone number...           │  │
│  └────────────────────────────────────┘  │
│                                          │
│  Password                                │
│  ┌────────────────────────────────────┐  │
│  │ 🔒 *********                     👁│  │
│  └────────────────────────────────────┘  │
│  [Forgot Password?]                      │
│                                          │
│  [        Login         ]                │
│                                          │
│  ─────────── OR ───────────              │
│                                          │
│  [ 🔵 Continue with Google ]             │
│  [ 🍏 Continue with Apple  ]             │
│                                          │
│  New to VentourKids? [Sign Up]           │
│                                          │
└──────────────────────────────────────────┘
```

**Sign Up Screen (Parent):**

```
┌──────────────────────────────────────────┐
│  ← │     Create Account                 │
├──────────────────────────────────────────┤
│                                          │
│  Join VentourKids                        │
│                                          │
│  Full Name *                             │
│  ┌────────────────────────────────────┐  │
│  │ e.g., Nguyễn Văn A                 │  │
│  └────────────────────────────────────┘  │
│                                          │
│  Phone Number *                          │
│  ┌────────────────────────────────────┐  │
│  │ 🇻🇳 +84 | 912-345-678               │  │
│  └────────────────────────────────────┘  │
│                                          │
│  Password *                              │
│  ┌────────────────────────────────────┐  │
│  │ 🔒 Create a password             👁│  │
│  └────────────────────────────────────┘  │
│  Password strength: ████░░ (Medium)      │
│                                          │
│  ☐ I agree to the [Terms of Service]     │
│    and [Privacy Policy].                 │
│                                          │
│  [       Create Account       ]          │
│                                          │
└──────────────────────────────────────────┘
```

**Interaction Details:**
- **Teacher/Guide/Staff:** Accounts are provisioned by the School/Admin. They will receive an email invitation to set up their password. They only use the Login screen.
- **Parent:** Can sign up manually or use SSO (Google/Apple). After successful signup, the Parent is immediately directed to the "Student Verification (CCCD Linking)" flow (§4.2.6) before they can see any tour data.
- **Validation:** Phone number must be 10 digits (Vietnam format). Password must be at least 8 characters, including 1 uppercase letter and 1 number.
- **Biometric Login:** After the first login, the app prompts to enable Face ID / Touch ID for faster subsequent logins.


### 4.2 Parent Mobile – Thiết kế chi tiết

#### 4.2.1 Dashboard Screen (Home Tab)

**Layout Structure:**

```
┌──────────────────────────────────────────┐
│  ☰  │     VENTOURKIDS      │  🔔 [3]   │ ← App Bar
├──────────────────────────────────────────┤
│                                          │
│  Parent Dashboard                        │ ← Title
│  Updated: 2 mins ago                     │ ← Sync timestamp
│                                          │
│  ┌── Current Trip ──────────────────┐    │
│  │  School Shuttle #402              │    │
│  │  [En Route]  4.2 miles remaining  │    │ ← Trip summary card
│  │  ETA: 3:45 PM  ● On Time         │    │
│  └──────────────────────────────────┘    │
│                                          │
│  Quick Access                            │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐  │
│  │  🗺️       │ │  📹       │ │  🤖       │  │
│  │ Tracking  │ │ Cabin    │ │ Ventour  │  │ ← Quick access grid
│  │   Map     │ │  Feed    │ │   AI     │  │
│  │ [View →]  │ │ [View →] │ │ [Ask →]  │  │
│  └──────────┘ └──────────┘ └──────────┘  │
│                                          │
│  Recent Alerts                           │
│  ┌────────────────────────────────────┐  │
│  │ ✅ Pickup confirmed - 8:02 AM      │  │
│  │ ⚠️ Route deviation - 8:15 AM       │  │ ← Alert list
│  │ ✅ Checkpoint cleared - 9:30 AM     │  │
│  └────────────────────────────────────┘  │
│  [View Full History]                     │
│                                          │
├──────────────────────────────────────────┤
│   🏠        ⭐          🧭          👤   │ ← Bottom nav
│  Home    Activities    Explore     Profile│
└──────────────────────────────────────────┘
```

**Interaction Details:**
- Current Trip card: Tap → Navigate to Tour Detail
- Trip Status Badge: Color-coded per status (green=on-time, orange=delayed)
- Quick Access cards: Tap → Navigate to respective feature
- Alert items: Tap → Navigate to Alert Detail
- Auto-refresh interval: 30 seconds (configurable)
- Pull-to-refresh: Supported

#### 4.2.2 Child List & Profile

**Child List:**

```
┌──────────────────────────────────────────┐
│  ← │     My Children        │  🔔       │
├──────────────────────────────────────────┤
│                                          │
│  ┌────────────────────────────────────┐  │
│  │ [Photo] Nguyễn Văn An              │  │
│  │         Class 5A - Sunrise School   │  │
│  │         [On Trip: Science Museum]   │  │
│  │                          [View →]   │  │
│  └────────────────────────────────────┘  │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │ [Photo] Nguyễn Thị Bình            │  │
│  │         Class 3B - Sunrise School   │  │
│  │         [No Active Tour]            │  │
│  │                          [View →]   │  │
│  └────────────────────────────────────┘  │
│                                          │
│  [+ Link Another Child]                 │
│                                          │
└──────────────────────────────────────────┘
```

**Child Profile Detail:**

```
┌──────────────────────────────────────────┐
│  ← │     Child Profile      │  🔔       │
├──────────────────────────────────────────┤
│         [Child Photo]                    │
│      Nguyễn Văn An                       │
│      [On Trip: Science Museum]           │
│                                          │
│  Academic Info                           │
│  ┌─ School ──── Sunrise International ─┐ │
│  └─ Class ───── 5A                    ─┘ │
│                                          │
│  Assignment                              │
│  ┌─ Group ──── Alpha Group            ─┐ │
│  └─ Guide ──── Mr. Trần Văn B        ─┘ │
│                                          │
│  Quick Actions                           │
│  ┌──────┐ ┌──────┐ ┌──────┐ ┌──────┐    │
│  │ Tour │ │Track │ │Stream│ │Consen│    │
│  │ Info │ │  Map │ │      │ │  t   │    │
│  └──────┘ └──────┘ └──────┘ └──────┘    │
│                                          │
│  Documents                               │
│  [View Submitted Documents →]            │
│                                          │
└──────────────────────────────────────────┘
```

#### 4.2.3 Tour Information Flow

```
Tour List → Tour Detail → Daily Itinerary
                        → Packing List
                        → Important Notes
                        → Bus/Group Info → Bus Detail
                                        → Group Info
                                        → Seat/Pickup Info
                        → Assigned Guide → Guide Profile
                                        → Emergency Contact
```

**Tour Detail Screen:**

```
┌──────────────────────────────────────────┐
│  ← │     Tour Detail        │  🔔       │
├──────────────────────────────────────────┤
│                                          │
│  🏛️ Science Museum Discovery Tour       │
│  [Confirmed]   Jun 20 - Jun 22, 2026    │
│                                          │
│  ┌─ Tab Bar ─────────────────────────┐   │
│  │ [Overview] [Itinerary] [Notes]    │   │
│  │ [Group]    [Guide]               │   │
│  └───────────────────────────────────┘   │
│                                          │
│  Overview                                │
│  ┌────────────────────────────────────┐  │
│  │ Tour summary text with objectives  │  │
│  │ and educational goals...           │  │
│  │                                    │  │
│  │ 👥 45 Students  │ 🚌 3 Buses       │  │
│  │ 👨‍🏫 5 Guides    │ ⏱ 3 Days         │  │
│  └────────────────────────────────────┘  │
│                                          │
│  What to Bring                           │
│  ☐ Sunscreen    ☐ Hat                    │
│  ☐ Water bottle ☐ Comfortable shoes      │
│                                          │
└──────────────────────────────────────────┘
```

#### 4.2.4 Tracking Map Screen

**Full layout:**

```
┌──────────────────────────────────────────┐
│  ← │     Tracking Map       │  🔔       │
├──────────────────────────────────────────┤
│  Monitoring Group Alpha                  │
│  Last sync: 2 min ago                    │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │                                    │  │
│  │      [Map with TrackAsia tiles]    │  │
│  │                                    │  │
│  │  📍 Sarah (GPS)                    │  │
│  │  🚌 Bus Alpha (LBS ≈)             │  │ ← Location source visible
│  │  🚩 Adventure Park                 │  │
│  │                                    │  │
│  │                        [+][-][⊙]   │  │ ← Map controls
│  └────────────────────────────────────┘  │
│                                          │
│  ┌── Safety Status ──────────────────┐   │
│  │  ✅ All Children Safe              │   │
│  │                                    │   │
│  │  [📞 Call Guide]  [📸 Media]       │   │
│  └────────────────────────────────────┘  │
│                                          │
│  ⚠️ Pending Verification                │ ← Only if BR-94 applies
│  Tracker replaced in field. Awaiting     │
│  Tour Manager confirmation.              │
│                                          │
└──────────────────────────────────────────┘
```

**Quan trọng (BR-44, BR-45, BR-46):**
- Mọi vị trí PHẢI hiển thị nguồn: `GPS` / `LBS (≈)` / `Last Known`
- Hiển thị thời gian cập nhật cuối cùng
- LBS phải kèm ký hiệu xấp xỉ (≈) và vùng accuracy circle
- Khi tracker offline → hiển thị "Location Unavailable" với thời điểm cuối

#### 4.2.5 Consent Center Screen

```
┌──────────────────────────────────────────┐
│  ← │     Consent Center     │  🔔       │
├──────────────────────────────────────────┤
│                                          │
│  Manage consent for: Nguyễn Văn An       │
│                                          │
│  ┌── Face Attendance ────────────────┐   │
│  │  🛡️ Face Attendance Consent       │   │
│  │  Allow facial recognition for     │   │
│  │  attendance verification.         │   │
│  │                                   │   │
│  │  [●═══════ Granted]   [History]   │   │
│  └───────────────────────────────────┘   │
│                                          │
│  ┌── Media Sharing ──────────────────┐   │
│  │  📸 Media / Live Stream Consent   │   │
│  │  Allow photos and videos to be    │   │
│  │  shared in the tour media feed.   │   │
│  │                                   │   │
│  │  [═══════● Denied]    [History]   │   │
│  └───────────────────────────────────┘   │
│                                          │
│  ┌── Location Tracking ─────────────┐   │
│  │  📍 Selected Tracker Consent      │   │
│  │  Allow individual GPS tracking    │   │
│  │  device for your child.           │   │
│  │                                   │   │
│  │  [Not Required]                   │   │
│  └───────────────────────────────────┘   │
│                                          │
│  ℹ️ Each consent scope is independent.   │
│  Revoking media consent does NOT         │
│  affect face attendance consent.         │
│                                          │
└──────────────────────────────────────────┘
```

#### 4.2.6 Student Verification (CCCD Linking)

```
┌──────────────────────────────────────────┐
│         VENTOURKIDS                      │
│                                          │
│  Verify Student                          │
│                                          │
│  Student Citizen ID (CCCD) *             │
│  ┌────────────────────────────────────┐  │
│  │ XXX-XXX-XXXX-XX                    │  │ ← Input mask
│  └────────────────────────────────────┘  │
│                                          │
│  [     Verify     ]                      │
│                                          │
│  ┌── How it works ───────────────────┐   │
│  │ 1. Enter your child's CCCD number │   │
│  │ 2. System verifies against school │   │
│  │    roster                         │   │
│  │ 3. Upon verification, you can     │   │
│  │    access student records and     │   │
│  │    monitoring features            │   │
│  │                                   │   │
│  │ ⚠️ Administrative approval may    │   │
│  │   be required for full access.    │   │
│  └───────────────────────────────────┘   │
│                                          │
│  Don't have CCCD?                        │
│  [Use Fallback Verification →]           │ ← BR-72: student code + DOB + phone
│                                          │
└──────────────────────────────────────────┘
```

**Fallback Verification (BR-72):**
- Student Code + Date of Birth + Registered Parent Phone
- Rate-limited attempts (BR-73)
- Show remaining attempts count

### 4.3 Teacher Mobile – Thiết kế chi tiết

#### 4.3.1 Teacher Navigation

```mermaid
graph TD
    T[Teacher Shell] --> T1[Tours Tab]
    T[Teacher Shell] --> T2[Students Tab]
    T[Teacher Shell] --> T3[Alerts Tab]
    T[Teacher Shell] --> T4[Profile Tab]
    
    T1 --> T1a[Assigned Tour List]
    T1a --> T1b[Tour Detail]
    
    T2 --> T2a[Student Roster]
    T2a --> T2b[Face Enrollment Consent Status]
    T2b --> T2c[Face Capture]
    T2c --> T2d[Face Enrollment Result]
    T2a --> T2e[Face Attendance Session]
    
    T3 --> T3a[Group Status & Alerts]
    T3 --> T3b[Attendance Overview]
    T3 --> T3c[Incident Support]
    T3 --> T3d[Handover Confirmation]
```

#### 4.3.2 Face Enrollment Flow

**Face Capture Screen:**

```
┌──────────────────────────────────────────┐
│  ← │  Register Face Profile  │          │
├──────────────────────────────────────────┤
│                                          │
│        ┌─────────────────────┐           │
│        │                     │           │
│        │   [Camera Preview]  │           │
│        │                     │           │
│        │    ┌───────────┐    │           │
│        │    │  (  O  )  │    │           │ ← Circular guide frame
│        │    └───────────┘    │           │
│        │                     │           │
│        └─────────────────────┘           │
│                                          │
│  "Turn face slowly to the Left"          │ ← Real-time instruction
│                                          │
│  ┌─ Capture Progress ───────────────┐    │
│  │ ✅ Front │ ⏳ Left │ ○ Right     │    │
│  │ ○ Up    │ ○ Down  │             │    │ ← Multi-angle progress
│  └──────────────────────────────────┘    │
│                                          │
│  "Front view captured. Please turn       │
│   your head to the left."               │
│                                          │
│    [   Capture   ]     [Cancel]          │
│                                          │
│  ⚠️ Errors:                              │
│  • Face not detected                     │ ← Real-time validation
│  • Low lighting                          │
│  • Multiple faces detected               │
│                                          │
└──────────────────────────────────────────┘
```

#### 4.3.3 Face Attendance Session

```
┌──────────────────────────────────────────┐
│  ← │  Face Attendance        │  🔔      │
├──────────────────────────────────────────┤
│                                          │
│  Tour: Science Museum  │  Group: Alpha   │
│  Checkpoint: Departure │  [Start Scan]   │
│                                          │
│  ┌── Attendance Status ─────────────┐    │
│  │ ✅ Matched: 18/22                 │    │
│  │ ❓ Unmatched: 2                   │    │
│  │ ❌ Missing: 2                     │    │
│  └───────────────────────────────────┘   │
│                                          │
│  ┌── Matched Students ──────────────┐    │
│  │ ✅ Nguyễn Văn A   Conf: 98%      │    │
│  │ ✅ Trần Thị B     Conf: 95%      │    │
│  │ ⚠️ Lê Văn C       Conf: 72%      │    │ ← Low confidence → manual confirm
│  │    [Confirm Manually]             │    │
│  └───────────────────────────────────┘   │
│                                          │
│  ┌── Missing Students ──────────────┐    │
│  │ ❌ Phạm Thị D                     │    │
│  │    [Mark Present] [Report Missing]│    │
│  │ ❌ Hoàng Văn E                    │    │
│  │    [Mark Present] [Report Missing]│    │
│  └───────────────────────────────────┘   │
│                                          │
│  [Complete Attendance]                   │
│                                          │
└──────────────────────────────────────────┘
```

**Quan trọng (BR-30, BR-31):**
- Face recognition confidence < 80%: Highlight orange, yêu cầu manual confirmation
- Luôn cho phép manual override
- Hiển thị "Face recognition is supplementary. Manual confirmation is required for uncertain results."

### 4.4 Tour Guide Mobile – Thiết kế chi tiết

#### 4.4.1 Tour Guide Navigation

```mermaid
graph TD
    G[Guide Shell] --> G1[Tours Tab]
    G[Guide Shell] --> G2[Checklist Tab]
    G[Guide Shell] --> G3[Alerts Tab]
    G[Guide Shell] --> G4[Profile Tab]
    
    G1 --> G1a[Assigned Tour List]
    G1a --> G1b[Tour Detail]
    G1b --> G1c[Group & Student List]
    G1b --> G1d[Route Progress]
    G1d --> G1e[Checkpoint Arrival]
    G1b --> G1f[Live Stream]
    
    G2 --> G2a[Pre-Departure Checklist]
    G2 --> G2b[End Tour Checklist]
    
    G3 --> G3a[Manual Headcount]
    G3 --> G3b[Incident Report]
    G3 --> G3c[Tracker Replacement]
    G3 --> G3d[Handover Confirmation]
```

#### 4.4.2 Key Tour Guide Screens

**Pre-Departure Checklist:**

```
┌──────────────────────────────────────────┐
│  ← │  Pre-Departure Checklist │  🔔     │
├──────────────────────────────────────────┤
│                                          │
│  Tour: Science Museum  │  Group: Alpha   │
│  Departure: 7:30 AM                      │
│                                          │
│  Progress: ████████░░ 80%                │
│                                          │
│  ✅ Verify student count (22/22)         │
│  ✅ Confirm bus assignment               │
│  ✅ Check first aid kit                  │
│  ☐ Verify tracker devices               │
│  ☐ Confirm emergency contacts loaded    │
│                                          │
│  [Complete Pre-Departure Check]          │
│                                          │
└──────────────────────────────────────────┘
```

**Incident Report:**

```
┌──────────────────────────────────────────┐
│  ← │  Report Incident       │           │
├──────────────────────────────────────────┤
│                                          │
│  Severity *                              │
│  [Low ○] [Medium ○] [High ●] [Critical] │
│                                          │
│  Involved Student(s) *                   │
│  ┌────────────────────────────────────┐  │
│  │ Search student name...             │  │
│  └────────────────────────────────────┘  │
│  ┌─ Selected ────────────────────────┐   │
│  │ Nguyễn Văn A  [×]                 │   │
│  └───────────────────────────────────┘   │
│                                          │
│  Description *                           │
│  ┌────────────────────────────────────┐  │
│  │ Describe what happened...          │  │
│  │                                    │  │
│  └────────────────────────────────────┘  │
│                                          │
│  Evidence                                │
│  [📷 Photo] [🎥 Video] [📎 File]         │
│                                          │
│  📍 Location: Auto-attached              │
│     (Group Alpha last known position)    │
│                                          │
│  [Submit Incident Report]                │
│                                          │
│  💾 Works offline - will sync            │ ← Offline indicator
│     when connection returns              │
│                                          │
└──────────────────────────────────────────┘
```

**Tracker Replacement (Emergency):**

```
┌──────────────────────────────────────────┐
│  ← │  Replace Tracker       │           │
├──────────────────────────────────────────┤
│                                          │
│  Current Device                          │
│  ┌────────────────────────────────────┐  │
│  │ 📡 TRK-001  │  ⚠️ Offline          │  │
│  │ Assigned: Group Alpha              │  │
│  │ Battery: Unknown │ Last seen: 15m  │  │
│  └────────────────────────────────────┘  │
│                                          │
│  Replacement Device                      │
│  ┌────────────────────────────────────┐  │
│  │ [Scan QR/Barcode]                  │  │ ← Camera scanner
│  │ or enter device ID manually:       │  │
│  │ ┌──────────────────────────────┐   │  │
│  │ │ TRK-___                      │   │  │
│  │ └──────────────────────────────┘   │  │
│  └────────────────────────────────────┘  │
│                                          │
│  Reason *                                │
│  ┌────────────────────────────────────┐  │
│  │ ▼ Select reason                    │  │ ← Dropdown
│  │   • Device malfunction             │  │
│  │   • Low battery                    │  │
│  │   • Device lost                    │  │
│  │   • Device damaged                 │  │
│  └────────────────────────────────────┘  │
│                                          │
│  [Replace Tracker]                       │
│                                          │
│  ⚠️ This action will be reviewed by      │
│  Tour Manager. Requires verification.    │
│                                          │
│  💾 Works offline                        │
│                                          │
└──────────────────────────────────────────┘
```

### 4.5 Offline Mode Design

#### Offline Indicator

```
┌──────────────────────────────────────────┐
│  ⚡ You are offline                       │ ← Persistent banner (yellow)
│  Actions will sync when connected.       │
└──────────────────────────────────────────┘
```

| State | Visual |
|-------|--------|
| **Online** | No banner, green sync icon in status area |
| **Offline** | Yellow persistent banner at top, grayed cloud icon |
| **Syncing** | Blue banner "Syncing... (3 items)", rotating sync icon |
| **Sync Success** | Green toast "All items synced successfully" |
| **Sync Conflict** | Orange banner "1 conflict needs resolution", tap to view |
| **Sync Failed** | Red banner "Sync failed. Retrying...", retry button |

#### Offline Queue Management

```
┌──────────────────────────────────────────┐
│  ← │  Offline Queue         │           │
├──────────────────────────────────────────┤
│                                          │
│  3 items pending sync                    │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │ 📋 Manual Headcount               │  │
│  │    Group Alpha - Checkpoint 3      │  │
│  │    Saved: 10:30 AM (offline)      │  │
│  │    Status: ⏳ Pending sync         │  │
│  └────────────────────────────────────┘  │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │ 🚨 Incident Report                │  │
│  │    Severity: High                  │  │
│  │    Saved: 10:45 AM (offline)      │  │
│  │    Status: ⏳ Pending sync         │  │
│  └────────────────────────────────────┘  │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │ 📡 Tracker Replacement            │  │
│  │    TRK-001 → TRK-015              │  │
│  │    Saved: 11:00 AM (offline)      │  │
│  │    Status: ⚠️ Sync conflict        │  │
│  │    [View Conflict Details]         │  │
│  └────────────────────────────────────┘  │
│                                          │
└──────────────────────────────────────────┘
```

---

## 5. Web Portal Design (React/Vite)

### 5.1 Layout & Navigation Architecture

#### Master Layout

```
┌──────────────────────────────────────────────────────────────┐
│ Sidebar │                     Content Area                    │
│         │ ┌────────────────────────────────────────────────┐  │
│ [Logo]  │ │ Top Bar: Breadcrumb │ Search │ 🔔 │ 👤 User  │  │
│         │ ├────────────────────────────────────────────────┤  │
│ 📊 Dash │ │                                                │  │
│ 🏫 Sch  │ │                                                │  │
│ 👥 User │ │              Page Content                      │  │
│ 📋 Tour │ │                                                │  │
│ 🗺️ Ops  │ │                                                │  │
│ 📊 Rep  │ │                                                │  │
│ ⚙️ Set  │ │                                                │  │
│         │ │                                                │  │
│─────────│ │                                                │  │
│ 👤 Prof │ └────────────────────────────────────────────────┘  │
│ 🚪 Out  │                                                    │
└──────────────────────────────────────────────────────────────┘
```

#### Top Bar

```
┌────────────────────────────────────────────────────────────┐
│ Dashboard > Tours > Tour Detail    │ 🔍 │ 🔔[5] │ 👤 Duy │
└────────────────────────────────────────────────────────────┘
```

| Component | Specification |
|-----------|--------------|
| Breadcrumb | Path navigation, clickable segments |
| Search | Global search with `Ctrl+K` shortcut, searches across entities |
| Notifications | Bell icon with unread count badge |
| User menu | Avatar + name, dropdown: Profile, Settings, Logout |

### 5.2 Admin Module – Thiết kế chi tiết

#### 5.2.1 Admin Dashboard

```
┌────────────────────────────────────────────────────────────┐
│  Command Center Overview                      [Refresh]    │
│                                                            │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐     │
│  │ Active   │ │ Pending  │ │ System   │ │ Total    │     │
│  │ Tours    │ │ Approvals│ │ Alerts   │ │ Users    │     │ ← Metric cards
│  │   12     │ │    5     │ │    2     │ │   1,234  │     │
│  │  +3 ↑    │ │  -1 ↓   │ │  ● High  │ │  +45 ↑   │     │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘     │
│                                                            │
│  ┌── Core Modules ─────────────────────────────────────┐   │
│  │ [🏫 Schools] [👥 Users] [🔐 Roles] [📋 Audit]      │   │
│  │ [⚙️ Config]  [🔔 Notif] [📊 Reports]               │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                            │
│  ┌── System Alerts ──────────────────────────────────┐     │
│  │ ⚠️ CompreFace integration timeout - 5 min ago     │     │
│  │ ℹ️ Scheduled backup completed - 1 hour ago         │     │
│  └───────────────────────────────────────────────────┘     │
│                                                            │
│  ┌── Recent Activity ───────────────────────────────┐      │
│  │ Time     │ User      │ Action          │ Status  │      │
│  │ 10:30 AM │ admin     │ Lock account    │ ✅      │      │
│  │ 10:25 AM │ schoolRep │ Import roster   │ ✅      │      │
│  │ 10:20 AM │ admin     │ Update role     │ ✅      │      │
│  └──────────────────────────────────────────────────┘      │
│                                                            │
└────────────────────────────────────────────────────────────┘
```

#### 5.2.2 Account Management

**List View:**

```
┌────────────────────────────────────────────────────────────┐
│  User Management                    [+ Create Account]     │
│                                                            │
│  [🔍 Search by name or email]                              │
│  [All ▼] [Admin] [Guide] [Teacher] [Parent] [Staff]       │
│                                                            │
│  ┌────────────────────────────────────────────────────────┐│
│  │ ☐ │ Name          │ Email           │ Role    │ Status ││
│  ├───┼───────────────┼─────────────────┼─────────┼────────┤│
│  │ ☐ │ Nguyễn Văn A  │ a@school.vn     │ Teacher │ Active ││
│  │ ☐ │ Trần Thị B    │ b@company.vn    │ Guide   │ Active ││
│  │ ☐ │ Lê Văn C      │ c@parent.vn     │ Parent  │ Locked ││
│  └───┴───────────────┴─────────────────┴─────────┴────────┘│
│                                                            │
│  Selected: 0  │  Showing 1-10 of 1,234  [← 1 2 3 4 5 →]  │
│                                                            │
│  Bulk Actions: [Lock Selected] [Export]                    │
│                                                            │
└────────────────────────────────────────────────────────────┘
```

**Account Detail / Edit:**

```
┌────────────────────────────────────────────────────────────┐
│  ← Account Detail              [Edit] [Lock] [Sessions]   │
│                                                            │
│  ┌─ Personal Information ─────────────────────────────┐    │
│  │ [Avatar]  Nguyễn Văn A                             │    │
│  │           a@school.vn                              │    │
│  │           +84 912-345-678                          │    │
│  │           Status: [Active]                         │    │
│  │           Last login: 15/06/2026 10:30 AM          │    │
│  └────────────────────────────────────────────────────┘    │
│                                                            │
│  ┌─ Roles & Permissions ─────────────────────────────┐     │
│  │ Assigned Roles: [Teacher] [x]                     │     │
│  │                 [+ Assign Role]                    │     │
│  │                                                   │     │
│  │ Effective Permissions:                            │     │
│  │ ✅ STUDENT_VIEW  ✅ ATTENDANCE_MANAGE             │     │
│  │ ✅ FACE_ENROLL   ✅ INCIDENT_SUPPORT              │     │
│  │ ❌ ACCOUNT_MANAGE ❌ SYSTEM_CONFIG                │     │
│  └───────────────────────────────────────────────────┘     │
│                                                            │
│  ┌─ Activity Log ────────────────────────────────────┐     │
│  │ Recent actions by this user...                    │     │
│  └───────────────────────────────────────────────────┘     │
│                                                            │
└────────────────────────────────────────────────────────────┘
```

#### 5.2.3 Role & Permission Matrix

```
┌────────────────────────────────────────────────────────────┐
│  Role & Permission Management             [+ Create Role]  │
│                                                            │
│  ┌─ Roles ────┐ ┌─ Permissions ──────────────────────────┐ │
│  │            │ │                                        │ │
│  │ ● Admin    │ │ Tour Management                        │ │
│  │ ○ Teacher  │ │ ☑ TOUR_VIEW    ☑ TOUR_CREATE           │ │
│  │ ○ Guide    │ │ ☑ TOUR_EDIT    ☑ TOUR_APPROVE          │ │
│  │ ○ Parent   │ │ ☑ TOUR_DELETE  ☑ TOUR_ARCHIVE          │ │
│  │ ○ Sales    │ │                                        │ │
│  │ ○ SchoolRep│ │ User Management                        │ │
│  │ ○ Operator │ │ ☑ ACCOUNT_VIEW ☑ ACCOUNT_CREATE        │ │
│  │ ○ Manager  │ │ ☑ ACCOUNT_EDIT ☑ ACCOUNT_LOCK          │ │
│  │            │ │                                        │ │
│  │[+ New Role]│ │ GPS & Tracking                         │ │
│  │            │ │ ☑ GPS_VIEW     ☑ GPS_DEVICE_MANAGE     │ │
│  └────────────┘ │ ☐ GPS_INDIVIDUAL_VIEW                  │ │
│                 │                                        │ │
│                 │        [Select All] [Clear All]         │ │
│                 │        [Save Changes] [Cancel]         │ │
│                 └────────────────────────────────────────┘ │
└────────────────────────────────────────────────────────────┘
```

#### 5.2.4 Consent & Data Governance

```
┌────────────────────────────────────────────────────────────┐
│  Consent & Data Governance                                 │
│                                                            │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐                  │
│  │ Active   │ │ Pending  │ │ Retention│                  │
│  │ Policies │ │ Consents │ │ Alerts   │                  │
│  │   8      │ │   23     │ │   3      │                  │
│  └──────────┘ └──────────┘ └──────────┘                  │
│                                                            │
│  ┌─ Data Categories ────────────────────────────────┐      │
│  │ Category         │ Consent Req │ Retention │ Action│     │
│  │ Biometric Data   │ Mandatory   │ Tour+30d  │ [⚙️]  │     │
│  │ Location Data    │ Mandatory   │ Tour+7d   │ [⚙️]  │     │
│  │ Media Content    │ Optional    │ 90 days   │ [⚙️]  │     │
│  │ Personal ID      │ Mandatory   │ Contract  │ [⚙️]  │     │
│  └──────────────────────────────────────────────────┘      │
│                                                            │
│  ┌─ Anonymization Requests ─────────────────────────┐      │
│  │ Request ID │ Requester    │ Type    │ Status      │      │
│  │ ANO-001    │ Parent A     │ Account │ Pending     │      │
│  │ ANO-002    │ School X     │ Roster  │ Processing  │      │
│  └──────────────────────────────────────────────────┘      │
│                                                            │
└────────────────────────────────────────────────────────────┘
```

### 5.3 Sales Management Module

#### 5.3.1 Sales Dashboard

```
┌────────────────────────────────────────────────────────────┐
│  Sales Dashboard                                           │
│                                                            │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐     │
│  │ Revenue  │ │ Convert  │ │ Active   │ │ Est.     │     │
│  │ YTD      │ │ Rate     │ │ Deals    │ │ Value    │     │
│  │ ₫2.5B    │ │ 68%      │ │   15     │ │ ₫800M    │     │
│  │ +12% ↑   │ │ +5% ↑   │ │ +3 ↑    │ │ ₫+200M ↑ │     │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘     │
│                                                            │
│  ┌─ Pipeline ─────────────┐ ┌─ Follow-ups ─────────────┐  │
│  │ Kanban-style board:    │ │ Today:                    │  │
│  │ [New] [Contacted]      │ │ ○ Call School X - 2:00 PM │  │
│  │ [Qualified] [Proposed] │ │ ○ Meeting School Y - 4 PM │  │
│  │ [Negotiating] [Won]    │ │ [View All →]              │  │
│  └────────────────────────┘ └───────────────────────────┘  │
│                                                            │
│  ┌─ Recent Activity ───────────────────────────────────┐   │
│  │ [All] [Deals] [Calls]                               │   │
│  │ 10:30 AM │ Proposal sent to School X │ Rep: Duy    │   │
│  │ 10:15 AM │ Lead qualified: School Y  │ Rep: An     │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                            │
└────────────────────────────────────────────────────────────┘
```

#### 5.3.2 School Leads Management

Standard list view with:
- Search by school name, contact
- Filter: Region, School Type (Public/Private/Charter/International), Status (New/Contacted/Qualified)
- Columns: School Name (with ID), Contact Person, Region/Type, Lead Status, Last Contact, Actions
- Actions: View Detail, Edit, Add Follow-up, Create Proposal

#### 5.3.3 Proposal / Quotation

Standard list view with:
- Status tabs: [Draft] [Sent] [Accepted] [Rejected]
- Bulk actions: Resend, Export
- Columns: Proposal ID, School, Tour Type, Amount, Status, Sent Date, Actions
- Create/Edit form: Tour package selector, pricing calculator, add-on services

### 5.4 School Management Module

#### 5.4.1 School Dashboard

```
┌────────────────────────────────────────────────────────────┐
│  School Dashboard                                          │
│                                                            │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐                  │
│  │ Active   │ │ Pending  │ │ Upcoming │                  │
│  │ Tours    │ │ Consents │ │ Checkpts │                  │
│  │   3      │ │   12     │ │   5      │                  │
│  └──────────┘ └──────────┘ └──────────┘                  │
│                                                            │
│  ┌─ Upcoming Checkpoints ───────────────────────────┐      │
│  │ Tour       │ Destination │ Next CP    │ Status    │      │
│  │ Science    │ Museum      │ Main Hall  │ On Time   │      │
│  │ Adventure  │ Park        │ Entrance   │ Delayed   │      │
│  └──────────────────────────────────────────────────┘      │
│                                                            │
│  ┌─ Recent Activities ──────────────────────────────┐      │
│  │ 📋 Roster imported for Summer Tour - 10:30 AM    │      │
│  │ 📄 Consent received from Parent A - 10:15 AM     │      │
│  │ ⚠️ Transport delay for Science Tour - 9:45 AM     │      │
│  └──────────────────────────────────────────────────┘      │
│                                                            │
└────────────────────────────────────────────────────────────┘
```

#### 5.4.2 Student Roster Management

```
┌────────────────────────────────────────────────────────────┐
│  Student Roster                [Import CSV] [+ Add Student]│
│                                                            │
│  [🔍 Search student name or ID]                            │
│  [All ▼] [Grade 5] [Grade 4] [Grade 3]                   │
│                                                            │
│  ┌────────────────────────────────────────────────────────┐│
│  │ Name         │Grade│Student ID│ Consent   │Parent    ││
│  ├──────────────┼─────┼──────────┼───────────┼──────────┤│
│  │ Nguyễn Văn A │ 5A  │ VK-99201 │ ✅✅❌N/A │ Linked   ││
│  │ Trần Thị B   │ 5A  │ VK-99202 │ ⏳✅✅✅  │ Linked   ││
│  │ Lê Văn C     │ 4B  │ VK-99203 │ 📄❌❌N/A │ Pending  ││
│  └──────────────┴─────┴──────────┴───────────┴──────────┘│
│                                                            │
│  Consent Legend: [Face][Media][Stream][Tracker]            │
│  ✅ Granted  📄 Paper  ⏳ Pending  ❌ Denied  N/A         │
│                                                            │
└────────────────────────────────────────────────────────────┘
```

#### 5.4.3 Document Management

- Upload area: Drag-and-drop zone
- Document list with status badges: Pending/Submitted/Approved/Rejected
- Review workflow: View uploaded file → Approve / Reject (with reason) / Request Re-upload
- Template downloads available

### 5.5 Tour Management Module

#### 5.5.1 Tour Manager Dashboard

```
┌────────────────────────────────────────────────────────────┐
│  Tour Manager Dashboard                [Refresh] [Export]  │
│                                                            │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐     │
│  │ Active   │ │ Pending  │ │ Resource │ │ System   │     │
│  │ Tours    │ │ Approvals│ │ Alerts   │ │ Status   │     │
│  │   5      │ │   3      │ │   2      │ │ ● Online │     │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘     │
│                                                            │
│  ┌─ Active Tours ──────────────────────────────────────┐   │
│  │ [Map View 🗺️] [List View 📋]                        │   │
│  │                                                      │   │
│  │ Tour ID │ Location    │ Status      │ ETA    │ [...]│   │
│  │ T-001   │ Sector A    │ In Progress │ 14:30  │      │   │
│  │ T-002   │ Sector B    │ Delayed     │ 15:00  │      │   │
│  │ T-003   │ Sector C    │ On Standby  │ --     │      │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                            │
│  ┌─ Pending Actions ──────────────────────────────────┐    │
│  │ ● Proposal PRO-045: School X - [Approve] [Reject] │    │
│  │ ● Operation Plan OP-012 - [Review] [Approve]       │    │
│  │ ● Freeze Override REQ-003 - [Review]               │    │
│  └────────────────────────────────────────────────────┘    │
│                                                            │
└────────────────────────────────────────────────────────────┘
```

#### 5.5.2 Tour Creation Wizard

Multi-step form:

```
Step 1: Basic Info → Step 2: Itinerary Builder → Step 3: Resources → Step 4: Review & Confirm
```

**Step indicators at top:**

```
[1 Basic Info ✅] ─── [2 Itinerary ●] ─── [3 Resources ○] ─── [4 Review ○]
```

Auto-save draft với green confirmation: "Draft saved"

### 5.6 Operation Planning Module

#### 5.6.1 Assignment Board

```
┌────────────────────────────────────────────────────────────┐
│  Assignment Board          Jun 20, 2026   [Day▼] [Week]   │
│  [Filter ▼]  [Auto-Assign All]                            │
│                                                            │
│  ┌─ Timeline ──────────────────────────────────────────┐   │
│  │ Time │ Tour T-001    │ Tour T-002    │ Tour T-003  │   │
│  │ 7:00 │ 👤 Guide A    │               │ ⚠️ Empty    │   │
│  │      │ 🚌 Bus-01     │ 🚌 Bus-03     │             │   │
│  │      │ 📡 TRK-001    │ 📡 TRK-005    │ ⚠️ No track │   │
│  │      │               │               │             │   │
│  │ 8:00 │ ── ongoing ── │ 👤 Guide B    │ ⚠️ Conflict │   │
│  │      │               │ 🚌 Bus-03     │ [Resolve]   │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                            │
│  ┌─ Unassigned Resources ─────────────────────────────┐    │
│  │ Guides: 3 available │ Vehicles: 2 │ Trackers: 8   │    │
│  │ [Guide C] [Guide D] [Guide E]                     │    │ ← Drag-and-drop
│  │ [Bus-05] [Bus-07]                                  │    │
│  │ [TRK-008] [TRK-009] [TRK-010] ...                │    │
│  └────────────────────────────────────────────────────┘    │
│                                                            │
└────────────────────────────────────────────────────────────┘
```

### 5.7 Live Operations Monitor

```
┌────────────────────────────────────────────────────────────┐
│  Live Operations Monitor        [All ▼] [Groups] [Vehicles]│
│  🟢 Live Updates Active                                    │
│                                                            │
│  ┌─ Active Alerts ─────────────────────────────────────┐   │
│  │ 🔴 HIGH: Group Beta delayed at Checkpoint 3         │   │
│  │    [Dispatch Rescue] [Acknowledge]                  │   │
│  │ 🟡 MED: Vehicle V-03 low fuel                       │   │
│  │    [Acknowledge]                                    │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                            │
│  ┌──────────────────────────────────────────────────┐      │
│  │                                                  │      │
│  │           [Live Map with TrackAsia]               │      │
│  │                                                  │      │
│  │   🚌 V-01 (On Time)    👥 Group Alpha            │      │
│  │   🚌 V-03 (Delayed)    ⚠️ Incident at Park       │      │
│  │   🚩 CP-1  🚩 CP-2  🚩 CP-3                      │      │
│  │                                                  │      │
│  └──────────────────────────────────────────────────┘      │
│                                                            │
│  ┌─ Group Status ──────────────────────────────────────┐   │
│  │ Group     │ Location  │ ETA   │ Status              │   │
│  │ Alpha     │ Museum    │ 14:30 │ ● On Time           │   │
│  │ Beta      │ Sector B  │ 15:00 │ ⚠️ Delayed          │   │
│  │ Gamma     │ Park      │ --    │ 🔴 Incident         │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                            │
└────────────────────────────────────────────────────────────┘
```

---

## 6. Interaction Patterns

### 6.1 Loading & Skeleton States

| Scenario | Pattern |
|----------|---------|
| Page load | Full-page skeleton matching layout structure |
| Data table | Skeleton rows (5 rows) with animated shimmer |
| Card content | Skeleton card with title, subtitle, metrics placeholders |
| Map | Map tiles loading indicator + spinner overlay |
| Image/Media | Gray placeholder with shimmer, aspect ratio preserved |

**Skeleton Animation:**
- Light gray background (#E2E8F0) with shimmer sweep
- Duration: 1.5s, infinite loop
- Direction: left to right

### 6.2 Error Handling

| Error Type | UI Treatment |
|-----------|-------------|
| Form validation | Inline error below field, red border, error icon |
| API error | Toast notification with retry option |
| Network error | Full-width banner "Connection lost. Retrying..." |
| 404 | Custom illustration + "Page not found" + Home button |
| 403 | "You don't have permission" + request access option |
| 500 | "Something went wrong" + contact support link |
| Session expired | Modal overlay → redirect to login |

### 6.3 Form Validation

| Rule | Timing | Visual |
|------|--------|--------|
| Required field | On blur + on submit | Red border, "This field is required" |
| Email format | On blur (debounce 500ms) | Red border, "Invalid email format" |
| Password strength | Real-time | Strength bar: weak (red), medium (orange), strong (green) |
| CCCD format | Real-time mask | Auto-format, error if invalid length |
| Confirm password | On blur | "Passwords do not match" |
| Rate limiting (child linking) | After attempt | "X attempts remaining. Try again in Y minutes." |

### 6.4 Toast & Snackbar Notifications

```
┌────────────────────────────────────────┐
│ ✅ Account locked successfully    [×]  │  ← Success (green)
└────────────────────────────────────────┘

┌────────────────────────────────────────┐
│ ❌ Failed to save. Retry?    [Retry]  │  ← Error (red)
└────────────────────────────────────────┘

┌────────────────────────────────────────┐
│ ⚠️ Operation will freeze in 2 hours   │  ← Warning (orange)
└────────────────────────────────────────┘
```

| Property | Specification |
|----------|--------------|
| Position | Bottom-center (mobile), top-right (web) |
| Duration | 4 seconds (auto-dismiss), persistent for errors |
| Max width | 400px (web), full-width - 32px (mobile) |
| Animation | Slide in from bottom (mobile) / right (web), fade out |

### 6.5 Pull-to-Refresh & Infinite Scroll

| Pattern | Platform | Specification |
|---------|---------|--------------|
| Pull-to-refresh | Mobile only | Material-style circular indicator, threshold 80dp |
| Infinite scroll | Mobile lists | Load next page at 80% scroll position, loading spinner at bottom |
| Pagination | Web tables | Button-based pagination (10/25/50 per page) |

### 6.6 Micro-animations

| Element | Animation | Duration | Easing |
|---------|-----------|----------|--------|
| Button press | Scale to 0.97 | 100ms | ease-out |
| Card hover (web) | Subtle lift (translateY -2px) + shadow increase | 200ms | ease-out |
| Badge count update | Bounce scale (1.0 → 1.3 → 1.0) | 300ms | ease-in-out |
| Status change | Color transition | 300ms | linear |
| Page transition (mobile) | Slide left/right | 250ms | ease-in-out |
| Modal open | Fade in + scale (0.95 → 1.0) | 200ms | ease-out |
| Toast appear | Slide in + fade | 300ms | ease-out |
| Notification dot | Pulse animation (opacity 1 → 0.5 → 1) | 2s | infinite |
| LIVE badge | Pulse dot + glow | 1.5s | infinite |
| Skeleton shimmer | Linear sweep | 1.5s | infinite |
| Map marker appear | Drop-in + bounce | 400ms | spring |

---

## 7. Responsive Design

### Breakpoints

| Name | Range | Columns | Sidebar | Notes |
|------|-------|---------|---------|-------|
| Mobile | < 768px | 4 | Hidden (overlay) | Mobile-first layout |
| Tablet | 768px - 1023px | 8 | Collapsed (icons only) | Hybrid layout |
| Desktop | 1024px - 1439px | 12 | Expanded | Full layout |
| Desktop XL | ≥ 1440px | 12 | Expanded | Max-width container |

### Responsive Behavior

| Component | Mobile | Tablet | Desktop |
|-----------|--------|--------|---------|
| Sidebar | Overlay drawer | Collapsed (72px) | Expanded (260px) |
| Data Table | Card list view | Horizontal scroll | Full table |
| Dashboard metrics | 2 per row, stacked | 2 per row | 4 per row |
| Modal | Full-screen | Centered (70%) | Centered (480px max) |
| Map | Full-width | Full-width | Side panel + map |
| Form | Single column | Single column | Two columns |
| Search | Expandable icon | Inline (shorter) | Full-width inline |

---

## 8. Accessibility (a11y)

| Tiêu chí | Quy định |
|----------|---------|
| **WCAG Level** | AA compliance target |
| **Color Contrast** | Minimum 4.5:1 for text, 3:1 for large text and UI components |
| **Focus Indicators** | 2px solid `--color-primary-500` outline, offset 2px |
| **Keyboard Navigation** | All interactive elements reachable via Tab, Shift+Tab |
| **Screen Reader** | All images have alt text; icons have aria-label; form inputs linked to labels |
| **Touch Targets** | Minimum 48×48dp on mobile, 36×36px on web |
| **Motion** | Respect `prefers-reduced-motion` – disable non-essential animations |
| **Text Sizing** | Support browser text zoom up to 200% without layout break |
| **Error Identification** | Not rely solely on color; include icons and text descriptions |
| **Form Labels** | Every input must have a visible label or aria-label |
| **Language** | `lang="vi"` attribute on HTML root; support future i18n |

---

## 9. Consent & Privacy UX

### Nguyên tắc thiết kế Consent

| # | Nguyên tắc | Chi tiết thiết kế |
|:-:|-----------|-------------------|
| 1 | **Transparency** | Mỗi consent scope giải thích rõ: dữ liệu gì, dùng để làm gì, ai truy cập |
| 2 | **Granularity** | 4 consent scopes độc lập: Face Attendance, Media Sharing, Live Stream, Selected Tracker (BR-93, BR-95) |
| 3 | **Reversibility** | Revoke button luôn visible; revoke yêu cầu confirmation dialog với impact explanation |
| 4 | **Auditability** | History timeline cho mỗi consent scope: thời gian grant, revoke, actor |
| 5 | **Active Tour Safety** | Nếu revoke trong active tour → warning: "Safety processing continues until handover" (BR-64) |

### Data Masking Rules

| Dữ liệu | Hiển thị |
|----------|---------|
| CCCD | `***-***-****-34` (chỉ 2-4 ký tự cuối) |
| Email (in logs) | `n***a@school.vn` |
| Phone | `+84 ***-***-678` |
| Face samples | Thumbnail chỉ hiển thị cho Teacher khi enroll, KHÔNG downloadable |
| Health notes | Chỉ hiển thị cho authorized roles (Teacher assigned, Guide assigned) |

### Privacy Indicators

| Indicator | Vị trí | Mô tả |
|-----------|--------|-------|
| 🔒 | Bên cạnh trường dữ liệu nhạy cảm | "This information is encrypted and access-logged" |
| 🛡️ | Header của Consent section | "Your consent choices are recorded and auditable" |
| ⚠️ Pending Verification | Map view, tracker card | Tracker chưa được Manager verify (BR-94) |
| 📍 GPS / LBS (≈) / Last Known | Map markers | Nguồn dữ liệu vị trí (BR-44) |

---

## 10. Phụ lục – Screen Mapping Reference

### Mobile Screens (Flutter) → SRS Screen IDs

| SRS # | Module | Screen Name | Section tham chiếu |
|:-----:|--------|------------|-------------------|
| 1-9 | Authentication | Login, Forgot Password, Reset Password, Third Party Login | §4.2.6 |
| 10-15 | Profile | View/Update Profile, Change Password, Notification Center | §4.2.8 |
| 16-57 | School Rep (Web+Mobile) | Tour Request, Student Roster, Documents, Consent | §5.4 |
| 58-59 | Parent (Linking) | Student Verification, Child Linking | §4.2.6 |
| 60-61 | Parent | Child List, Child Profile | §4.2.2 |
| 62-70 | Parent | Tour Info, Itinerary, Packing, Bus/Group | §4.2.3 |
| 71-73 | Parent | Guide Info, Emergency Contact | §4.2.3 |
| 74-77 | Parent | Live Tracking, Map, ETA, Location Unavailable | §4.2.4 |
| 78-80 | Parent | Notifications & Alerts | §3.9 |
| 81-85 | Parent | Media Timeline, Photos, Videos, Live Stream | §3.11 |
| 86-89 | Parent | Consent Center | §4.2.5 |
| 90-93 | Parent | AI Q&A | §3.12 |
| 94-95 | Parent | Tour History | §4.2.3 |
| 96-108 | Teacher | Tours, Roster, Face Enrollment, Attendance, Incidents | §4.3 |
| 153-168 | Tour Guide | Tours, Checklist, Headcount, Incident, Tracker, Stream, Handover | §4.4 |

### Web Screens (React/Vite) → SRS Screen IDs

| SRS # | Module | Screen Name | Section tham chiếu |
|:-----:|--------|------------|-------------------|
| 110-141 | Sales Management | Dashboard, Leads, Packages, Consultations, Proposals, Contracts | §5.3 |
| 142-152 | Operation Planning | Dashboard, Plans, Itinerary, Checkpoints, Bus/Group, Trackers, Checklists | §5.6 |
| 169-185 | Tour Management | Dashboard, Approvals, Partners, Assignments, Live Monitor, Reports | §5.5, §5.7 |
| 186-208 | Admin | Dashboard, Accounts, Roles, Permissions, Consent, Audit, Config, Reports | §5.2 |

---

> **Document Version:** 1.0  
> **Created:** June 2026  
> **Last Updated:** June 2026  
> **Author:** VentourKids Design Team  
> **References:** SRS Report 3, SDD Report 4
