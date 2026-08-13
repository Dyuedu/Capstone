import http from 'k6/http';
import { group } from 'k6';
import { API_BASE, THRESHOLDS, STAGES, checkOk, jsonHeaders, authenticateSetup, thinkTime } from '../config.js';

export const options = {
  stages: STAGES.load,
  thresholds: {
    ...THRESHOLDS,
    'http_reqs{name:booking_list}': ['rate>=200'],
  },
};

export function setup() {
  const token = authenticateSetup();
  return { token };
}

export default function (data) {
  group('booking', () => {
    const token = data ? data.token : null;
    if (!token) {
      return;
    }

    const res = http.get(`${API_BASE}/bookings`, {
      headers: jsonHeaders(token),
      tags: { name: 'booking_list' },
    });
    checkOk(res, 'booking list');
  });

  thinkTime(0.1, 0.8);
}
