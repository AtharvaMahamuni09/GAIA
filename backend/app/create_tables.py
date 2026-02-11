import sqlite3
import os

def create_tables():
    # Backup existing database if needed
    if os.path.exists('gaia.db'):
        os.rename('gaia.db', 'gaia.db.backup')
        print("Existing database backed up as gaia.db.backup")
    
    conn = sqlite3.connect('gaia.db')
    
    # Courses table
    conn.execute('''
        CREATE TABLE courses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            code TEXT UNIQUE NOT NULL,
            description TEXT,
            start_date DATE,
            end_date DATE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Assignments table
    conn.execute('''
        CREATE TABLE assignments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            course_id INTEGER,
            title TEXT NOT NULL,
            description TEXT,
            due_date DATETIME,
            max_points INTEGER,
            ai_detection_enabled BOOLEAN DEFAULT TRUE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (course_id) REFERENCES courses (id)
        )
    ''')
    
    # Submissions table
    conn.execute('''
        CREATE TABLE submissions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            assignment_id INTEGER,
            student_name TEXT NOT NULL,
            student_email TEXT,
            content TEXT,
            submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            ai_probability REAL DEFAULT 0,
            grade INTEGER,
            feedback TEXT,
            FOREIGN KEY (assignment_id) REFERENCES assignments (id)
        )
    ''')
    
    conn.commit()
    conn.close()
    print("Database tables created successfully!")

if __name__ == "__main__":
    create_tables()
