import sqlite3
import os

def fix_database_schema():
    """Fix database schema by recreating tables with proper structure"""
    print("🔧 Fixing database schema...")
    
    # Connect directly to the database file
    db_path = 'app/gaia.db'
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    
    try:
        # Drop and recreate assignments table with proper structure
        conn.execute("DROP TABLE IF EXISTS assignments_backup")
        conn.execute("CREATE TABLE assignments_backup AS SELECT * FROM assignments")
        print("✅ Created backup of assignments table")
        
        # Create new assignments table with all required columns
        conn.execute('''
            CREATE TABLE IF NOT EXISTS assignments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                professor_id INTEGER NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                due_date DATETIME,
                assignment_type TEXT NOT NULL,
                correct_answers TEXT,
                total_questions INTEGER DEFAULT 5,
                passing_grade INTEGER DEFAULT 60,
                question_file_path TEXT,
                reference_materials_path TEXT,
                instructions TEXT,
                is_published BOOLEAN DEFAULT TRUE,
                allow_resubmission BOOLEAN DEFAULT FALSE,
                question_type TEXT DEFAULT 'standard',
                FOREIGN KEY (professor_id) REFERENCES users (id)
            )
        ''')
        print("✅ Created new assignments table")
        
        # Copy data back from backup
        conn.execute('''
            INSERT INTO assignments (
                id, title, description, professor_id, created_at, due_date, 
                assignment_type, correct_answers, total_questions, passing_grade,
                question_file_path, reference_materials_path, instructions, is_published
            )
            SELECT 
                id, title, description, professor_id, created_at, due_date, 
                assignment_type, correct_answers, total_questions, passing_grade,
                question_file_path, reference_materials_path, instructions, is_published
            FROM assignments_backup
        ''')
        print("✅ Restored assignments data")
        
        # Drop backup table
        conn.execute("DROP TABLE assignments_backup")
        
        # Ensure submissions table has all required columns
        conn.execute('''
            CREATE TABLE IF NOT EXISTS submissions (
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
        print("✅ Ensured submissions table structure")
        
        conn.commit()
        print("🎯 Database schema fixed successfully!")
        
    except Exception as e:
        print(f"❌ Error fixing database: {e}")
        conn.rollback()
    finally:
        conn.close()

if __name__ == "__main__":
    fix_database_schema()

