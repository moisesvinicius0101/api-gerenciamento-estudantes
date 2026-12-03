
import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import select

load_dotenv(Path(__file__).resolve().parent / ".env")

from database import SessionLocal
from models.users import User, UserRole
from utill.security import hash_password


def main() -> None:
    email = os.environ["ADMIN_EMAIL"].strip().lower()
    password = os.environ["ADMIN_PASSWORD"]

    with SessionLocal() as db:
        user = db.scalar(select(User).where(User.email == email))

        if user:
            if user.role != UserRole.ADMIN:
                user.role = UserRole.ADMIN
                db.commit()
                print(f"{email} promovido a admin.")
            else:
                print(f"{email} já é admin. Nada a fazer.")
            return

        db.add(User(
            email=email,
            hashed_password=hash_password(password),
            role=UserRole.ADMIN,
        ))
        db.commit()
        print(f"Admin {email} criado.")


if __name__ == "__main__":
    main()