import sqlite3
import os
from auth_working import register_user, authenticate_user

def test_complete_system():
    """Test the entire system with new users"""
    print("🧪 COMPLETE SYSTEM TEST")
    print("=" * 50)
    
    # New test users (different emails)
    test_users = [
        {"email": "prof1@wmich.edu", "password": "prof123", "role": "professor"},
        {"email": "student1@wmich.edu", "password": "stu123", "role": "student"}
    ]
    
    # Register test users
    for user in test_users:
        print(f"\n🔧 Registering {user['role']}: {user['email']}")
        success = register_user(user['email'], user['password'], user['role'], "WMU")
        if success:
            print(f"✅ Successfully registered {user['email']}")
        else:
            print(f"❌ Failed to register {user['email']}")
    
    # Test authentication
    print(f"\n🔐 Testing authentication:")
    for user in test_users:
        auth_user = authenticate_user(user['email'], user['password'])
        if auth_user:
            print(f"✅ {user['role']} login works: {auth_user['email']}")
        else:
            print(f"❌ {user['role']} login failed")
    
    # Test database structure
    print(f"\n📊 Testing database structure:")
    try:
        conn = sqlite3.connect('app/gaia.db')
        conn.row_factory = sqlite3.Row
        
        # Check tables
        tables = conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
        print(f"✅ Database tables: {[table[0] for table in tables]}")
        
        # Check users table columns
        users_columns = conn.execute("PRAGMA table_info(users)").fetchall()
        print(f"✅ Users table columns: {[col[1] for col in users_columns]}")
        
        # Check users
        users = conn.execute("SELECT * FROM users").fetchall()
        print(f"✅ Total users: {len(users)}")
        for user in users:
            print(f"   - {user['email']} ({user['role']})")
        
        # Check assignments
        assignments = conn.execute("SELECT * FROM assignments").fetchall()
        print(f"✅ Total assignments: {len(assignments)}")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ Database test failed: {e}")
    
    print(f"\n🎯 TEST COMPLETE")
    print("👉 You can now login with:")
    print("   Professor: prof1@wmich.edu / prof123")
    print("   Student: student1@wmich.edu / stu123")

if __name__ == "__main__":
    test_complete_system()
