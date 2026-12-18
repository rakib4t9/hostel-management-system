from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import engine
from models import Base
from router import admin, auth, student

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://nibas.vercel.app",
        "https://hostel-management-system-f6yx.onrender.com",
        ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

Base.metadata.create_all(bind=engine)

app.include_router(auth.router)
app.include_router(student.router)
app.include_router(admin.router)

@app.get("/")
def root():
    return {"message": "Welcome to the Hostel Management System API!"}