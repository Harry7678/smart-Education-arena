
from getpass import getpass

import main
from auth.models import User
from auth.security import hash_password

db = main.SessionLocal()

try:
    if db.query(User).filter(User.role == "system_admin").first():
        print("A system administrator already exists.")
    else:
        username = input("Administrator username: ").strip().lower()
        email = input("Administrator email: ").strip().lower()

        password = getpass("Create password: ")
        confirm = getpass("Confirm password: ")

        if len(username) < 3:
            raise ValueError("Username must have at least 3 characters.")

        if len(password) < 12:
            raise ValueError("Password must have at least 12 characters.")

        if password != confirm:
            raise ValueError("Passwords do not match.")

        duplicate = db.query(User).filter(
            (User.username == username) | (User.email == email)
        ).first()

        if duplicate:
            raise ValueError("Username or email already exists.")

        admin = User(
            username=username,
            email=email,
            password_hash=hash_password(password),
            role="system_admin",
            status="approved",
            is_active=True,
        )

        db.add(admin)
        db.commit()

        print("\nFIRST ADMINISTRATOR CREATED SUCCESSFULLY!")
        print("Username:", username)
        print("Role: system_admin")
        print("Status: approved")

except Exception:
    db.rollback()
    raise

finally:
    db.close()
