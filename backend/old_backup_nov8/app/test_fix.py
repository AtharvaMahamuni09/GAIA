import sqlite3
import os
from auth_fixed import register_user, authenticate_user

def test_system():
    """Test the entire system"""
    print("🧪 TESTING GAIA PLATFORM FIXES")
    print("=" * 50)
    
    # Test users
    test_users = [
        {"email": "professor@wmich.edu", "password": "prof123", "role": "professor"},
        {"email": "student@wmich.edu", "password": "stu123", "role": "student"}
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
        
        # Check users
        users = conn.execute("SELECT * FROM users").fetchall()
        print(f"✅ Total users: {len(users)}")
        
        # Check assignments
        assignments = conn.execute("SELECT * FROM assignments").fetchall()
        print(f"✅ Total assignments: {len(assignments)}")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ Database test failed: {e}")
    
    print(f"\n🎯 TEST COMPLETE")
    print("👉 You can now login with:")
    print("   Professor: professor@wmich.edu / prof123")
    print("   Student: student@wmich.edu / stu123")

if __name__ == "__main__":
    test_system()
