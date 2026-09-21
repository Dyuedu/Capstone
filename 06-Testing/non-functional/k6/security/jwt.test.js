import http from 'k6/http';
import { check, group } from 'k6';
import { API_BASE, jsonHeaders, authenticateSetup, parseJson } from '../config.js';

export const options = {
  vus: 1,
  iterations: 1,
  thresholds: {
    checks: ['rate==1'],
    http_req_failed: ['rate<1'],
  },
};

export function setup() {
  return { token: authenticateSetup() };
}

export default function (data) {
  group('jwt-missing', () => {
    const res = http.get(`${API_BASE}/auth/session`, { tags: { name: 'jwt_missing' } });
    check(res, {
      'missing JWT is 401 or 403': (r) => r.status === 401 || r.status === 403,
      'missing JWT has no stack trace': (r) => !/Exception|at com\.|stackTrace/i.test(r.body || ''),
    });
  });

  group('jwt-malformed', () => {
    const res = http.get(`${API_BASE}/auth/session`, {
      headers: jsonHeaders('not.a.valid.jwt'),
      tags: { name: 'jwt_malformed' },
    });
    check(res, {
      'malformed JWT is 401 or 403': (r) => r.status === 401 || r.status === 403,
      'malformed JWT does not leak secrets': (r) => !/secret|privateKey|password/i.test(r.body || ''),
    });
  });

  group('jwt-valid', () => {
    const token = data ? data.token : null;
    check({ token }, { 'setup got accessToken': (d) => !!d.token });
    if (!token) {
      return;
    }
    const res = http.get(`${API_BASE}/auth/session`, {
      headers: jsonHeaders(token),
      tags: { name: 'jwt_valid' },
    });
    const body = parseJson(res);
    check(res, {
      'valid JWT session is 200': (r) => r.status === 200,
      'valid JWT session has data': () => body && body.data !== undefined,
    });
  });
}
