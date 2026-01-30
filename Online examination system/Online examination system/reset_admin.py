from database import db

admin_email = "harsh@examcore.com"
admin_pass = "Admin123!" # Valid password based on regex

# Check if user exists
user = db.users.find_one({"Email": admin_email})

if user:
    print(f"User {admin_email} found. Updating password and role...")
    hashed = db.hash_password(admin_pass)
    db.users.update_one(
        {"Email": admin_email},
        {"$set": {"Password": hashed, "Role": "Admin", "Name": "Admin User"}}
    )
    print("✅ Admin updated successfully.")
else:
    print(f"User {admin_email} not found. Creating new admin...")
    res, msg = db.register_user("Admin User", admin_email, admin_pass)
    if res:
        # Force role update just in case register didn't catch the domain logic (though it should)
        db.users.update_one({"Email": admin_email}, {"$set": {"Role": "Admin"}})
        print("✅ New Admin created successfully.")
    else:
        print(f"❌ Failed to create admin: {msg}")
