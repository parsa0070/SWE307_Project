
from app.repositories import UserRepository


class AuthService:

    @staticmethod
    def login(email, password):

        # Validate the input
        if not isinstance(email, str):
            return None

        if not isinstance(password, str):
            return None

        email = email.strip().lower()

        if not email or not password:
            return None

        # Find the user
        user = UserRepository.findByEmail(email)

        if user is None:
            return None

        # Verify the password
        if not user.checkPassword(password):
            return None

        # Return the authenticated user
        return user

    @staticmethod
    def getUserById(user_id):

        return UserRepository.findById(user_id)
