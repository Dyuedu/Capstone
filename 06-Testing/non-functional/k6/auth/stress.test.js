import { group } from 'k6';
import { TEST_CREDENTIALS, STAGES, login, thinkTime } from '../config.js';

export const options = {
  stages: STAGES.stress,
  thresholds: {
    http_req_failed: ['rate<0.05'],
    http_req_duration: ['p(95)<2000', 'p(99)<5000'],
  },
};

export default function () {
  group('auth', () => {
    login(TEST_CREDENTIALS.identifier, TEST_CREDENTIALS.password);
  });

  thinkTime(0.05, 0.25);
}
