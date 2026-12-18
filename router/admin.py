from decimal import Decimal
from typing import Annotated, Literal
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload
from schemas.student import  StudentOut
from dependencies import db_dependency, user_dependency
from database import Sessionlocal
from models import Room, Student, complaints, feedbacks

router = APIRouter()


def get_db():
    db = Sessionlocal()
    try:
        yield db
    finally:
        db.close




def verify_admin(current_user: user_dependency):
    if current_user.get("role") != "Admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Forbidden: Admin access required",
        )
    return current_user


class RoomCreate(BaseModel):
    building_name: str
    floor: str
    room_number: str
    capacity: int
    rent_per_seat: Decimal
    room_type: str


class StudentCreate(BaseModel):
    name: str
    roll: int
    department: str
    phone: str
    guardian_name: str | None = None
    guardian_phone: str | None = None
    address: str | None = None
    
class StudentUpdate(BaseModel):
    name: str | None = None
    department: str | None = None
    phone: str | None = None
    guardian_name: str | None = None
    guardian_phone: str | None = None
    address: str | None = None


class ComplaintStatusUpdate(BaseModel):
    status: Literal["Pending", "Resolved"]





@router.get("/admin/students", dependencies = [Depends(verify_admin)], status_code = status.HTTP_200_OK)
def get_students(db: db_dependency):
    students = db.query(Student).all()
    return students





@router.post("/admin/rooms", dependencies = [Depends(verify_admin)], status_code = status.HTTP_201_CREATED)
def create_room(room_data: RoomCreate,db: db_dependency):
    existing = db.query(Room).filter(Room.room_number == room_data.room_number).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Room number already exists",
        )

    new_room = Room(
        building_name= room_data.building_name,
        floor = room_data.floor,
        room_number=room_data.room_number,
        capacity=room_data.capacity,
        rent_per_seat=room_data.rent_per_seat,
        room_type=room_data.room_type,
        status="Available",
    )
    db.add(new_room)
    db.commit()
    db.refresh(new_room)

    return {
        "message": "Room created successfully",
        "data": {
            "id": new_room.id,
            "building_name" : new_room.building_name,
            "floor" : new_room.floor,
            "room_number": new_room.room_number,
            "capacity": new_room.capacity,
            "rent_per_seat": str(new_room.rent_per_seat),
            "room_type" : new_room.room_type,
            "status": new_room.status,
        },
    }





@router.get("/admin/rooms", dependencies = [Depends(verify_admin)], status_code = status.HTTP_200_OK)
def list_rooms(db: db_dependency):
    rooms = db.query(Room).all()
    return {
        "message": "Rooms fetched successfully",
        "data": [
            {
                "id": r.id,
                "building_name" : r.building_name,
                "floor" : r.floor,
                "room_number": r.room_number,
                "capacity": r.capacity,
                "rent_per_seat": str(r.rent_per_seat),
                "room_type" : r.room_type,
                "status": r.status,
            }
            for r in rooms
        ],
    }




@router.post("/admin/students", dependencies = [Depends(verify_admin)], status_code = status.HTTP_201_CREATED)
def create_student(student_data: StudentCreate,db: db_dependency):
    exsisting_student = db.query(Student).filter(Student.roll == student_data.roll).first()
    
    if exsisting_student:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Student with this roll number already exists",
        )
    new_student = Student(
        name = student_data.name,
        roll = student_data.roll,
        department = student_data.department,
        phone = student_data.phone,
        guardian_name = student_data.guardian_name,
        guardian_phone = student_data.guardian_phone,
        address = student_data.address,
        is_active = True,
    )
    db.add(new_student)
    db.commit()
    db.refresh(new_student)

    return {
        "message": "Student added successfully",
        "data": {
            "id": new_student.id,
            "name": new_student.name,
            "roll": new_student.roll,
            "department": new_student.department,
            "phone": new_student.phone,
            "is_active": new_student.is_active,
        },
    }
    
    
    
    
@router.get("/admin/complaints", dependencies = [Depends(verify_admin)], status_code = status.HTTP_200_OK)
def all_complaints(db: db_dependency, complaint_status : str | None = None):
        query = db.query(complaints).options(joinedload(complaints.student))
        if complaint_status:
            query = query.filter(complaints.status == complaint_status)
        items = query.order_by(complaints.created_at.desc()).all()
        return[
            {
                "id" : c.id,
                "description": c.description,
                "status": c.status,
                "created_at": c.created_at,
                "student_name": c.student.name,
                "student_roll": c.student.roll,
            }
            for c in items
        ]







@router.get("/admin/feedbacks", dependencies=[Depends(verify_admin)], status_code=status.HTTP_200_OK)
def all_feedbacks(db: db_dependency):
    items = db.query(feedbacks).options(joinedload(feedbacks.student)).order_by(feedbacks.created_at.desc())
    return [
        {
            "id": f.id,
            "description": f.description,
            "rating": f.rating,
            "created_at": f.created_at,
            "student_name": f.student.name,
            "student_roll": f.student.roll,
        }
        for f in items
    ]





@router.get("/admin/rooms/availability", dependencies=[Depends(verify_admin)], status_code=status.HTTP_200_OK)
def rooms_availability(db: db_dependency, only_available: bool = False):
    rows = (
        db.query(Room, func.count(Student.id).label("occupied"))
        .outerjoin(Student, Student.id == Room.id)
        .group_by(Room.id)
        .all()
    )
    result = []
    for room, occupied in rows:
        available = room.capacity - occupied
        if only_available and available <= 0:
            continue
        result.append({
            "room_number": room.room_number,
            "building_name": room.building.name,
            "capacity": room.capacity,
            "occupied": occupied,
            "available": available,
        })
    return result




@router.get("/admin/complaints/pending-count", dependencies=[Depends(verify_admin)], status_code=status.HTTP_200_OK)
def pending_complaints_count(db: db_dependency):
    count = db.query(func.count(complaints.id)).filter(complaints.status == "Pending").scalar()
    return {"count": count}



@router.get("/admin/summary", dependencies=[Depends(verify_admin)], status_code=status.HTTP_200_OK)
def dashboard_summary(db: db_dependency):
    return {
        "total_students": db.query(func.count(Student.id)).scalar(),
        "total_rooms": db.query(func.count(Room.id)).scalar(),
        "pending_complaints": db.query(func.count(complaints.id)).filter(complaints.status == "Pending").scalar(),
        "average_rating": db.query(func.avg(feedbacks.rating)).scalar(),
    }



@router.get("/admin/students/{roll}", dependencies=[Depends(verify_admin)], status_code = status.HTTP_200_OK)
def get_student(roll: int, db: db_dependency):
    student = db.query(Student).filter(Student.roll == roll).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    return student

@router.patch("/admin/complaints/{complaint_id}", dependencies=[Depends(verify_admin)], status_code = status.HTTP_200_OK)
def update_complaint_status(complaint_id: int, data: ComplaintStatusUpdate, db: db_dependency):
    
    complaint = db.query(complaints).filter(complaints.id == complaint_id).first()
    if not complaint:
        raise HTTPException(status_code=404, detail="Complaint not found")
    complaint.status = data.status
    db.commit()
    return {"message": "Status updated"}