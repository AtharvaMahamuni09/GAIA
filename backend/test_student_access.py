# test_student_access.py
import requests
import json
import time

BASE_URL = "http://localhost:8000"

def test_student_access():
    print("🧪 Testing Student Access to Assignments...")
    print("=" * 50)
    
    # Wait a moment for server to be ready
    time.sleep(2)
    
    # Test 1: Get student courses
    print("\n1. 📚 Getting student courses...")
    try:
        response = requests.get(f"{BASE_URL}/api/student/courses?student_email=student1@gaia.edu", timeout=10)
        if response.status_code == 200:
            courses = response.json()
            print(f"✅ SUCCESS: Student has {len(courses)} courses:")
            for course in courses:
                print(f"   - {course['name']} ({course['code']})")
                print(f"     Assignments: {course.get('assignment_count', 0)}")
        else:
            print(f"❌ FAILED: Status {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"❌ ERROR: Could not connect to server - {e}")
        print("   Make sure your FastAPI server is running on http://localhost:8000")
        return False
    
    # Test 2: Get assignments for first course
    if courses:
        course_id = courses[0]['id']
        course_name = courses[0]['name']
        print(f"\n2. 📝 Getting assignments for course: {course_name}")
        response = requests.get(f"{BASE_URL}/api/student/assignments?course_id={course_id}&student_email=student1@gaia.edu", timeout=10)
        if response.status_code == 200:
            assignments = response.json()
            print(f"✅ SUCCESS: Found {len(assignments)} assignments:")
            for assignment in assignments:
                due_date = assignment['due_date'].split('T')[0] if 'T' in assignment['due_date'] else assignment['due_date']
                print(f"   - {assignment['title']}")
                print(f"     Type: {assignment['assignment_type']}, Due: {due_date}")
        else:
            print(f"❌ FAILED: Status {response.status_code} - {response.text}")
            return False
    
    # Test 3: Check debug endpoint
    print(f"\n3. 🔍 Checking database state...")
    response = requests.get(f"{BASE_URL}/api/debug/enrollments", timeout=10)
    if response.status_code == 200:
        debug_info = response.json()
        print(f"✅ SUCCESS: Database has {debug_info['total_enrollments']} enrollments and {debug_info['total_assignments']} assignments")
        
        # Show some enrollment details
        if debug_info['enrollments']:
            print(f"   Sample enrollments:")
            for i, enroll in enumerate(debug_info['enrollments'][:3]):  # Show first 3
                print(f"     {i+1}. {enroll['student_email']} → {enroll['course_name']}")
        
        # Show some assignment details  
        if debug_info['assignments']:
            print(f"   Sample assignments:")
            for i, assign in enumerate(debug_info['assignments'][:3]):  # Show first 3
                print(f"     {i+1}. {assign['title']} → {assign['course_name']}")
    else:
        print(f"❌ FAILED: Status {response.status_code} - {response.text}")
    
    # Test 4: Test teacher access
    print(f"\n4. 👨‍🏫 Testing teacher access...")
    response = requests.get(f"{BASE_URL}/api/teacher/courses", timeout=10)
    if response.status_code == 200:
        teacher_courses = response.json()
        print(f"✅ SUCCESS: Teacher has {len(teacher_courses)} courses")
    else:
        print(f"❌ FAILED: Status {response.status_code} - {response.text}")
    
    print("\n" + "=" * 50)
    print("🎯 TEST COMPLETED!")
    print("If you see assignments above, students can now see teacher-created assignments!")
    
    return True

def quick_fix_check():
    """Quick check for common issues"""
    print("\n🔧 Quick Fix Check:")
    print("1. Make sure you replaced main.py with the new version")
    print("2. Make sure you deleted the old database (rm app/gaia.db)")
    print("3. Make sure FastAPI server is running")
    print("4. Try creating a new course and assignment as teacher")
    print("5. Login as student1@gaia.edu to check")

if __name__ == "__main__":
    print("GAIA Student Access Test")
    print("Make sure your FastAPI server is running on http://localhost:8000")
    print()
    
    test_student_access()
    quick_fix_check()
