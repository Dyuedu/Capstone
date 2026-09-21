import http from 'k6/http';
import { group } from 'k6';
import { API_BASE, selectedStages, selectedThresholds, checkOk, jsonHeaders, authenticateSetup, thinkTime } from '../config.js';

export const options = {
  stages: selectedStages('load'),
  thresholds: {
    ...selectedThresholds('load'),
    'http_req_duration{group:::tracking}': ['p(95)<300'],
  },
};

export function setup() {
  const token = authenticateSetup();
  return { token };
}

export default function (data) {
  group('tracking', () => {
    const token = data ? data.token : null;
    if (!token) {
      return;
    }

    const operations = http.get(`${API_BASE}/tracking/operations?page=0&size=20`, {
      headers: jsonHeaders(token),
      tags: { name: 'tracking_operations' },
    });
    checkOk(operations, 'tracking operations');
  });

  thinkTime(0.1, 0.6);
}
