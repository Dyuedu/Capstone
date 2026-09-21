import http from 'k6/http';
import { check } from 'k6';
import {
  API_BASE,
  selectedStages,
  selectedThresholds,
  jsonHeaders,
  authenticateSetup,
  parseJson,
  thinkTime,
} from './config.js';

const METHOD = (__ENV.METHOD || 'GET').toUpperCase();
const NEED_AUTH = __ENV.AUTH !== '0';
const ACCEPT = (__ENV.ACCEPT || '200').split(',').map((s) => Number(s.trim())).filter((n) => !Number.isNaN(n));
const BODY = __ENV.BODY || '';
const P95 = Number(__ENV.P95 || 500);

http.setResponseCallback(http.expectedStatuses(...ACCEPT));

export const options = {
  stages: selectedStages('load'),
  thresholds: {
    ...selectedThresholds('load'),
    http_req_duration: [`p(95)<${P95}`, 'p(99)<1500'],
    checks: ['rate>0.95'],
  },
};

function firstId(payload) {
  if (!payload) {
    return null;
  }
  const data = payload.data;
  const rows = Array.isArray(data) ? data : data && (data.content || data.items || data.records || []);
  if (Array.isArray(rows) && rows[0] && rows[0].id) {
    return rows[0].id;
  }
  return null;
}

function resolvePath(token, rawPath) {
  let path = rawPath || '/auth/session';
  if (!token) {
    return path;
  }
  if (path.includes('{bookingId}') || (path.includes('{id}') && path.includes('/bookings/'))) {
    const list = http.get(`${API_BASE}/bookings?page=0&size=1`, { headers: jsonHeaders(token), tags: { name: 'setup_bookings' } });
    const id = firstId(parseJson(list)) || '00000000-0000-4000-8000-00000000eeee';
    path = path.replaceAll('{bookingId}', id).replaceAll('{id}', id);
  }
  if (path.includes('{planId}') || path.includes('{operationPlanId}')) {
    const list = http.get(`${API_BASE}/operation-plans?page=0&size=1`, { headers: jsonHeaders(token), tags: { name: 'setup_plans' } });
    const id = firstId(parseJson(list)) || '00000000-0000-4000-8000-00000000ffff';
    path = path.replaceAll('{planId}', id).replaceAll('{operationPlanId}', id);
  }
  if (path.includes('{tourId}')) {
    const list = http.get(`${API_BASE}/attendance/active-tours`, { headers: jsonHeaders(token), tags: { name: 'setup_tours' } });
    const id = firstId(parseJson(list)) || '00000000-0000-4000-8000-00000000aaaa';
    path = path.replaceAll('{tourId}', id);
  }
  return path;
}

export function setup() {
  const token = NEED_AUTH ? authenticateSetup() : null;
  const path = resolvePath(token, __ENV.PATH || '/auth/session');
  return { token, path };
}

export default function (data) {
  const path = (data && data.path) || __ENV.PATH || '/auth/session';
  const url = `${API_BASE}${path}`;
  const params = {
    headers: NEED_AUTH ? jsonHeaders(data.token) : { 'Content-Type': 'application/json' },
    tags: { name: path.split('?')[0] },
    timeout: __ENV.TIMEOUT || '60s',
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
    [`${METHOD} ${path} status in ACCEPT`]: (r) => ACCEPT.includes(r.status),
    [`${METHOD} ${path} not 5xx`]: (r) => r.status < 500,
  });

  thinkTime(0.1, 0.6);
}
