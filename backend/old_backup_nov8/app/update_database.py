import sqlite3
from database import get_sqlite_db

def update_database_schema():
    """Update database schema to track submissions and custom questions"""
    with get_sqlite_db() as conn:
        # Add submission tracking column
        try:
            conn.execute("ALTER TABLE assignments ADD COLUMN allow_resubmission BOOLEAN DEFAULT FALSE")
            print("✅ Added allow_resubmission column")
        except:
            print("✅ allow_resubmission column already exists")

        # Create custom questions table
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

        # Add question_type to assignments
        try:
            conn.execute("ALTER TABLE assignments ADD COLUMN question_type TEXT DEFAULT 'standard'")
            print("✅ Added question_type column")
        except:
            print("✅ question_type column already exists")

        conn.commit()

if __name__ == "__main__":
    update_database_schema()
    print("🎯 Database schema updated successfully!")
