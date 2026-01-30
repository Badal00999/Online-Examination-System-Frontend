from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from database import db
from functools import wraps
import datetime

app = Flask(__name__)
app = Flask(__name__)
app.secret_key = "examcore_secret_key_prod" # Secure secret key

# --- Helper for CSV Export ---
import csv
import io
from flask import Response

# --- Decorators ---

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'role' not in session or session['role'] != 'Admin':
            return redirect(url_for('dashboard'))
        return f(*args, **kwargs)
    return decorated_function

# --- Routes ---

@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        user = db.login_user(email, password)
        if user:
            session['user_id'] = str(user['_id'])
            session['role'] = user.get('Role', 'Student')
            session['name'] = user.get('Name', 'User')
            return redirect(url_for('dashboard'))
        else:
            flash("Invalid email or password", "danger")
            
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm = request.form.get('confirm_password')
        
        if password != confirm:
            flash("Passwords do not match", "danger")
            return render_template('signup.html')
            
        success, msg = db.register_user(name, email, password)
        if success:
            flash("Account created successfully! Please login.", "success")
            return redirect(url_for('login'))
        else:
            flash(msg, "danger")
            
    return render_template('signup.html')

@app.route('/dashboard')
@login_required
def dashboard():
    if session.get('role') == 'Admin':
        return redirect(url_for('admin_dashboard'))
    
    # Student Dashboard Data
    user_id = session['user_id']
    # db.get_dashboard_stats(user_id) # Stats REMOVED for student as per request
    
    available_exams = db.get_available_exams()
    
    # Check completion status for each exam
    for exam in available_exams:
        exam['completed'] = db.check_exam_completion(user_id, exam['_id'])
        
    return render_template('student_dashboard.html', 
                          exams=available_exams, 
                          user_name=session['name'])

@app.route('/admin')
@login_required
@admin_required
def admin_dashboard():
    # Admin Data
    stats = db.get_dashboard_stats(None, role="Admin")
    students = db.get_all_student_results()
    
    return render_template('admin_dashboard.html', 
                          stats=stats, 
                          students=students,
                          user_name=session['name'])

@app.route('/settings')
@login_required
def settings():
    return render_template('settings.html', user_name=session['name'])

@app.route('/exam/<exam_id>/info')
@login_required
def exam_instructions(exam_id):
    if db.check_exam_completion(session['user_id'], exam_id):
        flash("You have already completed this exam.", "warning")
        return redirect(url_for('dashboard'))
        
    all_exams = db.get_available_exams()
    exam_val = next((e for e in all_exams if e['_id'] == exam_id), None)
    
    if not exam_val:
        return redirect(url_for('dashboard'))
        
    return render_template('instructions.html', exam=exam_val)

@app.route('/exam/<exam_id>')
@login_required
def start_exam(exam_id):
    # This route now starts the actual exam
    if db.check_exam_completion(session['user_id'], exam_id):
        flash("You have already completed this exam.", "warning")
        return redirect(url_for('dashboard'))
        
    questions = db.get_questions_by_exam(exam_id)
    if not questions:
        flash("No questions found for this exam.", "danger")
        return redirect(url_for('dashboard'))
        
    all_exams = db.get_available_exams()
    exam_meta = next((e for e in all_exams if e['_id'] == exam_id), None)
    
    return render_template('exam.html', 
                          exam=exam_meta, 
                          questions=questions)

@app.route('/thank_you')
@login_required
def thank_you():
    return render_template('thank_you.html')

@app.route('/submit_exam', methods=['POST'])
@login_required
def submit_exam():
    data = request.json
    exam_id = data.get('exam_id')
    answers = data.get('answers')
    
    # Calculate score
    questions = db.get_questions_by_exam(exam_id)
    correct_count = 0
    
    for i, q in enumerate(questions):
        idx_str = str(i)
        if idx_str in answers and answers[idx_str] == q['correct_answer']:
            correct_count += 1
            
    total = len(questions)
    wrong = total - correct_count
    
    result = db.submit_exam_result(
        session['user_id'],
        exam_id,
        correct_count,
        total,
        correct_count,
        wrong,
        answers
    )
    
    if result:
        return jsonify({"status": "success", "redirect": url_for('thank_you')})
    else:
        return jsonify({"status": "error", "message": "Failed to save result"}), 500

@app.route('/logout')
@login_required
def logout():
    session.clear()
    return redirect(url_for('login'))

# --- Admin API Routes ---

@app.route('/admin/data/students')
@login_required
@admin_required
def get_students_data():
    students = db.get_all_student_results()
    return jsonify(students)

@app.route('/admin/data/student/<student_id>')
@login_required
@admin_required
def get_single_student_data(student_id):
    students = db.get_all_student_results()
    student = next((s for s in students if s['_id'] == student_id), None)
    if student:
        return jsonify(student)
    return jsonify({'error': 'Student not found'}), 404

@app.route('/admin/data/exams')
@login_required
@admin_required
def get_exams_data():
    exams = db.get_all_exams_admin()
    return jsonify(exams)

@app.route('/admin/action/add_exam', methods=['POST'])
@login_required
@admin_required
def add_new_exam():
    data = request.json
    title = data.get('title')
    duration = data.get('duration')
    questions = data.get('questions', []) # List of question dicts
    
    if not title or not duration:
        return jsonify({'status': 'error', 'message': 'Missing fields'}), 400
        
    exam_id = db.add_exam(title, duration)
    if not exam_id:
        return jsonify({'status': 'error', 'message': 'Failed to create exam'}), 500
        
    # Add questions if provided
    count = 0
    for q in questions:
        success = db.add_question(
            exam_id, 
            q['text'], 
            q['options'][0], q['options'][1], q['options'][2], q['options'][3],
            q['correct']
        )
        if success: count += 1
            
    return jsonify({'status': 'success', 'message': f'Exam specified with {count} questions'})

@app.route('/admin/action/toggle_exam/<exam_id>', methods=['POST'])
@login_required
@admin_required
def toggle_exam(exam_id):
    success, new_status = db.toggle_exam_status(exam_id)
    if success:
        return jsonify({'status': 'success', 'new_status': new_status})
    return jsonify({'status': 'error', 'message': 'Failed to update'}), 500

@app.route('/admin/action/toggle_user/<user_id>', methods=['POST'])
@login_required
@admin_required
def toggle_user(user_id):
    success, new_status = db.toggle_user_status(user_id)
    if success:
        return jsonify({'status': 'success', 'new_status': new_status})
    return jsonify({'status': 'error', 'message': 'Failed to update'}), 500

@app.route('/admin/action/export_report')
@login_required
@admin_required
def export_report():
    students = db.get_all_student_results()
    
    # Generate CSV
    si = io.StringIO()
    cw = csv.writer(si)
    cw.writerow(['Student Name', 'Email', 'Exam Title', 'Score', 'Status', 'Date'])
    
    for s in students:
        for res in s.get('exam_results', []):
            cw.writerow([
                s.get('Name'),
                s.get('Email'),
                res.get('exam_title'),
                f"{res.get('score')}/{res.get('total_questions')}",
                res.get('status'),
                res.get('get', {}).get('date', 'N/A') if isinstance(res, dict) else res.get('date', 'N/A')
            ])
            
    output = make_response(si.getvalue())
    output.headers["Content-Disposition"] = "attachment; filename=examcore_report.csv"
    output.headers["Content-type"] = "text/csv"
    return output

@app.route('/admin/action/export_student_report/<student_id>')
@login_required
@admin_required
def export_student_report(student_id):
    students = db.get_all_student_results()
    student = next((s for s in students if s['_id'] == student_id), None)
    
    if not student:
        return "Student not found", 404
        
    si = io.StringIO()
    cw = csv.writer(si)
    cw.writerow(['Exam Title', 'Score', 'Total Questions', 'Percentage', 'Status', 'Date'])
    
    for res in student.get('exam_results', []):
        date_val = res.get('get', {}).get('date', 'N/A') if isinstance(res, dict) else res.get('date', 'N/A')
        cw.writerow([
            res.get('exam_title'),
            res.get('score'),
            res.get('total_questions'),
            f"{res.get('percentage', 0)}%",
            res.get('status'),
            date_val
        ])
            
    output = make_response(si.getvalue())
    filename = f"{student.get('Name', 'report').replace(' ', '_')}_report.csv"
    output.headers["Content-Disposition"] = f"attachment; filename={filename}"
    output.headers["Content-type"] = "text/csv"
    return output

@app.route('/admin/action/update_profile', methods=['POST'])
@login_required
@admin_required
def update_admin_profile():
    data = request.json
    success = db.update_admin_profile(session['user_id'], data.get('name'), data.get('email'))
    
    if data.get('password'):
        db.update_password(session['user_id'], "ignored_for_admin_override", data.get('password')) # Need to fix update_password to maybe allow override or just use raw hash update for admin self-reset if needed, but for now reuse standard
        # Actually standard update_password requires old password. Let's make a direct update for simplicity as requested "Settings button".
        # We will assume admin is authenticated.
        hashed = db.hash_password(data.get('password'))
        db.users.update_one({"_id": ObjectId(session['user_id'])}, {"$set": {"Password": hashed}})
        
    if success:
        return jsonify({'status': 'success'})
    return jsonify({'status': 'error'}), 500

# Need to import make_response
from flask import make_response
from bson import ObjectId # Ensure ObjectId is available for the password update patch

if __name__ == '__main__':
    print("🚀 ExamCore Web App starting on port 5000...")
    app.run(debug=True, port=5000)
