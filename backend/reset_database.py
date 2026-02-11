#!/usr/bin/env python3
"""
Database Reset Script for GAIA System
Complete version with proper relationships
"""

import sqlite3
import os
import uuid
from datetime import datetime, timedelta
import json

def reset_database():
    # Remove existing database
    if os.path.exists("app/gaia.db"):
        os.remove("app/gaia.db")
        print("Removed existing database")
    
    # Create new database
    conn = sqlite3.connect("app/gaia.db")
    cursor = conn.cursor()
    
    # Create tables with proper relationships
    print("Creating tables...")
    
    # Users table (for both teachers and students)
    cursor.execute('''
        CREATE TABLE users (
            id TEXT PRIMARY KEY,
            email TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            user_type TEXT NOT NULL CHECK (user_type IN ('teacher', 'student')),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Courses table
    cursor.execute('''
        CREATE TABLE courses (
            id TEXT PRIMARY KEY,
            teacher_id TEXT NOT NULL,
            name TEXT NOT NULL,
            description TEXT,
            code TEXT UNIQUE NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (teacher_id) REFERENCES users (id)
        )
    ''')
    
    # Enrollments table
    cursor.execute('''
        CREATE TABLE enrollments (
            id TEXT PRIMARY KEY,
            course_id TEXT NOT NULL,
            student_id TEXT NOT NULL,
            enrolled_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (course_id) REFERENCES courses (id),
            FOREIGN KEY (student_id) REFERENCES users (id),
            UNIQUE(course_id, student_id)
        )
    ''')
    
    # Assignments table
    cursor.execute('''
        CREATE TABLE assignments (
            id TEXT PRIMARY KEY,
            course_id TEXT NOT NULL,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            assignment_type TEXT NOT NULL,
            due_date TIMESTAMP NOT NULL,
            max_score INTEGER DEFAULT 100,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (course_id) REFERENCES courses (id)
        )
    ''')
    
    # Submissions table with AI detection
    cursor.execute('''
        CREATE TABLE submissions (
            id TEXT PRIMARY KEY,
            assignment_id TEXT NOT NULL,
            student_id TEXT NOT NULL,
            content TEXT NOT NULL,
            word_count INTEGER DEFAULT 0,
            submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            -- AI Grading Fields --
            ai_score REAL DEFAULT 0,
            ai_feedback TEXT,
            confidence_score REAL DEFAULT 0,
            -- AI Detection Fields --
            ai_tool_detected TEXT DEFAULT 'none',
            ai_confidence REAL DEFAULT 0,
            originality_score REAL DEFAULT 100,
            detection_details TEXT,
            grading_method TEXT DEFAULT 'ai',
            FOREIGN KEY (assignment_id) REFERENCES assignments (id),
            FOREIGN KEY (student_id) REFERENCES users (id)
        )
    ''')
    
    # Insert demo data
    print("Inserting demo data...")
    
    # Demo teacher
    teacher_id = str(uuid.uuid4())
    cursor.execute(
        "INSERT INTO users (id, email, name, user_type) VALUES (?, ?, ?, ?)",
        (teacher_id, "teacher@gaia.edu", "Demo Teacher", "teacher")
    )
    
    # Demo students
    demo_students = [
        ("student1@gaia.edu", "Alice Johnson"),
        ("student2@gaia.edu", "Bob Smith"), 
        ("student3@gaia.edu", "Carol Davis"),
        ("student4@gaia.edu", "David Wilson"),
        ("student5@gaia.edu", "Eva Brown")
    ]
    
    student_ids = []
    for email, name in demo_students:
        student_id = str(uuid.uuid4())
        student_ids.append(student_id)
        cursor.execute(
            "INSERT INTO users (id, email, name, user_type) VALUES (?, ?, ?, ?)",
            (student_id, email, name, "student")
        )
    
    # Demo courses
    courses_data = [
        ("Mathematics 101", "Introduction to Calculus and Algebra", "MATH101"),
        ("Computer Science Fundamentals", "Programming basics and algorithms", "CS101"),
        ("English Composition", "Academic writing and rhetoric", "ENG101"),
        ("Data Science Principles", "Statistical analysis and machine learning basics", "DS101")
    ]
    
    course_ids = []
    for name, description, code in courses_data:
        course_id = str(uuid.uuid4())
        course_ids.append(course_id)
        cursor.execute(
            "INSERT INTO courses (id, teacher_id, name, description, code) VALUES (?, ?, ?, ?, ?)",
            (course_id, teacher_id, name, description, code)
        )
    
    # Enroll students in courses
    for course_id in course_ids:
        for student_id in student_ids:  # Enroll all students in all courses
            enrollment_id = str(uuid.uuid4())
            cursor.execute(
                "INSERT INTO enrollments (id, course_id, student_id) VALUES (?, ?, ?)",
                (enrollment_id, course_id, student_id)
            )
    
    # Demo assignments
    assignments_data = [
        ("Calculus Problem Set 1", "Solve the following derivative and integral problems. Show all your work step by step.", "homework", 7, course_ids[0]),
        ("Linear Algebra Quiz", "Complete the quiz on matrix operations and vector spaces.", "quiz", 3, course_ids[0]),
        ("Python Programming Assignment", "Create a Python program that implements basic data structures and algorithms.", "project", 14, course_ids[1]),
        ("Web Development Project", "Build a responsive website using HTML, CSS, and JavaScript.", "project", 21, course_ids[1]),
        ("Essay: Technology Impact", "Write a 1500-word essay on technology's impact on modern society.", "essay", 10, course_ids[2]),
        ("Midterm Exam", "Comprehensive exam covering all topics from the first half of the semester.", "midterm", 5, course_ids[3])
    ]
    
    assignment_ids = []
    for title, description, assignment_type, days_due, course_id in assignments_data:
        assignment_id = str(uuid.uuid4())
        assignment_ids.append(assignment_id)
        due_date = datetime.now() + timedelta(days=days_due)
        cursor.execute(
            """INSERT INTO assignments 
            (id, course_id, title, description, assignment_type, due_date, max_score) 
            VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (assignment_id, course_id, title, description, assignment_type, due_date.isoformat(), 100)
        )
    
    # Create demo submissions
    for assignment_id in assignment_ids[:3]:  # Add submissions to first 3 assignments
        for i, student_id in enumerate(student_ids[:3]):  # First 3 students submit
            submission_id = str(uuid.uuid4())
            
            # Different content for different detection scenarios
            if i == 0:
                # AI-generated content
                content = """
                The exponential growth of technology has fundamentally transformed modern society in numerous ways. 
                Technological advancements have revolutionized communication, education, and healthcare sectors. 
                These developments bring both opportunities and challenges that require careful consideration. 
                The integration of artificial intelligence in daily life necessitates ongoing ethical discussions 
                to ensure responsible implementation. While technology offers tremendous benefits, society must 
                navigate its complexities with thoughtful deliberation and strategic planning.
                """
                ai_tool_detected = "chatgpt"
                ai_confidence = 0.85
                originality_score = 65.5
                ai_score = 78.5
            elif i == 1:
                # Suspected AI content
                content = """
                Technology has significantly changed how we communicate and access information. 
                The internet allows instant communication across the globe, which has both positive 
                and negative implications for society. While it connects people, it also presents 
                challenges regarding privacy and information overload. These developments require 
                careful consideration of their social impacts and ethical dimensions.
                """
                ai_tool_detected = "suspected"
                ai_confidence = 0.65
                originality_score = 75.2
                ai_score = 72.3
            else:
                # Original content
                content = """
                Technology changed everything for me. I remember when we had to go to the library 
                to find information for school projects. Now I can just search online. My grandma 
                says phones used to be stuck on walls with cords. Now we carry computers in our pockets. 
                Sometimes I worry we use phones too much though. In class, people are always checking 
                their devices. But technology also helps my cousin who lives far away - we can video 
                chat anytime. It's complicated - good and bad mixed together.
                """
                ai_tool_detected = "none"
                ai_confidence = 0.15
                originality_score = 88.2
                ai_score = 68.0
            
            detection_details = json.dumps({
                "reasons": [
                    "Consistent sentence structure patterns",
                    "Limited vocabulary diversity", 
                    "Formulaic transitions"
                ] if i < 2 else ["Authentic personal voice", "Varied sentence structure"],
                "analysis": {
                    "perplexity_score": 45.2 if i == 0 else (68.5 if i == 1 else 285.7),
                    "burstiness_score": 12.3 if i == 0 else (18.7 if i == 1 else 45.8),
                    "word_diversity": 0.38 if i == 0 else (0.52 if i == 1 else 0.62)
                },
                "strengths": [
                    "Clear organization",
                    "Good topic coverage",
                    "Proper grammar"
                ],
                "weaknesses": [
                    "Overly formal tone",
                    "Lacks personal perspective",
                    "Predictable structure"
                ] if i < 2 else [
                    "Informal language",
                    "Some spelling errors", 
                    "Could use more academic vocabulary"
                ]
            })
            
            cursor.execute('''
                INSERT INTO submissions 
                (id, assignment_id, student_id, content, word_count, ai_score, ai_feedback, 
                 confidence_score, ai_tool_detected, ai_confidence, originality_score, detection_details)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                submission_id,
                assignment_id,
                student_id,
                content,
                len(content.split()),
                ai_score,
                "Well-structured analysis but shows patterns consistent with AI assistance. Consider developing a more personal voice." if i == 0 else 
                "Good content with some AI-like patterns. Work on developing unique phrasing." if i == 1 else
                "Authentic personal perspective with good examples. Work on formal academic tone and proofreading.",
                0.82 if i == 0 else (0.75 if i == 1 else 0.78),
                ai_tool_detected,
                ai_confidence,
                originality_score,
                detection_details
            ))
    
    conn.commit()
    conn.close()
    
    print("Database reset completed successfully!")
    print(f"Created {len(courses_data)} courses")
    print(f"Created {len(demo_students)} students")
    print("Demo teacher: teacher@gaia.edu")
    print("Demo students: student1@gaia.edu, student2@gaia.edu, etc.")
    print("All students enrolled in all courses with assignments and submissions!")

if __name__ == "__main__":
    reset_database()
