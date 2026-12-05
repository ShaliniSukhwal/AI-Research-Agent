
import getpass

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from backend.app.database.connection import SessionLocal
from backend.app.models.user import User
from backend.app.core.security import hash_password


def create_admin():
    name = input("Admin name: ").strip()
    email = input("Admin email: ").strip().lower()
    password = getpass.getpass("Admin password: ")

    if not name or not email or not password:
        print("Name, email and password are required.")
        return

    if len(password) < 12:
        print("Password must contain at least 12 characters.")
        return

    with SessionLocal() as db:
        existing_user = db.scalar(
            select(User).where(User.email == email)
        )

        if existing_user:
            print("An account with this email already exists.")
            return

        admin = User(
            name=name,
            email=email,
            password_hash=hash_password(password),
            role="admin",
            is_active=True
        )

        db.add(admin)

        try:
            db.commit()
            print("Admin account created successfully!")
        except IntegrityError:
            db.rollback()
            print("Could not create admin. Email may already exist.")


if __name__ == "__main__":
    create_admin()
