"""VerifyOnce Flask API.

Current authentication storage is deliberately demo-only and in-memory. The
Supabase persistence layer must replace it after the database schema is agreed.

"""

import os
import re
import time
from collections import defaultdict, deque
from pathlib import Path
from uuid import uuid4

from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request
from flask_jwt_extended import (
    JWTManager,
    create_access_token,
    get_jwt_identity,
    jwt_required,
)
from werkzeug.security import check_password_hash, generate_password_hash

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


def create_app(test_config=None):
    app = Flask(
        __name__,
        template_folder=str(BASE_DIR / "templates"),
        static_folder=str(BASE_DIR / "static"),
    )
    app.config.from_mapping(
        SECRET_KEY=os.getenv("SECRET_KEY", "local-only-change-this-secret"),
        JWT_SECRET_KEY=os.getenv("JWT_SECRET_KEY", "local-jwt-secret-change-this-secret"),
        JWT_ACCESS_TOKEN_EXPIRES=60 * 60 * 4,
        JWT_TOKEN_LOCATION=["headers"],
        JWT_HEADER_NAME="Authorization",
        JWT_HEADER_TYPE="Bearer",
        APP_MODE=os.getenv("APP_MODE", "demo").strip().lower(),
        DEMO_OTP=os.getenv("DEMO_OTP", "123456"),
        OTP_TTL_SECONDS=300,
        OTP_MAX_ATTEMPTS=5,
        MAX_CONTENT_LENGTH=10 * 1024 * 1024,
        JSON_SORT_KEYS=False,
        TESTING=False,
    )
    if test_config:
        app.config.update(test_config)

    if app.config["APP_MODE"] not in {"demo", "production", "test"}:
        raise RuntimeError("APP_MODE must be demo, test or production.")

    JWTManager(app)

    # Demo-only ephemeral store. Replace with repository/database calls after
    # the DB teammate supplies the finalized schema and integration contract.
    app.config["USERS_BY_EMAIL"] = {}
    app.config["USERS_BY_MOBILE"] = {}
    app.config["OTP_BY_USER"] = {}
    app.config["RATE_BUCKETS"] = defaultdict(deque)

    def api_error(message, status=400, code="bad_request"):
        return jsonify({"success": False, "error": {"code": code, "message": message}}), status

    def demo_auth_only():
        if app.config["APP_MODE"] not in {"demo", "test"}:
            return api_error(
                "Authentication persistence is not configured. Demo authentication is disabled in production.",
                503,
                "auth_not_configured",
            )
        return None

    def rate_limited(bucket, limit, window_seconds=60):
        """Small single-process safety throttle; use shared Redis in production."""
        now = time.monotonic()
        key = (bucket, request.remote_addr or "unknown")
        events = app.config["RATE_BUCKETS"][key]
        while events and now - events[0] > window_seconds:
            events.popleft()
        if len(events) >= limit:
            return api_error("Too many attempts. Please wait and try again.", 429, "rate_limited")
        events.append(now)
        return None

    def find_user(identity):
        identity = str(identity or "").strip()
        return (
            app.config["USERS_BY_EMAIL"].get(identity.lower())
            or app.config["USERS_BY_MOBILE"].get(identity)
        )

    def public_user(user):
        return {
            "id": user["id"],
            "full_name": user["full_name"],
            "email": user["email"],
            "mobile": user["mobile"],
            "is_verified": user["is_verified"],
            "citizen_id": user["citizen_id"],
        }

    def json_body():
        if not request.is_json:
            return None, api_error("Content-Type must be application/json.", 415, "unsupported_media_type")
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return None, api_error("Request body must be a valid JSON object.", 400, "invalid_json")
        return data, None

    # Website pages
    @app.get("/")
    def home():
        return render_template("index.html")

    @app.get("/register")
    def register_page():
        return render_template("register.html")

    @app.get("/login")
    def login_page():
        return render_template("login.html")

    @app.get("/dashboard")
    def dashboard_page():
        return render_template("dashboard.html")

    @app.get("/documents")
    def documents_page():
        return render_template("documents.html")

    @app.get("/schemes")
    def schemes_page():
        return render_template("schemes.html")

    @app.get("/officer")
    def officer_page():
        # UI-only preview until officer authentication and review APIs are approved.
        return render_template("officer.html")

    # API
    @app.get("/api/health")
    def health():
        return jsonify({"status": "healthy", "project": "VerifyOnce", "mode": app.config["APP_MODE"]})

    @app.post("/api/auth/register")
    def register():
        unavailable = demo_auth_only()
        if unavailable:
            return unavailable
        limited = rate_limited("register", 10)
        if limited:
            return limited
        data, error = json_body()
        if error:
            return error

        name = str(data.get("full_name", "")).strip()
        email = str(data.get("email", "")).strip().lower()
        mobile = str(data.get("mobile", "")).strip()
        password = data.get("password", "")
        if not isinstance(password, str):
            return api_error("Password must be text.")
        if not 2 <= len(name) <= 100 or any(ord(char) < 32 for char in name):
            return api_error("Full name must be between 2 and 100 valid characters.")
        if len(email) > 254 or not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            return api_error("Enter a valid email address.")
        if not re.fullmatch(r"[0-9]{10}", mobile):
            return api_error("Mobile number must contain exactly 10 digits.")
        if len(password) < 10 or len(password) > 128:
            return api_error("Password must contain between 10 and 128 characters.")
        if email in app.config["USERS_BY_EMAIL"] or mobile in app.config["USERS_BY_MOBILE"]:
            return api_error("An account with this email or mobile already exists.", 409, "account_exists")

        user = {
            "id": str(uuid4()),
            "full_name": name,
            "email": email,
            "mobile": mobile,
            "password_hash": generate_password_hash(password),
            "is_verified": False,
            "citizen_id": None,
        }
        app.config["USERS_BY_EMAIL"][email] = user
        app.config["USERS_BY_MOBILE"][mobile] = user
        app.config["OTP_BY_USER"][user["id"]] = {
            "code": str(app.config["DEMO_OTP"]),
            "expires_at": time.time() + int(app.config["OTP_TTL_SECONDS"]),
            "attempts": 0,
        }

        result = {
            "success": True,
            "message": "Demo OTP created. Verify it to activate this demo account.",
            "otp_required": True,
            "otp_expires_in": int(app.config["OTP_TTL_SECONDS"]),
        }
        if app.config["APP_MODE"] in {"demo", "test"}:
            result["demo_otp"] = str(app.config["DEMO_OTP"])
        return jsonify(result), 201

    @app.post("/api/auth/otp/verify")
    def verify_otp():
        unavailable = demo_auth_only()
        if unavailable:
            return unavailable
        limited = rate_limited("otp_verify", 15)
        if limited:
            return limited
        data, error = json_body()
        if error:
            return error
        identity = str(data.get("identity", "")).strip()
        otp = str(data.get("otp", "")).strip()
        user = find_user(identity)
        if not user:
            return api_error("No pending account found for that email or mobile.", 404, "account_not_found")
        pending = app.config["OTP_BY_USER"].get(user["id"])
        if not pending:
            if user["is_verified"]:
                return api_error("This account is already verified. Please sign in.", 409, "already_verified")
            return api_error("No active OTP. Register again or request a new OTP.", 400, "otp_not_found")
        if time.time() > pending["expires_at"]:
            app.config["OTP_BY_USER"].pop(user["id"], None)
            return api_error("OTP expired. Please register again.", 400, "otp_expired")
        if pending["attempts"] >= int(app.config["OTP_MAX_ATTEMPTS"]):
            app.config["OTP_BY_USER"].pop(user["id"], None)
            return api_error("Maximum OTP attempts reached. Please register again.", 429, "otp_attempts_exceeded")
        if not otp or otp != pending["code"]:
            pending["attempts"] += 1
            return api_error("The OTP is incorrect.", 400, "invalid_otp")

        user["is_verified"] = True
        compact_id = user["id"].replace("-", "").upper()
        user["citizen_id"] = f"CID-{compact_id[:4]}-{compact_id[4:8]}-{compact_id[8:12]}"
        app.config["OTP_BY_USER"].pop(user["id"], None)
        token = create_access_token(identity=user["id"])
        return jsonify({
            "success": True,
            "message": "Demo contact verification completed.",
            "access_token": token,
            "token_type": "Bearer",
            "citizen": public_user(user),
        })

    @app.post("/api/auth/login")
    def login():
        unavailable = demo_auth_only()
        if unavailable:
            return unavailable
        limited = rate_limited("login", 10)
        if limited:
            return limited
        data, error = json_body()
        if error:
            return error
        user = find_user(data.get("identity", ""))
        password = data.get("password", "")
        if not user or not isinstance(password, str) or not check_password_hash(user["password_hash"], password):
            return api_error("Invalid email/mobile or password.", 401, "invalid_credentials")
        if not user["is_verified"]:
            return api_error("Please complete demo OTP verification before signing in.", 403, "account_not_verified")
        token = create_access_token(identity=user["id"])
        return jsonify({
            "success": True,
            "access_token": token,
            "token_type": "Bearer",
            "citizen": public_user(user),
        })

    @app.get("/api/citizens/me")
    @jwt_required()
    def current_citizen():
        user_id = get_jwt_identity()
        user = next((item for item in app.config["USERS_BY_EMAIL"].values() if item["id"] == user_id), None)
        if not user:
            return api_error("Citizen account not found.", 404, "citizen_not_found")
        return jsonify({"success": True, "citizen": public_user(user)})

    @app.get("/api/documents")
    @jwt_required()
    def documents():
        return jsonify({
            "success": True,
            "items": [],
            "module_status": "pending_integration",
            "message": "Document metadata API will be enabled after the database schema is finalized.",
        })

    @app.get("/api/applications")
    @jwt_required()
    def applications():
        return jsonify({
            "success": True,
            "items": [],
            "module_status": "pending_integration",
            "message": "Applications API will be enabled after the database and automation contracts are finalized.",
        })

    @app.errorhandler(404)
    def not_found(_error):
        if request.path.startswith("/api/"):
            return api_error("Resource not found.", 404, "not_found")
        return "Page not found", 404

    @app.errorhandler(413)
    def request_too_large(_error):
        return api_error("Request exceeds the 10 MB limit.", 413, "payload_too_large")

    @app.errorhandler(500)
    def internal_error(_error):
        app.logger.exception("Unhandled server error")
        if request.path.startswith("/api/"):
            return api_error("An unexpected server error occurred.", 500, "internal_error")
        return "Internal server error", 500

    @app.after_request
    def security_headers(response):
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        response.headers.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
        response.headers.setdefault("Cache-Control", "no-store" if request.path.startswith("/api/") else "no-cache")
        return response

    return app


app = create_app()

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.getenv("PORT", "5000")),
        debug=os.getenv("FLASK_DEBUG", "false").lower() == "true",
    )
