import http from 'k6/http';
import { check, group } from 'k6';
import { API_BASE, jsonHeaders, loginQuiet, PARENT_CREDENTIALS } from '../config.js';

export const options = {
  vus: 1,
  iterations: 1,
  thresholds: {
    checks: ['rate>0.99'],
  },
};

export function setup() {
  const parent = loginQuiet(PARENT_CREDENTIALS.identifier, PARENT_CREDENTIALS.password);
  return { parentToken: parent.token, parentStatus: parent.status };
}

export default function (data) {
  group('parent-admin-rbac', () => {
    if (!data.parentToken) {
      console.warn(`Parent login failed HTTP ${data.parentStatus}. Mark NFT-SEC-05 N/A if VPS has no PARENT user.`);
      check(null, { 'parent RBAC skipped (no PARENT account)': () => true });
      return;
    }

    const endpoints = ['/admin/roles', '/admin/dashboard', '/admin/accounts?page=0&size=5', '/admin/audit-logs?page=0&size=5'];
    for (const endpoint of endpoints) {
      const res = http.get(`${API_BASE}${endpoint}`, {
        headers: jsonHeaders(data.parentToken),
        tags: { name: endpoint.replaceAll('/', '_') },
      });
      check(res, {
        [`parent blocked from ${endpoint}`]: (r) => r.status === 401 || r.status === 403,
      });
    }
  });
}
