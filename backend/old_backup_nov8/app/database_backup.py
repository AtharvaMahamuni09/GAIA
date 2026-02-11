import sqlite3
from contextlib import contextmanager

DATABASE_URL = "file:./gaia.db"

@contextmanager
def get_db():
    conn = sqlite3.connect("gaia.db")
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()

def init_db():
    with get_db() as conn:
        # Users table
        conn.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                role TEXT NOT NULL,
                institution TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Assignments table
        conn.execute('''
            CREATE TABLE IF NOT EXISTS assignments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                professor_id INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                due_date TIMESTAMP,
                assignment_type TEXT DEFAULT 'essay',
                correct_answers TEXT,
                total_questions INTEGER DEFAULT 0,
                passing_grade INTEGER DEFAULT 60,
                question_file_path TEXT,
                reference_materials_path TEXT,
                instructions TEXT,
                is_published BOOLEAN DEFAULT TRUE,
                FOREIGN KEY (professor_id) REFERENCES users (id)
            )
        ''')
        
        # Submissions table
        conn.execute('''
            CREATE TABLE IF NOT EXISTS submissions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                assignment_id INTEGER,
                student_id INTEGER,
                answers TEXT,
                submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                ai_feedback TEXT,
                ai_grade REAL,
                strengths TEXT,
                improvements TEXT,
                is_graded BOOLEAN DEFAULT FALSE,
                mcq_correct INTEGER DEFAULT 0,
                mcq_total INTEGER DEFAULT 0,
                mcq_result TEXT DEFAULT 'pending',
                time_taken INTEGER DEFAULT 0,
                FOREIGN KEY (assignment_id) REFERENCES assignments (id),
                FOREIGN KEY (student_id) REFERENCES users (id)
            )
        ''')
        
        conn.commit()
        print("✅ Database initialized successfully!")
