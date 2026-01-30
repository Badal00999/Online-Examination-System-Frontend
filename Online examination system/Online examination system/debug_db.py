from database import db
import pprint

print("--- Checking Exams ---")
exams = db.get_available_exams()
pprint.pprint(exams)

if exams:
    exam_id = exams[0]["_id"]
    print(f"\n--- Checking Questions for Exam {exam_id} ---")
    qs = db.get_questions_by_exam(exam_id)
    print(f"Found {len(qs)} questions.")
    if qs:
        pprint.pprint(qs[0])
else:
    print("No exams found.")
