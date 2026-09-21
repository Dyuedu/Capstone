import http from 'k6/http';
import { group } from 'k6';
import { API_BASE, selectedStages, selectedThresholds, checkOk, jsonHeaders, authenticateSetup, thinkTime } from '../config.js';

export const options = {
  stages: selectedStages('load'),
  thresholds: selectedThresholds('load'),
};

export function setup() {
  const token = authenticateSetup();
  return { token };
}

export default function (data) {
  group('operations', () => {
    const token = data ? data.token : null;
    if (!token) {
      return;
    }

    const endpoints = [
      '/operation-plans?page=0&size=20',
      '/tracking/operations?page=0&size=20',
    ];

    if (__ENV.OPERATION_PLAN_ID) {
      endpoints.push(`/operation-plans/${__ENV.OPERATION_PLAN_ID}/ready-check`);
      endpoints.push(`/tracking/operations/${__ENV.OPERATION_PLAN_ID}/snapshot`);
      endpoints.push(`/tracking/operations/${__ENV.OPERATION_PLAN_ID}/staff`);
      endpoints.push(`/tracking/operations/${__ENV.OPERATION_PLAN_ID}/alerts`);
    }

    for (const endpoint of endpoints) {
      const res = http.get(`${API_BASE}${endpoint}`, {
        headers: jsonHeaders(token),
        tags: { name: endpoint.split('?')[0].replaceAll('/', '_') },
      });
      checkOk(res, endpoint);
    }
  });

  thinkTime(0.2, 1);
}
