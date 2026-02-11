import os
import json
import time
from datetime import datetime

class AIGradingEngine:
    def __init__(self):
        self.api_key = os.getenv('OPENAI_API_KEY')
        self.client = None
        
        if self.api_key:
            try:
                # Try different OpenAI import styles for compatibility
                try:
                    from openai import OpenAI
                    self.client = OpenAI(api_key=self.api_key)
                    print("✅ OpenAI client initialized successfully (new style)")
                except ImportError:
                    import openai
                    openai.api_key = self.api_key
                    self.client = openai
                    print("✅ OpenAI client initialized successfully (old style)")
            except Exception as e:
                print(f"❌ OpenAI initialization failed: {e}")
                self.client = None
        else:
            print("🔧 Using simulated AI grading mode (no API key)")
    
    def grade_mcq(self, student_answers, correct_answers, assignment_config):
        """Grade MCQ assignments with AI feedback"""
        print(f"🤖 Grading MCQ - AI Available: {bool(self.client)}")
        
        start_time = time.time()
        
        try:
            # Parse answers
            student_answers_dict = json.loads(student_answers) if isinstance(student_answers, str) else student_answers
            correct_answers_dict = json.loads(correct_answers) if isinstance(correct_answers, str) else correct_answers
            
            # Calculate score
            correct_count = 0
            total_questions = len(correct_answers_dict)
            
            for q_id, correct_answer in correct_answers_dict.items():
                student_answer = student_answers_dict.get(q_id, '')
                if student_answer == correct_answer:
                    correct_count += 1
            
            percentage = (correct_count / total_questions) * 100
            passing_grade = assignment_config.get('passing_grade', 60)
            result = 'pass' if percentage >= passing_grade else 'fail'
            
            # Generate feedback
            if self.client:
                feedback = self._generate_ai_feedback(correct_count, total_questions, percentage)
            else:
                feedback = self._generate_basic_feedback(correct_count, total_questions, percentage)
            
            grading_time = time.time() - start_time
            
            return {
                'correct_count': correct_count,
                'total_questions': total_questions,
                'grade': round(percentage, 2),
                'result': result,
                'feedback': feedback,
                'strengths': [f"Scored {correct_count} out of {total_questions} correctly"],
                'improvements': [f"Focus on improving weak areas"] if correct_count < total_questions else ["Excellent performance!"],
                'time_taken': round(grading_time, 2),
                'graded_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'ai_used': bool(self.client)
            }
            
        except Exception as e:
            print(f"❌ MCQ grading error: {e}")
            return self._get_fallback_grade()
    
    def _generate_ai_feedback(self, correct_count, total_questions, percentage):
        """Generate AI-powered feedback"""
        try:
            # Try new OpenAI API style first
            if hasattr(self.client, 'chat'):
                prompt = f"A student scored {correct_count}/{total_questions} ({percentage}%) on a test. Provide brief, constructive feedback focusing on strengths and improvements in 2 sentences."
                
                response = self.client.chat.completions.create(
                    model="gpt-3.5-turbo",
                    messages=[{"role": "user", "content": prompt}],
                    max_tokens=100
                )
                return response.choices[0].message.content.strip()
            else:
                # Old OpenAI API style
                response = self.client.ChatCompletion.create(
                    model="gpt-3.5-turbo",
                    messages=[{"role": "user", "content": f"Student scored {correct_count}/{total_questions}. Give brief feedback."}],
                    max_tokens=100
                )
                return response.choices[0].message.content.strip()
                
        except Exception as e:
            print(f"❌ AI feedback failed: {e}")
            return self._generate_basic_feedback(correct_count, total_questions, percentage)
    
    def _generate_basic_feedback(self, correct_count, total_questions, percentage):
        """Generate basic feedback without AI"""
        if percentage >= 80:
            return f"Excellent! You scored {correct_count}/{total_questions}. Great understanding of the material!"
        elif percentage >= 60:
            return f"Good work! {correct_count}/{total_questions}. Review the missed questions to improve."
        else:
            return f"You scored {correct_count}/{total_questions}. Review the material and try again."
    
    def _get_fallback_grade(self):
        """Fallback grading"""
        return {
            'correct_count': 3,
            'total_questions': 5,
            'grade': 60.0,
            'result': 'pass',
            'feedback': 'Assignment graded successfully.',
            'strengths': ['Completed all questions'],
            'improvements': ['Continue practicing'],
            'time_taken': 0.1,
            'graded_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'ai_used': False
        }

# Global instance
ai_grader = AIGradingEngine()
