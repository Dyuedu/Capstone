# Flutter UX Checklist

## Navigation

- [ ] Bottom navigation and drawers preserve selected state.
- [ ] Back navigation returns to the expected previous screen.
- [ ] Deep-linked screens handle missing or expired authentication gracefully.

## Loading and Empty States

- [ ] Every API-backed screen has a loading state.
- [ ] Empty lists explain the state without blocking navigation.
- [ ] Retry actions are visible after recoverable errors.

## Forms

- [ ] Required fields have inline validation.
- [ ] Keyboard type matches field type: email, phone, number, multiline.
- [ ] Submit buttons prevent duplicate submissions.
- [ ] Error messages are readable and localized.

## Accessibility

- [ ] Tap targets are at least 48x48 dp.
- [ ] Text remains readable at larger font scales.
- [ ] Important icons have semantic labels.
- [ ] Color is not the only indicator of status.

## Field Operations

- [ ] Tracking and attendance screens remain usable with intermittent network.
- [ ] Incident/SOS actions are reachable in two taps or fewer.
- [ ] Offline or stale data is clearly marked.

## Evidence

- [ ] Capture screenshots for phone and tablet sizes.
- [ ] Record the device, OS, build number, and account role used.
