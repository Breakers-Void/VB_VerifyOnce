# VerifyOnce Backend API (current starter contract)

Base URL locally: `http://127.0.0.1:5000`

All request bodies must be JSON. Authentication uses `Authorization: Bearer <access_token>`.

## `GET /api/health`
Public health check. Returns project name, status and configured mode.

## `POST /api/auth/register`
Demo/test mode only until persistent authentication is integrated.

```json
{"full_name":"Test Citizen","email":"citizen@example.com","mobile":"9876543210","password":"StrongPass123"}
```

Returns `201`, `otp_required`, expiry seconds and `demo_otp` in demo/test mode. The demo OTP is simulated; no SMS is sent.

## `POST /api/auth/otp/verify`

```json
{"identity":"citizen@example.com","otp":"123456"}
```

Returns a bearer access token and citizen profile. OTP lifetime is five minutes and there are at most five attempts.

## `POST /api/auth/login`

```json
{"identity":"citizen@example.com","password":"StrongPass123"}
```

Returns a bearer access token and citizen profile.

## `GET /api/citizens/me`
Requires bearer token. Returns the authenticated citizen profile.

## `GET /api/documents`
Requires bearer token. Currently returns an empty list with `module_status: pending_integration`; document metadata requires the final DB schema.

## `GET /api/applications`
Requires bearer token. Currently returns an empty list with `module_status: pending_integration`; application decisions require database and automation integration.

## Error shape

```json
{"success":false,"error":{"code":"invalid_credentials","message":"Invalid email/mobile or password."}}
```

## Important integration notes

- Current user records and OTP state are in-memory and disappear on restart. Do not use this authentication store for real users or production.
- `APP_MODE=production` disables demo registration, OTP verification and login until persistent authentication is implemented.
- The small rate limiter is process-local. A multi-worker deployment needs a shared store such as Redis for reliable throttling.
- Citizen IDs generated here are demo identifiers, not official IDs.
- Documents and applications are intentionally not persisted until the database teammate provides the schema and ownership model.
- The frontend must treat `module_status: pending_integration` as a not-yet-available feature, not as an empty real account history.
