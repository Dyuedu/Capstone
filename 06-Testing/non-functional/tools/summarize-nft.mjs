import fs from 'node:fs';
import path from 'node:path';

const reportDir = process.argv[2] || '07-Reports/non-functional/latest';
const absoluteReportDir = path.resolve(reportDir);
fs.mkdirSync(absoluteReportDir, { recursive: true });
const files = fs.existsSync(absoluteReportDir) ? fs.readdirSync(absoluteReportDir) : [];

const lines = [
  '# VentourKids Non-Functional Test Report',
  '',
  `Generated: ${new Date().toISOString()}`,
  `Report directory: ${absoluteReportDir}`,
  '',
  '## k6 Summaries',
  '',
];

const k6Summaries = files.filter((file) => file.endsWith('-summary.json'));
if (k6Summaries.length === 0) {
  lines.push('No k6 summary files found.', '');
} else {
  lines.push('| Suite | Requests | Failed Rate | p95 ms | p99 ms |', '|---|---:|---:|---:|---:|');
  for (const file of k6Summaries) {
    const summary = JSON.parse(fs.readFileSync(path.join(absoluteReportDir, file), 'utf8'));
    const metrics = summary.metrics || {};
    const requests = metrics.http_reqs?.count ?? 0;
    const failedRate = metrics.http_req_failed?.rate ?? 0;
    const p95 = metrics.http_req_duration?.percentiles?.['95'] ?? metrics.http_req_duration?.values?.['p(95)'] ?? 0;
    const p99 = metrics.http_req_duration?.percentiles?.['99'] ?? metrics.http_req_duration?.values?.['p(99)'] ?? 0;
    lines.push(`| ${file.replace('-summary.json', '')} | ${requests} | ${(failedRate * 100).toFixed(2)}% | ${Number(p95).toFixed(0)} | ${Number(p99).toFixed(0)} |`);
  }
  lines.push('');
}

lines.push('## Web Performance', '');
const webReport = path.join(absoluteReportDir, 'web-performance.json');
if (fs.existsSync(webReport)) {
  const report = JSON.parse(fs.readFileSync(webReport, 'utf8'));
  lines.push('| Route | Status | FCP ms | Load ms | Transfer KB | Issues |', '|---|---:|---:|---:|---:|---|');
  for (const result of report.results || []) {
    const issues = (report.failures || []).filter((failure) => failure.route === result.route).map((failure) => failure.issue).join(', ');
    lines.push(`| ${result.route} | ${result.status} | ${Number(result.firstContentfulPaintMs).toFixed(0)} | ${Number(result.loadEventMs).toFixed(0)} | ${(Number(result.transferSizeBytes) / 1024).toFixed(1)} | ${issues || 'OK'} |`);
  }
} else {
  lines.push('No web performance report found.');
}
lines.push('');

lines.push('## Mobile Automation', '');
for (const file of ['mobile-analyze.log', 'mobile-test.log', 'mobile-build.log']) {
  lines.push(`- ${file}: ${files.includes(file) ? 'captured' : 'not captured'}`);
}
lines.push('');

lines.push('## Raw Artifacts', '');
for (const file of files.sort()) {
  lines.push(`- ${file}`);
}
lines.push('');

fs.writeFileSync(path.join(absoluteReportDir, 'summary.md'), `${lines.join('\n')}\n`);
console.log(`Summary written to ${path.join(absoluteReportDir, 'summary.md')}`);
