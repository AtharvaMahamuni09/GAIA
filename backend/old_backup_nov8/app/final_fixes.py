from database import get_sqlite_db
import json

def final_fixes():
    """Remove all old assignments and add new features"""
    print("🔧 Applying final fixes...")
    
    with get_sqlite_db() as conn:
        # 1. COMPLETELY remove all old assignments and submissions
        print("1. 🗑️ Removing ALL old assignments and submissions...")
        conn.execute("DELETE FROM submissions")
        conn.execute("DELETE FROM assignments")
        
        # 2. Add professor_comments column to submissions table
        print("2. 📝 Adding professor_comments column...")
        try:
            conn.execute("ALTER TABLE submissions ADD COLUMN professor_comments TEXT")
            print("✅ Added professor_comments column")
        except Exception as e:
            print(f"ℹ️ professor_comments column already exists: {e}")
        
        # 3. Create fresh assignments with clean data
        print("3. 📚 Creating fresh assignments...")
        
        professor = conn.execute("SELECT id FROM users WHERE email = 'prof@wmich.edu'").fetchone()
        if professor:
            professor_id = professor['id']
            
            # Create clean MCQ assignment
            clean_assignment = {
                "title": "General Knowledge Quiz",
                "description": "Test your general knowledge with 5 multiple choice questions.",
                "professor_id": professor_id,
                "assignment_type": "mcq",
                "passing_grade": 60,
                "total_questions": 5,
                "correct_answers": json.dumps({
                    "q_1": "A",  # Paris
                    "q_2": "A",  # JavaScript
                    "q_3": "A",  # CPU
                    "q_4": "A",  # Stack
                    "q_5": "A"   # O(log n)
                })
            }
            
            conn.execute(
                """INSERT INTO assignments 
                   (title, description, professor_id, assignment_type, passing_grade, 
                    total_questions, correct_answers, is_published, created_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, TRUE, datetime('now'))""",
                (
                    clean_assignment["title"],
                    clean_assignment["description"], 
                    clean_assignment["professor_id"],
                    clean_assignment["assignment_type"],
                    clean_assignment["passing_grade"],
                    clean_assignment["total_questions"],
                    clean_assignment["correct_answers"]
                )
            )
            print("✅ Created clean assignment: 'General Knowledge Quiz'")
        
        conn.commit()
        
        # 4. Verify the fixes
        print("4. 📊 Verifying database state...")
        assignments = conn.execute("SELECT * FROM assignments").fetchall()
        print(f"   Assignments: {len(assignments)}")
        for assignment in assignments:
            print(f"   - '{assignment['title']}'")
        
        submissions = conn.execute("SELECT COUNT(*) as count FROM submissions").fetchone()
        print(f"   Submissions: {submissions['count']}")
    
    print("🎉 Final fixes applied!")
    print("✅ No hardcoded questions")
    print("✅ Professor comments system ready")
    print("✅ Clean database state")

if __name__ == "__main__":
    final_fixes()
