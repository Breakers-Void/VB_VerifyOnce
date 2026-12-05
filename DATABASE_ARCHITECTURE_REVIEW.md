# VerifyOnce database architecture review

**Status: review proposal only — no SQL migrations generated.**

This review is based on `README-VerifyOnce-Full-PRD.md` supplied with the project. The PRD explicitly describes its data model as conceptual and says the final table names must be agreed with the backend teammate. The current `BACKEND_STATUS.md` also says not to invent table names or database contracts. Therefore this document records a proposed logical model and the decisions required before schema SQL is approved.

## 1. PRD requirements that affect the schema

The database must support:

- A reusable citizen profile kept separate from individual applications.
- Unique, non-guessable internal identifiers and a human-readable demo Citizen ID.
- Verified account registration, while never storing plaintext passwords or OTPs.
- Private document objects in Supabase Storage, with PostgreSQL storing metadata and storage paths only.
- OCR raw text kept separate from parsed candidate fields and their found/missing/invalid/uncertain state.
- Configurable schemes and rules, with explainable rule-by-rule preliminary results.
- Applications linked to the citizen, scheme and relevant documents.
- Separate preliminary automation outcomes and human review outcomes.
- Review identity, action, timestamp and note.
- Append-only audit/history records for important status changes.
- Owner- and role-based authorization enforced by Flask/backend policies.

## 2. Architecture issues to resolve before SQL

1. **`users` versus `citizens`:** the PRD lists `citizens / users` as alternatives. The backend currently models an account and citizen attributes in one in-memory user object. Decide whether `users` is the authentication principal and `citizen_profiles` stores reusable profile fields, or whether a single `citizens` table owns both. Do not create both without a clear ownership boundary.
2. **Profile scope:** profile fields must not be copied into each application as the source of truth. If an application needs a point-in-time snapshot, define that as an explicit immutable snapshot with consent/version semantics.
3. **OTP lifecycle:** the database must not store plaintext OTP values. Decide whether OTP state is hashed and persisted, how expiry/attempt limits are enforced, and whether demo OTP behavior remains memory-only.
4. **Document relationship:** one document may be reusable across applications, or may be attached to one application only. This affects whether a join table is needed and how consent/reuse is recorded.
5. **Automation versioning:** retain the pipeline/rules version and result payload for reproducibility. Avoid overwriting previous evaluations.
6. **Review versus automation status:** keep machine-generated preliminary status separate from human review action/outcome. A reviewer action should create a review-history record and an audit event.
7. **Audit integrity:** decide which events are append-only, who can read them, and whether update/delete is prohibited through application permissions or database policy.
8. **Storage consistency:** define a safe upload sequence and cleanup behavior if Storage upload succeeds but metadata insertion fails, or vice versa.
9. **Role enforcement:** officer/admin access must be checked server-side. Hiding UI controls is not authorization.
10. **Supabase access model:** decide whether Flask uses a server-side service credential and performs ownership checks, or whether user-scoped Supabase access/RLS is used. Never expose service credentials in browser code.

## 3. Proposed logical entities (for review)

The following is a logical proposal, not an approved physical schema:

| Logical entity | Responsibility | Key relationships |
|---|---|---|
| Account / user | Login identity, password hash, verification state, role and account status | One-to-one or one-to-one optional reusable citizen profile |
| Citizen profile | Reusable citizen attributes and public demo Citizen ID | Belongs to account |
| OTP challenge | Hashed challenge, expiry, attempts and consumed timestamp | Belongs to account |
| Document | Private Storage object path, original filename, detected MIME type, size, checksum and processing state | Belongs to citizen; may link to applications |
| Scheme | Demo scheme metadata, publication/active state and version | Has many rules and applications |
| Scheme rule | Configurable criterion/operator/value and explanation metadata | Belongs to scheme version |
| Application | Citizen, scheme, reference, status and lifecycle timestamps | Belongs to citizen and scheme |
| Application-document link | Explicit association between an application and reusable document | Joins application and document |
| Automation run/result | OCR/extraction/rules output, pipeline version, preliminary status and timestamps | Belongs to application; may reference documents |
| Extracted field | Candidate value, field status, confidence/uncertainty and source reference | Belongs to automation run |
| Rule evaluation | Rule-level pass/fail/missing/uncertain result and explanation | Belongs to automation run and scheme rule |
| Review | Reviewer, action/outcome, note and timestamp | Belongs to application; separate from automation result |
| Audit event | Actor, event type, target, timestamp and safe metadata | References affected record and actor |

## 4. Relationships and cardinalities to confirm

- Account → citizen profile: one-to-one is recommended for the prototype.
- Citizen profile → documents: one-to-many.
- Citizen profile → applications: one-to-many.
- Scheme → scheme rules: one-to-many, with scheme/rule versioning.
- Scheme → applications: one-to-many.
- Application ↔ documents: many-to-many through an explicit association if reuse is allowed.
- Application → automation runs: one-to-many to preserve reruns and prior outcomes.
- Automation run → extracted fields/rule evaluations: one-to-many.
- Application → reviews: one-to-many to preserve review history.
- Actor/account → audit events: one-to-many.

## 5. Constraints and indexes to plan

- UUID primary keys for internal records.
- Unique normalized email and mobile constraints, with agreed nullability.
- Unique human-readable demo Citizen ID.
- Foreign keys for every ownership and parent-child relationship.
- Check constraints for enumerated states and non-negative file sizes/attempt counts.
- Indexes on foreign keys, normalized login identifiers, application reference, citizen/application status and created timestamps.
- Unique constraint preventing duplicate application-document links.
- Explicit `created_at` and `updated_at` policy; `updated_at` trigger if the team chooses database-managed updates.
- JSONB only for versioned, flexible OCR/rules payloads—not for core relational ownership fields.

## 6. Supabase security and Storage

- `citizen-documents` is the planned private bucket in the PRD.
- PostgreSQL stores the object path and metadata; file bytes remain in Storage.
- The backend must validate file content, size and ownership before accepting metadata.
- Define RLS policies only after deciding whether access is through Flask service-role operations or user-scoped Supabase sessions.
- A service-role key must remain server-side. If Flask uses it, every endpoint must enforce ownership/role checks before querying or returning records.
- Do not seed real identity data. Use fictional names and synthetic documents only.

## 7. Approval checklist before SQL implementation

Please confirm these with the Backend Lead before creating migrations:

- [ ] Canonical account/profile table names and whether profile is separate.
- [ ] Role model and allowed role values.
- [ ] Whether OTP challenges persist in PostgreSQL or remain ephemeral in demo mode.
- [ ] Whether documents can be reused across multiple applications.
- [ ] Exact application statuses and allowed transitions.
- [ ] Exact review actions/outcomes and whether multiple reviews are allowed.
- [ ] Automation payload versioning and extracted-field representation.
- [ ] Audit event retention and immutability requirements.
- [ ] Supabase RLS versus Flask-only service-role access.
- [ ] Agreed API request/response fields matching the physical schema.

**Next database milestone:** after these decisions are approved, produce the ER diagram and a single ordered SQL migration set (extensions, enums/types, tables, constraints, indexes, triggers, RLS/policies), then test it in a fresh Supabase project before adding synthetic seed data.
