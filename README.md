# VerifyOnce – Clean Flask Starter

A simplified, readable project layout for the VerifyOnce hackathon prototype.

## Project structure

```text
VerifyOnce-Clean-Structure/
├── app.py                 # All Flask routes, demo auth and temporary data store
├── requirements.txt
├── .env.example
├── .gitignore
├── templates/             # HTML pages rendered by Flask
│   ├── index.html
│   ├── register.html
│   ├── login.html
│   └── dashboard.html
└── static/
    ├── css/app.css
    └── js/app.js
```

There are no separate `backend/` and `frontend/` directories. Flask's `templates/` and `static/` folders are the only supporting folders needed by this layout.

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

Demo OTP defaults to `123456`. You can change it in your local `.env` file. The demo store is in memory and resets when the server restarts.

## Render deployment

- **Root Directory:** repository root (leave blank if this ZIP's contents are at the repository root)
- **Build Command:** `pip install -r requirements.txt`
- **Start Command:** `gunicorn app:app`

Set `APP_MODE=demo`, `SECRET_KEY`, and `JWT_SECRET_KEY` in Render's Environment settings. Use long, random, separate values for both secrets. Do not commit `.env` or expose secret values in frontend code.

## API endpoints

- `GET /api/health`
- `POST /api/auth/register`
- `POST /api/auth/otp/verify`
- `POST /api/auth/login`
- `GET /api/citizens/me` (JWT required)
- `GET /api/documents` (JWT required; placeholder)
- `GET /api/applications` (JWT required; placeholder)

## Important prototype limitations

- This is a hackathon demo, not an official government identity service.
- OTP is simulated; no SMS is sent and no real identity verification occurs.
- Citizen IDs are demo identifiers only.
- User data is held in temporary in-memory dictionaries and is lost when the process restarts. Supabase is not connected in this starter.
- Use fictional test data only. Do not upload real Aadhaar, PAN, bank, health, or other sensitive documents.
- The Supabase environment placeholders are included for later integration after the database schema is finalized.
