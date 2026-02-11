import os
import json
import time
from datetime import datetime

try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False
    print("⚠️  OpenAI package not installed. Using simulated grading.")

class AIGradingEngine:
    def __init__(self):
        # Load environment variables
        from dotenv import load_dotenv
        load_dotenv()
        
        self.api_key = os.getenv('OPENAI_API_KEY')
        self.client = None
        
        if self.api_key and OPENAI_AVAILABLE:
            try:
                self.client = OpenAI(api_key=self.api_key)
                print("✅ OpenAI client initialized successfully")
            except Exception as e:
                print(f"❌ OpenAI initialization failed: {e}")
                self.client = None
        else:
            if not self.api_key:
                print("⚠️  No OpenAI API key found in .env file")
            if not OPENAI_AVAILABLE:
                print("⚠️  OpenAI package not installed")
            print("🔧 Using simulated AI grading mode")
    
    def grade_mcq(self, student_answers, correct_answers, assignment_config):
        """Grade MCQ assignments with AI feedback"""
        print(f"🤖 Grading MCQ with AI: {bool(self.client)}")
        
        start_time = time.time()
        
        try:
            # Parse answers
            student_answers_dict = json.loads(student_answers) if isinstance(student_answers, str) else student_answers
            correct_answers_dict = json.loads(correct_answers) if isinstance(correct_answers, str) else correct_answers
            
            # Basic grading
            correct_count = 0
            total_questions = len(correct_answers_dict)
            question_feedback = []
            
            for q_id, correct_answer in correct_answers_dict.items():
                student_answer = student_answers_dict.get(q_id, '')
                is_correct = student_answer == correct_answer
                
                if is_correct:
                    correct_count += 1
                
                question_feedback.append({
                    'question': q_id,
                    'student_answer': student_answer,
                    'correct_answer': correct_answer,
                    'is_correct': is_correct
                })
            
            percentage = (correct_count / total_questions) * 100
            passing_grade = assignment_config.get('passing_grade', 60)
            result = 'pass' if percentage >= passing_grade else 'fail'
            
            # Generate AI feedback if API available
            if self.client:
                feedback = self._generate_mcq_feedback(question_feedback, percentage, total_questions)
            else:
                feedback = self._generate_basic_feedback(question_feedback, percentage, total_questions)
            
            grading_time = time.time() - start_time
            
            return {
                'correct_count': correct_count,
                'total_questions': total_questions,
                'grade': round(percentage, 2),
                'result': result,
                'feedback': feedback,
                'strengths': self._identify_strengths(question_feedback),
                'improvements': self._identify_improvements(question_feedback),
                'time_taken': round(grading_time, 2),
                'graded_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'ai_used': bool(self.client)
            }
            
        except Exception as e:
            print(f"❌ MCQ grading error: {e}")
            return self._get_fallback_grade()
    
    def grade_essay(self, essay_text, assignment_rubric=None):
        """Grade essays using AI with detailed feedback"""
        print(f"🤖 Grading Essay with AI: {bool(self.client)}")
        start_time = time.time()
        
        try:
            if self.client:
                return self._grade_essay_with_ai(essay_text, assignment_rubric, start_time)
            else:
                return self._grade_essay_basic(essay_text, start_time)
                
        except Exception as e:
            print(f"❌ Essay grading error: {e}")
            return self._get_fallback_essay_grade(essay_text, start_time)
    
    def _generate_mcq_feedback(self, question_feedback, percentage, total_questions):
        """Generate AI-powered feedback for MCQ"""
        try:
            correct_count = sum(1 for q in question_feedback if q['is_correct'])
            
            prompt = f"""
            A student scored {correct_count} out of {total_questions} ({percentage}%) on an MCQ test.
            Provide constructive feedback in 2-3 sentences. Focus on:
            - What they did well
            - Areas for improvement
            - Encouragement for next attempt
            
            Keep it positive and educational.
            """
            
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=150
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            print(f"❌ AI feedback generation failed: {e}")
            return self._generate_basic_feedback(question_feedback, percentage, total_questions)
    
    def _generate_basic_feedback(self, question_feedback, percentage, total_questions):
        """Generate basic feedback without AI"""
        correct_count = sum(1 for q in question_feedback if q['is_correct'])
        
        if percentage >= 80:
            return f"Excellent work! You scored {correct_count}/{total_questions}. You have a strong understanding of the material."
        elif percentage >= 60:
            return f"Good effort! You scored {correct_count}/{total_questions}. Review the incorrect answers to improve."
        else:
            return f"You scored {correct_count}/{total_questions}. Please review the material and try again. Focus on understanding the concepts."
    
    def _grade_essay_with_ai(self, essay_text, rubric, start_time):
        """Grade essay using OpenAI"""
        prompt = f"""
        Grade the following student essay and provide detailed feedback:
        
        ESSAY:
        {essay_text}
        
        Please provide:
        1. A grade from 0-100
        2. 3 key strengths
        3. 3 areas for improvement
        4. Overall feedback (2-3 sentences)
        
        Format your response as JSON:
        {{
            "grade": 85,
            "strengths": ["strength1", "strength2", "strength3"],
            "improvements": ["improvement1", "improvement2", "improvement3"],
            "feedback": "Overall feedback here"
        }}
        """
        
        response = self.client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=500
        )
        
        result_text = response.choices[0].message.content.strip()
        
        # Parse JSON response
        try:
            result = json.loads(result_text)
        except:
            result = self._parse_text_response(result_text)
        
        result['time_taken'] = round(time.time() - start_time, 2)
        result['graded_at'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        result['ai_used'] = True
        
        return result
    
    def _grade_essay_basic(self, essay_text, start_time):
        """Basic essay grading without AI"""
        word_count = len(essay_text.split())
        
        # Simple heuristic grading
        if word_count > 200:
            grade = 85
            feedback = "Good essay length with reasonable content. Consider adding more specific examples and improving structure."
        elif word_count > 100:
            grade = 70
            feedback = "Adequate response but could be more detailed. Expand on your main points with examples."
        else:
            grade = 50
            feedback = "Essay is too brief. Please provide more detailed analysis and examples."
        
        return {
            'grade': grade,
            'strengths': ['Attempted to address the topic', 'Basic structure present'],
            'improvements': ['Add more details and examples', 'Improve paragraph structure', 'Expand word count'],
            'feedback': feedback,
            'time_taken': round(time.time() - start_time, 2),
            'graded_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'ai_used': False
        }
    
    def _identify_strengths(self, question_feedback):
        """Identify student strengths"""
        correct_questions = [q['question'] for q in question_feedback if q['is_correct']]
        if len(correct_questions) > 0:
            return [f"Strong understanding of questions: {', '.join(correct_questions[:3])}"]
        return ["Willingness to attempt all questions"]
    
    def _identify_improvements(self, question_feedback):
        """Identify areas for improvement"""
        wrong_questions = [q['question'] for q in question_feedback if not q['is_correct']]
        if len(wrong_questions) > 0:
            return [f"Review concepts in questions: {', '.join(wrong_questions[:3])}"]
        return ["Continue practicing to maintain performance"]
    
    def _get_fallback_grade(self):
        """Provide fallback grade if grading fails"""
        return {
            'correct_count': 0,
            'total_questions': 5,
            'grade': 0,
            'result': 'fail',
            'feedback': 'Grading system temporarily unavailable. Please try again.',
            'strengths': [],
            'improvements': ['System issue - please resubmit'],
            'time_taken': 0.1,
            'graded_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'ai_used': False
        }
    
    def _get_fallback_essay_grade(self, essay_text, start_time):
        """Provide fallback essay grade"""
        return {
            'grade': 75,
            'strengths': ['Submission received'],
            'improvements': ['AI grading temporarily unavailable'],
            'feedback': 'Your essay has been received. Detailed AI feedback will be available soon.',
            'time_taken': round(time.time() - start_time, 2),
            'graded_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'ai_used': False
        }
    
    def _parse_text_response(self, text):
        """Parse text response if JSON parsing fails"""
        return {
            'grade': 75,
            'strengths': ['Essay submitted successfully'],
            'improvements': ['Waiting for detailed AI analysis'],
            'feedback': text[:200] + "..." if len(text) > 200 else text
        }

# Global instance
ai_grader = AIGradingEngine()
