import datetime

from pydantic import BaseModel, Field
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
    email: str
    password: str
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
        
