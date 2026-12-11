from fastapi import APIRouter, HTTPException, Depends, status
from fastapi.responses import JSONResponse
from typing import Annotated

from pytest import Session

from dependencies import db_dependency, verify_admin, user_dependency
from models import Student, complaints, feedbacks
from schemas.student import ComplaintCreate, FeedbackCreate, StudentCreate
from router.admin import StudentUpdate, get_db

router = APIRouter()


@router.get("/profile", status_code = status.HTTP_200_OK)
def student_profile(current_user: user_dependency, db: db_dependency):
    student = db.query(Student).filter(Student.id == current_user.get("id")).first()
    if not student:
        raise HTTPException(status_code = status.HTTP_404_NOT_FOUND, detail="Student not found")
    return {
        "data": {
            "id": student.id,
            "name": student.name,
            "roll": student.roll,
            "department": student.department,
            "phone": student.phone,
            "guardian_name": student.guardian_name,
            "guardian_phone": student.guardian_phone,
            "address": student.address
        }
    }


@router.put("/students/{student_roll}", status_code = status.HTTP_200_OK)
def update_student(current_user : user_dependency, student_data: StudentUpdate, db: db_dependency):
    student = db.query(Student).filter(Student.roll == current_user.roll).first()
    
    if not student:
        raise HTTPException(status_code = status.HTTP_404_NOT_FOUND, detail ="Student not found")
    
    update_data = student_data.dict(exclude_unset=True)
    if "roll" in update_data:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Roll number cannot be updated")
    
    for key, value in student_data.model_dump(exclude_unset=True).items():
        setattr(student, key, value)

    db.commit()
    db.refresh(student)
    return{"message": "Student updated"}


@router.get("/room", status_code = status.HTTP_200_OK)
def get_student_room(current_user: user_dependency, db: db_dependency):
    student = db.query(Student).filter(Student.id == current_user.get("id")).first()
    if not student:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student not found")

    room = student.room
    if not room:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={"message": "No room assigned to this student"},
        )

    return {
        "data": {
            "room_number": room.room_number,
            "bulding_name": room.building.name,
            "floor_number": room.floor_number,
            "room_type": room.room_type,
            "capacity": room.capacity,
        },
    }
    
    
@router.post("/complaints", status_code = status.HTTP_201_CREATED)
def create_complaint(current_user:user_dependency,data: ComplaintCreate,db: db_dependency):
    
    complaint = complaints(
        description = data.description,
        student_id = current_user.get("id"),
    )
    db.add(complaint)
    db.commit()
    db.refresh(complaint)
    return complaint
    
@router.post("/feedbacks", status_code = status.HTTP_201_CREATED)
def create_feedback(current_user : user_dependency, data: FeedbackCreate,db: db_dependency):
    feedback = feedbacks(
        description = data.description,
        rating = data.rating,
        student_id = current_user.get("id"),
    )
    db.add(feedback)
    db.commit()
    db.refresh(feedback)
    return feedback
