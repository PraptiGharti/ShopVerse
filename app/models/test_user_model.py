
from app.models.user_model import UserModel

# Sample test account
name = "Test Customer"
email = "testcustomer@example.com"
password = "Test@12345"

# Check whether the user already exists
existing_user = UserModel.get_user_by_email(email)

if existing_user:
    print("Test user already exists.")
else:
    success = UserModel.create_user(
        full_name=name,
        email=email,
        password=password,
        phone="9800000000"
    )

    if success:
        print("User registered successfully!")
    else:
        print("User registration failed.")

# Retrieve the user
user = UserModel.get_user_by_email(email)

if user:
    print("User found:", user["full_name"])

    # Verify password
    if UserModel.verify_password(
        password,
        user["password_hash"]
    ):
        print("Password verification successful!")
    else:
        print("Password verification failed.")
else:
    print("Could not retrieve test user.")
