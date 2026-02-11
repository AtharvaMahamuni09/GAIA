import sqlite3
import hashlib
import os
from database import get_sqlite_db

def hash_password(password):
    """Hash a password for storing."""
    return hashlib.sha256(password.encode()).hexdigest()

def verify_password(stored_password, provided_password):
    """Verify a stored password against one provided by user"""
    return stored_password == hash_password(provided_password)

def register_user(email, password, role, institution=""):
    """Register a new user"""
    try:
        with get_sqlite_db() as conn:
            # Check if user already exists
            existing_user = conn.execute(
                "SELECT * FROM users WHERE email = ?", (email,)
            ).fetchone()
            
            if existing_user:
                print(f"❌ User {email} already exists")
                return False
            
            # Insert new user - using 'password' column to match database
            password_hash = hash_password(password)
            conn.execute(
                "INSERT INTO users (email, password, role, institution) VALUES (?, ?, ?, ?)",
                (email, password_hash, role, institution)
            )
            conn.commit()
            print(f"✅ Registered user: {email} as {role}")
            return True
            
    except Exception as e:
        print(f"❌ Registration error: {e}")
        return False

def authenticate_user(email, password):
    """Authenticate a user"""
    try:
        with get_sqlite_db() as conn:
            user = conn.execute(
                "SELECT * FROM users WHERE email = ?", (email,)
            ).fetchone()
            
            if user and verify_password(user['password'], password):
                print(f"✅ Authenticated user: {email}")
                return {
                    'id': user['id'],
                    'email': user['email'],
                    'role': user['role'],
                    'institution': user['institution']
                }
            else:
                print(f"❌ Authentication failed for: {email}")
                return None
                
    except Exception as e:
        print(f"❌ Authentication error: {e}")
        return None

# Test the authentication system
if __name__ == "__main__":
    # Test registration
    test_email = "test@wmich.edu"
    test_password = "password123"
    
    print("🧪 Testing authentication system...")
    
    # Register test user
    if register_user(test_email, test_password, "professor", "WMU"):
        print("✅ Registration test passed")
    else:
        print("❌ Registration test failed")
    
    # Test authentication
    user = authenticate_user(test_email, test_password)
    if user:
        print(f"✅ Authentication test passed - User: {user}")
    else:
        print("❌ Authentication test failed")
