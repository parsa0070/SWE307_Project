
import os

from flask import Flask, jsonify
from sqlalchemy import event

from config import Config
from app.extensions import db, login_manager


def create_app(config_class=Config):

    app = Flask(__name__)

    app.config.from_object(config_class)

    os.makedirs(app.instance_path, exist_ok=True)

    db.init_app(app)
    login_manager.init_app(app)

    from app import models

    with app.app_context():

        if db.engine.dialect.name == "sqlite":

            @event.listens_for(db.engine, "connect")
            def enable_foreign_keys(connection, connection_record):
                cursor = connection.cursor()
                cursor.execute("PRAGMA foreign_keys=ON")
                cursor.close()

        db.create_all()

    @app.route("/", methods=["GET"])
    def home():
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
