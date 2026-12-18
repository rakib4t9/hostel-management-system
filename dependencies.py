import os
from datetime import datetime, timedelta, timezone
from typing import Annotated
from urllib.parse import unquote
from dotenv import load_dotenv
from fastapi import Depends, HTTPException, status, Request
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt ,ExpiredSignatureError
from passlib.context import CryptContext
from sqlalchemy.orm import Session

from database import get_db
from models import User

load_dotenv()
SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = "HS256"

bcrypt_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
OAuth2_bearer = OAuth2PasswordBearer(tokenUrl="/login")

db_dependency = Annotated[Session, Depends(get_db)]


def authenticate_user(email, password, db):
    user = db.query(User).filter(User.email == email).first()
    if user is None:
        return False
    if bcrypt_context.verify(password, user.password):
        return user
    return False


def create_access_token(email: str, user_id: int, role: str, expires_date: timedelta):
    encode = {"sub": email, "id": user_id, "role": role}
    expires = datetime.now(timezone.utc) + expires_date
    encode.update({"exp": expires})
    return jwt.encode(encode, SECRET_KEY, algorithm=ALGORITHM)


def get_current_user(request : Request, auto_error = False):
    token = request.cookies.get("access_token")
    if not token:
        if auto_error:
            raise HTTPException(status_code=401, detail="Not authenticated")
        return None

    token = unquote(token)
    if token.startswith("Bearer "):
        token = token[len("Bearer "):]  # Remove "Bearer " prefix
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email = payload.get("sub")
        user_id = payload.get("id")
        role = payload.get("role")

        if email is None or user_id is None:
            raise HTTPException(status_code=401, detail="Invalid token")
        return {"email": email, "id": user_id, "role": role}
    except ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired")
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")


user_dependency = Annotated[dict, Depends(get_current_user)]


def verify_admin(current_user: user_dependency):
    if current_user.get("role") != "Admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Forbidden: Admin access required",
        )
    return current_user