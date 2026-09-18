# Mobile Non-Functional Automation

Run locally:

```bash
flutter analyze --no-fatal-infos
flutter test --coverage
flutter build apk --debug --analyze-size
```

Run through the repo runner:

```powershell
.\06-Testing\non-functional\tools\run-nft.ps1 -Suite mobile
```

## Automated Coverage

- Static analysis for accessibility and reliability lint rules.
- Unit/widget tests with coverage output.
- Debug APK build and size analysis to catch oversized assets or dependency drift.

## Manual Device Evidence Still Required

- Android phone, Android tablet, and low-memory emulator smoke screenshots.
- Offline/online transition for tracking, attendance, incident, and media flows.
- Push notification receipt and foreground/background behavior.
