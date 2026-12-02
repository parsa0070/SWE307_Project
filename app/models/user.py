
from flask_login import UserMixin
from werkzeug.security import generate_password_hash
from werkzeug.security import check_password_hash

from app.extensions import db


class User(UserMixin, db.Model):

    __tablename__ = "users"

    user_id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(100), nullable=False)

    email = db.Column(
        db.String(120), unique=True, nullable=False
    )

    password_hash = db.Column(
        db.String(255), nullable=False
    )

    role = db.Column(db.String(10), nullable=False)

    __table_args__ = (
        db.CheckConstraint(
            "role IN ('admin', 'staff')"
        ),
    )

    def get_id(self):
        return str(self.user_id)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def checkPassword(self, password):
        return check_password_hash(
            self.password_hash, password
        )
