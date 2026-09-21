/**
 * k6 config — VentourKids NFT
 *
 * VPS (k6 chạy local, trỏ server 103.118.29.216):
 *   BASE_URL=https://api.ventourkids.io.vn
 *   (DNS của host này trỏ đúng IP; HTTP vào IP thuần /api sẽ 404 vì NPM cần Host + HTTPS)
 *
 * Local:
 *   BASE_URL=http://localhost:18080
 *
 * Profile:
 *   NFT_PROFILE=performance | report | full | stress
 */

export const BASE_URL = __ENV.BASE_URL || 'http://localhost:18080';
export const API_BASE = `${BASE_URL.replace(/\/$/, '')}/api/v1`;
export const HEALTH_URL = __ENV.HEALTH_URL || 'http://localhost:8080';
export const NFT_PROFILE = (__ENV.NFT_PROFILE || 'report').toLowerCase();
export const SKIP_ACTUATOR =
  __ENV.SKIP_ACTUATOR === '1' ||
  __ENV.SKIP_ACTUATOR === 'true' ||
  /103\.118\.29\.216|ventourkids\.io\.vn/i.test(BASE_URL);

export const TEST_CREDENTIALS = {
  email: __ENV.TEST_USER_EMAIL || 'admin@test.vn',
  identifier: __ENV.TEST_USER_IDENTIFIER || __ENV.TEST_USER_EMAIL || 'admin@test.vn',
  password: __ENV.TEST_USER_PASSWORD || '123456',
};

export const PARENT_CREDENTIALS = {
  identifier: __ENV.PARENT_USER_IDENTIFIER || 'parent@test.vn',
  password: __ENV.PARENT_USER_PASSWORD || '123456',
};

export const GUIDE_CREDENTIALS = {
  identifier: __ENV.GUIDE_USER_IDENTIFIER || 'guide@test.vn',
  password: __ENV.GUIDE_USER_PASSWORD || '123456',
};

export const THRESHOLDS = {
  http_req_duration: ['p(95)<500', 'p(99)<1500'],
  http_req_failed: ['rate<0.01'],
  'http_req_duration{group:::auth}': ['p(95)<400'],
  'http_req_duration{group:::booking}': ['p(95)<700'],
  'http_req_duration{group:::tracking}': ['p(95)<300'],
};

export const STRESS_THRESHOLDS = {
  http_req_failed: ['rate<0.05'],
  http_req_duration: ['p(95)<2000', 'p(99)<5000'],
};

export function jsonHeaders(token) {
  const headers = { 'Content-Type': 'application/json' };
  if (token) {
    headers['Authorization'] = `Bearer ${token}`;
  }
  return headers;
}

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
      } catch (_) {
        return false;
      }
    },
  });

  if (res.status === 200) {
    try {
      return JSON.parse(res.body).data.accessToken;
    } catch (_) {
      return null;
    }
  }
  return null;
}

export function loginQuiet(email, password) {
  const res = http.post(
    `${API_BASE}/auth/login`,
    JSON.stringify({
      identifier: email,
      password,
      deviceId: __ENV.TEST_DEVICE_ID || 'k6-nft',
    }),
    { headers: { 'Content-Type': 'application/json' }, tags: { name: 'auth_login_quiet' } }
  );
  if (res.status !== 200) {
    return { token: null, status: res.status, body: res.body };
  }
  try {
    return { token: JSON.parse(res.body).data.accessToken, status: 200, body: res.body };
  } catch (_) {
    return { token: null, status: res.status, body: res.body };
  }
}

export function authenticateSetup(email, password) {
  let token = login(email || TEST_CREDENTIALS.identifier, password || TEST_CREDENTIALS.password);
  if (!token) {
    token = login('admin@test.vn', '123456');
  }
  if (!token) {
    token = login('admin.demo@seed.vn', '123456');
  }
  return token;
}

export function checkOk(res, name) {
  return check(res, {
    [`${name} status 200`]: (r) => r.status === 200,
    [`${name} has data`]: (r) => {
      try {
        return JSON.parse(r.body).data !== undefined;
      } catch (_) {
        return true;
      }
    },
  });
}

export function checkCreated(res, name) {
  return check(res, {
    [`${name} status 201`]: (r) => r.status === 201,
  });
}

import { sleep } from 'k6';

export function thinkTime(min = 0.5, max = 1.5) {
  sleep(min + Math.random() * (max - min));
}

export const STAGES = {
  performance: [{ duration: '1m', target: 5 }],
  smoke: [{ duration: '1m', target: 5 }],
  loadReport: [
    { duration: '30s', target: 10 },
    { duration: '1m', target: 20 },
    { duration: '30s', target: 0 },
  ],
  load: [
    { duration: '2m', target: 10 },
    { duration: '5m', target: 50 },
    { duration: '8m', target: 50 },
    { duration: '2m', target: 0 },
  ],
  stressVps: [
    { duration: '30s', target: 20 },
    { duration: '1m', target: 50 },
    { duration: '1m', target: 80 },
    { duration: '30s', target: 0 },
  ],
  stress: [
    { duration: '2m', target: 50 },
    { duration: '2m', target: 100 },
    { duration: '2m', target: 150 },
    { duration: '2m', target: 200 },
    { duration: '2m', target: 0 },
  ],
  spikeVps: [
    { duration: '20s', target: 5 },
    { duration: '20s', target: 80 },
    { duration: '40s', target: 5 },
  ],
  spike: [
    { duration: '30s', target: 5 },
    { duration: '30s', target: 500 },
    { duration: '1m', target: 5 },
  ],
  soakReport: [
    { duration: '30s', target: 10 },
    { duration: '5m', target: 10 },
    { duration: '30s', target: 0 },
  ],
  soak: [
    { duration: '2m', target: 30 },
    { duration: '30m', target: 30 },
    { duration: '2m', target: 0 },
  ],
};

export function selectedStages(kind = 'load') {
  const p = NFT_PROFILE;
  if (p === 'performance' || kind === 'performance') {
    return STAGES.performance;
  }
  if (p === 'stress' || kind === 'stress') {
    return p === 'full' || kind === 'stress-full' ? STAGES.stress : STAGES.stressVps;
  }
  if (p === 'spike' || kind === 'spike') {
    return p === 'full' ? STAGES.spike : STAGES.spikeVps;
  }
  if (kind === 'soak' || p === 'soak') {
    return p === 'full' ? STAGES.soak : STAGES.soakReport;
  }
  if (p === 'full') {
    return STAGES.load;
  }
  return STAGES.loadReport;
}

export function selectedThresholds(kind = 'load') {
  if (NFT_PROFILE === 'stress' || NFT_PROFILE === 'spike' || kind === 'stress' || kind === 'spike') {
    return STRESS_THRESHOLDS;
  }
  return THRESHOLDS;
}

export function parseJson(res) {
  try {
    return JSON.parse(res.body);
  } catch (_) {
    return null;
  }
}
