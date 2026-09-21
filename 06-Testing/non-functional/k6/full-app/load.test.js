import http from 'k6/http';
import { check, group } from 'k6';
import { API_BASE, selectedStages, selectedThresholds, checkOk, jsonHeaders, authenticateSetup, thinkTime } from '../config.js';

export const options = {
  stages: selectedStages('load'),
  thresholds: selectedThresholds('load'),
};

export function setup() {
  const token = authenticateSetup();
  return { token };
}

export default function (data) {
  const token = data ? data.token : null;

  group('public-surface', () => {
    for (const endpoint of ['/public/tour-packages?page=0&size=12', '/public/blog-posts?page=0&size=6', '/ai/config']) {
      const res = http.get(`${API_BASE}${endpoint}`, {
        tags: { name: endpoint.split('?')[0].replaceAll('/', '_') },
      });
      check(res, {
        [`${endpoint} status expected`]: (r) => [200, 204, 429, 503].includes(r.status),
      });
    }
  });

  if (!token) {
    thinkTime();
    return;
  }

  group('authenticated-surface', () => {
    const endpoints = [
      '/auth/session',
      '/bookings',
      '/tour-packages?page=0&size=20',
      '/operation-plans?page=0&size=20',
      '/tracking/operations?page=0&size=20',
      '/attendance/active-tours',
      '/notifications/unread-count',
      '/media/review-queue?page=0&size=20',
    ];

    for (const endpoint of endpoints) {
      const res = http.get(`${API_BASE}${endpoint}`, {
        headers: jsonHeaders(token),
        tags: { name: endpoint.split('?')[0].replaceAll('/', '_') },
      });
      checkOk(res, endpoint);
    }
  });

  thinkTime(0.2, 1);
}
