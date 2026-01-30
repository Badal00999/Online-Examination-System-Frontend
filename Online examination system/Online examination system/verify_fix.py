import customtkinter as ctk
# Prevent main.py from running its mainloop on import if not guarded (it is guarded, but good practice)
import sys
import main 
from main import ExamFrame, COLORS
import time

# Mock controller
class MockController:
    def bind_all(self, *args): pass
    def show_dashboard(self): print("Show Dashboard called")
    def show_result(self, res): print("Show Result called")
    def unbind_all(self, *args): pass
    def show_error_screen(self, msg): print(f"Error Screen: {msg}")

# Mock Data
exam = {"_id": "1", "Title": "Test Exam", "Duration": 30}
questions = [
    {
        "question_text": f"Question {i}", 
        "option1": "Op1", "option2": "Op2", "option3": "Op3", "option4": "Op4",
        "correct_answer": "Op1"
    } for i in range(10)
]

def test_ui():
    print("--- Starting Auto-Verification ---")
    try:
        app = ctk.CTk()
        # Mock parent
        controller = MockController()
        
        print("1. Instantiating ExamFrame...")
        frame = ExamFrame(app, controller, exam, questions)
        frame.pack(fill="both", expand=True)
        
        print("2. Forcing UI Update (rendering)...")
        app.update()
        print("✅ ExamFrame Rendered Successfully without Crash")
        
        # Check if palette buttons were created
        palette_btns = frame.p_grid.winfo_children()
        print(f"✅ Question Palette: {len(palette_btns)} buttons found")
        
        # Check if render_q ran
        q_widgets = frame.q_area_frame.winfo_children()
        print(f"✅ Question Area: {len(q_widgets)} primary containers found")
        
        print("3. Verification PASSED.")
        app.destroy()
        return True
    except Exception as e:
        print(f"❌ Verification FAILED: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    if not test_ui():
        sys.exit(1)
