import sys
import os
from getpass import getpass

# Add backend folder to Python path
sys.path.append(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
)

from database import SessionLocal
from models import User
from utils.checking_password import hash_password


db = SessionLocal()

try:

    email = input("Enter manager email: ")

    manager = db.query(User).filter(
        User.email == email,
        User.role == "manager"
    ).first()

    if not manager:
        print("Manager account not found!")

    else:

        password = getpass("Enter new password: ")
        confirm_password = getpass("Confirm new password: ")

        if len(password) < 8:
            print("Password must contain at least 8 characters.")

        elif password != confirm_password:
            print("Passwords do not match!")

        else:

            manager.hashed_password = hash_password(password)

            db.commit()

            print("Manager password updated successfully!")

finally:
    db.close()