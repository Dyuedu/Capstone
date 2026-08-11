import { group } from 'k6';
import { TEST_CREDENTIALS, THRESHOLDS, STAGES, login, thinkTime } from '../config.js';

export const options = {
  stages: STAGES.load,
  thresholds: {
    ...THRESHOLDS,
    'http_reqs{scenario:default}': ['rate>=100'],
  },
};

export default function () {
  group('auth', () => {
    login(TEST_CREDENTIALS.identifier, TEST_CREDENTIALS.password);
  });

  thinkTime(0.1, 0.5);
}
