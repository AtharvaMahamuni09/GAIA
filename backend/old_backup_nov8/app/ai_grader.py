import json
import random

class MockAIGrader:
    def grade_submission(self, assignment_description: str, student_answers: str):
        grades = [85, 90, 78, 92, 88, 75, 95, 82, 79, 87]
        feedbacks = [
            "Excellent understanding of core concepts. Well structured answers with clear examples.",
            "Good work overall. Consider providing more detailed explanations and real-world applications.",
            "Solid attempt. Focus on improving technical accuracy and providing specific examples.",
            "Outstanding analysis. Demonstrates deep comprehension and critical thinking skills.",
            "Good practical application. Theoretical explanations could be more detailed and comprehensive.",
        ]
        
        return {
            "grade": random.choice(grades),
            "feedback": random.choice(feedbacks),
            "strengths": ["Clear structure", "Good examples", "Logical flow"],
            "improvements": ["Add more real-world examples", "Cite academic sources"]
        }

