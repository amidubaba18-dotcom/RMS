from core.database import SessionLocal
from core.models import User, Role, Department

def test_db():
    print("Connecting to the database...")
    session = SessionLocal()
    
    try:
        # 1. Test fetching a user
        # We are querying the user with username 'records1' that we inserted in MySQL
        user = session.query(User).filter(User.username == 'records1').first()
        
        if user:
            print("\n✅ Successfully connected and fetched data!")
            print(f"User Full Name: {user.full_name}")
            print(f"Role: {user.role.name}")
            print(f"Department: {user.department.name}")
        else:
            print("\n⚠️ Connected, but no user found with username 'records1'.")
            
    except Exception as e:
        print(f"\n❌ Error connecting to the database: {e}")
    finally:
        session.close()

if __name__ == "__main__":
    test_db()