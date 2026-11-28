"""VerifyOnce Flask application.

Hackathon prototype only: authentication and citizen records use temporary
in-memory storage until the team's Supabase schema is finalized and integrated.
Never use real identity documents or sensitive citizen data in this demo.
"""

import os
import re
from uuid import uuid4
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request
from flask_jwt_extended import JWTManager, create_access_token, get_jwt_identity, jwt_required
from werkzeug.security import check_password_hash, generate_password_hash


# Load local .env when running on a developer machine. Render uses dashboard env vars.
load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
app = Flask(__name__, template_folder=str(BASE_DIR / "templates"), static_folder=str(BASE_DIR / "static"))
app.config.update(
    SECRET_KEY=os.getenv("SECRET_KEY", "local-only-change-this-secret"),
    JWT_SECRET_KEY=os.getenv("JWT_SECRET_KEY", "local-jwt-secret-change-this-secret"),
    JWT_ACCESS_TOKEN_EXPIRES=60 * 60 * 4,
    APP_MODE=os.getenv("APP_MODE", "demo"),
    DEMO_OTP=os.getenv("DEMO_OTP", "123456"),
)
JWTManager(app)

# Temporary demo store. It resets whenever the server restarts.
USERS_BY_EMAIL = {}
USERS_BY_MOBILE = {}
OTP_BY_USER = {}


def api_error(message, status=400):
    return jsonify({"success": False, "message": message}), status


def find_user(identity):
    identity = str(identity or "").strip()
    return USERS_BY_EMAIL.get(identity.lower()) or USERS_BY_MOBILE.get(identity)


def public_user(user):
    return {
        "id": user["id"],
        "full_name": user["full_name"],
        "email": user["email"],
        "mobile": user["mobile"],
        "is_verified": user["is_verified"],
        "citizen_id": user["citizen_id"],
    }


# -----------------------------------------------------------------------------
# Website pages
# -----------------------------------------------------------------------------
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


# -----------------------------------------------------------------------------
# API: health and authentication
# -----------------------------------------------------------------------------
@app.get("/api/health")
def health():
    return jsonify({"status": "healthy", "project": "VerifyOnce", "mode": app.config["APP_MODE"]})


@app.post("/api/auth/register")
def register():
    data = request.get_json(silent=True) or {}
    name = str(data.get("full_name", "")).strip()
    email = str(data.get("email", "")).strip().lower()
    mobile = str(data.get("mobile", "")).strip()
    password = str(data.get("password", ""))

    if len(name) < 2 or not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        return api_error("Enter a valid name and email address.")
    if not re.fullmatch(r"[0-9]{10}", mobile):
        return api_error("Mobile number must contain exactly 10 digits.")
    if len(password) < 8:
        return api_error("Password must contain at least 8 characters.")
    if email in USERS_BY_EMAIL or mobile in USERS_BY_MOBILE:
        return api_error("An account with this email or mobile already exists.", 409)

    user = {
        "id": str(uuid4()),
        "full_name": name,
        "email": email,
        "mobile": mobile,
        "password_hash": generate_password_hash(password),
        "is_verified": False,
        "citizen_id": None,
    }
    USERS_BY_EMAIL[email] = user
    USERS_BY_MOBILE[mobile] = user
    OTP_BY_USER[user["id"]] = app.config["DEMO_OTP"]

    result = {
        "success": True,
        "message": "Demo OTP created. Verify it to activate this demo account.",
        "otp_required": True,
    }
    if app.config["APP_MODE"] == "demo":
        result["demo_otp"] = app.config["DEMO_OTP"]
    return jsonify(result), 201


@app.post("/api/auth/otp/verify")
def verify_otp():
    data = request.get_json(silent=True) or {}
    identity = str(data.get("identity", "")).strip()
    otp = str(data.get("otp", "")).strip()
    user = find_user(identity)
    if not user:
        return api_error("No pending account found for that email or mobile.", 404)

    expected = OTP_BY_USER.get(user["id"])
    if not expected or otp != expected:
        return api_error("The demo OTP is incorrect or no longer valid.")

    user["is_verified"] = True
    compact_id = user["id"].replace("-", "").upper()
    user["citizen_id"] = f"CID-{compact_id[:4]}-{compact_id[4:8]}-{compact_id[8:12]}"
    OTP_BY_USER.pop(user["id"], None)
    token = create_access_token(identity=user["id"])
    return jsonify({
        "success": True,
        "message": "Demo contact verification completed.",
        "access_token": token,
        "citizen": public_user(user),
    })


@app.post("/api/auth/login")
def login():
    data = request.get_json(silent=True) or {}
    user = find_user(data.get("identity", ""))
    password = str(data.get("password", ""))
    if not user or not check_password_hash(user["password_hash"], password):
        return api_error("Invalid email/mobile or password.", 401)
    if not user["is_verified"]:
        return api_error("Please complete demo OTP verification before signing in.", 403)
    token = create_access_token(identity=user["id"])
    return jsonify({"success": True, "access_token": token, "citizen": public_user(user)})


# -----------------------------------------------------------------------------
# API: citizen profile and future modules
# -----------------------------------------------------------------------------
@app.get("/api/citizens/me")
@jwt_required()
def current_citizen():
    user_id = get_jwt_identity()
    user = next((item for item in USERS_BY_EMAIL.values() if item["id"] == user_id), None)
    if not user:
        return api_error("Citizen account not found.", 404)
    return jsonify({"success": True, "citizen": public_user(user)})


@app.get("/api/documents")
@jwt_required()
def documents():
    return jsonify({
        "success": True,
        "items": [],
        "message": "Document upload will be connected in a later milestone.",
    })


@app.get("/api/applications")
@jwt_required()
def applications():
    return jsonify({
        "success": True,
        "items": [],
        "message": "Application API will be connected in a later milestone.",
    })


@app.errorhandler(404)
def not_found(_error):
    if request.path.startswith("/api/"):
        return api_error("Resource not found.", 404)
    return "Page not found", 404


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")), debug=os.getenv("FLASK_DEBUG", "false").lower() == "true")
