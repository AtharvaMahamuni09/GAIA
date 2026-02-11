import sqlite3
import os

def reset_database_complete():
    """Completely reset the database with correct schema"""
    print("🔄 Completely resetting database...")
    
    # Remove existing database
    if os.path.exists('app/gaia.db'):
        os.remove('app/gaia.db')
        print("✅ Removed old database")
    
    # Create new database with proper schema
    conn = sqlite3.connect('app/gaia.db')
    conn.row_factory = sqlite3.Row
    
    try:
        # Create users table with CORRECT columns
        conn.execute('''
            CREATE TABLE users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL,
                institution TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        print("✅ Created users table with password_hash column")
        
        # Create assignments table
        conn.execute('''
            CREATE TABLE assignments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                professor_id INTEGER NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                assignment_type TEXT NOT NULL,
                correct_answers TEXT,
                total_questions INTEGER DEFAULT 5,
                passing_grade INTEGER DEFAULT 60,
                is_published BOOLEAN DEFAULT TRUE,
                FOREIGN KEY (professor_id) REFERENCES users (id)
            )
        ''')
        print("✅ Created assignments table")
        
        # Create submissions table
        conn.execute('''
            CREATE TABLE submissions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                assignment_id INTEGER NOT NULL,
                student_id INTEGER NOT NULL,
                answers TEXT NOT NULL,
                ai_feedback TEXT,
                ai_grade INTEGER,
                strengths TEXT,
                improvements TEXT,
                mcq_correct INTEGER DEFAULT 0,
                mcq_total INTEGER DEFAULT 0,
                mcq_result TEXT,
                time_taken REAL,
                submitted_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                is_graded BOOLEAN DEFAULT TRUE,
                FOREIGN KEY (assignment_id) REFERENCES assignments (id),
                FOREIGN KEY (student_id) REFERENCES users (id)
            )
        ''')
        print("✅ Created submissions table")
        
        conn.commit()
        print("🎯 Database completely reset with correct schema!")
        
    except Exception as e:
        print(f"❌ Error resetting database: {e}")
        conn.rollback()
    finally:
        conn.close()

if __name__ == "__main__":
    reset_database_complete()
