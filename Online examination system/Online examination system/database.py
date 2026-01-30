from pymongo import MongoClient
from bson import ObjectId
import datetime
import bcrypt
import re
import secrets
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

class Database:
    def __init__(self):
        self.db = None
        self.users = None
        self.exams = None
        self.questions = None
        self.results = None
        self.status = None
        
        try:
            self.client = MongoClient("mongodb://localhost:27017/", serverSelectionTimeoutMS=2000)
            self.client.server_info() # Check connection
            self.db = self.client["Online_Examination_System"]
            
            self.users = self.db["Users"]
            self.exams = self.db["Exam"]
            self.questions = self.db["question"]
            self.results = self.db["results"]
            self.status = self.db["exam_status"]
            self.reset_tokens = self.db["password_reset_tokens"]
            
            # Create indexes for better performance
            try:
                self.users.create_index("Email", unique=True)
            except:
                pass  # Index might already exist or have conflicts
            
            try:
                self.reset_tokens.create_index("token", unique=True)
                self.reset_tokens.create_index("expires_at")
            except:
                pass  # Index might already exist
            
            print("✅ MongoDB Connected Successfully")
        except Exception as e:
            print(f"❌ MongoDB Connection Failed: {e}")

    def is_connected(self):
        return self.db is not None

    def hash_password(self, password):
        """Hash a password using bcrypt"""
        return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

    def verify_password(self, password, hashed):
        """Verify a password against its hash"""
        return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))

    def validate_password_strength(self, password):
        """Validate password strength requirements"""
        if len(password) < 8:
            return False, "Password must be at least 8 characters long"
        if not re.search(r'[A-Z]', password):
            return False, "Password must contain at least one uppercase letter"
        if not re.search(r'[a-z]', password):
            return False, "Password must contain at least one lowercase letter"
        if not re.search(r'\d', password):
            return False, "Password must contain at least one digit"
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
            return False, "Password must contain at least one special character"
        return True, "Password is strong"

    def login_user(self, email, password):
        if not self.is_connected(): return None
        try:
            user = self.users.find_one({"Email": email})
            if user and self.verify_password(password, user.get("Password", "")):
                user["_id"] = str(user["_id"])
                
                # Auto-promote to Admin if domain matches, to fix legacy users
                if "@examcore.com" in email.lower() and user.get("Role") != "Admin":
                    self.users.update_one({"_id": user["_id"]}, {"$set": {"Role": "Admin"}})
                    user["Role"] = "Admin"
                
                if "Role" not in user:
                    # Fallback logic
                    is_admin = "admin" in email.lower() or "@examcore.com" in email.lower()
                    user["Role"] = "Admin" if is_admin else "Student"
                    
                return user
        except: pass
        return None

    def register_user(self, name, email, password):
        if not self.is_connected(): return False, "Database connection error."
        try:
            if self.users.find_one({"Email": email}):
                return False, "User already exists."
            
            # Validate password strength
            is_valid, msg = self.validate_password_strength(password)
            if not is_valid:
                return False, msg
            
            hashed_password = self.hash_password(password)
            
            # Auto-assign Admin role for examcore.com domain
            role = "Admin" if "@examcore.com" in email.lower() else "Student"
            
            user_data = {"Name": name, "Email": email, "Password": hashed_password, "Role": role}
            res = self.users.insert_one(user_data)
            return True, str(res.inserted_id)
        except Exception as e:
            return False, str(e)

    def update_password(self, user_id, current_password, new_password):
        """Update user password with verification of current password"""
        if not self.is_connected(): 
            return False, "Database connection error."
        
        try:
            # Find user by ID
            user = self.users.find_one({"_id": ObjectId(user_id)})
            if not user:
                return False, "User not found."
            
            # Verify current password
            if not self.verify_password(current_password, user.get("Password", "")):
                return False, "Current password is incorrect."
            
            # Validate new password strength
            is_valid, msg = self.validate_password_strength(new_password)
            if not is_valid:
                return False, msg
            
            # Hash new password
            hashed_new_password = self.hash_password(new_password)
            
            # Update only the password field using $set
            result = self.users.update_one(
                {"_id": ObjectId(user_id)},
                {"$set": {"Password": hashed_new_password}}
            )
            
            if result.modified_count > 0:
                return True, "Password updated successfully."
            else:
                return False, "Failed to update password."
                
        except Exception as e:
            return False, str(e)

    def initiate_password_reset(self, email):
        """Initiate password reset by generating token and sending email"""
        if not self.is_connected():
            return False, "Database connection error."
        
        try:
            # Check if user exists
            user = self.users.find_one({"Email": email})
            if not user:
                return False, "No account found with this email address."
            
            # Generate secure token
            token = secrets.token_urlsafe(32)
            
            # Store token with expiration (1 hour from now)
            expiry = datetime.datetime.now() + datetime.timedelta(hours=1)
            reset_data = {
                "email": email,
                "token": token,
                "expires_at": expiry,
                "used": False,
                "created_at": datetime.datetime.now()
            }
            
            self.reset_tokens.insert_one(reset_data)
            
            # Send reset email
            success = self._send_reset_email(email, token)
            if not success:
                # Clean up token if email failed
                self.reset_tokens.delete_one({"token": token})
                return False, "Failed to send reset email. Please try again."
            
            return True, "Password reset link sent to your email."
            
        except Exception as e:
            return False, str(e)

    def _send_reset_email(self, email, token):
        """Send password reset email"""
        try:
            # For demo purposes, we'll just print the reset link
            # In production, you'd configure SMTP settings
            reset_link = f"http://localhost:5000/reset-password?token={token}"
            
            # Create message
            msg = MIMEMultipart()
            msg['From'] = 'noreply@examcore.com'
            msg['To'] = email
            msg['Subject'] = 'Password Reset - ExamCore'
            
            body = f"""
            Hi,

            You requested a password reset for your ExamCore account.

            Click the link below to reset your password:
            {reset_link}

            This link will expire in 1 hour.

            If you didn't request this reset, please ignore this email.

            Best regards,
            ExamCore Team
            """
            
            msg.attach(MIMEText(body, 'plain'))
            
            # For demo, just print the email content
            print(f"\n=== PASSWORD RESET EMAIL ===")
            print(f"To: {email}")
            print(f"Subject: {msg['Subject']}")
            print(f"Body: {body}")
            print(f"Reset Link: {reset_link}")
            print("===========================\n")
            
            # In production, uncomment and configure SMTP:
            # server = smtplib.SMTP('smtp.gmail.com', 587)
            # server.starttls()
            # server.login("your-email@gmail.com", "your-password")
            # server.sendmail(msg['From'], email, msg.as_string())
            # server.quit()
            
            return True
            
        except Exception as e:
            print(f"Email sending error: {e}")
            return False

    def validate_reset_token(self, token):
        """Validate reset token and return email if valid"""
        if not self.is_connected():
            return None
        
        try:
            # Find token that hasn't expired and hasn't been used
            reset_doc = self.reset_tokens.find_one({
                "token": token,
                "used": False,
                "expires_at": {"$gt": datetime.datetime.now()}
            })
            
            if reset_doc:
                return reset_doc["email"]
            return None
            
        except Exception as e:
            print(f"Token validation error: {e}")
            return None

    def reset_password_with_token(self, token, new_password):
        """Reset password using valid token"""
        if not self.is_connected():
            return False, "Database connection error."
        
        try:
            # Validate token
            email = self.validate_reset_token(token)
            if not email:
                return False, "Invalid or expired reset token."
            
            # Validate new password strength
            is_valid, msg = self.validate_password_strength(new_password)
            if not is_valid:
                return False, msg
            
            # Find user
            user = self.users.find_one({"Email": email})
            if not user:
                return False, "User not found."
            
            # Hash new password
            hashed_password = self.hash_password(new_password)
            
            # Update password
            result = self.users.update_one(
                {"_id": user["_id"]},
                {"$set": {"Password": hashed_password}}
            )
            
            if result.modified_count > 0:
                # Mark token as used
                self.reset_tokens.update_one(
                    {"token": token},
                    {"$set": {"used": True}}
                )
                return True, "Password reset successfully."
            else:
                return False, "Failed to reset password."
                
        except Exception as e:
            return False, str(e)

    def get_dashboard_stats(self, user_id, role="Student"):
        if not self.is_connected(): return {"total": 0, "pending": 0, "completed": 0, "avg_score": 0}
        try:
            if role == "Admin":
                total_exams = self.exams.count_documents({})
                total_users = self.users.count_documents({"Role": "Student"})
                total_results = self.results.count_documents({})
                return {"total_exams": total_exams, "total_users": total_users, "total_results": total_results}
            
            total = self.exams.count_documents({})
            completed_docs = list(self.results.find({"user_id": str(user_id)}))
            completed = len(completed_docs)
            avg_score = sum(r.get("percentage", 0) for r in completed_docs) / completed if completed > 0 else 0
            
            return {
                "total": total, 
                "pending": max(0, total - completed), 
                "completed": completed,
                "avg_score": round(avg_score, 1)
            }
        except Exception as e:
            print(f"Stats Error: {e}")
            return {"total": 0, "pending": 0, "completed": 0, "avg_score": 0}

    def get_exam_history(self, user_id):
        if not self.is_connected(): return []
        try:
            results = list(self.results.find({"user_id": str(user_id)}).sort("_id", -1))
            for res in results:
                res["_id"] = str(res["_id"])
                exam = self.exams.find_one({"_id": ObjectId(res["exam_id"])})
                res["exam_title"] = exam.get("Title", exam.get("title", "Unknown Exam")) if exam else "Unknown Exam"
            return results
        except Exception as e:
            print(f"History Error: {e}")
            return []

    def get_available_exams(self):
        if not self.is_connected(): return []
        try:
            exams = list(self.exams.find({}, {"Title": 1, "Duration": 1, "TotalQuestions": 1, "title": 1, "duration": 1}))
            for exam in exams:
                exam["_id"] = str(exam["_id"])
            return exams
        except: return []

    def check_exam_completion(self, user_id, exam_id):
        if not self.is_connected(): return False
        return self.status.find_one({"user_id": str(user_id), "exam_id": str(exam_id), "status": "completed"}) is not None

    def get_questions_by_exam(self, exam_id):
        if not self.is_connected(): return []
        try:
            q_list = list(self.questions.find({"exam_id": str(exam_id)}))
            if not q_list:
                q_list = list(self.questions.find({"exam_id": ObjectId(exam_id)}))
            for q in q_list: q["_id"] = str(q["_id"])
            return q_list
        except: return []

    def submit_exam_result(self, user_id, exam_id, score, total_questions, correct, wrong, user_answers=None):
        if not self.is_connected(): return None
        try:
            # Enforce string keys for MongoDB BSON compatibility
            sanitized_answers = {}
            if user_answers:
                for k, v in user_answers.items():
                    sanitized_answers[str(k)] = v
            
            percentage = (score / total_questions * 100) if total_questions > 0 else 0
            result_data = {
                "user_id": str(user_id),
                "exam_id": str(exam_id),
                "score": score,
                "total_questions": total_questions,
                "correct": correct,
                "wrong": wrong,
                "user_answers": sanitized_answers,
                "percentage": percentage,
                "status": "Pass" if percentage >= 40 else "Fail",
                "date": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            res = self.results.insert_one(result_data)
            result_data["_id"] = str(res.inserted_id)
            self.status.update_one(
                {"user_id": str(user_id), "exam_id": str(exam_id)},
                {"$set": {"status": "completed", "final_score": score}},
                upsert=True
            )
            return result_data
        except Exception as e:
            print(f"Submit Error: {e}")
            return None

    # Admin Methods
    def add_exam(self, title, duration):
        if not self.is_connected(): return None
        res = self.exams.insert_one({"Title": title, "Duration": str(duration), "TotalQuestions": 0})
        return str(res.inserted_id)

    def add_question(self, exam_id, q_text, o1, o2, o3, o4, correct):
        if not self.is_connected(): return False
        try:
            self.questions.insert_one({
                "exam_id": str(exam_id),
                "question_text": q_text,
                "option1": o1, "option2": o2, "option3": o3, "option4": o4,
                "correct_answer": correct
            })
            self.exams.update_one({"_id": ObjectId(exam_id)}, {"$inc": {"TotalQuestions": 1}})
            return True
        except: return False

    def get_all_users(self):
        if not self.is_connected(): return []
        users = list(self.users.find({"Role": "Student"}))
        for u in users: u["_id"] = str(u["_id"])
        return users

    def get_all_student_results(self):
        if not self.is_connected(): return []
        try:
            # Aggregate to join Users and Results
            pipeline = [
                {"$match": {"Role": "Student"}},
                {"$lookup": {
                    "from": "results",
                    "let": {"uid": {"$toString": "$_id"}},
                    "pipeline": [
                        {"$match": {"$expr": {"$eq": ["$user_id", "$$uid"]}}}
                    ],
                    "as": "exam_results"
                }},
                {"$project": {
                    "Name": 1, 
                    "Email": 1, 
                    "exam_results": 1
                }}
            ]
            
            users = list(self.users.aggregate(pipeline))
            
            # Clean up ObjectId and structure for UI
            final_data = []
            for u in users:
                u["_id"] = str(u["_id"])
                
                # Process results
                processed_results = []
                for res in u.get("exam_results", []):
                    res["_id"] = str(res["_id"])
                    
                    # Fetch Exam Title
                    exam = self.exams.find_one({"_id": ObjectId(res["exam_id"])})
                    res["exam_title"] = exam.get("Title", "Unknown") if exam else "Unknown"
                    
                    processed_results.append(res)
                
                u["exam_results"] = processed_results
                final_data.append(u)
                
            return final_data
        except Exception as e:
            print(f"Admin Data Error: {e}")
            return []

    def toggle_exam_status(self, exam_id):
        if not self.is_connected(): return False
        try:
            exam = self.exams.find_one({"_id": ObjectId(exam_id)})
            new_status = not exam.get("is_active", True) # Default to active, toggle
            self.exams.update_one({"_id": ObjectId(exam_id)}, {"$set": {"is_active": new_status}})
            return True, new_status
        except: return False, None

    def toggle_user_status(self, user_id):
        if not self.is_connected(): return False
        try:
            user = self.users.find_one({"_id": ObjectId(user_id)})
            new_status = not user.get("is_active", True)
            self.users.update_one({"_id": ObjectId(user_id)}, {"$set": {"is_active": new_status}})
            return True, new_status
        except: return False, None

    def update_admin_profile(self, user_id, name, email):
        if not self.is_connected(): return False
        try:
            self.users.update_one({"_id": ObjectId(user_id)}, {"$set": {"Name": name, "Email": email}})
            return True
        except: return False

    def get_all_exams_admin(self):
        if not self.is_connected(): return []
        try:
            exams = list(self.exams.find({}))
            for e in exams:
                e["_id"] = str(e["_id"])
                e["is_active"] = e.get("is_active", True)
            return exams
        except: return []

db = Database()
