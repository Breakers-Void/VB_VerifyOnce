
# VerifyOnce — Apply Everywhere

> **Verify once. Reuse responsibly. Apply with clarity.**
>
> A citizen-profile and document-assisted application-preparation prototype built for the Homingo Hackathon — Automation Track.

VerifyOnce explores how a person could maintain a reusable profile and use supporting documents to prepare applications for multiple public-service schemes. Its automation prototype combines OCR, candidate-field extraction, validation, and configurable rules to produce an **explainable preliminary result**.

> [!IMPORTANT]
> VerifyOnce is a hackathon prototype, not an official government portal, identity-verification service, or authority for determining scheme eligibility. Automated results are preliminary and require human review. Use fictional data and synthetic documents only.

---

## Table of Contents

- The Problem
- Our Approach
- Features
- Automation Workflow
- Technology Stack
- Project Structure
- Getting Started
- Environment Configuration
- Running the Application
- Running Tests
- API Overview
- Current Implementation Status
- Security and Responsible Use
- Roadmap
- Contributing
- License

## The Problem

Applying for different services can require people to enter similar information and provide supporting documents repeatedly. This can lead to duplicated effort, incomplete forms, inconsistent information, and uncertainty about why an application needs further attention.

## Our Approach

VerifyOnce is designed around a reusable citizen profile and a document-assisted workflow:

1. A citizen creates a profile.
2. The prototype demonstrates contact verification using a simulated OTP.
3. The system creates a demo VerifyOnce Citizen ID.
4. Supporting sample documents can be processed by the automation package.
5. OCR and extraction identify candidate information.
6. Validation marks information as found, missing, invalid, or uncertain.
7. Configured demo rules are evaluated and explained.
8. Incomplete or uncertain cases are marked for human review.

## Features

### Citizen Experience

- Landing page explaining the product and workflow.
- Citizen registration and login screens.
- Demo OTP verification flow.
- Demo VerifyOnce Citizen ID generation.
- Citizen dashboard and profile view.
- Document-centre and application-history interface states.

### Automation Prototype

- Image preprocessing and OCR using Tesseract.
- Candidate field extraction from document text.
- Field normalization and validation.
- Configurable, data-driven scheme rules.
- Rule-by-rule results with explanatory reasons.
- Preliminary outcomes such as `preliminary_eligible`, `not_eligible`, and `needs_review`.
- Explicit handling of missing, invalid, and uncertain values.

### Developer Experience

- Flask application factory.
- JSON API with bearer-token authentication for protected routes.
- Standardized API error responses.
- Basic request throttling and security response headers.
- Pytest test suite for application and automation behavior.

> Some screens and modules are previews or pending integration. See Current Implementation Status.

## Automation Workflow

```text
Sample document / supplied text
              |
              v
       OCR text extraction
              |
              v
      Candidate field extraction
              |
              v
       Normalize and validate
              |
              v
      Configurable scheme rules
              |
              v
    Explainable preliminary result
              |
              v
       Human review required
```

The standalone automation package can be used independently of Flask:

```python
from verifyonce_automation import process_document, process_text

# Process an image or file-like object
result = process_document(
    file_or_image=uploaded_file.stream,
    document_type="Sample Income Certificate",
    scheme_definition=scheme_config,
)

# Or process text when OCR has already been performed
result = process_text(
    raw_text="Name: Sample Citizen\nAnnual Income: 120000",
    document_type="Sample Income Certificate",
    scheme_definition=scheme_config,
)
```

The exact accepted fields and configuration format are documented in `AUTOMATION_HANDOFF.md`, `docs/RULES_CONFIGURATION.md`, and `docs/INTEGRATION_CONTRACT.md`.

## Technology Stack

| Area | Technologies |
|---|---|
| Backend | Python, Flask |
| Authentication prototype | Flask-JWT-Extended, Werkzeug password hashing |
| Automation | Python, Tesseract OCR, pytesseract, Pillow |
| Frontend | HTML, CSS, JavaScript, Jinja templates |
| Database / storage integration | Supabase client (integration work pending) |
| Testing | pytest |
| Deployment configuration | Gunicorn; Render-compatible start command |

## Project Structure

```text
VB_VerifyOnce-main/
├── app.py
├── requirements.txt
├── pyproject.toml
├── .env.example
├── API_DOCUMENTATION.md
├── AUTOMATION_HANDOFF.md
├── BACKEND_STATUS.md
├── DATABASE_ARCHITECTURE_REVIEW.md
├── README-VerifyOnce-Full-PRD.md
├── docs/
│   ├── INTEGRATION_CONTRACT.md
│   └── RULES_CONFIGURATION.md
├── examples/
│   ├── demo_scheme.json
│   └── sample_document.txt
├── rules/
├── services/
│   ├── document_storage.py
│   ├── ocr_service.py
│   └── supabase_client.py
├── static/
│   ├── css/
│   │   └── app.css
│   └── js/
│       └── app.js
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── register.html
│   ├── login.html
│   ├── dashboard.html
│   ├── documents.html
│   ├── schemes.html
│   ├── officer.html
│   └── _workspace_nav.html
├── tests/
└── verifyonce_automation/
    ├── extraction.py
    ├── ocr.py
    ├── pipeline.py
    ├── rules.py
    └── validation.py
```

## Getting Started

### Prerequisites

- Python 3.10 or newer.
- pip.
- Git (optional, for cloning the repository).
- Tesseract OCR installed if you want to run image OCR locally.

### 1. Clone the Repository

```bash
git clone https://github.com/Void-breakers/VB_VerifyOnce.git
cd VB_VerifyOnce
```

If you already downloaded the project, open a terminal in the project root instead.

### 2. Create and Activate a Virtual Environment

**Windows PowerShell**

```powershell
py -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Copy the example file:

**Windows PowerShell**

```powershell
Copy-Item .env.example .env
```

**macOS / Linux**

```bash
cp .env.example .env
```

Open `.env` and set local development values. See Environment Configuration.

### 5. Install Tesseract OCR

The OCR service uses the Tesseract executable. Install Tesseract for your operating system and set `TESSERACT_CMD` in `.env` to its executable path if it is not available on your system PATH.

Example Windows path:

```dotenv
TESSERACT_CMD=C:\Program Files\Tesseract-OCR\tesseract.exe
```

Example Linux path:

```dotenv
TESSERACT_CMD=/usr/bin/tesseract
```

The OCR service currently requests the English language model (`eng`).

## Environment Configuration

The `.env.example` file documents these variables:

| Variable | Purpose |
|---|---|
| `APP_MODE` | `demo`, `test`, or `production` |
| `SECRET_KEY` | Flask application secret; use a long random value |
| `JWT_SECRET_KEY` | Separate secret for signing JWTs |
| `DEMO_OTP` | Simulated OTP used by the demo flow |
| `SUPABASE_URL` | Supabase project URL; integration is pending |
| `SUPABASE_SECRET_KEY` | Server-side Supabase secret; never expose it in frontend code |
| `TESSERACT_CMD` | Optional path to the Tesseract executable |

For local demonstration, use `APP_MODE=demo`. The current in-memory demo authentication is intentionally disabled in `production` mode.

**Never commit your real `.env` file or publish secret keys.**

## Running the Application

From the project root, with the virtual environment activated:

```bash
python app.py
```

Open:

```text
http://127.0.0.1:5000
```

The application uses port `5000` by default. The `PORT` environment variable can override it.

## Running Tests

Run the complete test suite:

```bash
python -m pytest -v
```

The repository also includes standalone prototype checks:

```bash
python test_ocr.py
python test_rules.py
```

OCR tests may require Tesseract to be installed and configured.

## API Overview

The current starter API base URL is:

```text
http://127.0.0.1:5000
```

| Method | Endpoint | Purpose | Authentication |
|---|---|---|---|
| `GET` | `/api/health` | Health check | No |
| `POST` | `/api/auth/register` | Demo registration | No |
| `POST` | `/api/auth/otp/verify` | Verify simulated OTP | No |
| `POST` | `/api/auth/login` | Citizen login | No |
| `GET` | `/api/citizens/me` | Current citizen profile | Bearer token |
| `GET` | `/api/documents` | Document module status | Bearer token |
| `GET` | `/api/applications` | Application module status | Bearer token |

Protected requests use:

```http
Authorization: Bearer <access_token>
```

All API request bodies must use JSON. For request examples, response formats, and error codes, see `API_DOCUMENTATION.md`.

## Current Implementation Status

The repository contains a working prototype, but not every planned product feature is integrated.

| Component | Current Status |
|---|---|
| Flask web application and page routes | Implemented |
| Registration, simulated OTP, and login | Demo/test mode; in-memory only |
| JWT-protected citizen profile endpoint | Implemented for demo accounts |
| OCR and automation package | Standalone prototype included |
| Configurable preliminary rules engine | Included in automation package |
| Documents API and persistence | Pending integration |
| Applications API and persistence | Pending integration |
| Supabase database integration | Not finalized |
| Document upload API | Not exposed by the current Flask app |
| Officer review workspace | Design preview; no complete review authorization or action API |
| Scheme catalogue and submission | Illustrative frontend preview; APIs not finalized |

The demo authentication data is lost when the Flask process restarts. The current OCR and rules modules are not yet wired into Flask API routes. Supabase helper code does not mean that persistent user, document, or application workflows are complete.

For implementation handoff details, see `BACKEND_STATUS.md`, `AUTOMATION_HANDOFF.md`, and `DATABASE_ARCHITECTURE_REVIEW.md`.

## Security and Responsible Use

- Use fictional names, sample records, and synthetic documents only.
- Do not upload real Aadhaar, PAN, bank, health, or other sensitive personal documents.
- OTP verification is simulated; no SMS or email provider is connected.
- Demo accounts are stored in memory and are not suitable for real users.
- OCR extracts candidate text; it does not prove that a document is genuine.
- Preliminary rules results are not official eligibility decisions.
- Human review must remain available for uncertain or consequential cases.
- Do not deploy the demo authentication flow as a production identity system.
- Keep server secrets out of source control and browser JavaScript.
- Production deployment requires persistent authentication, finalized database/API contracts, authorization checks, secure document handling, and production-grade rate limiting.

## Roadmap

The following are potential next steps, subject to team decisions and integration contracts:

- Finalize and approve the database schema.
- Integrate persistent authentication and account storage.
- Connect document metadata and private storage to authenticated APIs.
- Integrate the automation pipeline with the backend.
- Finalize scheme catalogue and application APIs.
- Implement backend-enforced officer roles and review actions.
- Add audit logging and production-grade shared rate limiting.
- Complete end-to-end testing of the citizen-to-review workflow.

## Contributing

Contributions and feedback are welcome. Before implementing a cross-module feature, coordinate the API contract and data ownership with the relevant team members. Avoid inventing database tables or API fields before the team has agreed on the integration design.

Suggested contribution workflow:

1. Create a focused branch.
2. Make a small, clearly scoped change.
3. Run the relevant tests.
4. Update documentation when behavior or API contracts change.
5. Open a pull request describing the change and test results.

## License

No license file was present in the supplied project archive. Add a `LICENSE` file before describing the project as open source or specifying reuse permissions.
