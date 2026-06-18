# VTK-FE-IMP-001 - Frontend Base Setup Implementation Plan

| Field | Value |
|-------|-------|
| **Document ID** | `VTK-FE-IMP-001` |
| **Version** | `1.0` |
| **Date** | `2026-06-16` |
| **Status** | `Draft` |
| **Author** | `Codex - AI Engineering Assistant` |
| **Technology Stack** | `Flutter`, `React 19`, `Vite 8`, `JavaScript/JSX`, `Material UI`, `React Compiler` |
| **Target Apps** | `05-Development/ventourkid-mobile`, `05-Development/ventourkid-web` |

> Tai lieu nay mo ta cac nhiem vu setup base frontend cho project VentourKid, gom Flutter mobile app va React + Vite web app. Muc tieu la tao nen tang code sach, compile/run duoc, de mo rong theo feature/module, khong hardcode API URL va khong commit secret.

## 1. Muc tieu chung

- Setup base structure cho 2 app:
  - `ventourkid-mobile`: Flutter mobile app.
  - `ventourkid-web`: React + Vite web app.
- Chia thu muc theo feature/module, khong chia theo role nhu `admin`, `parent`, `guide`.
- Chuan bi san cac lop nen tang:
  - Network client.
  - Routing va protected route/route guard.
  - Auth token storage.
  - Theme.
  - UI shared components.
  - Form validation.
  - State management.
- Code sau setup phai compile/run duoc.
- API URL phai doc tu config runtime/build-time, khong hardcode trong source.
- Khong commit secret, token, password, private key, hoac file env chua secret.

## 2. Flutter Mobile Base

### 2.1 Package setup

Cap nhat `05-Development/ventourkid-mobile/pubspec.yaml` voi cac package sau.

Core packages:

- `dio`: REST API client, interceptor, upload/download.
- `go_router`: routing va route guard.
- `flutter_riverpod`: state management.
- `flutter_secure_storage`: luu access token va refresh token.
- `shared_preferences`: luu setting don gian nhu theme/language.
- `intl`: format ngay gio, tien te.
- `freezed_annotation`, `json_annotation`: model/DTO annotation.

Dev dependencies:

- `build_runner`
- `freezed`
- `json_serializable`

UI/UX packages:

- `google_fonts`
- `flutter_svg`
- `cached_network_image`
- `lottie`
- `flutter_animate`
- `shimmer`
- `iconsax_flutter` hoac `lucide_icons_flutter`

Device/media packages:

- `permission_handler`
- `image_picker`
- `file_picker`

Firebase/push notification:

- Chi them `firebase_core`, `firebase_auth`, `firebase_messaging` khi project bat dau implement push notification hoac Firebase auth.
- Khong them Firebase config file neu chua co cau hinh moi truong ro rang.

### 2.2 Structure de xuat

Thay counter template trong `lib/main.dart` bang app bootstrap that su. Structure base:

```text
lib/
  main.dart
  src/
    app/
      app.dart
      router.dart
      route_guards.dart
      providers.dart
    core/
      config/
        app_config.dart
      network/
        dio_client.dart
        api_exception.dart
      storage/
        secure_storage_service.dart
      theme/
        app_theme.dart
    shared/
      widgets/
        app_button.dart
        app_text_field.dart
        app_loading.dart
        app_error_view.dart
        app_empty_view.dart
    features/
      auth/
        presentation/
          login_page.dart
      home/
        presentation/
          home_page.dart
      profile/
        presentation/
          profile_page.dart
      tours/
        presentation/
          tours_page.dart
```

Neu repo da co cac route stub trong `lib/app` hoac `lib/features`, hop nhat chung vao structure tren thay vi tao duplicate.

### 2.3 AppConfig

Tao `AppConfig` doc config tu `--dart-define`:

```dart
class AppConfig {
  static const String apiBaseUrl = String.fromEnvironment(
    'API_BASE_URL',
    defaultValue: 'http://10.0.2.2:8080/api',
  );

  static const String appEnv = String.fromEnvironment(
    'APP_ENV',
    defaultValue: 'local',
  );
}
```

Yeu cau:

- `DioClient` chi lay base URL tu `AppConfig.apiBaseUrl`.
- Khong hardcode API URL trong feature/page/widget.
- Huong dan run local:

```bash
flutter run --dart-define=API_BASE_URL=http://10.0.2.2:8080/api --dart-define=APP_ENV=local
```

### 2.4 SecureStorageService

Tao service bao boc `flutter_secure_storage`:

- `saveAccessToken(String token)`
- `Future<String?> getAccessToken()`
- `saveRefreshToken(String token)`
- `Future<String?> getRefreshToken()`
- `clearTokens()`

Yeu cau:

- Ten key token dat o mot noi co dinh.
- Khong log token.
- `clearTokens` xoa ca access token va refresh token.

### 2.5 DioClient

Tao `DioClient` voi:

- `baseUrl`: `AppConfig.apiBaseUrl`.
- Timeout: 15 giay.
- Default header: `Content-Type: application/json`.
- Request interceptor:
  - Doc access token tu `SecureStorageService`.
  - Neu co token thi gan `Authorization: Bearer <accessToken>`.
- Response/error interceptor:
  - Chuan hoa loi thanh `ApiException`.
  - Xu ly loi network, timeout, 401, 403, 500.
  - Khong crash app khi loi network.

### 2.6 Theme

Tao `AppTheme`:

- Dung Material 3.
- Dung Google Fonts.
- Co light theme.
- Co color scheme co ban.
- Chuan bi dark theme neu thuan tien, nhung light theme la bat buoc.

### 2.7 Routing

Tao `go_router` base:

- `/login`
- `/home`
- `/profile`
- `/tours`

Yeu cau guard:

- Neu route can auth va chua co token thi redirect ve `/login`.
- Neu da login va vao `/login` thi redirect ve `/home`.
- Guard dua tren token trong `SecureStorageService` hoac auth provider.
- Khong chia route theo role.

### 2.8 Shared widgets

Tao cac shared widgets:

- `AppButton`
- `AppTextField`
- `AppLoading`
- `AppErrorView`
- `AppEmptyView`

Yeu cau:

- Widget nho gon, reusable.
- Dung theme chung.
- Khong gan business logic vao shared widget.

### 2.9 Flutter acceptance checklist

- `flutter pub get` chay thanh cong.
- `flutter analyze` khong co loi blocking.
- `flutter test` chay duoc.
- App run duoc toi `/login`.
- Sau khi mock/gan token, protected route vao duoc `/home`, `/profile`, `/tours`.
- Network error khong lam crash app.

## 3. React + Vite Web Base

### 3.1 Nguyen tac bat buoc

- Project dung JavaScript/JSX.
- File component dung `.jsx`.
- File logic/helper dung `.js`.
- Khong tao `.ts`, `.tsx`.
- Khong tao type/interface TypeScript.
- Co bat React Compiler.
- Khong hardcode API URL.
- Khong commit secret.

### 3.2 Package setup

Cap nhat `05-Development/ventourkid-web/package.json` voi cac dependencies:

Core packages:

- `axios`
- `react-router-dom`
- `@tanstack/react-query`
- `zustand`
- `react-hook-form`
- `zod`
- `@hookform/resolvers`
- `dayjs`
- `lucide-react`
- `sonner`
- `recharts`
- `motion`

UI library:

- `@mui/material`
- `@emotion/react`
- `@emotion/styled`
- `@mui/icons-material`
- `@mui/x-data-grid`
- `@mui/x-date-pickers`

React Compiler packages:

- `babel-plugin-react-compiler`
- `@rolldown/plugin-babel`

Repo hien tai dang dung `@vitejs/plugin-react` version moi voi `reactCompilerPreset`; tiep tuc dung cau hinh nay va verify bang build.

### 3.3 Structure de xuat

```text
src/
  main.jsx
  app/
    App.jsx
    providers.jsx
    router.jsx
    layouts/
      DashboardLayout.jsx
    theme/
      theme.js
  core/
    config/
      env.js
    network/
      axiosClient.js
    storage/
      tokenStorage.js
  shared/
    components/
      AppButton.jsx
      AppTextField.jsx
      AppPageHeader.jsx
      AppDataGrid.jsx
      AppLoading.jsx
      AppErrorView.jsx
      AppEmptyView.jsx
      ConfirmDialog.jsx
  features/
    auth/
      pages/
        LoginPage.jsx
      store/
        authStore.js
      components/
        ProtectedRoute.jsx
    dashboard/
      pages/
        DashboardPage.jsx
    tours/
      pages/
        ToursPage.jsx
    tracking/
      pages/
        TrackingPage.jsx
    notifications/
      pages/
        NotificationsPage.jsx
    profile/
      pages/
        ProfilePage.jsx
```

Neu co file menu hien co trong `src/app/menu`, co the giu va import vao layout de tranh mat y tuong menu san co.

### 3.4 env.js

Tao `src/core/config/env.js`:

```js
export const env = {
  appEnv: import.meta.env.VITE_APP_ENV || 'local',
  apiBaseUrl: import.meta.env.VITE_API_BASE_URL,
}

if (!env.apiBaseUrl) {
  throw new Error('Missing required env: VITE_API_BASE_URL')
}
```

Yeu cau:

- Chi dung env co prefix `VITE_`.
- Khong doc bien secret phia backend trong frontend.
- `axiosClient.js` phai lay base URL tu `env.apiBaseUrl`.

Tao `.env.example` trong `ventourkid-web` neu chua co:

```text
VITE_APP_ENV=local
VITE_API_BASE_URL=http://localhost:8080/api
```

Khong commit `.env` that.

### 3.5 tokenStorage.js

Tao `src/core/storage/tokenStorage.js`:

- `getAccessToken()`
- `setAccessToken(token)`
- `getRefreshToken()`
- `setRefreshToken(token)`
- `clearTokens()`

Yeu cau:

- Su dung key co dinh.
- Khong log token.
- `clearTokens` xoa ca access token va refresh token.

### 3.6 axiosClient.js

Tao `src/core/network/axiosClient.js`:

- Base URL lay tu `env.apiBaseUrl`.
- Timeout 15 giay.
- Header JSON mac dinh.
- Request interceptor tu gan `Authorization: Bearer <accessToken>` neu co token.
- Response interceptor xu ly loi:
  - `401`: clear token va redirect ve `/login`.
  - `403`: throw loi permission ro rang.
  - `500`: throw loi server ro rang.
  - Network/timeout: throw loi than thien, khong lam app crash.

### 3.7 authStore.js

Tao Zustand store tai `src/features/auth/store/authStore.js`:

- `user`
- `isAuthenticated`
- `setUser(user)`
- `logout()`

Yeu cau:

- `logout` goi `clearTokens`.
- Auth state ban dau co the suy ra tu access token hien co.
- Khong luu secret vao store.

### 3.8 Routing

Tao `src/app/router.jsx` voi cac route:

- `/login`
- `/dashboard`
- `/tours`
- `/tracking`
- `/notifications`
- `/profile`

Tao `ProtectedRoute.jsx`:

- Neu chua authenticated thi redirect ve `/login`.
- Neu authenticated thi render child route.

`/dashboard`, `/tours`, `/tracking`, `/notifications`, `/profile` dung `DashboardLayout`.

### 3.9 providers.jsx

Tao `src/app/providers.jsx` boc cac provider:

- `QueryClientProvider`
- MUI `ThemeProvider`
- `CssBaseline`
- `Toaster` cua `sonner`

Yeu cau:

- QueryClient tao o module/provider, khong tao lai moi render.
- `main.jsx` render `<AppProviders><RouterProvider router={router} /></AppProviders>`.

### 3.10 MUI theme

Tao `src/app/theme/theme.js`:

- Material style hien dai.
- Co primary color.
- Custom border radius.
- Typography gon, de doc.
- Light mode truoc.

### 3.11 Shared components

Tao cac shared components:

- `AppButton.jsx`
- `AppTextField.jsx`
- `AppPageHeader.jsx`
- `AppDataGrid.jsx`
- `AppLoading.jsx`
- `AppErrorView.jsx`
- `AppEmptyView.jsx`
- `ConfirmDialog.jsx`

Yeu cau:

- Dung MUI component lam nen.
- Props don gian, de reuse.
- Khong gan business logic vao shared component.

### 3.12 DashboardLayout

Tao `DashboardLayout.jsx`:

- Co sidebar.
- Co topbar.
- Co content area.
- Sidebar menu:
  - Dashboard
  - Tours
  - Tracking
  - Notifications
  - Profile

Yeu cau:

- Dung `react-router-dom` `NavLink` hoac MUI list item state active.
- Layout responsive o muc base.
- Khong chia sidebar theo role trong base setup.

### 3.13 React Compiler

Giu cau hinh `vite.config.js` theo version hien tai cua project:

```js
import { defineConfig } from 'vite'
import react, { reactCompilerPreset } from '@vitejs/plugin-react'
import babel from '@rolldown/plugin-babel'

export default defineConfig({
  plugins: [
    react(),
    babel({ presets: [reactCompilerPreset()] }),
  ],
})
```

Yeu cau:

- Sau khi setup packages va source, chay `npm run build`.
- Neu React Compiler gay loi, sua code/component theo constraint cua compiler truoc khi merge.

### 3.14 Web acceptance checklist

- `npm install` chay thanh cong.
- `npm run lint` khong co loi blocking.
- `npm run build` thanh cong.
- App fail fast voi message ro rang neu thieu `VITE_API_BASE_URL`.
- Khi co `VITE_API_BASE_URL`, app vao duoc `/login`.
- Protected routes redirect ve `/login` khi chua co token.
- Khi co token/auth state, vao duoc dashboard layout va cac route chinh.
- 401 tu API clear token va redirect ve `/login`.

## 4. Security va config checklist

- Khong commit `.env`, `.env.local`, `.env.production`, hoac file chua secret.
- Chi commit `.env.example` voi gia tri mau khong nhay cam.
- Khong log access token/refresh token.
- Khong hardcode API URL trong source.
- Khong dua password, API key, database URL, SMTP credential vao frontend.
- Kiem tra `.gitignore` dam bao da ignore `.env` va `.env.*`, tru cac file example.

## 5. Definition of Done

- Flutter app co base structure theo feature/module va run duoc.
- Web app co base structure theo feature/module va build duoc.
- Network client, token storage, routing guard, theme, providers, shared components da san sang.
- React Compiler duoc cau hinh va build thanh cong.
- Tat ca config endpoint duoc doc tu `--dart-define` hoac `VITE_` env.
- Khong co secret moi duoc commit.
