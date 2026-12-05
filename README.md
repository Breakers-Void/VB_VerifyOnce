# VerifyOnce — Apply Everywhere

A Flask hackathon prototype for a reusable citizen profile and document-assisted application preparation. It is **not** an official government portal or identity-verification service.

## Frontend update

The current frontend has been refreshed with a dark, responsive design system, reusable Flask templates, accessible form states and progressive GSAP motion.

### Screens included

- Landing page with product explanation, workflow and feature sections.
- Citizen registration with client-side validation and the existing registration + simulated OTP APIs.
- Login using email/mobile and password.
- Citizen dashboard populated from the authenticated profile, documents and applications APIs.
- Document centre with explicit pending-integration state (upload is not exposed because the backend has no finalized upload API).
- Illustrative demo scheme catalogue and application-history area (scheme catalogue/create APIs are not finalized).
- Officer review workspace as a **design-only preview**; there is no officer authentication, review queue or review-action API yet.

### Frontend files

```text
templates/
├── base.html
├── index.html
├── register.html
├── login.html
├── dashboard.html
├── documents.html
├── schemes.html
├── officer.html
└── _workspace_nav.html

static/
├── css/app.css
└── js/app.js
```

`base.html` contains shared navigation, metadata, footer and external GSAP includes. `app.css` contains the responsive visual system. `app.js` contains API calls, form state, session handling, pending-module states and progressive animation setup.

## Run locally (Windows PowerShell)

```powershell
py -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
python app.py
```

Open `http://127.0.0.1:5000`.

Run tests:

```powershell
python -m pytest -v
```

The OCR and rules prototype scripts can be run separately:

```powershell
python test_ocr.py
python test_rules.py
```

## API integration boundary

The frontend currently integrates only the starter API contracts documented in [API_DOCUMENTATION.md](API_DOCUMENTATION.md):

- `POST /api/auth/register`
- `POST /api/auth/otp/verify`
- `POST /api/auth/login`
- `GET /api/citizens/me`
- `GET /api/documents`
- `GET /api/applications`

JWTs are held in `sessionStorage` and sent as `Authorization: Bearer ...` to match the current Flask API contract. This is a pragmatic prototype choice, not the preferred production session design: a production deployment should consider secure, HttpOnly, SameSite cookies and CSRF protection, agreed with the backend lead.

The UI does not fabricate API records. `module_status: pending_integration` is displayed as pending rather than being represented as a genuine empty account. Scheme cards are clearly labelled illustrative previews. The officer workspace is not connected to APIs and must not be treated as an authorization boundary.

## Backend and database status

See [DATABASE_ARCHITECTURE_REVIEW.md](DATABASE_ARCHITECTURE_REVIEW.md) for the PRD-based architecture review and proposed logical entities awaiting Backend Lead approval. The database PRD describes conceptual entities (`citizens`/`users`, `documents`, `schemes`, `applications`, `automation_results`, `reviews`, `audit_logs`) but explicitly leaves final table names and fields to the database teammate. No SQL schema has been invented or added in this frontend update. Coordinate the final schema and API request/response contracts with the backend and database leads before enabling persistence, uploads, scheme submission or officer actions.

The current authentication implementation is in-memory demo/test only. Accounts disappear when the process restarts. `APP_MODE=production` intentionally disables demo authentication until persistent auth is implemented.

## Configuration and deployment

Set `APP_MODE=demo` for local hackathon demonstration. Set distinct, long random `SECRET_KEY` and `JWT_SECRET_KEY` values in the server environment. Never commit `.env` or expose Supabase secret/service keys to browser JavaScript.

Render:
- Build: `pip install -r requirements.txt`
- Start: `gunicorn app:app`

## Prototype safety

- Use fictional names and synthetic records only.
- Do not upload real Aadhaar, PAN, bank, health or other sensitive documents.
- OTP is simulated; no SMS/email provider is connected.
- OCR output is untrusted and does not establish document authenticity.
- Scheme rules and results are illustrative and preliminary, never official decisions.
- Human review must remain available for uncertain or consequential cases.
