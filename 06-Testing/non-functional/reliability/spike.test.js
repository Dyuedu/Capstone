import http from 'k6/http';
import { group } from 'k6';
import { API_BASE, selectedStages, checkOk, jsonHeaders, authenticateSetup, thinkTime } from '../k6/config.js';

export const options = {
  stages: selectedStages('spike'),
  thresholds: {
    http_req_failed: ['rate<0.10'],
    http_req_duration: ['p(95)<3000', 'p(99)<7000'],
  },
};

export function setup() {
  return { token: authenticateSetup() };
}

export default function (data) {
  group('tracking', () => {
    const token = data ? data.token : null;
    if (!token) {
      return;
    }

    const res = http.get(`${API_BASE}/tracking/operations?page=0&size=20`, {
      headers: jsonHeaders(token),
      tags: { name: 'tracking_operations_spike' },
    });
    checkOk(res, 'tracking operations spike');
  });

  thinkTime(0.05, 0.2);
}
