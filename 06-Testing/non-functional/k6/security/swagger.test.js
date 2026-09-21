import http from 'k6/http';
import { check } from 'k6';
import { BASE_URL } from '../config.js';

export const options = {
  vus: 1,
  iterations: 1,
  thresholds: { checks: ['rate==1'] },
};

const PATHS = ['/swagger-ui.html', '/swagger-ui/index.html', '/v3/api-docs'];

export default function () {
  for (const path of PATHS) {
    const res = http.get(`${BASE_URL}${path}`, { tags: { name: path }, redirects: 0 });
    check(res, {
      [`${path} not 5xx`]: (r) => r.status < 500,
    });
    if (res.status === 200) {
      const body = res.body || '';
      check(res, {
        [`${path} does not embed JWT secret / DB password`]: () =>
          !/jwt[_-]?secret|POSTGRES_PASSWORD|REDIS_PASSWORD|private[_-]?key/i.test(body),
      });
      console.warn(`${path} is PUBLIC HTTP ${res.status} — ghi note (prod nên tắt Swagger).`);
    } else {
      check(res, {
        [`${path} blocked or missing (401/403/404)`]: (r) => [401, 403, 404].includes(r.status),
      });
    }
  }
}
