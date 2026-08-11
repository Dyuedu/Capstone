import http from 'k6/http';
import { check, group } from 'k6';
import { API_BASE, BASE_URL, TEST_CREDENTIALS, THRESHOLDS, jsonHeaders, login, thinkTime } from '../config.js';

export const options = {
  vus: Number(__ENV.VUS || 5),
  duration: __ENV.DURATION || '1m',
  thresholds: THRESHOLDS,
};

export default function () {
  group('auth', () => {
    const health = http.get(`${BASE_URL}/actuator/health`, { tags: { name: 'actuator_health' } });
    check(health, {
      'health is up': (r) => r.status === 200 && r.body.includes('UP'),
    });

    const token = login(TEST_CREDENTIALS.identifier, TEST_CREDENTIALS.password);
    if (token) {
      const session = http.get(`${API_BASE}/auth/session`, {
        headers: jsonHeaders(token),
        tags: { name: 'auth_session' },
      });
      check(session, {
        'session status 200': (r) => r.status === 200,
        'session has data': (r) => {
          try {
            return JSON.parse(r.body).data !== undefined;
          } catch (_) {
            return false;
          }
        },
      });
    }
  });

  thinkTime();
}
