
import os

from flask import Flask, jsonify
from sqlalchemy import event

from config import Config
from app.extensions import db


def create_app(config_class=Config):

    app = Flask(__name__)

    app.config.from_object(config_class)

    os.makedirs(app.instance_path, exist_ok=True)

    # Initialize database
    db.init_app(app)

    # Register database models
    from app import models

    # Initialize authentication
    from app.auth import init_auth

    init_auth(app)

    with app.app_context():

        # Enable SQLite foreign key enforcement
        @event.listens_for(db.engine, "connect")
        def enable_foreign_keys(
            dbapi_connection, connection_record
        ):

            cursor = dbapi_connection.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()

        # Create database tables
        db.create_all()

    # Register authentication routes
    from app.routes.auth_routes import auth_bp

    app.register_blueprint(auth_bp)

    @app.route("/", methods=["GET"])
    def index():

        return jsonify({
            "app": "StockSense",
            "status": "running"
        })

    @app.route("/health", methods=["GET"])
    def health():

        return jsonify({
            "status": "ok"
        })

    return app
