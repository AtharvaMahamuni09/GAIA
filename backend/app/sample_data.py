import sqlite3
from datetime import datetime, timedelta

def add_sample_data():
    """Add sample data only if it doesn't exist"""
    conn = sqlite3.connect('gaia.db')
    conn.row_factory = sqlite3.Row
    
    try:
        # Check if sample courses already exist
        existing_courses = conn.execute('SELECT code FROM courses WHERE code IN ("CS101", "CS201", "CS401")').fetchall()
        existing_course_codes = [course['code'] for course in existing_courses]
        
        # Add courses only if they don't exist
        courses_to_add = [
            ('CS101', 'Introduction to Computer Science', 'Fundamentals of programming and computer science', '2024-01-15', '2024-05-15'),
            ('CS201', 'Data Structures and Algorithms', 'Advanced data structures and algorithm analysis', '2024-01-15', '2024-05-15'),
            ('CS401', 'Artificial Intelligence', 'Introduction to AI concepts and techniques', '2024-01-15', '2024-05-15')
        ]
        
        for code, name, description, start_date, end_date in courses_to_add:
            if code not in existing_course_codes:
                conn.execute(
                    'INSERT INTO courses (code, name, description, start_date, end_date) VALUES (?, ?, ?, ?, ?)',
                    (code, name, description, start_date, end_date)
                )
                print(f"Added course: {code}")
        
        conn.commit()
        
        # Get course IDs for assignments
        courses = conn.execute('SELECT id, code FROM courses').fetchall()
        course_map = {course['code']: course['id'] for course in courses}
        
        # Check if sample assignments already exist
        existing_assignments = conn.execute('SELECT title FROM assignments').fetchall()
        existing_assignment_titles = [assignment['title'] for assignment in existing_assignments]
        
        # Add assignments only if they don't exist
        assignments_to_add = [
            ('Programming Basics', 'Basic programming concepts and exercises', course_map['CS101'], '2024-02-28 23:59:00', 100, 1),
            ('Object-Oriented Programming', 'OOP principles and implementation', course_map['CS101'], '2024-03-31 23:59:00', 100, 1),
            ('Linked Lists Implementation', 'Implement and analyze linked lists', course_map['CS201'], '2024-03-15 23:59:00', 100, 1),
            ('AI Ethics Essay', 'Write an essay on ethical implications of AI', course_map['CS401'], '2024-04-30 23:59:00', 100, 1)
        ]
        
        for title, description, course_id, due_date, max_points, ai_detection in assignments_to_add:
            if title not in existing_assignment_titles:
                conn.execute(
                    'INSERT INTO assignments (title, description, course_id, due_date, max_points, ai_detection_enabled) VALUES (?, ?, ?, ?, ?, ?)',
                    (title, description, course_id, due_date, max_points, ai_detection)
                )
                print(f"Added assignment: {title}")
        
        conn.commit()
        print("Sample data setup completed")
        
    except Exception as e:
        print(f"Error adding sample data: {e}")
        conn.rollback()
    finally:
        conn.close()