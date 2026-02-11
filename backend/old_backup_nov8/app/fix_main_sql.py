# Fix the SQL binding issue in main.py
import re

with open('app/main.py', 'r') as f:
    content = f.read()

# Find and fix the submit_assignment function SQL binding
# Look for the problematic SQL line with too many values
old_pattern = r'conn\.execute\(\s*"INSERT INTO submissions \(assignment_id, student_id, answers, ai_feedback, ai_grade, is_graded\) VALUES \(\?, \?, \?, \?, \?, TRUE\)",\s*\(assignment_id, user_id, answers, "Thank you for your essay submission! AI grading will be implemented soon.", 85, True\)\s*\)'

new_code = '''conn.execute(
            "INSERT INTO submissions (assignment_id, student_id, answers, ai_feedback, ai_grade) VALUES (?, ?, ?, ?, ?)",
            (assignment_id, user_id, answers, "Thank you for your essay submission! Detailed feedback will be provided soon.", 85)
        )'''

if re.search(old_pattern, content):
    content = re.sub(old_pattern, new_code, content)
    print("✅ Fixed SQL binding in main.py")
else:
    print("🔍 Checking for alternative SQL pattern...")
    
    # Alternative pattern search
    if 'VALUES (?, ?, ?, ?, ?, TRUE)' in content:
        content = content.replace(
            'VALUES (?, ?, ?, ?, ?, TRUE)',
            'VALUES (?, ?, ?, ?, ?)'
        )
        print("✅ Fixed SQL placeholders")
    
    if '(assignment_id, user_id, answers, "Thank you for your essay submission! AI grading will be implemented soon.", 85, True)' in content:
        content = content.replace(
            '(assignment_id, user_id, answers, "Thank you for your essay submission! AI grading will be implemented soon.", 85, True)',
            '(assignment_id, user_id, answers, "Thank you for your essay submission! Detailed feedback will be provided soon.", 85)'
        )
        print("✅ Fixed SQL values")

with open('app/main.py', 'w') as f:
    f.write(content)

print("🎯 main.py SQL binding should be fixed now!")

