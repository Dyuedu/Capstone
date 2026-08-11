import http from 'k6/http';
import { group } from 'k6';
import { API_BASE, THRESHOLDS, checkOk, jsonHeaders, login, thinkTime } from '../config.js';

export const options = {
  vus: Number(__ENV.VUS || 5),
  duration: __ENV.DURATION || '1m',
  thresholds: THRESHOLDS,
};

export default function () {
  group('booking', () => {
    const token = login();
    if (!token) {
      return;
    }

    const bookings = http.get(`${API_BASE}/bookings`, {
      headers: jsonHeaders(token),
      tags: { name: 'booking_list' },
    });
    checkOk(bookings, 'booking list');
  });

  thinkTime();
}
