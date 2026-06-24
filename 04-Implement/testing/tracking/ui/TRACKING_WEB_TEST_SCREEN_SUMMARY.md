# Tracking GPS/LBS Web Test Screen Summary

## Files Created / Updated
1. **Created:** `05-Development/ventourkid-web/src/features/tracking/api/trackingApi.js`
   - Added minimal tracking API client to interface with Tracking backend.
2. **Created:** `05-Development/ventourkid-web/src/features/tracking/pages/TrackingTestDashboard.jsx`
   - Built a lightweight, internal testing dashboard following the requested UI sections.
3. **Updated:** `05-Development/ventourkid-web/src/app/router.jsx`
   - Added route for `/tracking-test` inside the protected dashboard area.

## Route Path
- `/tracking-test`

## APIs Used
- `POST /api/v1/tracking/location`: For synthetic telemetry sender.
- `GET /api/v1/tracking/tours/{tourId}/vehicle`: For vehicle/group tracker viewer.
- `GET /api/v1/tracking/target/{targetId}`: For target tracker viewer.
- `GET /api/v1/tracking/raw/{trackerId}`: For unauthorized role/scope test.
- The default `fetch` was used (omitting auth headers) for testing unauthenticated behavior manually.

## How to Run the Web App
1. Navigate to the frontend directory: `cd 05-Development/ventourkid-web`
2. Install dependencies (if not already): `npm install`
3. Start the dev server: `npm run dev`
4. Login to the application and navigate to `/tracking-test`.

## How to Test Each API
1. **Send Telemetry:** Under "A. Synthetic Telemetry Sender", fill out the stub values (e.g. valid or invalid device secret) and click **Send Telemetry**. The response display will show success or HTTP error codes.
2. **Vehicle Location:** Under "B. Vehicle / Group Tracker Viewer", input a tour ID (e.g. `TOUR_DEMO_123`) and click **Load Vehicle Location** to observe the JSON response containing the group vehicle's location state.
3. **Target Location:** Under "C. Target Tracker Viewer", input a target ID and click **Load Target Location** to verify selected tracker visibility.
4. **Security Testing:** Under "D. Security / Error Test Panel", click **Test Unauthorized Role (Raw GPS)** to verify 403 Forbidden on the raw data endpoint, or **Test Unauthenticated Request** to observe a 401 Unauthorized result without exposing valid session tokens.

## Known Limitations
- The UI is built for internal testing only, using basic cards and standard inputs. No interactive map component is currently implemented.
- The UI exclusively uses hardcoded fake defaults. No actual child, school, or GPS data is utilized.
- It does not test or verify broader Notification, Emergency, Consent, or Post-Tour logic triggers.

## Compliance Certifications
- **Backend/Auth/RBAC Modified:** No backend code, Auth, or RBAC controls were modified. Only the frontend tracking views were added.
- **PII/GPS Data Used:** No real PII, student, school, or GPS data was used. Synthetic defaults were hardcoded in the testing forms.
