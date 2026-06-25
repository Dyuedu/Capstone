# TrackAsia UI Integration Summary

**Date/Time:** 2026-06-25T04:48:00+07:00

## 1. Files Created / Updated

### Web
- **Updated:** `05-Development/ventourkid-web/src/core/config/env.js` (Added `trackAsiaApiKey`)
- **Created:** `05-Development/ventourkid-web/src/features/tracking/components/TrackAsiaMapPanel.jsx` (MapLibre GL based map panel)
- **Updated:** `05-Development/ventourkid-web/src/features/tracking/pages/TrackingTestDashboard.jsx` (Integrated `TrackAsiaMapPanel`)
- **Dependencies added:** `maplibre-gl`, `react-map-gl`

### Mobile
- **Created:** `05-Development/ventourkid-mobile/lib/features/tracking/presentation/widgets/trackasia_map_panel.dart` (flutter_map based map panel)
- **Updated:** `05-Development/ventourkid-mobile/lib/features/tracking/presentation/views/tracking_test_screen.dart` (Integrated `TrackAsiaMapPanel`)
- **Dependencies added:** `flutter_map`, `latlong2`

## 2. Configuration Requirements
- **Web:** Set `VITE_TRACKASIA_API_KEY` or `TRACKASIA_API_KEY` in environment variables. Falls back to a default `public_test_key` if missing.
- **Mobile:** Run with `--dart-define=TRACKASIA_API_KEY=your_key` or use flutter environment configurations. Falls back to a default `public_test_key` if missing.

## 3. How to Run Web Map Screen
1. Change directory to `05-Development/ventourkid-web`
2. Run `npm install`
3. Run `npm run dev`
4. Navigate to `/tracking-test`

## 4. How to Run Mobile Map Screen
1. Change directory to `05-Development/ventourkid-mobile`
2. Run `flutter pub get`
3. Run `flutter run`
4. Access via the drawer `Dev: Tracking Test`

## 5. APIs Used
- `GET /api/v1/tracking/tours/{tourId}/vehicle`
- `GET /api/v1/tracking/target/{targetId}`
*(No backend changes were made; the UI simply reads the existing `lat`/`lng` from the response payload.)*

## 6. Manual Test Checklist
- [ ] Ensure valid Tour ID or Target ID returns coordinates and state.
- [ ] Ensure map renders at the returned coordinates.
- [ ] Verify the marker color corresponds to the state (e.g., Green for ACTIVE, Red for OFFLINE).
- [ ] Tap/Click the marker to view a popup displaying `trackerId`, `state`, `batteryLevel`, `sourceType`, and `lastKnownAt`.
- [ ] Test with unauthorized/invalid ID to ensure 403/401 panels correctly capture the error and map does not attempt to render.

## 7. Known Limitations
- The map only supports displaying the current tracker state. Historic paths, routing, geofence layers, or ETA calculations are explicitly excluded per scope control rules.
- Mobile implementation utilizes raster tiles instead of vector rendering to maintain a lightweight testing footprint.

## 8. Compliance & Security Confirmation
- **Backend Modified:** No.
- **Auth/RBAC Modified:** No.
- **Data Privacy:** Synthetic data is exclusively used. No real GPS, student, or school data is consumed or logged. No keys or tokens are inadvertently displayed in the UI.

## 9. Final Output Status
- **Web TrackAsia map added:** Yes
- **Mobile TrackAsia map added:** Yes
- **Backend modified:** No
- **Ready for UI QA review:** Yes
