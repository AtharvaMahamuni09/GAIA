import json
import time

class RealTimeMCQGrader:
    def evaluate_mcq(self, student_answers: str, correct_answers: str, assignment_data: dict):
        start_time = time.time()
        
        try:
            student_answers_dict = json.loads(student_answers)
            correct_answers_dict = json.loads(correct_answers)
            
            total_questions = len(correct_answers_dict)
            correct_count = 0
            
            for q_id, correct_answer in correct_answers_dict.items():
                student_answer = student_answers_dict.get(q_id, "").strip().lower()
                correct_answer_clean = correct_answer.strip().lower()
                
                if student_answer == correct_answer_clean:
                    correct_count += 1
            
            percentage = (correct_count / total_questions) * 100 if total_questions > 0 else 0
            passing_grade = assignment_data.get('passing_grade', 60)
            is_pass = percentage >= passing_grade
            
            end_time = time.time()
            time_taken = round(end_time - start_time, 2)
            
            return {
                "grade": round(percentage, 2),
                "correct_count": correct_count,
                "total_questions": total_questions,
                "result": "pass" if is_pass else "fail",
                "time_taken": time_taken,
                "feedback": self._generate_feedback(percentage, correct_count, total_questions, is_pass),
                "strengths": [f"Answered {correct_count} out of {total_questions} questions correctly"],
                "improvements": [f"Review {total_questions - correct_count} incorrect questions"] if correct_count < total_questions else []
            }
            
        except Exception as e:
            return self._get_fallback_grade()
    
    def _generate_feedback(self, percentage: float, correct: int, total: int, is_pass: bool) -> str:
        if percentage >= 90:
            return f"Excellent! You scored {correct}/{total} ({percentage}%). Outstanding performance!"
        elif percentage >= 75:
            return f"Very good! You scored {correct}/{total} ({percentage}%). Strong understanding demonstrated."
        elif percentage >= 60:
            return f"Good work! You scored {correct}/{total} ({percentage}%). You have passed the assessment."
        else:
            return f"You scored {correct}/{total} ({percentage}%). Review the material and try again."
    
    def _get_fallback_grade(self):
        return {
            "grade": 0,
            "correct_count": 0,
            "total_questions": 0,
            "result": "fail",
            "time_taken": 0,
            "feedback": "Evaluation error. Please try again.",
            "strengths": [],
            "improvements": ["System error occurred"]
        }
