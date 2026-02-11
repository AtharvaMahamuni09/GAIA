from fastapi import FastAPI, Request, Form, HTTPException, Cookie, Depends
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import auth
from database import init_sqlite_db, get_sqlite_db
from ai_grader_fixed import ai_grader
import json
from datetime import datetime
import os

print("🔄 Initializing GAIA AI Platform...")
init_sqlite_db()
print("✅ Database initialized!")

print("🤖 Initializing AI Grading Engine...")
print(f"🔑 OpenAI API Available: {bool(ai_grader.client)}")

app = FastAPI(title="GAIA Platform - AI Powered Grading")
app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")

def get_current_user(request: Request):
    user_id = request.cookies.get("user_id")
    user_role = request.cookies.get("user_role")
    user_email = request.cookies.get("user_email")
    return {"id": user_id, "role": user_role, "email": user_email} if user_id else None

@app.get("/")
async def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/register")
async def register(email: str = Form(...), password: str = Form(...), role: str = Form(...), institution: str = Form("")):
    try:
        if auth.register_user(email, password, role, institution):
            return RedirectResponse("/login", status_code=303)
        raise HTTPException(status_code=400, detail="User already exists")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Registration failed: {str(e)}")

@app.get("/login")
async def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

@app.post("/login")
async def login(request: Request, email: str = Form(...), password: str = Form(...)):
    user = auth.authenticate_user(email, password)
    if user:
        response = RedirectResponse("/dashboard", status_code=303)
        response.set_cookie(key="user_id", value=str(user['id']))
        response.set_cookie(key="user_role", value=user['role'])
        response.set_cookie(key="user_email", value=user['email'])
        return response
    raise HTTPException(status_code=401, detail="Invalid credentials")

@app.get("/dashboard")
async def dashboard(request: Request, user: dict = Depends(get_current_user)):
    if not user: return RedirectResponse("/login")
    if user['role'] == "student": return RedirectResponse("/student/dashboard")
    elif user['role'] == "professor": return RedirectResponse("/professor/dashboard")
    else: raise HTTPException(status_code=400, detail="Invalid role")

@app.get("/student/dashboard")
async def student_dashboard(request: Request, user: dict = Depends(get_current_user)):
    if not user or user['role'] != 'student': 
        return RedirectResponse("/login")
    
    with get_sqlite_db() as conn:
        # Get all published assignments
        assignments = conn.execute("SELECT * FROM assignments WHERE is_published = 1").fetchall()
        
        # Get student's submissions
        submissions = conn.execute(
            """SELECT s.*, a.title as assignment_title, a.assignment_type, a.allow_resubmission
               FROM submissions s 
               JOIN assignments a ON s.assignment_id = a.id 
               WHERE s.student_id = ? 
               ORDER BY s.submitted_at DESC""", 
            (user['id'],)
        ).fetchall()
    
    # Format submission dates
    submissions_list = []
    for sub in submissions:
        sub_dict = dict(sub)
        if sub_dict['submitted_at']:
            try: 
                date_obj = datetime.strptime(sub_dict['submitted_at'], '%Y-%m-%d %H:%M:%S')
                sub_dict['formatted_date'] = date_obj.strftime('%B %d, %Y at %I:%M %p')
            except: 
                sub_dict['formatted_date'] = sub_dict['submitted_at']
        else: 
            sub_dict['formatted_date'] = 'Recently'
        submissions_list.append(sub_dict)
    
    return templates.TemplateResponse("student_dashboard.html", {
        "request": request, 
        "assignments": assignments, 
        "submissions": submissions_list, 
        "user": user,
        "ai_grader": ai_grader
    })

@app.get("/professor/dashboard")
async def professor_dashboard(request: Request, user: dict = Depends(get_current_user)):
    if not user or user['role'] != 'professor': 
        return RedirectResponse("/login")
    
    with get_sqlite_db() as conn:
        assignments = conn.execute("SELECT * FROM assignments WHERE professor_id = ?", (user['id'],)).fetchall()
    
    return templates.TemplateResponse("professor_dashboard.html", {
        "request": request, 
        "assignments": assignments, 
        "user": user
    })

@app.post("/assignments/create")
async def create_assignment(
    request: Request, 
    title: str = Form(...), 
    description: str = Form(...), 
    assignment_type: str = Form(...), 
    passing_grade: int = Form(60), 
    total_questions: int = Form(5), 
    allow_resubmission: str = Form("false"),
    user: dict = Depends(get_current_user)
):
    if not user or user['role'] != "professor": 
        raise HTTPException(status_code=403, detail="Professors only")
    
    # Set default correct answers for MCQ
    correct_answers = None
    if assignment_type == 'mcq':
        correct_answers = '{"q_1": "A", "q_2": "A", "q_3": "A", "q_4": "A", "q_5": "A"}'
    
    with get_sqlite_db() as conn:
        conn.execute(
            """INSERT INTO assignments (title, description, professor_id, assignment_type, 
               passing_grade, total_questions, correct_answers, allow_resubmission, is_published, created_at) 
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, TRUE, datetime('now'))""", 
            (title, description, user['id'], assignment_type, passing_grade, total_questions, 
             correct_answers, allow_resubmission == "true")
        )
        conn.commit()
    
    return RedirectResponse("/professor/dashboard", status_code=303)

@app.post("/assignments/{assignment_id}/submit-mcq")
async def submit_mcq_assignment(request: Request, assignment_id: int, user: dict = Depends(get_current_user)):
    if not user: 
        return RedirectResponse("/login")
    
    form_data = await request.form()
    student_answers = {key: value for key, value in form_data.items() if key.startswith('q_')}
    
    with get_sqlite_db() as conn:
        assignment = conn.execute("SELECT * FROM assignments WHERE id = ?", (assignment_id,)).fetchone()
        if not assignment: 
            raise HTTPException(status_code=404, detail="Assignment not found")
        
        # Check if already submitted and resubmission not allowed
        existing_submission = conn.execute(
            "SELECT * FROM submissions WHERE assignment_id = ? AND student_id = ?", 
            (assignment_id, user['id'])
        ).fetchone()
        
        if existing_submission and not assignment['allow_resubmission']:
            raise HTTPException(status_code=400, detail="Assignment already submitted. Resubmission not allowed.")
        
        student_answers_json = json.dumps(student_answers)
        grading_result = ai_grader.grade_mcq(
            student_answers_json, 
            assignment['correct_answers'] or '{"q_1": "A", "q_2": "A", "q_3": "A", "q_4": "A", "q_5": "A"}', 
            {
                'passing_grade': assignment['passing_grade'],
                'total_questions': assignment['total_questions'] or len(student_answers)
            }
        )
        
        conn.execute(
            """INSERT INTO submissions (assignment_id, student_id, answers, ai_feedback, ai_grade, 
               strengths, improvements, mcq_correct, mcq_total, mcq_result, time_taken, submitted_at) 
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, datetime('now'))""", 
            (
                assignment_id, user['id'], student_answers_json, 
                grading_result['feedback'], grading_result['grade'],
                json.dumps(grading_result['strengths']), 
                json.dumps(grading_result['improvements']),
                grading_result['correct_count'], grading_result['total_questions'], 
                grading_result['result'], grading_result['time_taken']
            )
        )
        conn.commit()
    
    return RedirectResponse("/student/dashboard", status_code=303)

@app.post("/assignments/{assignment_id}/submit")
async def submit_assignment(
    request: Request, 
    assignment_id: int, 
    answers: str = Form(...),
    user: dict = Depends(get_current_user)
):
    if not user: 
        return RedirectResponse("/login")
    
    with get_sqlite_db() as conn:
        assignment = conn.execute("SELECT * FROM assignments WHERE id = ?", (assignment_id,)).fetchone()
        if not assignment: 
            raise HTTPException(status_code=404, detail="Assignment not found")
        
        # Check if already submitted and resubmission not allowed
        existing_submission = conn.execute(
            "SELECT * FROM submissions WHERE assignment_id = ? AND student_id = ?", 
            (assignment_id, user['id'])
        ).fetchone()
        
        if existing_submission and not assignment['allow_resubmission']:
            raise HTTPException(status_code=400, detail="Assignment already submitted. Resubmission not allowed.")
        
        # For essay assignments, use basic grading
        grading_result = ai_grader.grade_essay(answers)
        
        conn.execute(
            """INSERT INTO submissions (assignment_id, student_id, answers, ai_feedback, ai_grade, 
               strengths, improvements, time_taken, submitted_at) 
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, datetime('now'))""", 
            (
                assignment_id, user['id'], answers,
                grading_result['feedback'], grading_result['grade'],
                json.dumps(grading_result['strengths']), 
                json.dumps(grading_result['improvements']),
                grading_result['time_taken']
            )
        )
        conn.commit()
    
    return RedirectResponse("/student/dashboard", status_code=303)

@app.get("/logout")
async def logout():
    response = RedirectResponse("/")
    response.delete_cookie("user_id")
    response.delete_cookie("user_role")
    response.delete_cookie("user_email")
    return response

if __name__ == "__main__":
    import uvicorn
    print("🚀 Starting GAIA AI Platform with Submission Tracking")
    print("📍 Access at: http://localhost:8000")
    print("🎯 Features: Hide Submitted Assignments + Resubmission Control + AI Grading")
    uvicorn.run(app, host="0.0.0.0", port=8000)
