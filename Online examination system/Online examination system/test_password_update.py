from database import db

def test_password_update():
    """Test the password update functionality"""
    print("Testing password update functionality...")

    # First, let's create a test user
    test_email = "test@example.com"
    test_password = "TestPass123!"

    # Register a test user
    success, message = db.register_user("Test User", test_email, test_password)
    if not success:
        print(f"Failed to register test user: {message}")
        return

    print("✓ Test user registered successfully")

    # Login with the test user
    user = db.login_user(test_email, test_password)
    if not user:
        print("Failed to login with test user")
        return

    print("✓ Test user logged in successfully")

    # Try to update password with wrong current password
    success, message = db.update_password(user["_id"], "WrongPassword123!", "NewPass123!")
    if success:
        print("ERROR: Password update should have failed with wrong current password")
        return
    else:
        print("✓ Correctly rejected wrong current password")

    # Try to update password with weak new password
    success, message = db.update_password(user["_id"], test_password, "weak")
    if success:
        print("ERROR: Password update should have failed with weak password")
        return
    else:
        print("✓ Correctly rejected weak password")

    # Update password with correct current password and strong new password
    new_password = "NewStrongPass123!"
    success, message = db.update_password(user["_id"], test_password, new_password)
    if not success:
        print(f"Failed to update password: {message}")
        return

    print("✓ Password updated successfully")

    # Try to login with old password (should fail)
    user_old = db.login_user(test_email, test_password)
    if user_old:
        print("ERROR: Should not be able to login with old password")
        return

    print("✓ Cannot login with old password")

    # Login with new password (should succeed)
    user_new = db.login_user(test_email, new_password)
    if not user_new:
        print("ERROR: Should be able to login with new password")
        return

    print("✓ Can login with new password")

    # Clean up - delete test user
    db.users.delete_one({"_id": user["_id"]})
    print("✓ Test user cleaned up")

    print("\n🎉 All password update tests passed!")

if __name__ == "__main__":
    test_password_update()