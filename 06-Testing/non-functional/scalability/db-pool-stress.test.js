import http from 'k6/http';
import { group } from 'k6';
import { API_BASE, HEALTH_URL, checkOk, jsonHeaders, authenticateSetup, thinkTime } from '../k6/config.js';

export const options = {
  stages: [
    { duration: '1m', target: 25 },
    { duration: '3m', target: 100 },
    { duration: '3m', target: 150 },
    { duration: '1m', target: 0 },
  ],
  thresholds: {
    http_req_failed: ['rate<0.05'],
    http_req_duration: ['p(95)<2500'],
  },
};

export function setup() {
  return { token: authenticateSetup() };
}

export default function (data) {
  group('booking', () => {
    const token = data ? data.token : null;
    if (!token) {
      return;
    }

    const res = http.get(`${API_BASE}/bookings`, {
      headers: jsonHeaders(token),
      tags: { name: 'db_pool_booking_list' },
    });
    checkOk(res, 'db pool booking list');
  });

  group('observability', () => {
    http.get(`${HEALTH_URL}/actuator/prometheus`, { tags: { name: 'db_pool_metrics_scrape' } });
  });

  thinkTime(0.02, 0.15);
}
