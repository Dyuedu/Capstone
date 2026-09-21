import http from 'k6/http';
import { check } from 'k6';
import { API_BASE } from '../config.js';

const IDENTIFIER = __ENV.RATE_LIMIT_IDENTIFIER || 'nft-ratelimit-notexist@test.vn';
const ATTEMPTS = Number(__ENV.ATTEMPTS || 25);

export const options = {
  vus: 1,
  iterations: 1,
  thresholds: {
    checks: ['rate==1'],
  },
};

export default function () {
  const codes = [];
  for (let i = 0; i < ATTEMPTS; i += 1) {
    const res = http.post(
      `${API_BASE}/auth/login`,
      JSON.stringify({
        identifier: IDENTIFIER,
        password: `wrong-password-${i}`,
        deviceId: 'k6-rate-limit',
      }),
      { headers: { 'Content-Type': 'application/json' }, tags: { name: 'auth_login_bad' } }
    );
    codes.push(res.status);
  }

  const got429 = codes.includes(429);
  check(null, {
    'at least one HTTP 429 after repeated bad logins': () => got429,
  });

  console.log(`rate-limit statuses: ${codes.join(',')}`);
}
