
from flask import Blueprint, request, jsonify, session

from flask_login import (
    login_user,
    logout_user,
    login_required,
    current_user
)

from app.services import AuthService


auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/login", methods=["POST"])
def login():

    data = request.get_json(silent=True)

    # Validate request body
    if not isinstance(data, dict):
        return jsonify({
            "error": "Invalid request data."
        }), 400

    email = data.get("email")
    password = data.get("password")

    # Validate credentials format
    if not isinstance(email, str):
        return jsonify({
            "error": "Email is required."
        }), 400

    if not isinstance(password, str):
        return jsonify({
            "error": "Password is required."
        }), 400

    if not email.strip() or not password:
        return jsonify({
            "error": "Email and password are required."
        }), 400

    # Authenticate through the service layer
    user = AuthService.login(email, password)

    if user is None:
        return jsonify({
            "error": "Invalid email or password."
        }), 401

    # Establish the authenticated session
    session.clear()

    login_user(user)

    return jsonify({
        "message": "Login successful.",
        "user": {
            "id": user.user_id,
            "name": user.name,
            "role": user.role
        }
    }), 200


@auth_bp.route("/logout", methods=["POST"])
@login_required
def logout():

    # Remove the authenticated session
    logout_user()

    session.clear()

    return jsonify({
        "message": "Logout successful."
    }), 200


@auth_bp.route("/me", methods=["GET"])
@login_required
def me():

    # Return the currently authenticated user
    return jsonify({
        "id": current_user.user_id,
        "name": current_user.name,
        "role": current_user.role
    }), 200
