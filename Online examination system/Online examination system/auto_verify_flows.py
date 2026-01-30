
import unittest
from unittest.mock import MagicMock, patch
import sys

# Mock libraries BEFORE importing main
sys.modules['tkinter'] = MagicMock()
sys.modules['customtkinter'] = MagicMock()
sys.modules['PIL'] = MagicMock()
sys.modules['database'] = MagicMock()

# Now import main
try:
    import main
except ImportError:
    # If main imports fail due to other deps, we might need to mock them too
    pass


def run_tests():
    # Global cleanup not easy, so we do it per test
    try:
        test_settings_frame_password_update_success()
        print("\n✅ test_settings_frame_password_update_success PASSED")
    except Exception as e:
        print(f"\n❌ test_settings_frame_password_update_success FAILED: {e}")
        import traceback
        traceback.print_exc()

    try:
        test_reset_frame_success()
        print("\n✅ test_reset_frame_success PASSED")
    except Exception as e:
        print(f"\n❌ test_reset_frame_success FAILED: {e}")
        import traceback
        traceback.print_exc()

def reset_mocks():
    main.ctk.reset_mock()
    main.db.reset_mock()
    # Also reset return_values if needed, but side_effects we overwrite manually

def test_settings_frame_password_update_success():
    """Test that successful password update triggers auto-logout"""
    reset_mocks()
    print("\nTesting SettingsFrame Password Update Flow...")
    
    controller = MagicMock()
    controller.current_user = {"_id": "test_id", "Name": "Test"}
    
    # Pre-configure Entry mocks to return valid strings to pass validation
    # This needs to be done on the Class mock so any instance created inherits it
    # CTkEntry() -> instance. instance.get() -> "value"
    # We want different values for different entries potentially, but for simplicity:
    # We can configure the side_effect of get() to return different things? 
    # Or just make them all return "valid_pass" and manually handle current != new logic if needed.
    # Logic: if current == new: fail.
    # So we need distinctive values.
    
    # Instantiate
    frame = main.SettingsFrame(MagicMock(), controller)
    
    # Now we need to prepare the dialog environment. 
    # The dialog is created inside show_password_dialog.
    # We need to capture the entries created THERE.
    
    def immediate_thread(target, args=(), daemon=True):
        target()
            
    with patch('main.Thread', side_effect=immediate_thread):
        def immediate_after(ms, func):
            func()
        
        mock_dialog_instance = main.ctk.CTkToplevel.return_value
        mock_dialog_instance.after.side_effect = immediate_after
        
        # Capture the entries as they are created
        # We can assign distinct return values based on order of creation or just hack it
        # Since everything is mocked, we can just grab the LAST 3 entries created?
        # But looking up by instance is hard.
        
        # Simpler approach: Configure Class return_value.get.return_value to be a magic function
        # that returns different values based on which instance called it? No.
        
        # Let's just trust that if we set specific values it works.
        # But we need access to the instances.
        # We can iterate over main.ctk.CTkEntry.return_value? No, that's one mock.
        # main.ctk.CTkEntry() returns a NEW mock each time? 
        # Only if side_effect is not set. By default MagicMock returns the SAME child mock for return_value?
        # No, return_value is a specific mock object. 
        # So ALL entries are the SAME mock object "main.ctk.CTkEntry.return_value".
        
        # If all entries are the SAME mock object, then entry.get() returns the SAME value.
        # current = "val", new = "val", confirm = "val"
        # Logic: if current == new: return "New password must be different"
        # So this will FAIL the validation in the code.
        
        # We MUST ensure they are different.
        # We can set main.ctk.CTkEntry.side_effect = [mock1, mock2, mock3...]
        
        entry_mock_current = MagicMock()
        entry_mock_current.get.return_value = "current_pass"
        
        entry_mock_new = MagicMock()
        entry_mock_new.get.return_value = "new_pass"
        
        entry_mock_confirm = MagicMock()
        entry_mock_confirm.get.return_value = "new_pass"
        
        # There are other entries in the app (Login, Sidebar, etc.)
        # so we need an iterator that yields generic mocks then our specific ones?
        # That's brittle.
        # Instead, let's just bypass the validation logic by patching the validation check?
        # No, we want to test the flow.
        
        # Alternative: We modify the mock instances AFTER creation by finding them in call_args_list?
        # But we can't easily map call_args to the variable holding them.
        
        # BEST APPROACH: Use the side_effect of CTkEntry to return a sequence of unique mocks.
        # But we must account for all previous creations.
        
        # Better: Just make `current != new`.
        # If we use one mock for all, `current == new`.
        # So we MUST separate them.
        
        # Let's set side_effect but use a large list of default mocks
        main.ctk.CTkEntry.side_effect = lambda *args, **kwargs: MagicMock() 
        # This ensures every call returns a UNIQUE mock.
        
        # Now we run show_password_dialog
        frame.show_password_dialog()
        
        # Now we need to find the specific entry mocks created.
        # We can find them in the `kwargs` of calls, but `CTkEntry(parent, ...)`
        # The return value is what we need. 
        # We can't get the return values of past calls easily unless we wrapped the side_effect.
        
        # Let's restart the strategy for this test.
        # We can just manually set the values such that 'current' is different if we can find them.
        # But since we can't easily find them, let's try to mock the `update_password` function
        # inside the frame? No it's a closure.

        # Wait, validation:
        # if current == new: error
        # If we use `main.ctk.CTkEntry.return_value.get.return_value = "pass"`, 
        # then current="pass", new="pass". So it fails.
        
        # Hack: modify `SettingsFrame` code in memory? No.
        
        # Hack: Mock `db.update_password` is called is the GOAL.
        # If validation fails, it's not called.
        
        # If we can't easily separate the mocks, we can use `side_effect` on `get()`?
        # `get()` is called 3 times. 
        # current.get(), new.get(), confirm.get()
        # If we set `return_value.get.side_effect = ["current", "new", "new"]`
        # Then:
        # current = current.get() -> "current"
        # new = new.get() -> "new" (different! pass)
        # confirm = confirm.get() -> "new" (matches new! pass)
        
        # This assumes the order of calls in `update_password`:
        # 1. current.get()
        # 2. new.get()
        # 3. confirm.get()
        # Let's check `main.py`:
        # current = current_pass.get().strip()
        # new = new_pass.get().strip()
        # confirm = confirm_pass.get().strip()
        
        # YES! Order is deterministic.
        # But we need to make sure OTHER calls to get() don't use up our side_effect.
        # The buttons are disabled/etc, but no other get() calls happen in that function.
        
        main.ctk.CTkEntry.return_value.get.side_effect = ["old_pass", "new_pass", "new_pass"]
        
        # Find the command again
        update_cmd = None
        for call in reversed(main.ctk.CTkButton.call_args_list):
            _, kwargs = call
            if kwargs.get('text') == "Update Password" and 'command' in kwargs:
                update_cmd = kwargs['command']
                break
        
        if not update_cmd: raise Exception("Button not found")
            
        main.db.update_password.return_value = (True, "Success")
        
        update_cmd()
        
        if not main.db.update_password.called:
             raise Exception("Database update NOT called (Validation likely failed)")
        print("  ✓ Database update called")
        
        controller.logout.assert_called()
        print("  ✓ Controller.logout() called")
        
        mock_dialog_instance.destroy.assert_called()
        print("  ✓ Dialog.destroy() called")

def test_reset_frame_success():
    """Test that successful password reset triggers auto-redirect"""
    reset_mocks()
    print("\nTesting ResetPasswordFrame Flow...")
    
    controller = MagicMock()
    token = "test_token"
    main.db.validate_reset_token.return_value = "test@email.com"
    
    # We need to ensure new_pass and confirm_pass return matching values
    # reset_password calls:
    # 1. new.get()
    # 2. confirm.get()
    # Order matters.
    
    # Reset the side_effect for this test
    main.ctk.CTkEntry.return_value.get.side_effect = ["new_pass", "new_pass"]
    
    frame = main.ResetPasswordFrame(MagicMock(), controller, token)
    
    # Mock db
    main.db.reset_password_with_token.return_value = (True, "Reset Success")
    
    # Mock after
    def immediate_after(ms, func):
        func()
    frame.after = MagicMock(side_effect=immediate_after)
    
    # Mock threading
    def immediate_thread(target, args=(), daemon=True):
        target()
            
    with patch('main.Thread', side_effect=immediate_thread):
        frame.do_reset()
        
        main.db.reset_password_with_token.assert_called_with(token, "new_pass")
        print("  ✓ Database reset called")
        
        controller.show_login.assert_called()
        print("  ✓ Controller.show_login() called")

if __name__ == "__main__":
    run_tests()
