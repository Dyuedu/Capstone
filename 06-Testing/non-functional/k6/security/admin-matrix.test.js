import http from 'k6/http';
import { check } from 'k6';
import { API_BASE, jsonHeaders, authenticateSetup } from '../config.js';

export const options = {
  vus: 1,
  iterations: 1,
  thresholds: { checks: ['rate==1'] },
};

const ADMIN_PATHS = [
  '/admin/dashboard',
  '/admin/roles',
  '/admin/permissions',
  '/admin/audit-logs?page=0&size=5',
  '/admin/schools?page=0&size=5',
  '/admin/sessions',
  '/admin/system-policies',
  '/admin/retention-policies',
  '/admin/accounts?page=0&size=5',
  '/admin/contact-site',
  '/admin/ai-chatbot',
  '/admin/dev/mode',
];

export function setup() {
  return { token: authenticateSetup() };
}

export default function (data) {
  for (const path of ADMIN_PATHS) {
    const anon = http.get(`${API_BASE}${path}`, { tags: { name: `anon_${path.split('?')[0]}` } });
    check(anon, {
      [`anon ${path} is 401/403`]: (r) => r.status === 401 || r.status === 403,
      [`anon ${path} not 5xx`]: (r) => r.status < 500,
    });

    const auth = http.get(`${API_BASE}${path}`, {
      headers: jsonHeaders(data.token),
      tags: { name: `admin_${path.split('?')[0]}` },
    });
    check(auth, {
      [`admin ${path} is 200/204/404 (not 401)`]: (r) => [200, 204, 404].includes(r.status),
      [`admin ${path} not 5xx`]: (r) => r.status < 500,
    });
  }
}
