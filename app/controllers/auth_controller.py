
from app.models.user_model import UserModel


class AuthController:

    @staticmethod
    def register(full_name, email, password, phone=None):

        if not full_name or not email or not password:
            return False, "All required fields must be filled."

        if len(password) < 8:
            return False, "Password must be at least 8 characters."

        existing_user = UserModel.get_user_by_email(email)

        if existing_user:
            return False, "This email is already registered."

        success = UserModel.create_user(
            full_name,
            email,
            password,
            phone
        )

        if success:
            return True, "Registration successful!"

        return False, "Registration failed. Please try again."
