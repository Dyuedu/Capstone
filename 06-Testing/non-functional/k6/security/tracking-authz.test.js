import http from 'k6/http';
import { check, group } from 'k6';
import { API_BASE, jsonHeaders } from '../config.js';

export const options = {
  vus: 1,
  iterations: 1,
  thresholds: {
    checks: ['rate==1'],
  },
};

const FAKE_PLAN = __ENV.OPERATION_PLAN_ID || '00000000-0000-4000-8000-00000000ffff';

export default function () {
  group('tracking-unauthenticated', () => {
    const list = http.get(`${API_BASE}/tracking/operations?page=0&size=5`, {
      tags: { name: 'tracking_ops_no_token' },
    });
    check(list, {
      'tracking list without JWT is 401 or 403': (r) => r.status === 401 || r.status === 403,
    });

    const snapshot = http.get(`${API_BASE}/tracking/operations/${FAKE_PLAN}/snapshot`, {
      tags: { name: 'tracking_snapshot_no_token' },
    });
    check(snapshot, {
      'tracking snapshot without JWT is 401 or 403': (r) => r.status === 401 || r.status === 403,
    });

    const locations = http.get(`${API_BASE}/tracking/operations/${FAKE_PLAN}/locations`, {
      tags: { name: 'tracking_locations_no_token' },
    });
    check(locations, {
      'tracking locations without JWT is 401 or 403': (r) => r.status === 401 || r.status === 403,
    });

    const notifications = http.get(`${API_BASE}/notifications?page=0&size=5`, {
      tags: { name: 'notifications_no_token' },
    });
    check(notifications, {
      'notifications without JWT is 401 or 403': (r) => r.status === 401 || r.status === 403,
    });
  });

  group('telemetry-unauthenticated', () => {
    const res = http.post(
      `${API_BASE}/tracking/telemetry`,
      JSON.stringify({
        deviceCode: 'K6-UNAUTH-001',
        latitude: 21.0285,
        longitude: 105.8542,
        recordedAt: new Date().toISOString(),
      }),
      { headers: jsonHeaders(), tags: { name: 'telemetry_no_auth' } }
    );
    check(res, {
      'telemetry without auth is 401 or 403': (r) => r.status === 401 || r.status === 403,
    });
  });
}
