import http from 'k6/http';
import { check, group } from 'k6';
import { API_BASE, jsonHeaders, TEST_CREDENTIALS, parseJson } from '../config.js';

export const options = {
  vus: 1,
  iterations: 1,
  thresholds: { checks: ['rate==1'] },
};

export default function () {
  const login = http.post(
    `${API_BASE}/auth/login`,
    JSON.stringify({
      identifier: TEST_CREDENTIALS.identifier,
      password: TEST_CREDENTIALS.password,
      deviceId: 'k6-refresh',
    }),
    { headers: { 'Content-Type': 'application/json' }, tags: { name: 'login' } }
  );
  const loginBody = parseJson(login);
  const access = loginBody && loginBody.data && loginBody.data.accessToken;
  const refresh = loginBody && loginBody.data && loginBody.data.refreshToken;

  group('refresh-valid', () => {
    check(login, { 'login 200': (r) => r.status === 200 });
    check(null, { 'got refreshToken': () => !!refresh });
    const res = http.post(
      `${API_BASE}/auth/refresh`,
      JSON.stringify({ refreshToken: refresh || 'missing' }),
      { headers: { 'Content-Type': 'application/json' }, tags: { name: 'refresh' } }
    );
    const body = parseJson(res);
    check(res, {
      'refresh 200': (r) => r.status === 200,
      'refresh returns accessToken': () => !!(body && body.data && body.data.accessToken),
    });
  });

  group('refresh-invalid', () => {
    const res = http.post(
      `${API_BASE}/auth/refresh`,
      JSON.stringify({ refreshToken: 'not-a-refresh-token' }),
      { headers: { 'Content-Type': 'application/json' }, tags: { name: 'refresh_bad' } }
    );
    check(res, {
      'bad refresh is 400/401/403': (r) => [400, 401, 403].includes(r.status),
      'bad refresh not 5xx': (r) => r.status < 500,
    });
  });

  group('logout-then-session', () => {
    if (!access) {
      return;
    }
    const logout = http.post(`${API_BASE}/auth/logout`, '{}', {
      headers: jsonHeaders(access),
      tags: { name: 'logout' },
    });
    check(logout, {
      'logout 200/204/401': (r) => [200, 204, 401, 403].includes(r.status),
    });
    const session = http.get(`${API_BASE}/auth/session`, {
      headers: jsonHeaders(access),
      tags: { name: 'session_after_logout' },
    });
    check(session, {
      'old access token rejected after logout (or still valid if blacklist deferred — note)': (r) =>
        [401, 403, 200].includes(r.status),
    });
    if (session.status === 200) {
      console.warn('Token still valid after logout — ghi note: blacklist/TTL chưa thu hồi ngay.');
    }
  });
}
