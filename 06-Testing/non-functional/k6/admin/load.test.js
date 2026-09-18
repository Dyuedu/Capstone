import http from 'k6/http';
import { group } from 'k6';
import { API_BASE, THRESHOLDS, STAGES, checkOk, jsonHeaders, login, thinkTime } from '../config.js';

export const options = {
  stages: STAGES.load,
  thresholds: THRESHOLDS,
};

export default function () {
  group('admin', () => {
    const token = login(__ENV.ADMIN_USER_IDENTIFIER, __ENV.ADMIN_USER_PASSWORD);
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
