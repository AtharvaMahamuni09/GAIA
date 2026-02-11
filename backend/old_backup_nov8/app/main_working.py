from fastapi import FastAPI, Request, Form, HTTPException, Cookie
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
import auth
from database import init_sqlite_db, get_sqlite_db
import json
import os

# Initialize database
print("🔄 Initializing database...")
init_sqlite_db()
print("✅ Database initialized!")

# Create FastAPI app
app = FastAPI(
    title="GAIA Platform",
    description="Generative AI for Automated Assessment in Education", 
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8501", "http://127.0.0.1:8501", "http://localhost:8000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Setup templates and static files
app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")

# ========== BASIC ROUTES ==========

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/register", response_class=HTMLResponse)
async def register_page(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/register")
async def register(
    request: Request,
    email: str = Form(...),
    password: str = Form(...),
    role: str = Form(...),
    institution: str = Form("")
):
    if auth.register_user(email, password, role, institution):
        return RedirectResponse("/login", status_code=303)
    raise HTTPException(status_code=400, detail="User already exists")

@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

@app.post("/login")
async def login(
    request: Request,
    email: str = Form(...),
    password: str = Form(...)
):
    user = auth.authenticate_user(email, password)
    if user:
        response = RedirectResponse("/dashboard", status_code=303)
        response.set_cookie(key="user_id", value=str(user['id']))
        response.set_cookie(key="user_role", value=user['role'])
        response.set_cookie(key="user_email", value=user['email'])
        return response
    raise HTTPException(status_code=401, detail="Invalid credentials")

@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard(request: Request, user_id: str = Cookie(None), user_role: str = Cookie(None)):
    if not user_id:
        return RedirectResponse("/login")
    
    if user_role == "student":
        return RedirectResponse("/student/dashboard")
    elif user_role == "professor":
        return RedirectResponse("/professor/dashboard")
    else:
        raise HTTPException(status_code=400, detail="Invalid role")

@app.get("/student/dashboard", response_class=HTMLResponse)
async def student_dashboard(request: Request, user_id: str = Cookie(None)):
    if not user_id:
        return RedirectResponse("/login")
    
    with get_sqlite_db() as conn:
        submissions = conn.execute(
            "SELECT s.*, a.title as assignment_title FROM submissions s JOIN assignments a ON s.assignment_id = a.id WHERE s.student_id = ?",
            (user_id,)
        ).fetchall()
    
    submissions_list = [dict(sub) for sub in submissions]
    
    return templates.TemplateResponse("student_dashboard.html", {
        "request": request,
        "submissions": submissions_list
    })

@app.get("/professor/dashboard", response_class=HTMLResponse)
async def professor_dashboard(request: Request, user_id: str = Cookie(None)):
    if not user_id:
        return RedirectResponse("/login")
    
    return templates.TemplateResponse("professor_dashboard.html", {
        "request": request,
        "assignments": [],
        "analytics": []
    })

@app.get("/logout")
async def logout():
    response = RedirectResponse("/")
    response.delete_cookie("user_id")
    response.delete_cookie("user_role")
    response.delete_cookie("user_email")
    return response

@app.get("/api/health")
def health_check():
    return {"status": "healthy", "service": "GAIA Backend"}

if __name__ == "__main__":
    import uvicorn
    print("🚀 Starting GAIA Platform on http://localhost:8000")
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
