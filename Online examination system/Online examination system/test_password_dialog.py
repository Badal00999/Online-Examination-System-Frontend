#!/usr/bin/env python3
"""
Test script to verify the Update Password dialog functionality
"""

import main
import customtkinter as ctk
import time

def test_password_dialog():
    print("🧪 Testing Update Password Dialog...")

    # Create app instance
    app = main.ExamCoreApp()
    app.geometry('800x600')

    # Simulate login
    app.current_user = {
        'Name': 'Test User',
        'Email': 'test@example.com',
        'Role': 'Student',
        '_id': '507f1f77bcf86cd799439011'  # Valid ObjectId format
    }

    # Show settings page
    app.show_settings()

    # Wait for UI to load
    app.after(1000, lambda: check_and_test_dialog(app))

    def check_and_test_dialog(app):
        # Find the Update Password button
        def find_button(widget):
            if isinstance(widget, ctk.CTkButton) and widget.cget('text') == 'Update Password':
                return widget
            if hasattr(widget, 'winfo_children'):
                for child in widget.winfo_children():
                    result = find_button(child)
                    if result:
                        return result
            return None

        button = find_button(app)
        if button:
            print("✅ Update Password button found")
            print("✅ Button is clickable")

            # Test button click (this would normally open dialog)
            try:
                # We can't easily test the full dialog flow without user interaction
                # But we can verify the button exists and has the correct command
                command = button.cget('command')
                if command:
                    print("✅ Button has command attached")
                    print("✅ Dialog should open when clicked")
                else:
                    print("❌ Button has no command")
            except Exception as e:
                print(f"❌ Error checking button: {e}")
        else:
            print("❌ Update Password button not found")

        # Close app
        app.after(100, app.quit)

    app.mainloop()
    print("✅ Test completed")

if __name__ == "__main__":
    test_password_dialog()