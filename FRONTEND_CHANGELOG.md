# Frontend update — 2026-12-05

## Implemented
- Replaced the light starter UI with a responsive dark VerifyOnce visual system.
- Added shared Flask base template and reusable navigation.
- Built landing, registration, OTP, login, citizen dashboard, document centre, scheme preview and officer review-preview screens.
- Connected registration, OTP verification, login, citizen profile, documents and applications to the existing API routes.
- Added loading, error, empty and pending-integration states.
- Removed hardcoded dashboard statistics and sample application records from the citizen account view.
- Added session-scoped JWT storage and Bearer authorization headers matching the current API.
- Added progressive GSAP motion with reduced-motion fallback.

## Deliberately not implemented
- Persistent database integration or SQL schema: the PRD defines conceptual entities only; final schema must come from the database handoff.
- Document upload: no finalized upload endpoint, file constraints or metadata transaction contract exists.
- Scheme API / application submission: routes are proposed in the PRD, not currently implemented.
- Officer login, queue and review actions: no officer authorization or review API contract exists.
- OCR and rules result rendering from live APIs: automation contract is not finalized.

## Routes added
- `GET /documents`
- `GET /schemes`
- `GET /officer` (design preview only)
