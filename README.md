# VerifyOnce – Apply Everywhere

VerifyOnce is a hackathon prototype for a reusable citizen profile and a simplified application workflow. It is not an official government identity or verification service.

## Project structure

```text
VB_VerifyOnce-main/
├── app.py
├── requirements.txt
├── .env.example
├── API_DOCUMENTATION.md
├── BACKEND_STATUS.md
├── rules/
│   └── rules_engine.py
├── services/
│   ├── supabase_client.py
│   ├── document_storage.py
│   └── ocr_service.py
├── templates/
├── static/
├── test_app.py
├── test_ocr.py
└── test_rules.py
```

## Local setup (Windows PowerShell)

```powershell
py -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
python app.py
```

Open `http://127.0.0.1:5000`.

Run backend API tests:

```powershell
python -m pytest -v
```

The OCR and rules prototype scripts can be run separately:

```powershell
python test_ocr.py
python test_rules.py
```

## Configuration

Set `APP_MODE=demo` for local demonstration. Set distinct, long random `SECRET_KEY` and `JWT_SECRET_KEY` values in the server environment. Never commit `.env`, paste secrets into chat, or expose the Supabase secret key to browser JavaScript.

`APP_MODE=production` currently disables the demo in-memory authentication routes. Persistent authentication must be implemented against the finalized database schema before enabling real users.

## Current backend APIs

- `GET /api/health`
- `POST /api/auth/register`
- `POST /api/auth/otp/verify`
- `POST /api/auth/login`
- `GET /api/citizens/me` (Bearer JWT required)
- `GET /api/documents` (Bearer JWT required; pending database integration)
- `GET /api/applications` (Bearer JWT required; pending database and automation integration)

See [API_DOCUMENTATION.md](API_DOCUMENTATION.md) for request and response details. See [BACKEND_STATUS.md](BACKEND_STATUS.md) for completed work, dependencies and limitations.

## Deployment

Render build command: `pip install -r requirements.txt`

Render start command: `gunicorn app:app`

Set environment variables in Render's dashboard, not in source control. Do not deploy with `APP_MODE=demo` for real users. Production authentication is intentionally blocked until Supabase persistence and the agreed schema are integrated.

## Prototype limitations

- Demo accounts and OTP state are held in process memory and disappear on restart.
- OTP is simulated; no SMS/email provider is connected.
- Generated Citizen IDs are demo identifiers only.
- Document and application endpoints are placeholders until the database and automation interfaces are finalized.
- OCR text extraction does not prove document authenticity.
- Every automated eligibility result must remain preliminary and subject to authorized officer review.
- Use fictional test documents only. Do not upload real Aadhaar, PAN, bank, health or other sensitive documents.
