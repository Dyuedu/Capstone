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
  group('notification', () => {
    const token = data ? data.token : null;
    if (!token) {
      return;
    }

    for (const endpoint of ['/notifications?page=0&size=20', '/notifications/unread-count']) {
      const res = http.get(`${API_BASE}${endpoint}`, {
        headers: jsonHeaders(token),
        tags: { name: endpoint.split('?')[0].replaceAll('/', '_') },
      });
      checkOk(res, endpoint);
    }
  });

  thinkTime(0.2, 0.8);
}
