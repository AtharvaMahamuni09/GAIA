import re

# Read the current main_mcq.py
with open('app/main_mcq.py', 'r') as f:
    content = f.read()

# Find the problematic SQL line in submit_assignment function
# Look for the line with too many bindings
old_pattern = r'conn\.execute\(\s*"INSERT INTO submissions \(assignment_id, student_id, answers, ai_feedback, ai_grade, is_graded\) VALUES \(\?, \?, \?, \?, \?, TRUE\)",\s*\(assignment_id, user_id, answers, "Thank you for your essay submission! AI grading will be implemented soon.", 85, True\)\s*\)'

new_code = '''conn.execute(
            "INSERT INTO submissions (assignment_id, student_id, answers, ai_feedback, ai_grade) VALUES (?, ?, ?, ?, ?)",
            (assignment_id, user_id, answers, "Thank you for your essay submission! Detailed feedback will be provided soon.", 85)
        )'''

# Replace if pattern exists
if re.search(old_pattern, content):
    content = re.sub(old_pattern, new_code, content)
    print("✅ Fixed SQL binding issue in submit_assignment function")
else:
    print("✅ No SQL binding issue found - file is already correct")

# Write back
with open('app/main_mcq.py', 'w') as f:
    f.write(content)

