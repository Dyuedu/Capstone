import http from 'k6/http';
import { group } from 'k6';
import { API_BASE, STAGES, checkOk, jsonHeaders, authenticateSetup, thinkTime } from '../config.js';

export const options = {
  stages: STAGES.stress,
  thresholds: {
    http_req_failed: ['rate<0.05'],
    http_req_duration: ['p(95)<2000', 'p(99)<5000'],
  },
};

export function setup() {
  return { token: authenticateSetup() };
}

export default function (data) {
  group('auth', () => {
    const token = data ? data.token : null;
    if (!token) {
      return;
    }

    const session = http.get(`${API_BASE}/auth/session`, {
      headers: jsonHeaders(token),
      tags: { name: 'auth_session' },
    });
    checkOk(session, 'auth session stress');
  });

  thinkTime(0.05, 0.25);
}
