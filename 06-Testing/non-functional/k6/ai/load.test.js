import http from 'k6/http';
import { check, group } from 'k6';
import { API_BASE, selectedStages, selectedThresholds, jsonHeaders, thinkTime } from '../config.js';

export const options = {
  stages: selectedStages('load'),
  thresholds: selectedThresholds('load'),
};

export default function () {
  group('ai-public', () => {
    const config = http.get(`${API_BASE}/ai/config`, { tags: { name: 'ai_config' } });
    check(config, {
      'ai config status ok': (r) => [200, 204].includes(r.status),
    });

    const query = http.post(
      `${API_BASE}/ai/query`,
      JSON.stringify({ message: __ENV.AI_TEST_PROMPT || 'Goi y tour hoc sinh trong ngay' }),
      { headers: jsonHeaders(), tags: { name: 'ai_query' } },
    );
    check(query, {
      'ai query status expected': (r) => [200, 202, 400, 429, 503].includes(r.status),
    });
  });

  thinkTime(0.5, 2);
}
