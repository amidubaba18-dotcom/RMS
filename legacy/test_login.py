from core.database import SessionLocal
from core.auth_service import AuthService

def test_auth():
    session = SessionLocal()
    
    print("--- Testing Wrong Password ---")
    user, error = AuthService.login(session, "records1", "WrongPassword")
    print(f"Result: User={user}, Error={error}")
    
    print("\n--- Testing Non-existent User ---")
    user, error = AuthService.login(session, "ghost", "Password123!")
    print(f"Result: User={user}, Error={error}")
    
    print("\n--- Testing Correct Login ---")
    user, error = AuthService.login(session, "records1", "Password123!")
    if user:
        print(f"Result: SUCCESS! Welcome back, {user.full_name}")
        print(f"Your Role: {user.role.name}")
    else:
        print(f"Result: Failed. Error={error}")
        
    session.close()

if __name__ == "__main__":
    test_auth()