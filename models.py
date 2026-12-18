from sqlalchemy import Column, Integer, String, DateTime, Numeric, UniqueConstraint
from database import Base
from decimal import Decimal
from sqlalchemy import Float, ForeignKey,Date, Boolean
from datetime import date, datetime, timezone
from typing import Optional
from sqlalchemy.orm import relationship


class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key = True)
    name = Column(String(100), nullable = False)
    roll = Column(Integer, unique=True, index=True, nullable=True)
    department = Column(String(100), nullable= True)
    email = Column(String(180), unique=True, index=True)
    password = Column("hashed_password", String(255))
    role = Column(String(30), default = "Student")
    


class Student(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    roll = Column(Integer, unique = True, index = True, nullable=False)
    department = Column(String(100), nullable=False)
    phone = Column(String(20), index= True ,nullable=False)
    guardian_name = Column(String(100))
    guardian_phone = Column(String(20))
    address = Column(String(255))
    is_active = Column(Boolean, default=True)
    
    allocations = relationship("Allocation", back_populates="student")
    bills = relationship("Bill", back_populates="student")



class Room(Base):
    __tablename__ = "rooms"
    __tableargs__ = (
        UniqueConstraint("building_name", "floor", "room_number", name="unique_room_constraint"),
    )
    
    id = Column(Integer,primary_key = True, index= True)
    room_number = Column(String, index= True,nullable=False)
    building_name = Column(String,index= True)
    floor = Column(String, index= True)
    capacity = Column(Integer, nullable=False)
    rent_per_seat = Column(Numeric(10, 2), nullable=False)
    room_type = Column(String,index=True)
    status = Column(String, default= "Available")
    
    allocations = relationship("Allocation", back_populates="room")



class Allocation(Base):
    __tablename__ = "allocations"
    
    id = Column(Integer, primary_key= True)
    student_id = Column(ForeignKey("students.id"), index= True)
    room_id = Column(ForeignKey("rooms.id"),index = True)
    assigned_date = Column(Date)
    vacated_date = Column(Date, nullable=True)
    is_current = Column(Boolean, default= True)
    
    student = relationship("Student", back_populates="allocations")
    room = relationship("Room", back_populates="allocations")
    bills = relationship("Bill", back_populates="allocation")


class Bill(Base):
    __tablename__ = "bills"
    
    id = Column(Integer,primary_key= True)
    student_id = Column(ForeignKey("students.id"), index= True)
    allocatin_id = Column(ForeignKey("allocations.id"), index = True)
    billing_month = Column(String(7),index= True)
    amount = Column(Float(10,2))
    paid_amount = Column(Numeric(10, 2), default=Decimal("0.00"))
    status = Column(String(20), default= "Unpaid")
    
    student = relationship("Student", back_populates= "bills")
    allocation = relationship("Allocation", back_populates= "bills")
    
    
class complaints(Base):
    __tablename__ = "complaints"
    
    id = Column(Integer, primary_key= True)
    student_id = Column(ForeignKey("students.id"), index= True)
    description = Column(String(255), nullable=False)
    status = Column(String(20), default= "Pending")
    created_at = Column(DateTime, default=datetime.now(timezone.utc))
    
    student = relationship("Student", backref="complaints")
    
class feedbacks(Base):
    __tablename__ = "feedbacks"
    
    id = Column(Integer, primary_key= True)
    student_id = Column(ForeignKey("students.id"), index= True)
    description = Column(String(255), nullable=False)
    rating = Column(Integer, nullable=False)
    created_at = Column(DateTime, default = datetime.now(timezone.utc))
    
    student = relationship("Student", backref="feedbacks")
    