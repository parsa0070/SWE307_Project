
from app.extensions import db
from app.models import User


class UserRepository:

    @staticmethod
    def findAll():
        return db.session.scalars(
            db.select(User)
        ).all()

    @staticmethod
    def findById(user_id):
        return db.session.get(User, user_id)

    @staticmethod
    def findByEmail(email):
        return db.session.scalar(
            db.select(User).where(User.email == email)
        )

    @staticmethod
    def save(user):
        db.session.add(user)
        db.session.flush()
        return user
