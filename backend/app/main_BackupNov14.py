from flask import Flask, request, jsonify, render_template
from datetime import datetime
import sqlite3
import os
import random

app = Flask(__name__)

# Database configuration
DATABASE = 'gaia.db'

def get_db_connection():
    """Create and return a database connection"""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

# =============================================================================
# TEACHER API ROUTES
# =============================================================================

@app.route('/api/courses', methods=['GET', 'POST'])
def courses_api():
    """Handle courses - GET all courses or POST new course"""
    conn = get_db_connection()
    
    if request.method == 'GET':
        # Get all courses from database
        courses = conn.execute('SELECT * FROM courses').fetchall()
        conn.close()
        return jsonify([dict(course) for course in courses])
    
    elif request.method == 'POST':
        # Create a new course
        data = request.get_json()
        conn.execute('''
            INSERT INTO courses (name, code, description, start_date, end_date)
            VALUES (?, ?, ?, ?, ?)
        ''', (data['name'], data['code'], data['description'], data['start_date'], data['end_date']))
        conn.commit()
        course_id = conn.execute('SELECT last_insert_rowid()').fetchone()[0]
        conn.close()
        return jsonify({'id': course_id, **data})

@app.route('/api/courses/<int:course_id>', methods=['DELETE'])
def delete_course(course_id):
    """Delete a specific course by ID"""
    conn = get_db_connection()
    conn.execute('DELETE FROM courses WHERE id = ?', (course_id,))
    conn.commit()
    conn.close()
    return jsonify({'message': 'Course deleted successfully'})

@app.route('/api/assignments', methods=['GET', 'POST'])
def assignments_api():
    """Handle assignments - GET all assignments or POST new assignment"""
    conn = get_db_connection()
    
    if request.method == 'GET':
        # Get all assignments from database
        assignments = conn.execute('SELECT * FROM assignments').fetchall()
        conn.close()
        return jsonify([dict(assignment) for assignment in assignments])
    
    elif request.method == 'POST':
        # Create a new assignment
        data = request.get_json()
        conn.execute('''
            INSERT INTO assignments (course_id, title, description, due_date, max_points, ai_detection_enabled)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (data['course_id'], data['title'], data['description'], data['due_date'], data['max_points'], data['ai_detection_enabled']))
        conn.commit()
        assignment_id = conn.execute('SELECT last_insert_rowid()').fetchone()[0]
        conn.close()
        return jsonify({'id': assignment_id, **data})

@app.route('/api/submissions', methods=['GET', 'POST'])
def submissions_api():
    """Handle submissions - GET all submissions or POST new submission"""
    conn = None
    try:
        conn = get_db_connection()
        
        if request.method == 'GET':
            # Get all submissions with detailed information for teacher dashboard
            print("Fetching all submissions for teacher dashboard...")
            
            submissions = conn.execute('''
                SELECT 
                    s.*,
                    a.title as assignment_title,
                    a.max_points,
                    c.name as course_name,
                    c.code as course_code
                FROM submissions s
                JOIN assignments a ON s.assignment_id = a.id
                JOIN courses c ON a.course_id = c.id
                ORDER BY s.submitted_at DESC
            ''').fetchall()
            
            print(f"Found {len(submissions)} submissions")
            
            result = []
            for submission in submissions:
                sub_dict = dict(submission)
                print(f"Submission: {sub_dict}")
                # Ensure all fields are properly formatted
                sub_dict['grade'] = sub_dict.get('grade')
                sub_dict['feedback'] = sub_dict.get('feedback', '')
                result.append(sub_dict)
            
            return jsonify(result)
        
        elif request.method == 'POST':
            # Create a new submission (for student dashboard)
            data = request.get_json()
            
            print(f"Received submission data: {data}")  # Debug log
            
            if not data:
                return jsonify({'error': 'No JSON data provided'}), 400
            
            # Validate required fields - using student_email based on your schema
            required_fields = ['assignment_id', 'student_email', 'content']
            missing_fields = [field for field in required_fields if field not in data]
            if missing_fields:
                return jsonify({'error': f'Missing required fields: {missing_fields}'}), 400
            
            # Convert assignment_id to integer
            try:
                assignment_id = int(data['assignment_id'])
            except (ValueError, TypeError):
                return jsonify({'error': 'assignment_id must be an integer'}), 400
            
            # Check if assignment exists
            assignment = conn.execute(
                'SELECT * FROM assignments WHERE id = ?', 
                (assignment_id,)
            ).fetchone()
            
            if not assignment:
                return jsonify({'error': f'Assignment with id {assignment_id} not found'}), 404
            
            # Check if student already submitted this assignment
            existing_submission = conn.execute(
                'SELECT * FROM submissions WHERE assignment_id = ? AND student_email = ?',
                (assignment_id, data['student_email'])
            ).fetchone()
            
            if existing_submission:
                return jsonify({'error': 'You have already submitted this assignment'}), 400
            
            # Simulate AI detection
            ai_probability = simulate_ai_detection(data['content'])
            
            # Insert the submission using your exact schema
            cursor = conn.execute('''
                INSERT INTO submissions 
                (assignment_id, student_name, student_email, content, submitted_at, ai_probability)
                VALUES (?, ?, ?, ?, datetime('now'), ?)
            ''', (
                assignment_id,
                data.get('student_name', 'Student'),
                data['student_email'],
                data['content'],
                ai_probability
            ))
            
            conn.commit()
            submission_id = cursor.lastrowid
            
            # Get the created submission with all fields
            new_submission = conn.execute(
                'SELECT * FROM submissions WHERE id = ?', 
                (submission_id,)
            ).fetchone()
            
            result = dict(new_submission)
            print(f"Created submission: {result}")  # Debug log
            
            return jsonify(result), 201
            
    except Exception as e:
        print(f"Error in submissions_api: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': f'Internal server error: {str(e)}'}), 500
    finally:
        if conn:
            conn.close()

@app.route('/api/submissions/<int:submission_id>/grade', methods=['PUT'])
def grade_submission(submission_id):
    """Update grade and feedback for a specific submission"""
    data = request.get_json()
    conn = get_db_connection()
    
    try:
        # Update both grade and feedback
        conn.execute(
            'UPDATE submissions SET grade = ?, feedback = ? WHERE id = ?', 
            (data['grade'], data.get('feedback', ''), submission_id)
        )
        conn.commit()
        
        # Return the updated submission
        updated_submission = conn.execute('''
            SELECT s.*, a.title as assignment_title, a.max_points, c.name as course_name
            FROM submissions s
            JOIN assignments a ON s.assignment_id = a.id
            JOIN courses c ON a.course_id = c.id
            WHERE s.id = ?
        ''', (submission_id,)).fetchone()
        
        if updated_submission:
            return jsonify(dict(updated_submission))
        else:
            return jsonify({'error': 'Submission not found'}), 404
            
    except Exception as e:
        conn.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        conn.close()
@app.route('/api/generate-questions', methods=['POST'])
def generate_questions():
    """Generate questions using AI (mock implementation)"""
    data = request.get_json()
    # This would integrate with your AI question generation service
    # For now, return sample questions
    sample_questions = [
        {
            'id': 1,
            'text': f"Explain the concept of {data['topic']} in your own words",
            'type': data['question_type'],
            'correctAnswer': 'Sample correct answer',
            'points': 10
        }
    ]
    return jsonify(sample_questions)

@app.route('/api/questions', methods=['POST'])
def save_questions():
    """Save generated questions to database"""
    data = request.get_json()
    # Save questions to database (implementation needed)
    return jsonify({'message': 'Questions saved successfully'})

# =============================================================================
# STUDENT API ROUTES
# =============================================================================

@app.route('/api/student/assignments', methods=['GET'])
def student_assignments():
    """
    Get all available assignments for students
    Returns assignments with course information
    """
    conn = get_db_connection()
    
    # Get ALL assignments with course information (not just future ones)
    assignments = conn.execute('''
        SELECT a.*, c.name as course_name 
        FROM assignments a 
        JOIN courses c ON a.course_id = c.id
        ORDER BY a.due_date ASC
    ''').fetchall()
    
    conn.close()
    return jsonify([dict(assignment) for assignment in assignments])

@app.route('/api/student/submissions', methods=['GET'])
def student_submissions():
    """
    Get all submissions for the current student
    Using student_email based on your schema
    """
    # For demo purposes, using a default student email
    student_email = "student@gala.edu"
    
    conn = get_db_connection()
    
    try:
        # Get all submissions for this student with assignment and course details
        submissions = conn.execute('''
            SELECT s.*, a.title as assignment_title, a.max_points, c.name as course_name
            FROM submissions s
            JOIN assignments a ON s.assignment_id = a.id
            JOIN courses c ON a.course_id = c.id
            WHERE s.student_email = ?
            ORDER BY s.submitted_at DESC
        ''', (student_email,)).fetchall()
        
        result = [dict(submission) for submission in submissions]
        return jsonify(result)
        
    except Exception as e:
        print(f"Error in student_submissions: {str(e)}")
        return jsonify({'error': str(e)}), 500
    finally:
        conn.close()
    
    # Convert to list of dictionaries and ensure all expected fields are present
    result = []
    for submission in submissions:
        sub_dict = dict(submission)
        # Ensure all fields expected by frontend are present
        sub_dict['assignment_id'] = sub_dict.get('assignment_id')
        sub_dict['student_id'] = sub_dict.get('student_id')
        sub_dict['ai_probability'] = sub_dict.get('ai_probability', 0)
        result.append(sub_dict)
    
    return jsonify(result)

@app.route('/api/student/grades', methods=['GET'])
def student_grades():
    """
    Get graded submissions for the current student
    Returns only submissions that have been graded
    """
    student_email = "student@gala.edu"  # Demo student
    
    conn = get_db_connection()
    
    # Get graded submissions with detailed information
    grades = conn.execute('''
        SELECT s.*, a.title, a.max_points, c.name as course_name
        FROM submissions s
        JOIN assignments a ON s.assignment_id = a.id
        JOIN courses c ON a.course_id = c.id
        WHERE s.student_email = ? AND s.grade IS NOT NULL
        ORDER BY s.submitted_at DESC
    ''', (student_email,)).fetchall()
    
    conn.close()
    return jsonify([dict(grade) for grade in grades])

@app.route('/api/student/submit', methods=['POST'])
def submit_assignment():
    """
    Handle assignment submission from students
    Includes basic AI detection simulation
    """
    data = request.get_json()
    
    # Validate required fields
    if not all(k in data for k in ['assignment_id', 'student_name', 'student_email', 'content']):
        return jsonify({'error': 'Missing required fields'}), 400
    
    conn = get_db_connection()
    
    # Check if assignment exists and is still open
    assignment = conn.execute(
        'SELECT * FROM assignments WHERE id = ? AND due_date > datetime("now")',
        (data['assignment_id'],)
    ).fetchone()
    
    if not assignment:
        conn.close()
        return jsonify({'error': 'Assignment not found or due date has passed'}), 400
    
    # Check if student already submitted this assignment
    existing_submission = conn.execute(
        'SELECT * FROM submissions WHERE assignment_id = ? AND student_email = ?',
        (data['assignment_id'], data['student_email'])
    ).fetchone()
    
    if existing_submission:
        conn.close()
        return jsonify({'error': 'You have already submitted this assignment'}), 400
    
    # Simple AI detection simulation
    # In a real application, this would call an AI detection service
    content = data['content']
    ai_probability = simulate_ai_detection(content)
    
    # Insert the submission
    conn.execute('''
        INSERT INTO submissions 
        (assignment_id, student_name, student_email, content, submitted_at, ai_probability)
        VALUES (?, ?, ?, ?, datetime('now'), ?)
    ''', (
        data['assignment_id'],
        data['student_name'],
        data['student_email'],
        data['content'],
        ai_probability
    ))
    
    conn.commit()
    conn.close()
    
    return jsonify({
        'message': 'Assignment submitted successfully',
        'ai_probability': ai_probability
    })

def simulate_ai_detection(content):
    """
    Simulate AI content detection
    In a real application, this would integrate with an AI detection API
    """
    # Simple heuristic-based simulation
    content_length = len(content)
    word_count = len(content.split())
    
    # Factors that might indicate AI-generated content
    ai_indicators = 0
    
    if content_length > 1000:
        ai_indicators += 1
    if word_count > 5 and len(set(content.split())) / word_count < 0.5:  # Low lexical diversity
        ai_indicators += 1
    if 'artificial intelligence' in content.lower() or 'machine learning' in content.lower():
        ai_indicators += 1
    
    # Base probability with some randomness
    base_probability = 10 + (ai_indicators * 20)
    random_variation = random.randint(-10, 10)
    
    return min(95, max(5, base_probability + random_variation))

@app.route('/api/submissions/<int:submission_id>/grade', methods=['PUT'])
def grade_submission(submission_id):
    """Update grade for a specific submission"""
    data = request.get_json()
    conn = get_db_connection()
    conn.execute('UPDATE submissions SET grade = ? WHERE id = ?', (data['grade'], submission_id))
    conn.commit()
    conn.close()
    return jsonify({'message': 'Grade updated successfully'})

# =============================================================================
# AI AUTO-GRADING SYSTEM - ADD THESE NEW ROUTES
# =============================================================================

def evaluate_submission_with_ai(submission_content, assignment_rubric):
    """
    Evaluate submission using AI (simulated for now)
    In production, integrate with OpenAI GPT-4 or similar
    """
    # Simulate AI grading - replace with actual AI API call
    import random
    
    # Simple heuristic grading based on content length and quality indicators
    content_length = len(submission_content)
    word_count = len(submission_content.split())
    
    # Quality indicators (in real system, use AI to analyze content)
    quality_indicators = 0
    
    # Check for well-structured content
    if word_count > 50:
        quality_indicators += 1
    if '.' in submission_content:  # Has sentences
        quality_indicators += 1
    if len(submission_content) > 200:  # Substantial content
        quality_indicators += 1
    
    # Base grade with some randomness
    base_grade = 60 + (quality_indicators * 10)
    random_variation = random.randint(-5, 5)
    
    final_grade = min(100, max(50, base_grade + random_variation))
    
    # Generate AI feedback
    feedback_options = [
        "Good effort! Consider providing more specific examples.",
        "Well structured response. Work on expanding your explanations.",
        "Good understanding of concepts. Improve the depth of analysis.",
        "Solid submission. Consider adding more technical details.",
        "Good work! The response could be more comprehensive."
    ]
    
    feedback = random.choice(feedback_options)
    
    return {
        'grade': final_grade,
        'feedback': feedback,
        'ai_confidence': random.randint(80, 95)
    }

@app.route('/api/submissions/<int:submission_id>/auto-grade', methods=['POST'])
def auto_grade_submission(submission_id):
    """Automatically grade a submission using AI"""
    conn = get_db_connection()
    
    try:
        # Get submission and assignment details
        submission = conn.execute('''
            SELECT s.*, a.title, a.description, a.max_points
            FROM submissions s
            JOIN assignments a ON s.assignment_id = a.id
            WHERE s.id = ?
        ''', (submission_id,)).fetchone()
        
        if not submission:
            return jsonify({'error': 'Submission not found'}), 404
        
        submission_dict = dict(submission)
        
        # Perform AI grading
        grading_result = evaluate_submission_with_ai(
            submission_dict['content'],
            submission_dict['description']  # Using assignment description as rubric
        )
        
        # Update submission with AI grade
        conn.execute('''
            UPDATE submissions 
            SET grade = ?, feedback = ?, ai_probability = ?
            WHERE id = ?
        ''', (
            grading_result['grade'],
            grading_result['feedback'],
            grading_result['ai_confidence'],
            submission_id
        ))
        
        conn.commit()
        
        return jsonify({
            'message': 'Submission auto-graded successfully',
            'grade': grading_result['grade'],
            'feedback': grading_result['feedback'],
            'ai_confidence': grading_result['ai_confidence']
        })
        
    except Exception as e:
        print(f"Auto-grading error: {str(e)}")
        return jsonify({'error': f'Auto-grading failed: {str(e)}'}), 500
    finally:
        conn.close()

@app.route('/api/assignments/<int:assignment_id>/auto-grade-all', methods=['POST'])
def auto_grade_all_submissions(assignment_id):
    """Auto-grade all submissions for an assignment"""
    conn = get_db_connection()
    
    try:
        # Get all ungraded submissions for this assignment
        submissions = conn.execute('''
            SELECT s.*, a.title, a.description, a.max_points
            FROM submissions s
            JOIN assignments a ON s.assignment_id = a.id
            WHERE s.assignment_id = ? AND s.grade IS NULL
        ''', (assignment_id,)).fetchall()
        
        graded_count = 0
        results = []
        
        for submission in submissions:
            submission_dict = dict(submission)
            
            # Perform AI grading
            grading_result = evaluate_submission_with_ai(
                submission_dict['content'],
                submission_dict['description']
            )
            
            # Update submission
            conn.execute('''
                UPDATE submissions 
                SET grade = ?, feedback = ?, ai_probability = ?
                WHERE id = ?
            ''', (
                grading_result['grade'],
                grading_result['feedback'],
                grading_result['ai_confidence'],
                submission_dict['id']
            ))
            
            graded_count += 1
            results.append({
                'submission_id': submission_dict['id'],
                'grade': grading_result['grade'],
                'student_name': submission_dict['student_name']
            })
        
        conn.commit()
        
        return jsonify({
            'message': f'Auto-graded {graded_count} submissions',
            'graded_count': graded_count,
            'results': results
        })
        
    except Exception as e:
        print(f"Bulk auto-grading error: {str(e)}")
        return jsonify({'error': f'Bulk auto-grading failed: {str(e)}'}), 500
    finally:
        conn.close()

@app.route('/api/assignments/<int:assignment_id>/auto-grade-all', methods=['POST'])
def auto_grade_all_submissions(assignment_id):
    """Auto-grade all submissions for an assignment"""
    conn = get_db_connection()
    
    try:
        # Get all ungraded submissions for this assignment
        submissions = conn.execute('''
            SELECT s.*, a.title, a.description, a.max_points
            FROM submissions s
            JOIN assignments a ON s.assignment_id = a.id
            WHERE s.assignment_id = ? AND s.grade IS NULL
        ''', (assignment_id,)).fetchall()
        
        graded_count = 0
        results = []
        
        for submission in submissions:
            submission_dict = dict(submission)
            
            # Perform AI grading
            grading_result = evaluate_submission_with_ai(
                submission_dict['content'],
                submission_dict['description']
            )
            
            # Update submission
            conn.execute('''
                UPDATE submissions 
                SET grade = ?, feedback = ?, ai_probability = ?
                WHERE id = ?
            ''', (
                grading_result['grade'],
                grading_result['feedback'],
                grading_result['ai_confidence'],
                submission_dict['id']
            ))
            
            graded_count += 1
            results.append({
                'submission_id': submission_dict['id'],
                'grade': grading_result['grade'],
                'student_name': submission_dict['student_name']
            })
        
        conn.commit()
        
        return jsonify({
            'message': f'Auto-graded {graded_count} submissions',
            'graded_count': graded_count,
            'results': results
        })
        
    except Exception as e:
        print(f"Bulk auto-grading error: {str(e)}")
        return jsonify({'error': f'Bulk auto-grading failed: {str(e)}'}), 500
    finally:
        conn.close()

@app.route('/api/assignments/<int:assignment_id>/auto-grade-all', methods=['POST'])
def auto_grade_all_submissions(assignment_id):
    """Auto-grade all submissions for an assignment"""
    conn = get_db_connection()
    
    try:
        # Get all ungraded submissions for this assignment
        submissions = conn.execute('''
            SELECT s.*, a.title, a.description, a.max_points
            FROM submissions s
            JOIN assignments a ON s.assignment_id = a.id
            WHERE s.assignment_id = ? AND s.grade IS NULL
        ''', (assignment_id,)).fetchall()
        
        graded_count = 0
        results = []
        
        for submission in submissions:
            submission_dict = dict(submission)
            
            # Perform AI grading
            grading_result = evaluate_submission_with_ai(
                submission_dict['content'],
                submission_dict['description']
            )
            
            # Update submission
            conn.execute('''
                UPDATE submissions 
                SET grade = ?, feedback = ?, ai_probability = ?
                WHERE id = ?
            ''', (
                grading_result['grade'],
                grading_result['feedback'],
                grading_result['ai_confidence'],
                submission_dict['id']
            ))
            
            graded_count += 1
            results.append({
                'submission_id': submission_dict['id'],
                'grade': grading_result['grade'],
                'student_name': submission_dict['student_name']
            })
        
        conn.commit()
        
        return jsonify({
            'message': f'Auto-graded {graded_count} submissions',
            'graded_count': graded_count,
            'results': results
        })
        
    except Exception as e:
        print(f"Bulk auto-grading error: {str(e)}")
        return jsonify({'error': f'Bulk auto-grading failed: {str(e)}'}), 500
    finally:
        conn.close()

# ... then your existing generate-questions route continues ...
@app.route('/api/generate-questions', methods=['POST'])
def generate_questions():
    # ... your existing generate_questions code ...

# =============================================================================
# AUTHENTICATION ROUTES
# =============================================================================

@app.route('/api/auth/login', methods=['POST'])
def login():
    """Handle user login and redirect to appropriate dashboard"""
    data = request.get_json()
    email = data.get('email', '').lower()
    
    # Simple authentication logic - in production, use proper authentication
    if email == 'teacher@gala.edu':
        return jsonify({
            'success': True,
            'user_type': 'teacher',
            'redirect_url': '/teacher/dashboard'
        })
    elif email == 'student@gala.edu':
        return jsonify({
            'success': True, 
            'user_type': 'student',
            'redirect_url': '/student/dashboard'
        })
    else:
        return jsonify({
            'success': False,
            'error': 'Invalid email. Use teacher@gala.edu or student@gala.edu'
        }), 401

# =============================================================================
# DASHBOARD ROUTES
# =============================================================================

@app.route('/')
def index():
    """Serve the main login page"""
    return app.send_static_file('login.html')

@app.route('/teacher/dashboard')
def teacher_dashboard():
    """Serve the teacher dashboard"""
    return app.send_static_file('gaia-dashboard.html')

@app.route('/student/dashboard')  
def student_dashboard():
    """Serve the student dashboard"""
    return app.send_static_file('student-dashboard.html')

# =============================================================================
# HEALTH CHECK AND ERROR HANDLING
# =============================================================================

@app.route('/api/health')
def health_check():
    """Health check endpoint for monitoring"""
    try:
        conn = get_db_connection()
        conn.execute('SELECT 1')
        conn.close()
        return jsonify({'status': 'healthy', 'database': 'connected'})
    except Exception as e:
        return jsonify({'status': 'unhealthy', 'error': str(e)}), 500

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({'error': 'Resource not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    return jsonify({'error': 'Internal server error'}), 500

# =============================================================================
# APPLICATION STARTUP
# =============================================================================

if __name__ == '__main__':
    # Ensure the database and tables exist
    from create_tables import create_tables
    create_tables()
    
    # Check if database is empty before loading sample data
    conn = get_db_connection()
    try:
        course_count = conn.execute('SELECT COUNT(*) FROM courses').fetchone()[0]
        assignment_count = conn.execute('SELECT COUNT(*) FROM assignments').fetchone()[0]
        
        # Only load sample data if database is empty
        if course_count == 0 and assignment_count == 0:
            try:
                from sample_data import add_sample_data
                add_sample_data()
                print("Sample data loaded successfully (database was empty)")
            except Exception as e:
                print(f"Note: Sample data not loaded: {e}")
        else:
            print(f"Database already has data: {course_count} courses, {assignment_count} assignments")
            print("Skipping sample data loading to preserve existing data")
            
    except Exception as e:
        print(f"Error checking database: {e}")
    finally:
        conn.close()
    
    # Start the Flask application
    print("Starting GAIA Application...")
    print("Teacher Dashboard: http://127.0.0.1:5000/teacher/dashboard")
    print("Student Dashboard: http://127.0.0.1:5000/student/dashboard")
    print("Main Login: http://127.0.0.1:5000/")
    
    app.run(debug=True, host='0.0.0.0', port=5001)