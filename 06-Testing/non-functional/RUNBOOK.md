# VentourKids Non-Functional Testing Runbook

For the complete end-to-end guide, use `06-Testing/non-functional/FULL-RUN-GUIDE.md`. Test cases: `NFT-TEST-SCENARIOS.md` and `06-Testing/Report6_Non_Functional_Test_Cases.xlsx`.

## 1. Tooling

Windows:

```powershell
.\06-Testing\non-functional\tools\install-nft-tools.ps1
.\06-Testing\non-functional\tools\install-nft-tools.ps1 -Install
```

Linux/macOS:

```bash
./06-Testing/non-functional/tools/install-nft-tools.sh
INSTALL=true ./06-Testing/non-functional/tools/install-nft-tools.sh
```

Required tools: Docker, Node.js, npm, Flutter, k6, and Playwright Chromium.

## 2. API Coverage

Smoke:

```powershell
.\06-Testing\non-functional\tools\run-nft.ps1 -Suite smoke -BaseUrl http://localhost:18080
```

Load by domain:

```powershell
.\06-Testing\non-functional\tools\run-nft.ps1 -Suite load -BaseUrl http://localhost:18080
```

Full mixed surface:

```powershell
.\06-Testing\non-functional\tools\run-nft.ps1 -Suite full -BaseUrl http://localhost:18080
```

Covered API domains: auth, booking, catalog/blog, admin, operation plans, tracking, attendance, media/search, notifications, AI public query, soak, spike, DB pool, and Kafka/telemetry burst.

## 3. Web Performance

Start the web app, then run:

```powershell
.\06-Testing\non-functional\tools\run-nft.ps1 -Suite web -WebUrl http://localhost:5173
```

The web script checks route status, blank-body risk, first paint, first contentful paint, load event timing, transfer size, resource count, and screenshots.

## 4. Mobile Automation

```powershell
.\06-Testing\non-functional\tools\run-nft.ps1 -Suite mobile
```

This runs Flutter analyze, unit/widget tests with coverage, and debug APK size analysis. Manual device evidence is still required for push notifications, offline tracking, and low-memory behavior.

## 5. CI and Reports

GitLab now has a `non-functional` stage:

- `validate-nft-tooling`: syntax checks NFT JS/MJS scripts.
- `nft-web-performance`: builds and previews the Vite web app, then captures web performance artifacts.
- `nft-mobile-automation`: runs Flutter non-functional automation and publishes logs/coverage.
- `nft-k6-environment-smoke`: manual k6 smoke/mixed-load job against `NFT_BASE_URL`.

Reports are written under:

```text
07-Reports/non-functional/
```

Each local runner execution creates a timestamped folder with raw logs, JSON summaries, screenshots where applicable, and `summary.md`.
