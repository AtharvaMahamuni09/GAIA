import sqlite3
from database import get_sqlite_db

def fix_database_schema():
    """Fix database schema by adding missing columns"""
    print("🔧 Fixing database schema...")
    
    with get_sqlite_db() as conn:
        # Check if allow_resubmission column exists
        try:
            conn.execute("ALTER TABLE assignments ADD COLUMN allow_resubmission BOOLEAN DEFAULT FALSE")
            print("✅ Added allow_resubmission column to assignments")
        except sqlite3.OperationalError as e:
            if "duplicate column name" in str(e):
                print("✅ allow_resubmission column already exists")
            else:
                print(f"❌ Error adding column: {e}")

        # Check if we have all required columns for the new features
        try:
            # Add any other missing columns that might be needed
            conn.execute("ALTER TABLE assignments ADD COLUMN question_type TEXT DEFAULT 'standard'")
            print("✅ Added question_type column")
        except sqlite3.OperationalError as e:
            if "duplicate column name" in str(e):
                print("✅ question_type column already exists")
        
        # Create assignment_questions table if it doesn't exist
        conn.execute('''
            CREATE TABLE IF NOT EXISTS assignment_questions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                assignment_id INTEGER NOT NULL,
                question_text TEXT NOT NULL,
                option_a TEXT NOT NULL,
                option_b TEXT NOT NULL,
                option_c TEXT NOT NULL,
                option_d TEXT NOT NULL,
                correct_answer TEXT NOT NULL,
                question_order INTEGER DEFAULT 0,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (assignment_id) REFERENCES assignments (id) ON DELETE CASCADE
            )
        ''')
        print("✅ Created assignment_questions table")
        
        conn.commit()
    
    print("🎯 Database schema fixed successfully!")

if __name__ == "__main__":
    fix_database_schema()
