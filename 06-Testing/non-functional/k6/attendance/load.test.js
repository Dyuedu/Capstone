import http from 'k6/http';
import { group } from 'k6';
import { API_BASE, selectedStages, selectedThresholds, checkOk, jsonHeaders, authenticateSetup, loginQuiet, thinkTime } from '../config.js';

export const options = {
  stages: selectedStages('load'),
  thresholds: selectedThresholds('load'),
};

export function setup() {
  const guideId = __ENV.GUIDE_USER_IDENTIFIER || 'guide@test.vn';
  const guidePass = __ENV.GUIDE_USER_PASSWORD || '123456';
  const guide = loginQuiet(guideId, guidePass);
  return { token: guide.token || authenticateSetup() };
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
