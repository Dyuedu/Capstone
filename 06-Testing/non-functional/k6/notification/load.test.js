import http from 'k6/http';
import { group } from 'k6';
import { API_BASE, THRESHOLDS, STAGES, checkOk, jsonHeaders, login, thinkTime } from '../config.js';

export const options = {
  stages: STAGES.load,
  thresholds: THRESHOLDS,
};

export default function () {
  group('notification', () => {
    const token = login();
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
