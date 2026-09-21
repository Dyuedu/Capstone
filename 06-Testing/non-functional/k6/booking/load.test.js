import http from 'k6/http';
import { group } from 'k6';
import { API_BASE, NFT_PROFILE, selectedStages, selectedThresholds, checkOk, jsonHeaders, authenticateSetup, thinkTime } from '../config.js';

const extra = {};
if (NFT_PROFILE === 'full') {
  extra['http_reqs{name:booking_list}'] = ['rate>=200'];
}

export const options = {
  stages: selectedStages('load'),
  thresholds: {
    ...selectedThresholds('load'),
    'http_req_duration{group:::booking}': ['p(95)<700'],
    ...extra,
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
