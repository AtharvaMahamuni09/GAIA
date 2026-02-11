import sqlite3
from database import get_sqlite_db

def verify_database():
    print("🔍 VERIFYING DATABASE STRUCTURE...")
    print("=" * 50)
    
    with get_sqlite_db() as conn:
        # Check submissions table columns
        columns = conn.execute("PRAGMA table_info(submissions)").fetchall()
        column_names = [col[1] for col in columns]
        
        print("📋 submissions table columns:")
        for col in columns:
            print(f"   - {col[1]} ({col[2]})")
        
        # Check if we have all required columns
        required_columns = ['assignment_id', 'student_id', 'answers', 'ai_feedback', 'ai_grade', 'submitted_at']
        missing_columns = [col for col in required_columns if col not in column_names]
        
        if missing_columns:
            print(f"❌ MISSING COLUMNS: {missing_columns}")
        else:
            print("✅ All required columns present")
        
        # Check some sample data
        print(f"\n📊 Sample submissions count: {conn.execute('SELECT COUNT(*) FROM submissions').fetchone()[0]}")
        print(f"📊 Sample assignments count: {conn.execute('SELECT COUNT(*) FROM assignments').fetchone()[0]}")
        
        # Show recent submissions with timestamps
        recent_subs = conn.execute('''
            SELECT s.id, a.title, s.submitted_at, s.ai_grade, s.mcq_correct, s.mcq_total 
            FROM submissions s 
            JOIN assignments a ON s.assignment_id = a.id 
            ORDER BY s.submitted_at DESC 
            LIMIT 3
        ''').fetchall()
        
        if recent_subs:
            print(f"\n⏰ Recent submissions:")
            for sub in recent_subs:
                print(f"   - {sub[1]}: {sub[2]} | Grade: {sub[3]}% | MCQ: {sub[4]}/{sub[5]}")
        else:
            print("\n📭 No submissions yet")

if __name__ == "__main__":
    verify_database()
