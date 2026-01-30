from database import db
import bcrypt

def migrate_passwords():
    """Migrate any plain text passwords to hashed passwords"""
    if not db.is_connected():
        print("Database not connected")
        return

    users = db.users.find({})
    migrated_count = 0

    for user in users:
        password = user.get("Password", "")
        # Check if password is already hashed (bcrypt hashes start with $2b$ or $2a$)
        if not password.startswith("$2"):
            try:
                # Hash the plain text password
                hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
                db.users.update_one(
                    {"_id": user["_id"]},
                    {"$set": {"Password": hashed}}
                )
                migrated_count += 1
                print(f"Migrated password for user: {user.get('Email', 'Unknown')}")
            except Exception as e:
                print(f"Error migrating user {user.get('Email', 'Unknown')}: {e}")

    print(f"Migration complete. {migrated_count} passwords migrated.")

if __name__ == "__main__":
    migrate_passwords()