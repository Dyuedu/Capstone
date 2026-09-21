import http from 'k6/http';
import { check } from 'k6';
import { API_BASE, parseJson } from '../config.js';

export const options = {
  vus: 1,
  iterations: 1,
  thresholds: {
    checks: ['rate==1'],
  },
};

const PII_HINT = /parent_phone|parentPhone|parent_email|parentEmail|\+8493\d{7}|@seed\.vn|password|accessToken|refreshToken|secret/i;

export default function () {
  const res = http.get(`${API_BASE}/public/tour-packages?page=0&size=12`, {
    tags: { name: 'public_tour_packages' },
  });
  const body = res.body || '';
  check(res, {
    'public catalog is 200 or 204': (r) => r.status === 200 || r.status === 204,
    'public catalog is JSON': () => !body || body.trim().startsWith('{') || body.trim().startsWith('['),
    'public catalog has no parent PII / tokens': () => !PII_HINT.test(body),
  });

  const json = parseJson(res);
  check(json, {
    'public catalog payload has data or empty list': (j) => j === null || j.data !== undefined || Array.isArray(j),
  });
}
