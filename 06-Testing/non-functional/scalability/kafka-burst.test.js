import http from 'k6/http';
import { check, group } from 'k6';
import { API_BASE, jsonHeaders, thinkTime } from '../k6/config.js';

const deviceCode = __ENV.TRACKING_DEVICE_CODE || 'K6-BURST-001';
const deviceSecret = __ENV.TRACKING_DEVICE_SECRET || '';

export const options = {
  stages: [
    { duration: '30s', target: 20 },
    { duration: '2m', target: 100 },
    { duration: '30s', target: 0 },
  ],
  thresholds: {
    http_req_failed: ['rate<0.10'],
    http_req_duration: ['p(95)<1500'],
  },
};

export default function () {
  group('tracking', () => {
    const now = new Date().toISOString();
    const body = JSON.stringify({
      deviceCode,
      latitude: 10.7769 + Math.random() / 100,
      longitude: 106.7009 + Math.random() / 100,
      speedKmh: Math.round(Math.random() * 40),
      heading: Math.round(Math.random() * 359),
      recordedAt: now,
    });

    const headers = jsonHeaders();
    if (deviceSecret) {
      headers['X-Device-Secret'] = deviceSecret;
    }

    const res = http.post(`${API_BASE}/tracking/telemetry`, body, {
      headers,
      tags: { name: 'tracking_telemetry_burst' },
    });

    check(res, {
      'telemetry accepted or auth rejected predictably': (r) => [200, 201, 202, 400, 401, 403].includes(r.status),
    });
  });

  thinkTime(0.01, 0.05);
}
