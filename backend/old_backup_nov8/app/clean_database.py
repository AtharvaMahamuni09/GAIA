from database import get_sqlite_db

def clean_database():
    """Remove all existing assignments and start fresh"""
    print("🧹 Cleaning database - removing all assignments...")
    
    with get_sqlite_db() as conn:
        # Count assignments before cleanup
        assignments_before = conn.execute("SELECT COUNT(*) as count FROM assignments").fetchone()['count']
        submissions_before = conn.execute("SELECT COUNT(*) as count FROM submissions").fetchone()['count']
        
        print(f"📊 Before cleanup: {assignments_before} assignments, {submissions_before} submissions")
        
        # Remove all assignments and submissions
        conn.execute("DELETE FROM submissions")
        conn.execute("DELETE FROM assignments")
        conn.commit()
        
        # Count after cleanup
        assignments_after = conn.execute("SELECT COUNT(*) as count FROM assignments").fetchone()['count']
        submissions_after = conn.execute("SELECT COUNT(*) as count FROM submissions").fetchone()['count']
        
        print(f"📊 After cleanup: {assignments_after} assignments, {submissions_after} submissions")
        print("✅ Database cleaned! Professors can now create fresh assignments.")

if __name__ == "__main__":
    clean_database()

