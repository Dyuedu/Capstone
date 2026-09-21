import fs from 'node:fs';
import path from 'node:path';
import { chromium } from 'playwright';

const outDir = process.env.EVIDENCE_DIR
  || 'c:/Capstone2026/su26-sep490_g70/07-Reports/non-functional/20260919-221846/evidence-images';
fs.mkdirSync(outDir, { recursive: true });

const shots = [];

async function shot(page, name, { fullPage = false } = {}) {
  const file = path.join(outDir, `${name}.png`);
  await page.screenshot({ path: file, fullPage });
  shots.push(file);
  console.log('saved', file);
}

async function gotoShot(page, url, name, waitMs = 1500, fullPage = false) {
  try {
    await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 30000 });
    await page.waitForTimeout(waitMs);
    await shot(page, name, { fullPage });
  } catch (err) {
    console.warn(`FAIL ${name} ${url}: ${err.message}`);
    await shot(page, name).catch(() => {});
  }
}

const browser = await chromium.launch({ channel: 'msedge', headless: true });
const page = await browser.newPage({ viewport: { width: 1440, height: 900 } });

await gotoShot(page, 'http://localhost:8080/actuator/health', 'env-api-health', 800);
await gotoShot(page, 'http://localhost:9090/-/healthy', 'obs-prometheus-healthy', 600);
await gotoShot(page, 'http://localhost:9090/targets', 'obs-prometheus-targets', 2000, true);
await gotoShot(
  page,
  'http://localhost:9090/graph?g0.expr=up%7Bjob%3D%22ventourkid-api%22%7D&g0.tab=1',
  'obs-prometheus-up-api',
  1800,
);
await gotoShot(
  page,
  'http://localhost:9090/graph?g0.expr=up&g0.tab=0&g0.range_input=1h',
  'obs-prometheus-up-graph',
  2200,
);
await gotoShot(page, 'http://localhost:3000/api/health', 'obs-grafana-api-health', 800);
await gotoShot(page, 'http://localhost:3000/login', 'obs-grafana-login', 1200);

try {
  await page.goto('http://localhost:3000/login', { waitUntil: 'domcontentloaded', timeout: 30000 });
  await page.waitForTimeout(800);
  const user = page.locator('input[name="user"]');
  if (await user.count()) {
    await user.fill('admin');
    await page.locator('input[name="password"]').fill('ventourkids');
    await page.getByRole('button', { name: /log in/i }).click();
    await page.waitForTimeout(2500);
  }
  await page.goto(
    'http://localhost:3000/d/ventourkids-lightweight-ops?orgId=1&from=now-6h&to=now',
    { waitUntil: 'domcontentloaded', timeout: 30000 },
  );
  await page.waitForTimeout(4500);
  await shot(page, 'obs-grafana-dashboard', { fullPage: true });
} catch (err) {
  console.warn('Grafana dashboard:', err.message);
}

for (const [route, name] of [
  ['/', 'web-home'],
  ['/login', 'web-login'],
  ['/tour-packages', 'web-tour-packages'],
  ['/blog', 'web-blog'],
  ['/ai-assistant', 'web-ai-assistant'],
]) {
  try {
    const resp = await page.goto(`http://localhost:5173${route}`, {
      waitUntil: 'networkidle',
      timeout: 20000,
    });
    await page.waitForTimeout(1800);
    console.log(name, 'status', resp?.status());
    await shot(page, name, { fullPage: true });
  } catch (err) {
    console.warn(`${name}: ${err.message}`);
    await shot(page, name).catch(() => {});
  }
}

await browser.close();
console.log(`captured ${shots.length} files -> ${outDir}`);
