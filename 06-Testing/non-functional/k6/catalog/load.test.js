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
  group('catalog-public', () => {
    const packages = http.get(`${API_BASE}/public/tour-packages?page=0&size=12`, {
      tags: { name: 'public_tour_packages' },
    });
    check(packages, {
      'public packages status ok': (r) => [200, 204].includes(r.status),
    });

    const blogs = http.get(`${API_BASE}/public/blog-posts?page=0&size=6`, {
      tags: { name: 'public_blog_posts' },
    });
    check(blogs, {
      'public blogs status ok': (r) => [200, 204].includes(r.status),
    });
  });

  group('catalog-authenticated', () => {
    const token = data ? data.token : null;
    if (!token) {
      return;
    }

    for (const endpoint of ['/tour-packages?page=0&size=20', '/destinations?page=0&size=20', '/activities?page=0&size=20']) {
      const res = http.get(`${API_BASE}${endpoint}`, {
        headers: jsonHeaders(token),
        tags: { name: endpoint.split('?')[0].replace('/', '') },
      });
      checkOk(res, endpoint);
    }
  });

  thinkTime(0.2, 1);
}
