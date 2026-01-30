# Password Management System - ExamCore

## Overview
This document describes the secure password management system implemented for the ExamCore Online Examination Portal.

## Features Implemented

### 1. Secure Password Storage
- **Hashing**: All passwords are hashed using bcrypt with salt
- **Migration**: Existing plain-text passwords are automatically migrated to hashed versions
- **Verification**: Secure password verification using bcrypt.checkpw()

### 2. Password Strength Validation
- Minimum 8 characters
- At least one uppercase letter
- At least one lowercase letter
- At least one digit
- At least one special character (!@#$%^&*(),.?":{}|<>)

### 3. Change Password (Known Current Password)
- **Location**: Settings → Account Settings → Update Password
- **Requirements**:
  - User must enter correct current password
  - New password must meet strength requirements
  - New password must differ from current password
  - Confirmation required
- **UI Flow**:
  1. Click "Update Password" button
  2. Fill current password, new password, confirm password
  3. Click "Update Password" (shows "Updating..." during processing)
  4. On success: Show success message and "Continue" button
  5. User clicks "Continue" button
  6. Success popup appears: "Password updated successfully! You will now be logged out."
  7. Dialog closes and user is logged out
- **Security**:
  - Only password field is updated using MongoDB $set operator
  - No other user data is modified
  - Session invalidated after successful change
  - Forced re-login with new password

### 4. Forgot Password (Unknown Current Password)
- **Location**: Login screen → "Forgot Password?" link
- **UI Flow**:
  1. Click "Forgot Password?" link
  2. Enter registered email address
  3. Click "Send Reset Email" (shows "Sending..." during processing)
  4. On success: Show success message and close dialog after 2 seconds
  5. User receives reset link and clicks it
  6. Reset password page opens with new password fields
  7. User enters new password and confirmation
  8. Click "Reset Password" (shows "Resetting..." during processing)
  9. On success: Show success message and "Continue to Login" button
  10. User clicks "Continue to Login" button
  11. Success popup appears: "Password reset successfully! You can now login with your new password."
  12. Redirect to login screen
- **Security**:
  - Secure token generation (32 bytes, URL-safe)
  - Token expiration (1 hour)
  - Single-use tokens
  - Email validation required

### 5. Performance & UX Optimizations
- **Database Indexes**: Email and token fields indexed for fast lookups
- **Background Processing**: Password operations run in background threads
- **Loading States**: Buttons show loading indicators during operations
- **Fast Responses**: Optimized MongoDB queries with $set operations
- **Smooth UI**: No blocking operations, instant feedback

## Database Schema

### Users Collection
```javascript
{
  "_id": ObjectId,
  "Name": "string",
  "Email": "string", // indexed, unique
  "Password": "string", // bcrypt hash
  "Role": "Student|Admin"
}
```

### Password Reset Tokens Collection
```javascript
{
  "_id": ObjectId,
  "email": "string",
  "token": "string", // indexed, unique
  "expires_at": DateTime, // indexed
  "used": boolean,
  "created_at": DateTime
}
```

## Security Features

### Password Hashing
- **Algorithm**: bcrypt with automatic salt generation
- **Cost Factor**: Default bcrypt rounds for security/performance balance
- **Verification**: Constant-time comparison to prevent timing attacks

### Token Security
- **Generation**: cryptographically secure random tokens
- **Expiration**: 1-hour validity window
- **Single Use**: Tokens invalidated after successful password reset
- **Storage**: Securely stored in database with expiration indexing

### Session Management
- **Invalidation**: Sessions cleared after password changes
- **Re-authentication**: Forced login with new credentials
- **No Persistence**: Desktop app clears user state on logout

## API Methods

### Database Class Methods
- `hash_password(password)`: Hash a password
- `verify_password(password, hash)`: Verify password against hash
- `validate_password_strength(password)`: Check password requirements
- `update_password(user_id, current_pass, new_pass)`: Change password
- `initiate_password_reset(email)`: Start forgot password flow
- `validate_reset_token(token)`: Check token validity
- `reset_password_with_token(token, new_pass)`: Reset using token

## Testing

Run the test suite:
```bash
python test_password.py
```

Tests cover:
- Password validation rules
- Hashing and verification
- User registration/login
- Password updates
- Forgot password flow
- Security validations

## Usage Examples

### Change Password
```python
# In SettingsFrame
success, message = db.update_password(user_id, current_password, new_password)
if success:
    controller.logout()  # Force re-login
```

### Forgot Password
```python
# Initiate reset
success, message = db.initiate_password_reset(email)

# Reset with token
success, message = db.reset_password_with_token(token, new_password)
```

## Future Enhancements

1. **Email Integration**: Configure SMTP for actual email sending
2. **Rate Limiting**: Prevent brute force attacks on password reset
3. **Audit Logging**: Log password changes for security monitoring
4. **Multi-factor Authentication**: Add 2FA support
5. **Password History**: Prevent reuse of recent passwords

## Security Best Practices

- Never store plain-text passwords
- Use strong hashing algorithms (bcrypt/scrypt/Argon2)
- Implement password strength requirements
- Force password changes periodically
- Monitor for suspicious activity
- Use HTTPS for web applications
- Implement rate limiting and CAPTCHA for public endpoints