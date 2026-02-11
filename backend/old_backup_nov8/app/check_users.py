import sqlite3
from database import get_sqlite_db

def check_users():
    """Check all users in the database"""
    print("👥 Checking users in database...")
    
    with get_sqlite_db() as conn:
        users = conn.execute("SELECT * FROM users").fetchall()
        
        if users:
            print(f"✅ Found {len(users)} users:")
            for user in users:
                print(f"   - ID: {user['id']}, Email: {user['email']}, Role: {user['role']}")
        else:
            print("❌ No users found in database")

if __name__ == "__main__":
    check_users()
