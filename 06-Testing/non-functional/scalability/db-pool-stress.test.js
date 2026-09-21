import http from 'k6/http';
import { group } from 'k6';
import { API_BASE, HEALTH_URL, SKIP_ACTUATOR, selectedStages, checkOk, jsonHeaders, authenticateSetup, thinkTime } from '../k6/config.js';

export const options = {
  stages: selectedStages('stress'),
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

  if (!SKIP_ACTUATOR) {
    group('observability', () => {
      http.get(`${HEALTH_URL}/actuator/prometheus`, { tags: { name: 'db_pool_metrics_scrape' } });
    });
  }

  thinkTime(0.02, 0.15);
}
