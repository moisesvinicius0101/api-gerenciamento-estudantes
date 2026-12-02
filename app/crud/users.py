
from google.oauth2 import id_token
from google.auth.transport import requests as g_requests

from config import settings

from sqlalchemy import select
from sqlalchemy.orm import Session

from models.users import User
from models.users import UserRole
from utill.security import hash_password, verify_password

# Hash falso, usado para gastar o mesmo tempo quando o e-mail não existe
_DUMMY_HASH = hash_password("senha-falsa-para-igualar-tempo")


def get_user_by_email(db: Session, email: str) -> User | None:
    return db.scalar(select(User).where(User.email == email.lower()))


def create_user(db: Session, email: str, password: str) -> User | None:
    if get_user_by_email(db, email):
        return None

    new_user = User(email=email.lower(), hashed_password=hash_password(password))
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

def update_user_role(db: Session, user: User, role: UserRole) -> User:
    user.role = role
    db.commit()
    db.refresh(user)
    return user


def authenticate_user(db: Session, email: str, password: str) -> User | None:
    user = get_user_by_email(db, email)
    if not user:
        verify_password(password, _DUMMY_HASH)
        return None
    if not verify_password(password, user.hashed_password):
        return None
    return user

def authenticate_google_user(db: Session, credential: str) -> User | None:
    # 1. valida o token no Google (assinatura, validade e Client ID)
    try:
        info = id_token.verify_oauth2_token(
            credential,
            g_requests.Request(),
            settings.google_client_id,
            clock_skew_in_seconds=10,
        )
    except ValueError as e:
        return None

    # 2. só aceita e-mail verificado
    if not info.get("email_verified"):
        return None

    email = info["email"]

    # 3. acha o usuário (get_user_by_email já faz lower())
    user = get_user_by_email(db, email)
    if user:
        return user

    # 4. cria com role padrão (Google nunca cria admin)
    new_user = User(
        email=email.lower(),
        hashed_password="!google",  # nunca bate com um hash válido
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user