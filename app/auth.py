
from functools import wraps

from flask import jsonify
from flask_login import current_user

from app.extensions import login_manager
from app.services import AuthService


def load_user(user_id):

    try:
        user_id = int(user_id)

    except (ValueError, TypeError):
        return None

    return AuthService.getUserById(user_id)


def unauthorized():

    return jsonify({
        "error": "Authentication required."
    }), 401


def init_auth(app):

    login_manager.user_loader(load_user)

    login_manager.unauthorized_handler(unauthorized)

    login_manager.init_app(app)


def role_required(*allowed_roles):

    def decorator(function):

        @wraps(function)
        def wrapper(*args, **kwargs):

            # Check authentication
            if not current_user.is_authenticated:

                return unauthorized()

            # Check user permission
            if current_user.role not in allowed_roles:

                return jsonify({
                    "error": "Permission denied."
                }), 403

            # Execute the protected endpoint
            return function(*args, **kwargs)

        return wrapper

    return decorator


# Only administrators are allowed
admin_required = role_required("admin")


# Administrators and staff are allowed
staff_required = role_required("admin", "staff")
