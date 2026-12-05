# VerifyOnce — Apply Everywhere

> **A reusable citizen profile and document-assisted application platform**
>
> Homingo Hackathon · Automation Track · Project documentation / PRD

**Project status:** Hackathon prototype in development  
**Primary stack:** Python, Flask, Supabase (PostgreSQL + Storage), JavaScript, HTML, CSS  
**Repository:** `Void-breakers/VB_VerifyOnce`

---

## Table of Contents

1. [Project Summary](#1-project-summary)
2. [Problem Statement](#2-problem-statement)
3. [Vision and Goals](#3-vision-and-goals)
4. [Proposed Solution](#4-proposed-solution)
5. [Target Users and Roles](#5-target-users-and-roles)
6. [Core Features and Requirements](#6-core-features-and-requirements)
7. [End-to-End User Journey](#7-end-to-end-user-journey)
8. [Automation Workflow](#8-automation-workflow)
9. [System Architecture](#9-system-architecture)
10. [Technology Stack](#10-technology-stack)
11. [Data and Database Requirements](#11-data-and-database-requirements)
12. [API Requirements](#12-api-requirements)
13. [Security, Privacy and Responsible Use](#13-security-privacy-and-responsible-use)
14. [User Interface Requirements](#14-user-interface-requirements)
15. [Team Responsibilities](#15-team-responsibilities)
16. [Development Status](#16-development-status)
17. [Testing and Acceptance Criteria](#17-testing-and-acceptance-criteria)
18. [Deployment and Configuration](#18-deployment-and-configuration)
19. [Limitations and Future Scope](#19-limitations-and-future-scope)
20. [Local Setup](#20-local-setup)
21. [Project Structure](#21-project-structure)

---

## 1. Project Summary

VerifyOnce — Apply Everywhere is a hackathon prototype designed to demonstrate how a citizen could maintain one reusable profile and use it to prepare applications for multiple public-service schemes or services.

Instead of repeatedly entering the same information, a citizen creates a profile once, verifies access through a demo OTP flow, and receives a unique VerifyOnce Citizen ID. The citizen can then provide sample supporting documents. An automation pipeline extracts candidate information, checks data completeness, and evaluates configured demo rules. The platform presents an explainable **preliminary** result and routes uncertain cases for human review.

VerifyOnce aims to demonstrate a simpler, more consistent and transparent application-preparation experience. It is not an official government portal and does not make legally binding decisions.

### Product at a glance

| Area | Description |
|---|---|
| Product | VerifyOnce — Apply Everywhere |
| Primary audience | Citizens applying for multiple services or schemes |
| Secondary audience | Authorized officers/reviewers |
| Core concept | Reusable profile + document-assisted application |
| Unique identifier | VerifyOnce Citizen ID (demo identifier) |
| Automation | OCR, field extraction, validation and configurable rules |
| Data platform | Supabase PostgreSQL and private Supabase Storage |
| Backend | Flask / Python |
| Deployment target | Render (team deployment environment) |
| Prototype mode | Demo data and simulated verification |

## 2. Problem Statement

People applying for different services or schemes may need to enter similar personal information and provide supporting documents repeatedly. This can create avoidable effort and inconsistent records.

Common challenges the project is intended to explore:

- Re-entering similar profile information across separate applications.
- Uploading the same supporting information multiple times.
- Missing or inconsistent fields in application forms.
- Difficulty understanding why an application may need more information.
- Limited visibility into the preliminary checks performed on submitted information.
- Manual review effort for repetitive checks.

VerifyOnce explores a reusable profile and a document-assisted workflow to reduce repeated data entry and make preliminary checks easier to understand.

## 3. Vision and Goals

### Vision

**Verify once. Reuse responsibly. Apply with clarity.**

### Primary goals

1. Create a reusable citizen profile for the prototype.
2. Provide a unique demo Citizen ID after successful demo verification.
3. Allow citizens to submit fictional/sample supporting documents.
4. Extract candidate information from supported documents using OCR.
5. Identify missing, invalid or uncertain information rather than silently guessing.
6. Evaluate demo scheme criteria through a configurable rules engine.
7. Explain preliminary outcomes through reasons and rule-level results.
8. Provide an officer/reviewer workflow for cases requiring human attention.
9. Maintain an auditable record of application and review events in the planned data model.
10. Demonstrate a modular architecture that can be extended beyond the hackathon.

### Success measures for the prototype

- A demo user can register, verify a simulated OTP and access a profile.
- A sample document can pass through the local automation pipeline.
- The system can show extracted fields and flag incomplete or uncertain data.
- A configured demo scheme can return an explainable preliminary outcome.
- The frontend can display the outcome and its reasons.
- A reviewer can inspect a case in the intended review workflow.
- Automated tests run successfully without requiring real government services or real identity documents.

## 4. Proposed Solution

VerifyOnce combines four major capabilities:

### 4.1 Reusable citizen profile

A citizen enters basic profile information once. After the demo verification step, the platform generates a unique VerifyOnce Citizen ID. The profile is intended to be reused when preparing multiple demo applications.

### 4.2 Document-assisted information capture

A citizen can submit a supported sample document. OCR extracts text, and the automation layer identifies candidate fields. Extracted information is treated as unverified input until reviewed or validated through the prototype's defined checks.

### 4.3 Configurable preliminary rules evaluation

A rules engine compares available, validated profile information against a configured demo scheme definition. It returns a preliminary status, rule-level results, missing information and explanations.

### 4.4 Human review and auditability

Uncertain, incomplete or flagged cases are made available for officer/reviewer attention. Automated results are not final decisions. The intended system records relevant actions and status changes for traceability.

## 5. Target Users and Roles

### 5.1 Citizen

A citizen using the platform to create a profile and prepare applications.

Expected capabilities:
- Register and verify using the demo OTP flow.
- Log in and access their own dashboard.
- View their VerifyOnce Citizen ID and profile.
- Submit supported sample documents.
- View extracted information and missing-field warnings.
- Start or view demo applications.
- See preliminary outcomes and explanations.
- View application history and status where implemented.

### 5.2 Officer / Reviewer

An authorized reviewer who inspects applications flagged for review.

Intended capabilities:
- Access assigned or permitted review cases.
- View submitted application information and document references.
- Inspect OCR-extracted fields, warnings and rule results.
- Record a review outcome or request clarification, subject to the implemented workflow.
- Add a review note and preserve an audit event.

### 5.3 Administrator

A controlled role for managing prototype configuration.

Potential capabilities:
- Manage demo scheme definitions and rules.
- View system-level application information according to permissions.
- Manage reviewer access.
- Inspect audit records.

Role-specific functionality must be enforced by the backend, not merely hidden in the frontend.

## 6. Core Features and Requirements

### 6.1 Registration and demo verification

**Purpose:** Create a citizen account and demonstrate a verification-first registration flow.

Functional requirements:
- Accept required registration fields such as name, email, mobile number and password.
- Validate required fields and reject malformed input.
- Store passwords as secure password hashes, never as plaintext.
- Generate or issue a simulated OTP in demo mode.
- Verify the OTP before marking the account as verified.
- Generate a unique demo Citizen ID after successful verification.
- Prevent duplicate accounts according to the agreed database constraints.
- Return a session/authentication token after successful verification.

**Prototype note:** The current local prototype uses an in-memory data store and a demo OTP. This is not suitable for production and must be replaced or connected to persistent storage for the integrated deployment.

### 6.2 Login and authentication

Functional requirements:
- Support login using the configured email/mobile identifier and password.
- Verify the password hash.
- Issue a signed JWT after successful authentication.
- Protect private API routes.
- Validate token expiry and reject invalid or expired tokens.
- Never expose signing secrets to browser code or commit them to the repository.

### 6.3 Citizen profile and Citizen ID

Functional requirements:
- Give each verified demo citizen a unique, non-guessable internal identifier.
- Display the human-readable VerifyOnce Citizen ID.
- Allow an authenticated citizen to retrieve their own profile.
- Restrict profile access to the owner or an authorized role.
- Keep profile data separate from individual application records so it can be reused.

### 6.4 Document submission and storage

Functional requirements:
- Accept only explicitly supported file types.
- Enforce upload size limits and validate file content, not just filename extensions.
- Associate each uploaded document with the authenticated citizen and relevant application.
- Store files in a private Supabase Storage bucket.
- Store a storage path and metadata in PostgreSQL rather than making private documents publicly accessible.
- Restrict document access through backend authorization.
- Handle upload failures and invalid files safely.

Planned storage bucket: `citizen-documents` (private).

### 6.5 OCR and field extraction

Functional requirements:
- Extract text from supported sample documents.
- Preserve raw OCR text separately from parsed fields.
- Extract only the agreed fields for the demo.
- Record whether each field is found, missing, invalid or uncertain.
- Avoid fabricating missing values.
- Return warnings when the source is unclear or extraction is unreliable.
- Keep OCR and extraction independent from Flask route code.

Initial local prototype: Tesseract OCR. The automation teammate owns the completed pipeline and its final interface.

### 6.6 Scheme selection and rules evaluation

Functional requirements:
- Represent each demo scheme with a structured definition.
- Keep scheme criteria configurable rather than embedded in frontend code.
- Evaluate only available and valid values.
- Return rule-by-rule results and explanations.
- Distinguish a clear rule failure from missing or uncertain data.
- Handle invalid scheme definitions and unsupported operators safely.

Suggested preliminary statuses:

| Status | Meaning |
|---|---|
| `preliminary_eligible` | All required configured checks passed using available data |
| `not_eligible` | At least one clear, valid rule failed |
| `needs_review` | Required data is missing, invalid, uncertain or needs human assessment |

Every status is preliminary. The prototype must communicate that an authorized human review is still required.

### 6.7 Applications and history

Functional requirements:
- Allow an authenticated citizen to create or view a demo application.
- Link an application to the citizen, selected scheme and relevant document records.
- Track application status and timestamps.
- Keep previous decision/review events for traceability rather than silently overwriting history.
- Show application history to the owning citizen, subject to permissions.

### 6.8 Officer review

Intended requirements:
- Identify cases requiring review.
- Show submitted data, extracted fields, warnings and rule explanations.
- Allow an authorized reviewer to record a review action.
- Record reviewer identity, timestamp, action and note.
- Keep automated preliminary results distinct from human review outcomes.

The exact review statuses and database fields must be finalized with the database and frontend teammates.

## 7. End-to-End User Journey

### Citizen journey

1. Citizen opens VerifyOnce.
2. Citizen creates an account using the registration form.
3. Citizen completes the simulated OTP verification.
4. System generates a unique demo Citizen ID.
5. Citizen logs in and opens the dashboard.
6. Citizen reviews their reusable profile.
7. Citizen chooses a demo scheme or application.
8. Citizen submits a fictional/sample supporting document.
9. System stores the document privately and creates its metadata record.
10. Automation extracts candidate text and fields.
11. Validation identifies missing, invalid or uncertain information.
12. Rules engine evaluates the configured demo scheme.
13. System displays the preliminary result, reasons and any required clarification.
14. If review is required, the case is made available to an authorized reviewer.
15. Citizen can view the application status and history.

### Officer journey

1. Authorized officer signs in.
2. Officer opens the permitted review queue.
3. Officer selects a case.
4. Officer inspects profile information, document references, extracted fields, warnings and rule results.
5. Officer records the configured review action and note.
6. System records the review event and updates the application status according to the approved workflow.

## 8. Automation Workflow

The automation pipeline is owned by the automation teammate and should be reusable Python logic, independent of Flask and Supabase.

```text
Sample Document
      |
      v
File Type / Readability Checks
      |
      v
OCR Text Extraction
      |
      v
Candidate Field Extraction
      |
      v
Normalization and Validation
      |
      v
Missing / Invalid / Uncertain Field Detection
      |
      v
Configured Scheme Rules Engine
      |
      v
Preliminary Status + Reasons + Rule Results
      |
      v
Human Review Where Required
```

### Automation requirements

- OCR output is untrusted and is not proof of authenticity.
- Do not infer values that are not present.
- Uncertain values must be flagged.
- Rule results must be explainable.
- Unknown operators or malformed rules must fail safely.
- The automation layer must not directly make final legal/government decisions.
- Automation tests should use synthetic data and should not require Supabase credentials.

### Suggested automation response

```json
{
  "status": "needs_review",
  "requires_officer_review": true,
  "extracted_fields": {
    "full_name": {
      "value": "Rahul Sharma",
      "status": "found"
    },
    "annual_income": {
      "value": 150000,
      "status": "found"
    },
    "state": {
      "value": "Delhi",
      "status": "found"
    }
  },
  "missing_fields": [],
  "warnings": [
    "OCR output has not been independently verified."
  ],
  "rule_results": [],
  "reasons": [
    "This is a preliminary result based on sample data."
  ]
}
```

This is an illustrative contract. The final field names and response format must be agreed by the automation and backend teammates.

## 9. System Architecture

### High-level architecture

```text
                 CITIZEN / OFFICER
                         |
                         v
                Web Frontend (HTML/CSS/JS)
                         |
                         v
                   Flask Backend
              /          |          \
             /           |           \
        Auth/JWT     Application     API
             |        Services        |
             |           |            |
             v           v            v
        Supabase     Automation    Authorization
        PostgreSQL   Pipeline      and Validation
             |       /       \
             |      v         v
             |     OCR     Rules Engine
             |      \         /
             |       v       v
             |   Preliminary Result
             |
             v
      Supabase Storage
       (private bucket)
```

### Architectural responsibilities

- **Frontend:** Collects user input and displays application/profile/review information. It must not contain secret keys or perform trusted authorization.
- **Flask backend:** Owns authentication, authorization, API routes, request validation, orchestration and persistence.
- **Automation module:** Owns OCR, extraction, normalization, validation and preliminary rules evaluation.
- **Supabase PostgreSQL:** Persistent structured records, relationships and application/review metadata.
- **Supabase Storage:** Private storage for uploaded sample documents.
- **Render:** Planned hosting environment for the Flask application.

## 10. Technology Stack

| Layer | Technology | Responsibility |
|---|---|---|
| Frontend | HTML, CSS, JavaScript | Citizen and reviewer interface |
| Backend | Python, Flask | APIs and application logic |
| Authentication | Flask-JWT-Extended | JWT-based API authentication |
| Password security | Werkzeug password hashing | Password hash and verification |
| Database | Supabase PostgreSQL | Persistent application data |
| File storage | Supabase Storage | Private document storage |
| OCR | Tesseract / pytesseract (prototype) | Text extraction |
| Image processing | Pillow | Image preparation |
| Rules engine | Python | Configurable preliminary evaluation |
| Testing | pytest | Automated tests |
| Environment | python-dotenv | Local environment configuration |
| Deployment | Render / Gunicorn | Hosted Flask application |

Dependencies are maintained in `requirements.txt`. The final dependency list should be reviewed and pinned appropriately before release.

## 11. Data and Database Requirements

The database teammate owns the final schema. The following is a conceptual data model, not a claim that all tables have already been created.

### Suggested entities

| Entity | Purpose |
|---|---|
| `citizens` / `users` | Account and citizen profile |
| `documents` | Document metadata and private storage path |
| `schemes` | Configurable demo scheme definitions |
| `applications` | Citizen's application to a scheme |
| `automation_results` | OCR/extraction/rules output |
| `reviews` | Human review actions and notes |
| `audit_logs` | Traceable events and status changes |

### Data design principles

- Use stable primary keys (UUIDs are recommended).
- Use foreign keys to enforce relationships.
- Use timestamps for creation and updates.
- Use constraints and indexes for important identifiers and lookup fields.
- Use JSONB only where flexible structured output is appropriate.
- Keep document bytes in private object storage, not in database rows.
- Store storage paths and metadata in the database.
- Do not store plaintext passwords, OTPs or secret keys.
- Restrict access based on the authenticated user and role.
- Preserve decision/review history for auditability.
- Do not assume the conceptual table names match the teammate's final schema; backend integration must follow the delivered schema.

### Required database handoff

The database teammate should provide:
- Final SQL schema/migrations.
- Table and column documentation.
- Relationship/ER diagram.
- Required indexes and constraints.
- Supabase Storage bucket setup instructions.
- Safe demo seed data.
- Backend integration notes and example queries.

## 12. API Requirements

The Flask backend exposes JSON APIs. The current starter application includes some of the routes below; others are planned and should not be considered implemented until verified in the repository.

### Existing starter API routes

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/api/health` | Health check |
| `POST` | `/api/auth/register` | Register a demo account |
| `POST` | `/api/auth/otp/verify` | Verify simulated OTP |
| `POST` | `/api/auth/login` | Authenticate user |
| `GET` | `/api/citizens/me` | Retrieve current citizen profile |
| `GET` | `/api/documents` | Document endpoint placeholder |
| `GET` | `/api/applications` | Application endpoint placeholder |

The actual behavior and persistence of these routes depend on the current code and integration state.

### Planned API capabilities

Potential endpoints to finalize during implementation:

| Method | Proposed endpoint | Purpose |
|---|---|---|
| `GET` | `/api/schemes` | List available demo schemes |
| `POST` | `/api/documents` | Upload a document |
| `GET` | `/api/documents/<id>` | Retrieve authorized document metadata |
| `POST` | `/api/applications` | Create a demo application |
| `GET` | `/api/applications/<id>` | Retrieve an authorized application |
| `GET` | `/api/applications/<id>/result` | Retrieve preliminary automation result |
| `GET` | `/api/officer/reviews` | List permitted review cases |
| `POST` | `/api/officer/reviews/<id>` | Record a review action |

These are proposed routes, not a finalized API contract. The backend teammate should document request/response schemas, authentication requirements, validation errors and status codes before frontend integration.

### API conventions

- Use JSON for structured request and response bodies.
- Use appropriate HTTP status codes.
- Return consistent error objects.
- Validate all client input on the server.
- Require authentication for private endpoints.
- Enforce record ownership and role permissions on every protected resource.
- Do not expose internal stack traces or secret values to clients.

## 13. Security, Privacy and Responsible Use

VerifyOnce is a prototype involving identity-like and application information, so privacy and security must be considered from the beginning.

### Mandatory prototype safeguards

- Use fictional names and synthetic records.
- Do not upload real Aadhaar, PAN, bank, passport or other sensitive identity documents.
- Do not connect to real government databases or APIs.
- Keep Supabase secret/service keys on the server only.
- Never commit `.env` files or credentials.
- Use a private Storage bucket.
- Verify the authenticated user's ownership before document or application access.
- Validate file type, size and content.
- Hash passwords using a suitable password-hashing function.
- Use JWT expiry and secure signing secrets.
- Avoid logging passwords, OTPs, tokens or sensitive document contents.
- Keep reviewer/admin actions protected by server-side role checks.
- Treat OCR output as untrusted and potentially inaccurate.
- Clearly label all automated results as preliminary.
- Require human review for uncertain or consequential outcomes.

### Important limitations

A successful OCR extraction does not establish that a document is genuine. A rule engine only evaluates the data and rules supplied to it. Neither component independently verifies a citizen's legal identity or determines an official entitlement.

## 14. User Interface Requirements

### Citizen-facing screens

1. **Landing page:** Explain VerifyOnce and its purpose.
2. **Registration:** Collect required registration information.
3. **OTP verification:** Demonstrate the simulated verification process.
4. **Login:** Authenticate an existing demo user.
5. **Dashboard:** Display Citizen ID, profile summary, applications and status.
6. **Document submission:** Explain accepted sample file types and show upload status.
7. **Automation result:** Display extracted fields, warnings, missing information, preliminary status and reasons.
8. **Application history:** Show previous demo applications and their status.

### Officer-facing screens

1. **Officer login/access:** Restricted access.
2. **Review queue:** List cases requiring review.
3. **Case details:** Display submitted information, document metadata, extracted fields and rule results.
4. **Review action:** Record the allowed review outcome and note.
5. **Audit/history:** Show relevant case events where implemented.

### UI principles

- Clear, professional and accessible layout.
- Responsive behavior for desktop and mobile.
- Consistent status labels and error messages.
- Clear distinction between automated preliminary status and human review outcome.
- Never communicate a preliminary result as an official approval or rejection.

## 15. Team Responsibilities

| Role | Ownership | Expected output |
|---|---|---|
| Backend / Team Lead | Flask APIs, JWT authentication, authorization, service integration, Supabase connection and deployment coordination | Working backend and documented API contract |
| Automation | OCR, field extraction, normalization, validation, rules engine and automation tests | Reusable Python automation module and handoff README |
| Database | PostgreSQL schema, relationships, constraints, indexes, Storage setup and seed data | SQL schema, ER diagram and integration documentation |
| Frontend | Citizen UI, officer UI, API integration and responsive design | Working screens connected to backend APIs |

### Integration rule

Each teammate should own their module but agree on shared interfaces before integration. Avoid duplicate implementations, conflicting schema assumptions and uncoordinated changes to shared files.

## 16. Development Status

This section is a snapshot of the known project state when this README was prepared. Update it as the team completes and verifies each milestone.

### Backend / repository

- [x] Flask starter application exists.
- [x] Registration, simulated OTP verification and login routes exist in the starter application.
- [x] JWT-protected starter profile and placeholder routes exist.
- [x] Supabase client helper has been created.
- [x] Document storage helper has been created.
- [x] OCR prototype has been created.
- [x] Initial rules engine prototype has been created.
- [x] Python compilation check passed for `app.py`, `services` and `rules` on 4 December 2026.
- [ ] Convert standalone prototype scripts into meaningful pytest tests.
- [ ] Confirm all tests are discovered and pass.
- [ ] Integrate automation pipeline into Flask after automation teammate's handoff.
- [ ] Complete Supabase schema integration after database teammate's handoff.
- [ ] Add secure document upload route and ownership/file validation.
- [ ] Verify persistent registration, login, profile and application flows.
- [ ] Complete end-to-end integration tests.
- [ ] Verify deployed environment and production-like configuration.

### Team modules

- [ ] Automation teammate's completed pipeline and final response contract.
- [ ] Database teammate's finalized schema and setup documentation.
- [ ] Frontend integration with agreed API contract.
- [ ] Officer review workflow.
- [ ] Final demo walkthrough and acceptance testing.

**Status note:** A helper file or prototype being present does not mean the feature is fully integrated, secure or production-ready. Check off items only after testing the complete behavior.

## 17. Testing and Acceptance Criteria

### Backend tests

- Registration rejects invalid or incomplete input.
- Duplicate account handling follows database constraints.
- OTP verification succeeds only for the correct demo OTP.
- Citizen ID is generated only after successful verification.
- Login rejects invalid credentials.
- JWT-protected endpoints reject missing, invalid and expired tokens.
- A citizen cannot access another citizen's records.
- Upload validation rejects unsupported or oversized files.
- Storage failures are handled safely.

### Automation tests

- OCR extracts text from a clear synthetic sample.
- Invalid/unreadable documents return a documented error.
- Field extraction identifies expected fields.
- Missing values are marked missing rather than invented.
- Ambiguous values are flagged for review.
- Rules engine handles pass, fail and missing-data cases.
- Unknown operators and malformed rule definitions fail safely.
- Every result is marked preliminary and requires officer review.

### Database and integration tests

- Required tables and relationships exist.
- Constraints prevent invalid or duplicate records where appropriate.
- Storage bucket is private.
- Document metadata points to the correct storage object.
- Application and review records are linked correctly.
- Audit events are preserved.
- The application can operate in demo mode without live government integrations.

### Final acceptance criteria

The prototype is ready for a hackathon demonstration when a fictional citizen can register, verify, access a reusable profile, submit a synthetic sample document, receive an explainable preliminary result, and see the case routed for human review where needed. The core flow must be testable, and the team must be able to explain the system's limitations and security boundaries.

## 18. Deployment and Configuration

The project is intended to run as a Flask application and may be deployed to Render.

Typical Render configuration:

| Setting | Value |
|---|---|
| Build command | `pip install -r requirements.txt` |
| Start command | `gunicorn app:app` |
| Root directory | Repository root, if `app.py` is at the root |

### Environment variables

Example local `.env` configuration:

```env
SECRET_KEY=replace_with_a_long_random_secret
JWT_SECRET_KEY=replace_with_a_different_long_random_secret
APP_MODE=demo
DEMO_OTP=123456

SUPABASE_URL=
SUPABASE_SECRET_KEY=

TESSERACT_CMD=
```

Notes:
- `.env` must remain untracked and must never be committed.
- `.env.example` should contain placeholders only.
- Configure deployment secrets in the hosting provider's environment settings.
- `SUPABASE_SECRET_KEY` is a server-side secret. Never place it in frontend JavaScript or public repositories.
- `TESSERACT_CMD` is optional if Tesseract is available through the runtime PATH; otherwise configure the executable path for the deployment environment.
- A Windows-specific local Tesseract path will not automatically work on a Linux hosting environment. The deployment image/runtime must install and configure the OCR engine separately.
- Do not switch from demo mode until persistent database integration and the required security checks have been tested.

## 19. Limitations and Future Scope

### Current prototype limitations

- OTP is simulated; no real SMS/email verification provider is connected.
- No real government API or identity verification integration is included.
- OCR accuracy depends on image quality, document layout and language.
- OCR output can contain errors and requires validation/review.
- Scheme rules are demo configurations, not official eligibility policies.
- A preliminary rules result is not an official decision.
- Persistence and integrated workflows depend on completion of the database and backend integration.
- The current starter app's in-memory demo data is not persistent across restarts.

### Possible future enhancements

- Support more document formats and languages.
- Improve extraction with document-specific templates and confidence/uncertainty handling.
- Add secure, consent-based profile reuse across more application types.
- Add configurable scheme management for authorized administrators.
- Add reviewer assignment, clarification requests and notifications.
- Add stronger audit reporting and application analytics.
- Add accessibility and multilingual UI support.
- Integrate trusted external verification providers only where legally authorized and technically available.
- Conduct security, privacy and usability reviews before any real-world deployment.

## 20. Local Setup

### Requirements

- Python 3.11+ recommended; the current development environment has used Python 3.13.
- Git.
- Tesseract OCR installed locally for the OCR prototype.
- Supabase project credentials only when testing Supabase integration.

### Windows PowerShell

Clone the repository:

```powershell
git clone https://github.com/Void-breakers/VB_VerifyOnce.git
cd VB_VerifyOnce
```

Create and activate a virtual environment:

```powershell
py -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Create your local environment file:

```powershell
Copy-Item .env.example .env
```

Edit `.env` locally with the required development values. Do not share or commit secrets.

Run the application:

```powershell
python app.py
```

Run compilation checks:

```powershell
python -m compileall app.py services rules
```

Run automated tests:

```powershell
python -m pytest -v
```

Run the local health check in a browser:

```text
http://127.0.0.1:5000/api/health
```

If pytest reports `collected 0 items`, the test scripts have not yet been written as discoverable pytest tests. Test files should be named `test_*.py` and contain test functions named `test_*`.

## 21. Project Structure

The current repository has a compact structure:

```text
VerifyOnce/
│   app.py
│   requirements.txt
│   .env.example
│   .gitignore
│   README.md
│   test_ocr.py
│   test_rules.py
│
├── rules/
│   ├── __init__.py
│   └── rules_engine.py
│
├── services/
│   ├── __init__.py
│   ├── supabase_client.py
│   ├── document_storage.py
│   └── ocr_service.py
│
├── templates/
│   ├── index.html
│   ├── register.html
│   ├── login.html
│   └── dashboard.html
│
└── static/
    ├── css/
    │   └── app.css
    └── js/
        └── app.js
```

The structure may evolve as the team completes integration. Keep modules readable and avoid unnecessary folder nesting.

---

## Project Principles

1. **One reusable profile:** Reduce repeated data entry in the prototype.
2. **Privacy first:** Use synthetic data and private storage.
3. **Automation with explanation:** Show what was extracted and why a rule passed or failed.
4. **No invented information:** Missing or uncertain data must be identified.
5. **Human oversight:** Automated outcomes are preliminary, never final government decisions.
6. **Modular engineering:** Keep frontend, backend, database and automation responsibilities clear.
7. **Test before integration:** Agree on contracts and verify each module before connecting the complete workflow.

---

**VerifyOnce — Apply Everywhere**  
*Verify once. Reuse responsibly. Apply with clarity.*
