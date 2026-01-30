from database import db
import time

print("--- Verifying Database Queries ---")

if not db.is_connected():
    print("❌ MongoDB not connected")
    exit()
else:
    print("✅ MongoDB Connected")

# 1. Test Admin Overview Stats
print("\nTesting Admin Stats...")
try:
    stats = db.get_dashboard_stats(None, role="Admin")
    print(f"Stats Result: {stats}")
    if all(k in stats for k in ["total_exams", "total_users", "total_results"]):
        print("✅ Admin Stats Structure Correct")
    else:
        print("❌ Admin Stats Missing Keys")
except Exception as e:
    print(f"❌ Admin Stats Failed: {e}")

# 2. Test Student Results for Admin
print("\nTesting Student Results for Admin...")
try:
    results = db.get_all_student_results()
    print(f"Found {len(results)} students")
    
    if len(results) > 0:
        student = results[0]
        print(f"Sample Student: {student.get('Name')} | {student.get('Email')}")
        
        if "exam_results" in student:
            print(f"✅ 'exam_results' field present (Count: {len(student['exam_results'])})")
            if len(student['exam_results']) > 0:
                print(f"Sample Result: {student['exam_results'][0]}")
        else:
            print("❌ 'exam_results' field MISSING")
    else:
        print("⚠️ No students found to verify structure (this is okay if DB is empty)")
        
except Exception as e:
    print(f"❌ Student Results Query Failed: {e}")

print("\n--- Verification Complete ---")
