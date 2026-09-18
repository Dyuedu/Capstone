import http from 'k6/http';
import { group } from 'k6';
import { API_BASE, THRESHOLDS, STAGES, checkOk, jsonHeaders, authenticateSetup, thinkTime } from '../config.js';

export const options = {
  stages: STAGES.load,
  thresholds: THRESHOLDS,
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
