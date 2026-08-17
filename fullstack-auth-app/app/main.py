from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os
from .database import engine, Base
from .routers import auth, exams, attempts, users, stats

app = FastAPI(
    title="AuthApp",
    description="Fullstack authentication website backend",
    version="1.0.0"
)

Base.metadata.create_all(bind=engine)

app.include_router(auth.router)
app.include_router(exams.router)
app.include_router(attempts.router)
app.include_router(users.router)
app.include_router(stats.router)

# Mount static files
os.makedirs("static", exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
def serve_index():
    return FileResponse("static/index.html")

@app.get("/login")
def serve_login():
    return FileResponse("static/login.html")

@app.get("/register")
def serve_register():
    return FileResponse("static/register.html")

@app.get("/dashboard")
def serve_dashboard():
    return FileResponse("static/dashboard.html")

@app.get("/admin.html")
def serve_admin():
    return FileResponse("static/admin.html")

@app.get("/examiner.html")
def serve_examiner():
    return FileResponse("static/examiner.html")

@app.get("/student.html")
def serve_student():
    return FileResponse("static/student.html")

@app.get("/take_exam.html")
def serve_take_exam():
    return FileResponse("static/take_exam.html")

@app.get("/result.html")
def serve_result():
    return FileResponse("static/result.html")
