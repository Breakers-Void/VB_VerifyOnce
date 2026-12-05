# Backend status and handoff

## Completed in this backend pass

- Flask app factory to make API tests isolated and repeatable.
- JSON content-type/body validation for authentication endpoints.
- Stronger input length checks and password length policy.
- Demo OTP expiry, maximum attempts, and basic process-local request throttling.
- Standardized JSON error responses and API error handlers.
- Security response headers and request-size cap.
- Production-mode guard that disables the in-memory demo authentication flow.
- Pytest coverage for health, registration, duplicate registration, OTP, login, protected profile, malformed content type and production guard.
- API documentation and corrected `.env.example`.

## Waiting on other teammates

- **Database:** persistent users, OTP lifecycle, citizen profile, documents, applications, audit records, database constraints and storage metadata. Do not implement guessed SQL/table names.
- **Automation:** agreed service interface for OCR extraction, document validation, rules evaluation and decision payloads. The backend will call these services once delivered.
- **Frontend:** final API integration and UI states. Coordinate against `API_DOCUMENTATION.md`.

## Known limitations (do not present as completed)

- Authentication remains in-memory demo/test only. A process restart clears accounts.
- OTP is simulated; no SMS/email provider is connected.
- The current rate limiter is per-process and is not suitable as a distributed production control.
- Documents and applications are authenticated placeholders, not connected to Supabase tables.
- Supabase Storage helper is not exposed through an upload endpoint yet; that endpoint must wait for schema, ownership checks, file validation and metadata transaction design.
- OCR and rules modules are prototypes owned by the automation teammate and are not integrated into Flask routes.
- Do not use real Aadhaar, PAN, bank, health or other sensitive documents in this demo.
