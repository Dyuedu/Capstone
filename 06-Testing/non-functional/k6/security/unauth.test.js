import http from 'k6/http';
import { check } from 'k6';
import { API_BASE, jsonHeaders } from '../config.js';

const METHOD = (__ENV.METHOD || 'GET').toUpperCase();
const PATH = __ENV.PATH || '/auth/session';
const ACCEPT = (__ENV.ACCEPT || '401,403').split(',').map((s) => Number(s.trim())).filter((n) => !Number.isNaN(n));
const BODY = __ENV.BODY || '';
const TOKEN = __ENV.TOKEN || '';

http.setResponseCallback(http.expectedStatuses(...ACCEPT));

export const options = {
  vus: 1,
  iterations: 1,
  thresholds: {
    checks: ['rate==1'],
  },
};

export default function () {
  const url = `${API_BASE}${PATH}`;
  const params = {
    headers: TOKEN ? jsonHeaders(TOKEN) : { 'Content-Type': 'application/json' },
    tags: { name: PATH.split('?')[0] },
    timeout: __ENV.TIMEOUT || '15s',
  };

  let res;
  if (METHOD === 'POST') {
    res = http.post(url, BODY || '{}', params);
  } else if (METHOD === 'PATCH') {
    res = http.patch(url, BODY || '{}', params);
  } else if (METHOD === 'PUT') {
    res = http.put(url, BODY || '{}', params);
  } else if (METHOD === 'DELETE') {
    res = http.del(url, null, params);
  } else {
    res = http.get(url, params);
  }

  check(res, {
    [`${METHOD} ${PATH} rejected as expected`]: (r) => ACCEPT.includes(r.status),
    [`${METHOD} ${PATH} not 5xx`]: (r) => r.status < 500,
    'body has no stack trace': (r) => !/Exception|at com\.|stackTrace/i.test(r.body || ''),
  });
}
