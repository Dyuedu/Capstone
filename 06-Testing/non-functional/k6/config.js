/**
 * k6 - Config chung cho toàn bộ Non-Functional Tests của VentourKids
 *
 * Sử dụng:
 *   import { BASE_URL, getAuthHeaders, login, THRESHOLDS } from '../config.js';
 */

// ─── Base URL ───────────────────────────────────────────────────────────────
// Mặc định: qua nginx reverse proxy (localhost:18080)
// Override: k6 run -e BASE_URL=http://localhost:8080 script.js
export const BASE_URL = __ENV.BASE_URL || 'http://localhost:18080';
export const API_BASE = `${BASE_URL}/api/v1`;
export const HEALTH_URL = __ENV.HEALTH_URL || 'http://localhost:8080';

// ─── Tài khoản test ─────────────────────────────────────────────────────────
export const TEST_CREDENTIALS = {
  email: __ENV.TEST_USER_EMAIL || 'admin.demo@seed.vn',
  identifier: __ENV.TEST_USER_IDENTIFIER || __ENV.TEST_USER_EMAIL || 'admin.demo@seed.vn',
  password: __ENV.TEST_USER_PASSWORD || '123456',
};

// ─── Thresholds (SLA) ────────────────────────────────────────────────────────
export const THRESHOLDS = {
  // Áp dụng chung
  http_req_duration: ['p(95)<500', 'p(99)<1500'],
  http_req_failed: ['rate<0.01'],   // error rate < 1%

  // Theo nhóm (dùng với group())
  'http_req_duration{group:::auth}': ['p(95)<400'],
  'http_req_duration{group:::booking}': ['p(95)<700'],
  'http_req_duration{group:::tracking}': ['p(95)<300'],
};

// ─── Default headers ─────────────────────────────────────────────────────────
export function jsonHeaders(token) {
  const headers = { 'Content-Type': 'application/json' };
  if (token) {
    headers['Authorization'] = `Bearer ${token}`;
  }
  return headers;
}

// ─── Login helper — trả về accessToken ──────────────────────────────────────
import http from 'k6/http';
import { check } from 'k6';

export function login(email, password) {
  const res = http.post(
    `${API_BASE}/auth/login`,
    JSON.stringify({
      identifier: email || TEST_CREDENTIALS.identifier,
      password: password || TEST_CREDENTIALS.password,
      deviceId: __ENV.TEST_DEVICE_ID || 'k6-nft',
    }),
    { headers: { 'Content-Type': 'application/json' }, tags: { name: 'auth_login' } }
  );

  check(res, {
    'login status 200': (r) => r.status === 200,
    'login has accessToken': (r) => {
      try {
        return JSON.parse(r.body).data.accessToken !== undefined;
      } catch (_) { return false; }
    },
  });

  if (res.status === 200) {
    try {
      return JSON.parse(res.body).data.accessToken;
    } catch (_) { return null; }
  }
  return null;
}

/**
 * Setup helper — gọi 1 lần trong setup() để lấy token và truyền cho các VU.
 * Thử tài khoản primary trước (ENV/loadtest), nếu thất bại sẽ fallback tự động.
 */
export function authenticateSetup(email, password) {
  let token = login(email || TEST_CREDENTIALS.identifier, password || TEST_CREDENTIALS.password);
  if (!token && (!email || email === TEST_CREDENTIALS.identifier)) {
    token = login('admin.demo@seed.vn', '123456');
  }
  if (!token) {
    token = login('admin@test.vn', '123456');
  }
  return token;
}

// ─── Check helper ────────────────────────────────────────────────────────────
export function checkOk(res, name) {
  return check(res, {
    [`${name} status 200`]: (r) => r.status === 200,
    [`${name} has data`]: (r) => {
      try { return JSON.parse(r.body).data !== undefined; } catch (_) { return true; }
    },
  });
}

export function checkCreated(res, name) {
  return check(res, {
    [`${name} status 201`]: (r) => r.status === 201,
  });
}

// ─── Sleep helpers ────────────────────────────────────────────────────────────
import { sleep } from 'k6';

/** Ngẫu nhiên sleep giữa min và max giây (mô phỏng think time) */
export function thinkTime(min = 0.5, max = 1.5) {
  sleep(min + Math.random() * (max - min));
}

// ─── Stages thường dùng ──────────────────────────────────────────────────────
export const STAGES = {
  smoke: [
    { duration: '1m', target: 5 },
  ],
  load: [
    { duration: '2m', target: 10 },   // Ramp up
    { duration: '5m', target: 50 },   // Ramp up tiếp
    { duration: '8m', target: 50 },   // Giữ nguyên
    { duration: '2m', target: 0 },    // Ramp down
  ],
  stress: [
    { duration: '2m', target: 50 },
    { duration: '2m', target: 100 },
    { duration: '2m', target: 150 },
    { duration: '2m', target: 200 },
    { duration: '2m', target: 0 },
  ],
  spike: [
    { duration: '30s', target: 5 },
    { duration: '30s', target: 500 },  // Spike đột ngột
    { duration: '1m', target: 5 },     // Hạ xuống
  ],
  soak: [
    { duration: '2m', target: 30 },
    { duration: '30m', target: 30 },   // Giữ 30 phút
    { duration: '2m', target: 0 },
  ],
};
