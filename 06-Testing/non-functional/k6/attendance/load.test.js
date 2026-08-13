import http from 'k6/http';
import { group } from 'k6';
import { API_BASE, THRESHOLDS, STAGES, checkOk, jsonHeaders, authenticateSetup, thinkTime } from '../config.js';

export const options = {
  stages: STAGES.load,
  thresholds: THRESHOLDS,
};

export function setup() {
  const token = authenticateSetup(__ENV.GUIDE_USER_IDENTIFIER || 'guide@ventourkids.local', __ENV.GUIDE_USER_PASSWORD || '123456');
  return { token };
}

export default function (data) {
  group('attendance', () => {
    const token = data ? data.token : null;
    if (!token) {
      return;
    }

    const endpoints = [
      '/attendance/active-tours',
      '/attendance/upcoming-tours',
      '/attendance/tour-history',
    ];

    if (__ENV.ATTENDANCE_TOUR_ID) {
      endpoints.push(`/attendance/active-tours/${__ENV.ATTENDANCE_TOUR_ID}/students`);
      endpoints.push(`/attendance/active-tours/${__ENV.ATTENDANCE_TOUR_ID}/checkpoints`);
      endpoints.push(`/attendance/active-tours/${__ENV.ATTENDANCE_TOUR_ID}/itinerary`);
      endpoints.push(`/attendance/active-tours/${__ENV.ATTENDANCE_TOUR_ID}/pretrip-checklist`);
    }

    for (const endpoint of endpoints) {
      const res = http.get(`${API_BASE}${endpoint}`, {
        headers: jsonHeaders(token),
        tags: { name: endpoint.replaceAll('/', '_').replace(/[0-9a-f-]{36}/g, ':id') },
      });
      checkOk(res, endpoint);
    }
  });

  thinkTime(0.2, 0.8);
}
