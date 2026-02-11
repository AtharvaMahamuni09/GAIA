from database import get_sqlite_db

def create_test_assignment():
    """Create a test MCQ assignment"""
    print("📝 Creating test MCQ assignment...")
    
    with get_sqlite_db() as conn:
        # Check if professor exists
        professor = conn.execute("SELECT id FROM users WHERE email = 'prof@wmich.edu'").fetchone()
        if not professor:
            print("❌ Professor not found")
            return
        
        professor_id = professor['id']
        
        # Check if assignment already exists
        existing = conn.execute("SELECT id FROM assignments WHERE title = 'Test MCQ Assignment'").fetchone()
        if existing:
            print("✅ Test assignment already exists")
            return
        
        # Create test assignment
        conn.execute(
            """INSERT INTO assignments 
               (title, description, professor_id, assignment_type, passing_grade, total_questions, correct_answers, is_published, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, TRUE, datetime('now'))""",
            (
                "Test MCQ Assignment",
                "This is a test multiple choice assignment with 5 questions.",
                professor_id,
                "mcq",
                60,
                5,
                '{"q_1": "A", "q_2": "B", "q_3": "C", "q_4": "D", "q_5": "A"}'
            )
        )
        conn.commit()
        print("✅ Test MCQ assignment created successfully!")
        
        # Show assignments
        assignments = conn.execute("SELECT id, title, assignment_type FROM assignments").fetchall()
        print(f"📊 Current assignments: {len(assignments)}")
        for assignment in assignments:
            print(f"   - ID {assignment['id']}: {assignment['title']} ({assignment['assignment_type']})")

if __name__ == "__main__":
    create_test_assignment()
