from pymongo import MongoClient
from bson import ObjectId
import bcrypt

def seed_database():
    client = MongoClient("mongodb://localhost:27017/")
    db = client["Online_Examination_System"]
    
    # Collections
    exams_col = db["Exam"]
    questions_col = db["question"]
    
    # 1. Clear existing data to ensure a clean professional state
    exams_col.delete_many({})
    questions_col.delete_many({})
    print("Cleared existing exams and questions.")
    
    # helper to add exam and its questions
    def add_exam_with_questions(title, duration, questions):
        exam_doc = {
            "Title": title,
            "Duration": str(duration),
            "TotalQuestions": len(questions)
        }
        res = exams_col.insert_one(exam_doc)
        eid = str(res.inserted_id)
        
        for q in questions:
            q["exam_id"] = eid
            
        questions_col.insert_many(questions)
        print(f"Added Exam: {title} ({len(questions)} questions)")

    # --- 1. Python Programming ---
    py_qs = [
        {"question_text": "Which of these is used for multi-line comments in Python?", "option1": "#", "option2": "/* */", "option3": "''' '''", "option4": "//", "correct_answer": "''' '''"},
        {"question_text": "What is the output of 2**3?", "option1": "6", "option2": "8", "option3": "9", "option4": "5", "correct_answer": "8"},
        {"question_text": "Which keyword is used for function declaration?", "option1": "func", "option2": "define", "option3": "def", "option4": "function", "correct_answer": "def"},
        {"question_text": "What does PIP stand for?", "option1": "Preferred Installer Program", "option2": "Python Install Program", "option3": "Pip Installs Packages", "option4": "Process Install Package", "correct_answer": "Pip Installs Packages"},
        {"question_text": "Which data type is immutable?", "option1": "List", "option2": "Dictionary", "option3": "Set", "option4": "Tuple", "correct_answer": "Tuple"}
    ]
    add_exam_with_questions("Python Programming Fundamentals", 10, py_qs)

    # --- 2. Java Programming ---
    java_qs = [
        {"question_text": "Which of these is not a primitive data type in Java?", "option1": "int", "option2": "boolean", "option3": "String", "option4": "char", "correct_answer": "String"},
        {"question_text": "Which keyword is used to inherit a class in Java?", "option1": "implements", "option2": "extends", "option3": "inherits", "option4": "super", "correct_answer": "extends"},
        {"question_text": "What is the size of 'int' in Java?", "option1": "16-bit", "option2": "32-bit", "option3": "64-bit", "option4": "Depends on OS", "correct_answer": "32-bit"},
        {"question_text": "Which access modifier gives the widest visibility?", "option1": "private", "option2": "protected", "option3": "public", "option4": "default", "correct_answer": "public"},
        {"question_text": "Java is a ______ language.", "option1": "Platform dependent", "option2": "Platform independent", "option3": "Compiled only", "option4": "Interpreted only", "correct_answer": "Platform independent"}
    ]
    add_exam_with_questions("Java Programming", 15, java_qs)

    # --- 3. DSA with Python ---
    dsa_qs = [
        {"question_text": "What is the time complexity of searching in a Hash Map (average)?", "option1": "O(1)", "option2": "O(n)", "option3": "O(log n)", "option4": "O(n^2)", "correct_answer": "O(1)"},
        {"question_text": "Which data structure follows the LIFO principle?", "option1": "Queue", "option2": "Tree", "option3": "Stack", "option4": "Linked List", "correct_answer": "Stack"},
        {"question_text": "What is the worst-case complexity of QuickSort?", "option1": "O(n log n)", "option2": "O(n)", "option3": "O(n^2)", "option4": "O(1)", "correct_answer": "O(n^2)"},
        {"question_text": "A Linked List is a ______ data structure.", "option1": "Static", "option2": "Dynamic", "option3": "Recursive", "option4": "None", "correct_answer": "Dynamic"},
        {"question_text": "BFS uses which data structure?", "option1": "Stack", "option2": "Queue", "option3": "Priority Queue", "option4": "Tree", "correct_answer": "Queue"}
    ]
    add_exam_with_questions("DSA with Python", 20, dsa_qs)

    # --- 4. Artificial Intelligence ---
    ai_qs = [
        {"question_text": "Who is known as the father of AI?", "option1": "Alan Turing", "option2": "John McCarthy", "option3": "Elon Musk", "option4": "Andrew Ng", "correct_answer": "John McCarthy"},
        {"question_text": "Which test is used to determine a machine's ability to exhibit intelligent behavior?", "option1": "Turing Test", "option2": "IQ Test", "option3": "Captcha", "option4": "Unit Test", "correct_answer": "Turing Test"},
        {"question_text": "What does NLP stand for?", "option1": "Natural Level Programming", "option2": "Natural Language Processing", "option3": "New Logical Process", "option4": "Neural Link Program", "correct_answer": "Natural Language Processing"},
        {"question_text": "A heuristic is ______.", "option1": "A rule of thumb", "option2": "A mathematical proof", "option3": "An AI algorithm", "option4": "A type of robot", "correct_answer": "A rule of thumb"},
        {"question_text": "Which search algorithm always finds the shortest path?", "option1": "DFS", "option2": "Greedy Search", "option3": "A* Search", "option4": "Random Search", "correct_answer": "A* Search"}
    ]
    add_exam_with_questions("Artificial Intelligence", 15, ai_qs)

    # --- 5. Machine Learning ---
    ml_qs = [
        {"question_text": "What is supervised learning?", "option1": "Learning with labeled data", "option2": "Learning without labels", "option3": "Learning through rewards", "option4": "None", "correct_answer": "Learning with labeled data"},
        {"question_text": "Which algorithm is used for classification?", "option1": "Linear Regression", "option2": "K-Means", "option3": "Logistic Regression", "option4": "Apriori", "correct_answer": "Logistic Regression"},
        {"question_text": "Overfitting occurs when ______.", "option1": "Model is too simple", "option2": "Model is too complex", "option3": "Data is too small", "option4": "Model is not trained", "correct_answer": "Model is too complex"},
        {"question_text": "Which is an ensemble learning method?", "option1": "Random Forest", "option2": "Decision Tree", "option3": "SVM", "option4": "PCA", "correct_answer": "Random Forest"},
        {"question_text": "What is the goal of K-Means clustering?", "option1": "Classification", "option2": "Regression", "option3": "Grouping similar items", "option4": "Predicting values", "correct_answer": "Grouping similar items"}
    ]
    add_exam_with_questions("Machine Learning", 20, ml_qs)

    # --- 6. Operating System ---
    os_qs = [
        {"question_text": "Which is the core part of an operating system?", "option1": "Shell", "option2": "Kernel", "option3": "File System", "option4": "Application", "correct_answer": "Kernel"},
        {"question_text": "A deadlock can be resolved by ______.", "option1": "Rebooting", "option2": "Killing a process", "option3": "Resource allocation", "option4": "All of the above", "correct_answer": "All of the above"},
        {"question_text": "What is virtual memory?", "option1": "Cache memory", "option2": "RAM extender", "option3": "Physical disk space used as RAM", "option4": "CPU register", "correct_answer": "Physical disk space used as RAM"},
        {"question_text": "Which scheduling algorithm is non-preemptive?", "option1": "Round Robin", "option2": "FCFS", "option3": "Shortest Remaining Time", "option4": "Priority Scheduling", "correct_answer": "FCFS"},
        {"question_text": "Thread is a ______ process.", "option1": "Heavyweight", "option2": "Lightweight", "option3": "Static", "option4": "Zombie", "correct_answer": "Lightweight"}
    ]
    add_exam_with_questions("Operating Systems", 15, os_qs)
    
     
    # --- 7. Admin User ---
    hashed_admin_password = bcrypt.hashpw("admin".encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    db["Users"].update_one(
        {"Email": "admin@examcore.com"},
        {"$set": {"Name": "Admin Master", "Password": hashed_admin_password, "Role": "Admin"}},
        upsert=True
    )
    print("Added Admin User: admin@examcore.com / admin")

    print("\n--- Seeding Complete ---")

if __name__ == "__main__":
    seed_database()
