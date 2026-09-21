import http from 'k6/http';
import { group } from 'k6';
import { API_BASE, HEALTH_URL, SKIP_ACTUATOR, selectedStages, checkOk, jsonHeaders, authenticateSetup, thinkTime } from './config.js';

export const options = {
  stages: selectedStages('soak'),
  thresholds: {
    http_req_failed: ['rate<0.01'],
    http_req_duration: ['p(95)<750', 'p(99)<2000'],
  },
};

export function setup() {
  const token = authenticateSetup();
  return { token };
}

export default function (data) {
  group('auth', () => {
    const token = data ? data.token : null;
    if (!token) {
      return;
    }

    const endpoints = [
      `${API_BASE}/auth/session`,
      `${API_BASE}/bookings`,
      `${API_BASE}/tracking/operations?page=0&size=10`,
    ];

    for (const endpoint of endpoints) {
      const res = http.get(endpoint, {
        headers: jsonHeaders(token),
        tags: { name: endpoint.replace(API_BASE, '').replace(/[0-9a-f-]{36}/g, ':id') },
      });
      checkOk(res, endpoint);
    }
  });

  if (!SKIP_ACTUATOR) {
    group('observability', () => {
      const metrics = http.get(`${HEALTH_URL}/actuator/prometheus`, { tags: { name: 'actuator_prometheus' } });
      checkOk(metrics, 'prometheus scrape');
    });
  }

  thinkTime(0.5, 2);
}
