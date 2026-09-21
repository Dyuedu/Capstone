import http from 'k6/http';
import { check } from 'k6';
import { BASE_URL, API_BASE } from '../config.js';

export const options = {
  vus: 1,
  iterations: 1,
  thresholds: { checks: ['rate>0.99'] },
};

export default function () {
  const web = http.get(`${BASE_URL.replace(/\/api$/, '')}/`, { tags: { name: 'web_home' } });
  const api = http.get(`${API_BASE}/public/tour-packages?page=0&size=1`, { tags: { name: 'public_api' } });

  const headerBlob = `${JSON.stringify(web.headers)}\n${JSON.stringify(api.headers)}`;
  check(web, {
    'web home reachable': (r) => r.status === 200 || r.status === 301 || r.status === 302,
  });
  check(api, {
    'public API reachable': (r) => r.status === 200 || r.status === 204,
  });
const hasSec = /x-content-type-options|x-frame-options|referrer-policy|content-security-policy/i.test(headerBlob);
  if (!hasSec) {
    console.warn('Missing X-Content-Type-Options / X-Frame-Options / Referrer-Policy / CSP. Ghi Failed+note hoặc N/A nếu VPS chưa cấu hình.');
  }
  check(null, {
    'header scan completed': () => true,
    'security headers present': () => hasSec,
  });
  console.log(`web headers: ${JSON.stringify(web.headers)}`);
  console.log(`api headers: ${JSON.stringify(api.headers)}`);
}
