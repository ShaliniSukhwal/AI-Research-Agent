
import getpass

from sqlalchemy import select

from backend.app.database.connection import SessionLocal
from backend.app.models.user import User
from backend.app.core.security import hash_password


def reset_admin_password():
    email = input("Admin email: ").strip().lower()

    with SessionLocal() as db:
        admin = db.scalar(
            select(User).where(
                User.email == email,
                User.role == "admin"
            )
        )

        if admin is None:
            print("Admin account not found.")
            return

        new_password = getpass.getpass("New password: ")
        confirm_password = getpass.getpass("Confirm password: ")

        if len(new_password) < 12:
            print("Password must contain at least 12 characters.")
            return

        if new_password != confirm_password:
            print("Passwords do not match.")
            return

        admin.password_hash = hash_password(new_password)
        db.commit()

        print("Admin password updated successfully!")


if __name__ == "__main__":
    reset_admin_password()
