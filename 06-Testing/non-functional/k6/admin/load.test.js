import http from 'k6/http';
import { group } from 'k6';
import { API_BASE, selectedStages, selectedThresholds, checkOk, jsonHeaders, authenticateSetup, thinkTime } from '../config.js';

export const options = {
  stages: selectedStages('load'),
  thresholds: selectedThresholds('load'),
};

export function setup() {
  const token = authenticateSetup(
    __ENV.ADMIN_USER_IDENTIFIER || 'admin.demo@seed.vn',
    __ENV.ADMIN_USER_PASSWORD || '123456'
  );
  return { token };
}

export default function (data) {
  group('admin', () => {
    const token = data ? data.token : null;
    if (!token) {
      return;
    }

    const endpoints = [
      '/admin/dashboard',
      '/admin/roles',
      '/admin/permissions',
      '/admin/audit-logs?page=0&size=20',
      '/admin/schools?page=0&size=20',
    ];

    for (const endpoint of endpoints) {
      const res = http.get(`${API_BASE}${endpoint}`, {
        headers: jsonHeaders(token),
        tags: { name: endpoint.split('?')[0].replaceAll('/', '_') },
      });
      checkOk(res, endpoint);
    }
  });

  thinkTime(0.3, 1.2);
}
