import datetime
import re
from pydantic import BaseModel, EmailStr, Field,field_validator
from typing import Optional

class StudentCreate(BaseModel):
    name: str
    roll: int
    department: str
    phone: str
    guardian_name: Optional[str] = None
    guardian_phone: Optional[str] = None
    address: Optional[str] = None
    
class userCreate(BaseModel):
    name: str
    roll : int
    department : str
    email: EmailStr
    password: str
    
    @field_validator("password")
    @classmethod
    def validate_password(cls, value):
        if len(value) <8:
            raise ValueError("Password must be at least 8 characters long")
        if not re.search(r"[A-Z]", value):
            raise ValueError("Password must contain at least one uppercase letter")
        if not re.search(r"[a-z]", value):
            raise ValueError("Password must contain at least one lowercase letter")
        if not re.search(r"\d", value):
            raise ValueError("Password must contain at least one digit")
        if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", value):
            raise ValueError("Password must contain at least one special character")
        return value
    # role: Optional[str] = "Student"

    
    
class StudentOut(StudentCreate):
    id : int
    class Config:
        from_attributes = True
        


class ComplaintCreate(BaseModel):

    description: str
    
class ComplaintOut(BaseModel):
    id: int
    description: str
    status: str
    created_at: datetime.datetime

    class Config:
        from_attributes = True


class FeedbackCreate(BaseModel):
    description: str
    rating: int = Field(ge=1, le=5)
    

class FeedbackOut(BaseModel):
    id: int
    description: str
    rating: int
    created_at: datetime.datetime

    class Config:
        from_attributes = True
        
