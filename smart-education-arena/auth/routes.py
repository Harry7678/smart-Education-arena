
from datetime import datetime, timedelta, timezone
import secrets

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from main import SessionLocal, get_db, Teacher, Student  # SEA_STUDENT_FIRST_LOGIN_PATCH
from auth.models import User
from auth.sessions import LoginSession
from auth.security import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token,
)

router = APIRouter(prefix="/auth", tags=["Authentication"])

SESSION_HOURS = 8
COOKIE_NAME = "sea_access_token"


class RegisterRequest(BaseModel):
    username: str = Field(min_length=3, max_length=80)
    email: str = Field(min_length=5, max_length=150)
    password: str = Field(min_length=8, max_length=128)


class LoginRequest(BaseModel):
    username: str
    password: str


class ApprovalRequest(BaseModel):
    role: str


class ChangePasswordRequest(BaseModel):
    username: str = Field(min_length=3, max_length=80)
    current_password: str = Field(min_length=1, max_length=128)
    new_password: str = Field(min_length=8, max_length=128)


def user_data(user: User):
    return {
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "role": user.role,
        "status": user.status,
        "is_active": user.is_active,
        "teacher_id": user.teacher_id,
        "student_id": user.student_id,
    }


def get_current_user(request: Request, db: Session = Depends(get_db)):
    token = request.cookies.get(COOKIE_NAME)

    if not token:
        raise HTTPException(status_code=401, detail="Please log in")

    try:
        payload = decode_access_token(token)
        user_id = int(payload["sub"])
        token_id = payload["jti"]
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid or expired session")

    session = db.query(LoginSession).filter(
        LoginSession.token_id == token_id,
        LoginSession.revoked == False
    ).first()

    if not session:
        raise HTTPException(status_code=401, detail="Session expired")

    expires_at = session.expires_at

    # SQLite may return timezone-naive datetimes.
    # Treat stored naive timestamps as UTC.
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)

    if expires_at <= datetime.now(timezone.utc):
        raise HTTPException(status_code=401, detail="Session expired")

    user = db.query(User).filter(
        User.id == user_id,
        User.is_active == True,
        User.status == "approved"
    ).first()

    if not user or session.user_id != user.id:
        raise HTTPException(status_code=401, detail="Account not active")

    return user


def require_management(user: User = Depends(get_current_user)):
    if user.role not in ["system_admin", "principal"]:
        raise HTTPException(status_code=403, detail="Management access required")
    return user


@router.post("/register")
def register(data: RegisterRequest, db: Session = Depends(get_db)):
    username = data.username.strip().lower()
    email = data.email.strip().lower()

    if db.query(User).filter(
        (User.username == username) | (User.email == email)
    ).first():
        raise HTTPException(status_code=409, detail="Username or email already registered")

    user = User(
        username=username,
        email=email,
        password_hash=hash_password(data.password),
        role="pending",
        status="pending",
        is_active=False,
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return {
        "message": "Registration received. Your account requires approval.",
        "user": user_data(user),
    }


@router.post("/login")
def login(data: LoginRequest, request: Request, response: Response,
          db: Session = Depends(get_db)):
    username = data.username.strip().lower()

    user = db.query(User).filter(User.username == username).first()

    # First-time teacher activation:
    # Match an existing teacher record by their official employee code.
    if not user:
        teacher = db.query(Teacher).filter(
            Teacher.employee_code.ilike(username)
        ).first()

        if teacher:
            linked_user = db.query(User).filter(
                User.teacher_id == teacher.id
            ).first()

            if linked_user:
                user = linked_user
            else:
                email = (
                    teacher.email.strip().lower()
                    if teacher.email and teacher.email.strip()
                    else f"{username}@teachers.sea.local"
                )

                # Never overwrite an existing account or email.
                email_owner = db.query(User).filter(
                    User.email == email
                ).first()

                if email_owner:
                    raise HTTPException(
                        status_code=409,
                        detail="Teacher account setup needs administrator assistance.",
                    )

                user = User(
                    username=username,
                    email=email,
                    password_hash=hash_password(teacher.employee_code),
                    role="teacher",
                    status="approved",
                    teacher_id=teacher.id,
                    is_active=True,
                )
                db.add(user)
                db.commit()
                db.refresh(user)

    # Student first login: existing admission number is username and temporary password.
    if not user:
        student = db.query(Student).filter(Student.admission_number.ilike(username)).first()
        if student:
            user = db.query(User).filter(User.student_id == student.id).first()
            if not user:
                email = f"{username}@students.sea.local"
                if db.query(User).filter(User.email == email).first():
                    raise HTTPException(status_code=409, detail="Student account setup needs administrator assistance.")
                user = User(username=student.admission_number.strip().lower(), email=email,
                    password_hash=hash_password(student.admission_number), role="student",
                    status="approved", student_id=student.id, is_active=True)
                db.add(user); db.commit(); db.refresh(user)

    if not user or not verify_password(data.password, user.password_hash):
        raise HTTPException(
            status_code=401,
            detail="Incorrect username or password",
        )

    if not user.is_active or user.status != "approved":
        raise HTTPException(
            status_code=403,
            detail="Your account is awaiting approval",
        )

    # A teacher using their employee code as the password must change it.
    if user.teacher_id:
        teacher = db.query(Teacher).filter(
            Teacher.id == user.teacher_id
        ).first()

        if teacher and data.password.casefold() == teacher.employee_code.casefold():
            return {
                "message": "Your temporary password must be changed.",
                "requires_password_change": True,
                "user": user_data(user),
            }

    if user.student_id:
        student = db.query(Student).filter(Student.id == user.student_id).first()
        if student and data.password.casefold() == student.admission_number.casefold():
            return {"message": "Your temporary password must be changed.", "requires_password_change": True, "user": user_data(user)}

    token_id = secrets.token_urlsafe(32)
    expires_at = datetime.now(timezone.utc) + timedelta(hours=SESSION_HOURS)

    token = create_access_token(
        data={"sub": str(user.id), "jti": token_id},
        expires_delta=timedelta(hours=SESSION_HOURS),
    )

    login_session = LoginSession(
        user_id=user.id,
        token_id=token_id,
        expires_at=expires_at,
        revoked=False,
    )

    db.add(login_session)
    db.commit()

    response.set_cookie(
        key=COOKIE_NAME,
        value=token,
        httponly=True,
        secure=request.url.scheme == "https",
        samesite="lax",
        max_age=SESSION_HOURS * 3600,
        path="/",
    )

    return {"message": "Login successful", "user": user_data(user)}


@router.post("/teacher/change-password")
def teacher_change_password(
    data: ChangePasswordRequest,
    db: Session = Depends(get_db),
):
    username = data.username.strip().lower()

    user = db.query(User).filter(
        User.username == username,
        User.teacher_id.isnot(None),
    ).first()

    if not user or not verify_password(
        data.current_password, user.password_hash
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid teacher code or temporary password.",
        )

    teacher = db.query(Teacher).filter(
        Teacher.id == user.teacher_id
    ).first()

    if not teacher:
        raise HTTPException(status_code=404, detail="Teacher record not found.")

    # This endpoint is only for first-time activation.
    if data.current_password.casefold() != teacher.employee_code.casefold():
        raise HTTPException(
            status_code=403,
            detail="The temporary password has already been replaced. Please sign in normally.",
        )

    password = data.new_password

    if not (
        len(password) >= 8
        and any(char.isupper() for char in password)
        and any(char.islower() for char in password)
        and any(char.isdigit() for char in password)
        and any(not char.isalnum() for char in password)
    ):
        raise HTTPException(
            status_code=400,
            detail="Use at least 8 characters, including uppercase, lowercase, a number and a special character.",
        )

    if password.casefold() == teacher.employee_code.casefold():
        raise HTTPException(
            status_code=400,
            detail="Your new password must be different from your employee code.",
        )

    user.password_hash = hash_password(password)
    db.commit()

    return {
        "message": "Password updated successfully. Please sign in using your new password."
    }


@router.post("/logout")
def logout(request: Request, response: Response, db: Session = Depends(get_db)):
    token = request.cookies.get(COOKIE_NAME)

    if token:
        try:
            payload = decode_access_token(token)
            token_id = payload.get("jti")
            if token_id:
                session = db.query(LoginSession).filter(
                    LoginSession.token_id == token_id
                ).first()
                if session:
                    session.revoked = True
                    db.commit()
        except Exception:
            pass

    response.delete_cookie(COOKIE_NAME, path="/")
    return {"message": "Logged out"}


@router.get("/me")
def me(user: User = Depends(get_current_user)):
    return user_data(user)


@router.get("/pending")
def pending_accounts(
    db: Session = Depends(get_db),
    manager: User = Depends(require_management),
):
    users = db.query(User).filter(User.status == "pending").all()
    return [user_data(user) for user in users]


@router.post("/users/{user_id}/approve")
def approve_user(
    user_id: int,
    data: ApprovalRequest,
    db: Session = Depends(get_db),
    manager: User = Depends(require_management),
):
    allowed_roles = {
        "system_admin",
        "principal",
        "deputy_principal",
        "hod",
        "teacher",
        "student",
        "parent_guardian",
        "administrative_staff",
        "security_duty_officer",
    }

    role = data.role.strip().lower()

    if role not in allowed_roles:
        raise HTTPException(status_code=400, detail="Invalid role")

    if manager.role == "principal" and role in ["system_admin", "principal"]:
        raise HTTPException(status_code=403, detail="Only the system administrator can assign this role")

    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    user.role = role
    user.status = "approved"
    user.is_active = True

    db.commit()
    db.refresh(user)

    return {"message": "Account approved", "user": user_data(user)}


@router.post("/student/change-password")
def student_change_password(data: ChangePasswordRequest, db: Session = Depends(get_db)):
    username = data.username.strip().lower()
    user = db.query(User).filter(User.username == username, User.student_id.isnot(None),
        User.is_active == True, User.status == "approved").first()
    if not user or not verify_password(data.current_password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid admission number or temporary password.")
    student = db.query(Student).filter(Student.id == user.student_id).first()
    if not student: raise HTTPException(status_code=404, detail="Student record not found.")
    if data.current_password.casefold() != student.admission_number.casefold():
        raise HTTPException(status_code=403, detail="Temporary password already replaced. Sign in normally.")
    password=data.new_password
    if not (len(password)>=8 and any(c.isupper() for c in password) and any(c.islower() for c in password)
        and any(c.isdigit() for c in password) and any(not c.isalnum() for c in password)):
        raise HTTPException(status_code=400, detail="Use at least 8 characters with uppercase, lowercase, a number and a special character.")
    if password.casefold()==student.admission_number.casefold():
        raise HTTPException(status_code=400, detail="New password must differ from admission number.")
    user.password_hash=hash_password(password); db.commit()
    return {"message":"Password updated successfully. Please sign in using your new password."}
