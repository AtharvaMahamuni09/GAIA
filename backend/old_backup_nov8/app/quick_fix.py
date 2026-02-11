import os
import sqlite3
from database import get_sqlite_db
from auth import register_user

def quick_fix():
    """Quick fix for the database and create test users"""
    print("🔧 QUICK FIX - Fixing database and creating users...")
    
    # Remove old database
    if os.path.exists('gaia.db'):
        os.remove('gaia.db')
        print("✅ Removed old database")
    
    # Reinitialize database
    from database import init_sqlite_db
    init_sqlite_db()
    
    # Create test users
    test_users = [
        {"email": "prof@wmich.edu", "password": "prof123", "role": "professor"},
        {"email": "stu@wmich.edu", "password": "stu123", "role": "student"}
    ]
    
    print("\n👥 Creating test users...")
    for user in test_users:
        success = register_user(user['email'], user['password'], user['role'], "WMU")
        if success:
            print(f"✅ Created {user['role']}: {user['email']}")
        else:
            print(f"❌ Failed to create {user['email']}")
    
    # Verify everything works
    print("\n📊 Verifying setup...")
    conn = get_sqlite_db()
    
    # Check users
    users = conn.execute("SELECT * FROM users").fetchall()
    print(f"✅ Users in database: {len(users)}")
    for user in users:
        print(f"   - {user['email']} ({user['role']})")
    
    # Check tables
    tables = conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
    print(f"✅ Database tables: {[table[0] for table in tables]}")
    
    conn.close()
    
    print("\n🎯 QUICK FIX COMPLETE!")
    print("👉 You can now login with:")
    print("   Professor: prof@wmich.edu / prof123")
    print("   Student: stu@wmich.edu / stu123")

if __name__ == "__main__":
    quick_fix()
