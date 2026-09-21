import http from 'k6/http';
import { group } from 'k6';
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
  group('media-search', () => {
    const token = data ? data.token : null;
    if (!token) {
      return;
    }

    const endpoints = [
      '/media/review-queue?page=0&size=20',
      '/search/media?page=0&size=20',
      '/search/students/images?page=0&size=20',
    ];

    if (__ENV.MEDIA_TOUR_ID) {
      endpoints.push(`/media/tours/${__ENV.MEDIA_TOUR_ID}?page=0&size=20`);
    }

    if (__ENV.MEDIA_ID) {
      endpoints.push(`/media/${__ENV.MEDIA_ID}`);
    }

    for (const endpoint of endpoints) {
      const res = http.get(`${API_BASE}${endpoint}`, {
        headers: jsonHeaders(token),
        tags: { name: endpoint.split('?')[0].replaceAll('/', '_').replace(/[0-9a-f-]{36}/g, ':id') },
      });
      checkOk(res, endpoint);
    }
  });

  thinkTime(0.2, 1);
}
