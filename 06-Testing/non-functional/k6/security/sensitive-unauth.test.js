import http from 'k6/http';
import { check } from 'k6';
import { API_BASE, jsonHeaders } from '../config.js';

export const options = {
  vus: 1,
  iterations: 1,
  thresholds: { checks: ['rate==1'] },
};

const FAKE = '00000000-0000-4000-8000-00000000face';

export default function () {
  const paths = [
    { method: 'GET', path: `/face/students/${FAKE}/status` },
    { method: 'GET', path: `/face/tours/${FAKE}/students` },
    { method: 'GET', path: `/face/tours/${FAKE}/students/needs-enroll` },
    { method: 'GET', path: `/face/offline/active-tours/${FAKE}/embeddings` },
    { method: 'POST', path: '/face/search', body: '{"embedding":[]}' },
    { method: 'POST', path: '/offline/sync', body: '{"commands":[]}' },
    { method: 'GET', path: '/parents/children' },
    { method: 'GET', path: `/parents/children/${FAKE}` },
    { method: 'GET', path: `/public/consents/${FAKE}` },
  ];

  for (const item of paths) {
    const params = {
      headers: jsonHeaders(),
      tags: { name: item.path },
      timeout: '15s',
    };
    const res =
      item.method === 'POST'
        ? http.post(`${API_BASE}${item.path}`, item.body || '{}', params)
        : http.get(`${API_BASE}${item.path}`, params);
    const publicConsent = item.path.startsWith('/public/consents/');
    check(res, {
      [`${item.method} ${item.path} not 5xx`]: (r) => r.status < 500,
      [`${item.method} ${item.path} denied or not-found`]: (r) =>
        publicConsent ? [400, 401, 403, 404].includes(r.status) : [401, 403, 404].includes(r.status),
    });
  }
}
