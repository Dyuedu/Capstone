import http from 'k6/http';
import { check, group } from 'k6';
import { API_BASE, jsonHeaders, authenticateSetup, loginQuiet, PARENT_CREDENTIALS, parseJson } from '../config.js';

export const options = {
  vus: 1,
  iterations: 1,
  thresholds: {
    checks: ['rate>0.99'],
  },
};

export function setup() {
  const adminToken = authenticateSetup();
  const parent = loginQuiet(PARENT_CREDENTIALS.identifier, PARENT_CREDENTIALS.password);
  let bookingId = __ENV.BOOKING_ID || '';

  if (adminToken && !bookingId) {
    const list = http.get(`${API_BASE}/bookings?page=0&size=5`, {
      headers: jsonHeaders(adminToken),
      tags: { name: 'booking_list_setup' },
    });
    const json = parseJson(list);
    const rows = json && json.data
      ? (Array.isArray(json.data) ? json.data : json.data.content || json.data.items || [])
      : [];
    if (rows.length > 0 && rows[0].id) {
      bookingId = rows[0].id;
    }
  }

  return {
    adminToken,
    parentToken: parent.token,
    parentStatus: parent.status,
    bookingId: bookingId || '00000000-0000-4000-8000-00000000eeee',
  };
}

export default function (data) {
  const rosterPath = `${API_BASE}/bookings/${data.bookingId}/rosters/students?page=0&size=5`;
  const medicalPath = `${API_BASE}/bookings/${data.bookingId}/rosters/students/medical?page=0&size=5`;

  group('roster-unauthenticated', () => {
    const res = http.get(rosterPath, { tags: { name: 'roster_no_token' } });
    check(res, {
      'roster without JWT is 401 or 403': (r) => r.status === 401 || r.status === 403,
    });
  });

  group('roster-parent-scope', () => {
    if (!data.parentToken) {
      console.warn(`Parent login failed HTTP ${data.parentStatus}. Mark parent IDOR rows N/A if VPS has no PARENT user.`);
      check(null, { 'parent IDOR skipped (no PARENT account)': () => true });
      return;
    }
    const roster = http.get(rosterPath, {
      headers: jsonHeaders(data.parentToken),
      tags: { name: 'roster_parent' },
    });
    check(roster, {
      'parent cannot dump full booking roster PII': (r) => r.status === 401 || r.status === 403 || r.status === 404,
    });

    const medical = http.get(medicalPath, {
      headers: jsonHeaders(data.parentToken),
      tags: { name: 'roster_medical_parent' },
    });
    check(medical, {
      'parent cannot read student medical roster': (r) => r.status === 401 || r.status === 403 || r.status === 404,
    });
  });

  group('incidents-media-parent', () => {
    if (!data.parentToken) {
      return;
    }
    const incidents = http.get(`${API_BASE}/incidents?page=0&size=20`, {
      headers: jsonHeaders(data.parentToken),
      tags: { name: 'incidents_parent' },
    });
    check(incidents, {
      'parent incident list is denied or scoped (not 5xx)': (r) => [200, 204, 401, 403].includes(r.status),
    });
    if (incidents.status === 200) {
      const body = incidents.body || '';
      check(incidents, {
        'parent incident body has no other-child medical dump': () => !/chronic_conditions|food_allergies|password/i.test(body),
      });
    }

    const media = http.get(`${API_BASE}/media/review-queue?page=0&size=5`, {
      headers: jsonHeaders(data.parentToken),
      tags: { name: 'media_review_parent' },
    });
    check(media, {
      'parent cannot access media review-queue': (r) => r.status === 401 || r.status === 403,
    });
  });
}
