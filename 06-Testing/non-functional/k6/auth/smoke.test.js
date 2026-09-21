import http from 'k6/http';
import { check, group } from 'k6';
import { API_BASE, HEALTH_URL, SKIP_ACTUATOR, THRESHOLDS, jsonHeaders, authenticateSetup, thinkTime } from '../config.js';

export const options = {
  vus: Number(__ENV.VUS || 5),
  duration: __ENV.DURATION || '1m',
  thresholds: THRESHOLDS,
};

export function setup() {
  return { token: authenticateSetup() };
}

export default function (data) {
  group('auth', () => {
    if (!SKIP_ACTUATOR) {
      const health = http.get(`${HEALTH_URL}/actuator/health`, { tags: { name: 'actuator_health' } });
      check(health, {
        'health is up': (r) => r.status === 200 && r.body.includes('UP'),
      });
    }

    const token = data ? data.token : null;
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
