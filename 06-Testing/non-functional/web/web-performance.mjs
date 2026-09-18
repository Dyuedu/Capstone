import fs from 'node:fs';
import path from 'node:path';
import { chromium } from 'playwright';

const args = new Map();
for (let i = 2; i < process.argv.length; i += 2) {
  args.set(process.argv[i], process.argv[i + 1]);
}

const baseUrl = args.get('--url') || process.env.WEB_URL || 'http://localhost:5173';
const outFile = args.get('--out') || process.env.WEB_PERF_OUT || 'web-performance.json';
const routes = (process.env.WEB_PERF_ROUTES || '/,/login,/packages,/blog,/ai')
  .split(',')
  .map((route) => route.trim())
  .filter(Boolean);

const browser = await chromium.launch({ channel: 'msedge', headless: true });
const results = [];

for (const route of routes) {
  const page = await browser.newPage({ viewport: { width: 1366, height: 768 } });
  const startedAt = Date.now();
  let response = null;
  let timing = { domContentLoadedMs: 0, loadEventMs: 0, firstPaintMs: 0, firstContentfulPaintMs: 0, transferSizeBytes: 0, resourceCount: 0 };
  let title = '';
  let bodyText = '';
  try {
    response = await page.goto(new URL(route, baseUrl).toString(), { waitUntil: 'domcontentloaded', timeout: 30000 });
    timing = await page.evaluate(() => {
      const navigation = performance.getEntriesByType('navigation')[0];
      const paint = performance.getEntriesByType('paint');
      const resources = performance.getEntriesByType('resource');
      return {
        domContentLoadedMs: navigation?.domContentLoadedEventEnd ?? 0,
        loadEventMs: navigation?.loadEventEnd ?? 0,
        firstPaintMs: paint.find((entry) => entry.name === 'first-paint')?.startTime ?? 0,
        firstContentfulPaintMs: paint.find((entry) => entry.name === 'first-contentful-paint')?.startTime ?? 0,
        transferSizeBytes: resources.reduce((sum, entry) => sum + (entry.transferSize || 0), 0),
        resourceCount: resources.length,
      };
    });
    title = await page.title();
    bodyText = await page.locator('body').innerText({ timeout: 10000 }).catch(() => '');
  } catch (err) {
    console.warn(`Navigation to ${route} failed: ${err.message}`);
  }
  const screenshot = outFile.replace(/\.json$/i, `-${route.replace(/[^a-z0-9]+/gi, '-') || 'home'}.png`);
  await page.screenshot({ path: screenshot, fullPage: true });
  await page.close();

  results.push({
    route,
    url: new URL(route, baseUrl).toString(),
    status: response?.status() ?? 0,
    title,
    nonEmptyBody: bodyText.trim().length > 0,
    totalWallTimeMs: Date.now() - startedAt,
    ...timing,
    screenshot,
  });
}

await browser.close();

const thresholds = {
  firstContentfulPaintMs: Number(process.env.WEB_PERF_FCP_MS || 2500),
  loadEventMs: Number(process.env.WEB_PERF_LOAD_MS || 5000),
  transferSizeBytes: Number(process.env.WEB_PERF_TRANSFER_BYTES || 5_000_000),
};

const failures = results.flatMap((result) => {
  const issues = [];
  if (result.status >= 400 || result.status === 0) issues.push(`HTTP ${result.status}`);
  if (!result.nonEmptyBody) issues.push('blank body');
  if (result.firstContentfulPaintMs > thresholds.firstContentfulPaintMs) issues.push('FCP threshold');
  if (result.loadEventMs > thresholds.loadEventMs) issues.push('load threshold');
  if (result.transferSizeBytes > thresholds.transferSizeBytes) issues.push('transfer threshold');
  return issues.map((issue) => ({ route: result.route, issue }));
});

const report = {
  generatedAt: new Date().toISOString(),
  baseUrl,
  thresholds,
  results,
  failures,
};

fs.mkdirSync(path.dirname(path.resolve(outFile)), { recursive: true });
fs.writeFileSync(outFile, `${JSON.stringify(report, null, 2)}\n`);

if (failures.length > 0) {
  console.error(JSON.stringify(failures, null, 2));
  process.exit(1);
}

console.log(`Web performance report written to ${outFile}`);
