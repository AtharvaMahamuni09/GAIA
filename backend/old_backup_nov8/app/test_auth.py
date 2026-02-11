from auth import authenticate_user, register_user

def test_auth():
    print("🧪 Testing authentication...")
    
    # Test credentials
    test_email = "prof@wmich.edu"
    test_password = "prof123"
    
    # Test authentication
    user = authenticate_user(test_email, test_password)
    if user:
        print(f"✅ Authentication SUCCESS - User: {user['email']} ({user['role']})")
        return True
    else:
        print("❌ Authentication FAILED")
        return False

if __name__ == "__main__":
    test_auth()
