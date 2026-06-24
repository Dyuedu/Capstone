# Tracking GPS/LBS Mobile Test Screen Summary

## Files Created / Updated
1. **Created:** `05-Development/ventourkid-mobile/lib/features/tracking/data/datasources/tracking_remote_data_source.dart`
   - Added minimal Tracking API service utilizing the existing `DioClient`.
2. **Created:** `05-Development/ventourkid-mobile/lib/features/tracking/presentation/views/tracking_test_screen.dart`
   - Created the internal testing screen with the 4 required UI sections (Telemetry Sender, Vehicle Viewer, Target Viewer, Debug Panel).
3. **Updated:** `05-Development/ventourkid-mobile/lib/app/router.dart`
   - Added `/tracking-test` route mapping to the test screen.
4. **Updated:** `05-Development/ventourkid-mobile/lib/features/parent/presentation/views/parent_dashboard_page.dart`
   - Appended a 'Dev: Tracking Test' entry in the drawer navigation.

## Screen Route / Name
- **Route:** `/tracking-test`
- **Name:** Tracking Test Screen

## APIs Used
- `POST /api/v1/tracking/location`: To send synthetic telemetry.
- `GET /api/v1/tracking/tours/{tourId}/vehicle`: To request the active vehicle/group location.
- `GET /api/v1/tracking/target/{targetId}`: To request specific target location tracking.
- `GET /api/v1/tracking/raw/{trackerId}`: Dedicated endpoint for testing unauthorized scope boundaries (403 Forbidden).

## How to Run the Mobile App
1. Navigate to the mobile directory: `cd 05-Development/ventourkid-mobile`
2. Get packages: `flutter pub get`
3. Run the app on an emulator or device: `flutter run`

## How to Manually Test
1. **Login** to the app and open the drawer menu from the Dashboard.
2. Tap **Dev: Tracking Test** to launch the test screen.
3. Under **A. Send Synthetic Telemetry**, edit the default values if desired and press **Send Telemetry**. The response will appear in the debug panel.
4. Under **B. View Vehicle / Group Tracker**, enter a valid or mock Tour ID and press **Load Vehicle Location** to view the response.
5. Under **C. View Target Tracker**, enter a target ID and press **Load Target Location**.
6. Under **D. Debug Result Panel**, you can view the response or test the 403 HTTP error by pressing **Test 403** (Raw GPS query) to verify security controls.

## Known Limitations
- The UI is built purely for internal backend API validation and testing, therefore it lacks an interactive map view.
- Real GPS, location services, or background workers are entirely excluded. Only statically defined or manually input synthetic coordinates are submitted.
- Cross-module logic integrations such as Emergency or Post-Tour routines are out of scope.

## Compliance Certifications
- **Backend/Auth/RBAC Modified:** No backend codebase, Spring Security filters, or Auth logic was altered. This update strictly affected the Flutter frontend.
- **PII/GPS Data Used:** No real child, school, or genuine device GPS data was utilized. Hardcoded dummy IDs and synthetic coordinate pairs (e.g., `10.762622, 106.660172`) were employed exclusively.
