import http from 'k6/http';
import { group } from 'k6';
import { API_BASE, selectedStages, selectedThresholds, checkOk, jsonHeaders, authenticateSetup, thinkTime } from '../config.js';

export const options = {
  stages: selectedStages('load'),
  thresholds: {
    ...selectedThresholds('load'),
    'http_req_duration{group:::auth}': ['p(95)<400'],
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
    checkOk(session, 'auth session');
  });

  thinkTime(0.1, 0.5);
}
