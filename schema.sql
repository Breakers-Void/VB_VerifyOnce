-- VerifyOnce — initial PostgreSQL schema
-- Migration: 001_initial_schema.sql
-- Execute in Supabase SQL Editor against the intended project.
-- The ten application tables are kept exactly as approved.
-- Files themselves belong in the private Supabase Storage bucket, not PostgreSQL.

BEGIN;

CREATE EXTENSION IF NOT EXISTS pgcrypto;

-- 1. users: authentication identity and role.
CREATE TABLE IF NOT EXISTS public.users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    full_name VARCHAR(150) NOT NULL CHECK (char_length(btrim(full_name)) BETWEEN 2 AND 150),
    email VARCHAR(255),
    mobile VARCHAR(20),
    password_hash TEXT NOT NULL,
    role VARCHAR(20) NOT NULL DEFAULT 'citizen'
        CHECK (role IN ('citizen', 'officer', 'admin')),
    is_verified BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT users_email_or_mobile_required CHECK (
        NULLIF(btrim(email), '') IS NOT NULL OR NULLIF(btrim(mobile), '') IS NOT NULL
    )
);

-- Case-insensitive email uniqueness; mobile uniqueness after trimming.
CREATE UNIQUE INDEX IF NOT EXISTS uq_users_email_lower
    ON public.users (lower(email)) WHERE email IS NOT NULL;
CREATE UNIQUE INDEX IF NOT EXISTS uq_users_mobile
    ON public.users (btrim(mobile)) WHERE mobile IS NOT NULL;
CREATE INDEX IF NOT EXISTS idx_users_role ON public.users(role);

-- 2. citizens: reusable profile, separate from authentication.
CREATE TABLE IF NOT EXISTS public.citizens (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL UNIQUE REFERENCES public.users(id) ON DELETE CASCADE,
    citizen_id VARCHAR(50) UNIQUE,
    date_of_birth DATE,
    gender VARCHAR(30),
    address TEXT,
    city VARCHAR(100),
    state VARCHAR(100),
    pincode VARCHAR(10),
    annual_income NUMERIC(12,2) CHECK (annual_income IS NULL OR annual_income >= 0),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_citizens_state_city ON public.citizens(state, city);

-- 3. otp_challenges: persist only a hash, never the OTP itself.
CREATE TABLE IF NOT EXISTS public.otp_challenges (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES public.users(id) ON DELETE CASCADE,
    otp_hash TEXT NOT NULL,
    purpose VARCHAR(30) NOT NULL DEFAULT 'registration'
        CHECK (purpose IN ('registration', 'login', 'contact_change', 'password_reset')),
    expires_at TIMESTAMPTZ NOT NULL,
    attempts INTEGER NOT NULL DEFAULT 0 CHECK (attempts >= 0),
    max_attempts INTEGER NOT NULL DEFAULT 5 CHECK (max_attempts > 0),
    is_verified BOOLEAN NOT NULL DEFAULT FALSE,
    consumed_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT otp_consumption_consistent CHECK (
        (is_verified AND consumed_at IS NOT NULL) OR
        (NOT is_verified AND consumed_at IS NULL)
    )
);
CREATE INDEX IF NOT EXISTS idx_otp_user_created
    ON public.otp_challenges(user_id, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_otp_expiry_unconsumed
    ON public.otp_challenges(expires_at) WHERE consumed_at IS NULL;
CREATE UNIQUE INDEX IF NOT EXISTS uq_otp_one_unconsumed_per_user_purpose
    ON public.otp_challenges(user_id, purpose) WHERE consumed_at IS NULL;

-- 4. documents: metadata only; object bytes live in private Storage.
CREATE TABLE IF NOT EXISTS public.documents (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    citizen_id UUID NOT NULL REFERENCES public.citizens(id) ON DELETE RESTRICT,
    document_type VARCHAR(100) NOT NULL,
    file_name TEXT NOT NULL,
    storage_path TEXT NOT NULL UNIQUE,
    mime_type VARCHAR(100),
    file_size BIGINT CHECK (file_size IS NULL OR file_size >= 0),
    processing_status VARCHAR(30) NOT NULL DEFAULT 'pending'
        CHECK (processing_status IN (
            'pending', 'queued', 'processing', 'completed', 'needs_review', 'failed'
        )),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_documents_id_citizen UNIQUE (id, citizen_id)
);
CREATE INDEX IF NOT EXISTS idx_documents_citizen_created
    ON public.documents(citizen_id, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_documents_processing_status
    ON public.documents(processing_status);

-- 5. schemes: versioned demo scheme definitions.
CREATE TABLE IF NOT EXISTS public.schemes (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    scheme_name VARCHAR(200) NOT NULL,
    description TEXT,
    eligibility_description TEXT,
    required_documents JSONB NOT NULL DEFAULT '[]'::jsonb
        CHECK (jsonb_typeof(required_documents) = 'array'),
    version_no INTEGER NOT NULL DEFAULT 1 CHECK (version_no > 0),
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_scheme_name_version UNIQUE (scheme_name, version_no)
);
CREATE INDEX IF NOT EXISTS idx_schemes_active ON public.schemes(is_active);

-- 6. scheme_rules: individual, configurable rule rows.
CREATE TABLE IF NOT EXISTS public.scheme_rules (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    scheme_id UUID NOT NULL REFERENCES public.schemes(id) ON DELETE CASCADE,
    rule_name VARCHAR(150) NOT NULL,
    field_name VARCHAR(100) NOT NULL,
    operator VARCHAR(30) NOT NULL
        CHECK (operator IN ('equals', 'less_than', 'less_than_or_equal', 'greater_than', 'greater_than_or_equal', 'in')),
    expected_value JSONB NOT NULL,
    error_message TEXT,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_scheme_rule_name UNIQUE (scheme_id, rule_name)
);
CREATE INDEX IF NOT EXISTS idx_scheme_rules_scheme_active
    ON public.scheme_rules(scheme_id, is_active);

-- 7. applications: one citizen's application to one scheme version.
CREATE TABLE IF NOT EXISTS public.applications (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    citizen_id UUID NOT NULL REFERENCES public.citizens(id) ON DELETE RESTRICT,
    scheme_id UUID NOT NULL REFERENCES public.schemes(id) ON DELETE RESTRICT,
    scheme_version INTEGER NOT NULL DEFAULT 1 CHECK (scheme_version > 0),
    application_number VARCHAR(50) NOT NULL UNIQUE,
    status VARCHAR(40) NOT NULL DEFAULT 'submitted'
        CHECK (status IN (
            'draft', 'submitted', 'processing', 'needs_information',
            'needs_review', 'under_review', 'completed', 'withdrawn'
        )),
    submitted_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_applications_id_citizen UNIQUE (id, citizen_id)
);
CREATE INDEX IF NOT EXISTS idx_applications_citizen_created
    ON public.applications(citizen_id, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_applications_status_created
    ON public.applications(status, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_applications_scheme
    ON public.applications(scheme_id, scheme_version);

-- 8. application_documents: many-to-many link between applications and documents.
CREATE TABLE IF NOT EXISTS public.application_documents (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    application_id UUID NOT NULL,
    document_id UUID NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    citizen_id UUID NOT NULL,
    CONSTRAINT uq_application_document UNIQUE (application_id, document_id),
    CONSTRAINT fk_appdoc_application_owner
        FOREIGN KEY (application_id, citizen_id)
        REFERENCES public.applications(id, citizen_id) ON DELETE CASCADE,
    CONSTRAINT fk_appdoc_document_owner
        FOREIGN KEY (document_id, citizen_id)
        REFERENCES public.documents(id, citizen_id) ON DELETE RESTRICT
);
CREATE INDEX IF NOT EXISTS idx_application_documents_document
    ON public.application_documents(document_id);

-- 9. decisions: append a new row for each automation run or human review.
CREATE TABLE IF NOT EXISTS public.decisions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    application_id UUID NOT NULL REFERENCES public.applications(id) ON DELETE RESTRICT,
    reviewer_id UUID REFERENCES public.users(id) ON DELETE RESTRICT,
    decision_type VARCHAR(30) NOT NULL
        CHECK (decision_type IN ('automation_preliminary', 'officer_review')),
    result_status VARCHAR(40) NOT NULL
        CHECK (result_status IN (
            'preliminary_eligible', 'not_eligible', 'needs_review',
            'approved_after_review', 'rejected_after_review', 'clarification_requested'
        )),
    rule_results JSONB NOT NULL DEFAULT '[]'::jsonb
        CHECK (jsonb_typeof(rule_results) = 'array'),
    raw_ocr_text TEXT, -- optional OCR source text; keep distinct from parsed fields
    extracted_fields JSONB NOT NULL DEFAULT '{}'::jsonb
        CHECK (jsonb_typeof(extracted_fields) = 'object'),
    reasons JSONB NOT NULL DEFAULT '[]'::jsonb
        CHECK (jsonb_typeof(reasons) = 'array'),
    review_notes TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT decision_reviewer_matches_type CHECK (
        (decision_type = 'officer_review' AND reviewer_id IS NOT NULL)
        OR
        (decision_type = 'automation_preliminary' AND reviewer_id IS NULL)
    )
);
CREATE INDEX IF NOT EXISTS idx_decisions_application_created
    ON public.decisions(application_id, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_decisions_reviewer_created
    ON public.decisions(reviewer_id, created_at DESC) WHERE reviewer_id IS NOT NULL;

-- 10. audit_logs: append-only event history.
CREATE TABLE IF NOT EXISTS public.audit_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES public.users(id) ON DELETE RESTRICT,
    entity_type VARCHAR(100) NOT NULL,
    entity_id UUID,
    action VARCHAR(100) NOT NULL,
    details JSONB NOT NULL DEFAULT '{}'::jsonb
        CHECK (jsonb_typeof(details) = 'object'),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_audit_logs_entity
    ON public.audit_logs(entity_type, entity_id, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_audit_logs_user_created
    ON public.audit_logs(user_id, created_at DESC);

-- Keep updated_at consistent for mutable tables.
CREATE OR REPLACE FUNCTION public.set_updated_at()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_users_updated_at ON public.users;
CREATE TRIGGER trg_users_updated_at BEFORE UPDATE ON public.users
FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();

DROP TRIGGER IF EXISTS trg_citizens_updated_at ON public.citizens;
CREATE TRIGGER trg_citizens_updated_at BEFORE UPDATE ON public.citizens
FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();

DROP TRIGGER IF EXISTS trg_documents_updated_at ON public.documents;
CREATE TRIGGER trg_documents_updated_at BEFORE UPDATE ON public.documents
FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();

DROP TRIGGER IF EXISTS trg_schemes_updated_at ON public.schemes;
CREATE TRIGGER trg_schemes_updated_at BEFORE UPDATE ON public.schemes
FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();

DROP TRIGGER IF EXISTS trg_applications_updated_at ON public.applications;
CREATE TRIGGER trg_applications_updated_at BEFORE UPDATE ON public.applications
FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();

-- Audit history must be changed through an explicit administrative migration,
-- not silently edited/deleted by normal application code.
CREATE OR REPLACE FUNCTION public.reject_audit_log_mutation()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN
    RAISE EXCEPTION 'audit_logs is append-only';
END;
$$;

DROP TRIGGER IF EXISTS trg_audit_logs_immutable ON public.audit_logs;
CREATE TRIGGER trg_audit_logs_immutable
BEFORE UPDATE OR DELETE ON public.audit_logs
FOR EACH ROW EXECUTE FUNCTION public.reject_audit_log_mutation();

-- Flask is the only application-facing data access layer for this prototype.
-- Enable RLS and intentionally create no anon/authenticated policies.
-- Flask uses the server-side Supabase secret/service credential, which bypasses RLS.
ALTER TABLE public.users ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.citizens ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.otp_challenges ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.documents ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.schemes ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.scheme_rules ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.applications ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.application_documents ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.decisions ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.audit_logs ENABLE ROW LEVEL SECURITY;

COMMIT;

-- Verify after execution:
-- SELECT table_name FROM information_schema.tables
-- WHERE table_schema = 'public' AND table_type = 'BASE TABLE'
-- ORDER BY table_name;
