import os
from django.template import response
from dotenv import load_dotenv
from fastapi import APIRouter, Depends, HTTPException, status, Response
from fastapi.security import OAuth2PasswordBearer,OAuth2PasswordRequestForm
from pydantic import BaseModel
from datetime import datetime, timedelta,timezone
from database import Sessionlocal
from models import Student, User
from sqlalchemy.orm import Session
from fastapi.responses import JSONResponse
from passlib.context import CryptContext
from typing import Annotated
from jose import jwt,JWTError
from router.admin import create_student, verify_admin
from schemas.student import userCreate
from dependencies import create_access_token, authenticate_user, db_dependency, user_dependency

router = APIRouter()

bcrypt_context = CryptContext(schemes=["bcrypt"], deprecated = "auto")
OAuth2_bearer = OAuth2PasswordBearer(tokenUrl = "/admin/auth/login")

load_dotenv()
SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = 'HS256'

    


def hash_password(password: str):
    return bcrypt_context.hash(password)


def create_student_record(db: Session, user_id: int, user_data):
    student_profile = Student(
        id = user_id,
        name = getattr(user_data, "name","") or "",
        roll = getattr(user_data, "roll", None),
        department = getattr(user_data, "department","") or "",
        phone = getattr(user_data, "phone","") or "",
        guardian_name = getattr(user_data, "guardian_name", None),
        guardian_phone = getattr(user_data, "guardian_phone", None),
        address = getattr(user_data, "address", None)
    )
    db.add(student_profile)
    

@router.post("/student/register")
def register_user(user_data: userCreate, db: db_dependency):
    existing_user = db.query(User).filter(User.email == user_data.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="User with this email already exists")

    hashed_password = hash_password(user_data.password)
    new_user = User(
        name = user_data.name,
        roll = user_data.roll,
        department = user_data.department,
        email = user_data.email,
        password = hashed_password
    )
    db.add(new_user)
    db.flush()
    
    create_student_record(db,new_user.id, user_data)
    
    db.commit()
    db.refresh(new_user)

    return {"message": "User registered successfully", "user_id": new_user.id}


@router.post("/admin/register/student", dependencies = [Depends(verify_admin)])
def register_student(student_data: userCreate, db: db_dependency):
    existing_user = db.query(User).filter(User.email == student_data.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Student with this email already exists")

    hashed_password = hash_password(student_data.password)
    new_student = User(
        name = student_data.name,
        roll = student_data.roll,
        department = student_data.department,
        email = student_data.email,
        password = hashed_password,
        role = "Student"
    )
    db.add(new_student)
    db.flush()
    create_student_record(db,new_student.id, student_data)
    
    db.commit()
    db.refresh(new_student)

    return {"message": "Student registered successfully", "student_id": new_student.id}


@router.post("/login")
def user_login(db: db_dependency,form_data : Annotated[OAuth2PasswordRequestForm, Depends()]):
    user = authenticate_user(form_data.username, form_data.password,db)
    if not  user:
        raise HTTPException(status_code=401 , detail='Incorrect email or password')
    token = create_access_token(user.email, user.id,user.role, timedelta(minutes = 60))
    
    response.set_cookie(key="access_token",value=f"Bearer {token}",httponly=True,samesite = "none",secure=True,max_age=3600,path="/")
    return {"message": " Login successful","access_token": token}

@router.post("/logout")
def user_logout(response: Response):
    response.delete_cookie(key="access_token", path="/")
    return {"message": "Logged out successfully"}