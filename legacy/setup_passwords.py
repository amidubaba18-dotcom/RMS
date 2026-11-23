from core.database import SessionLocal
from core.models import User
from core.security import hash_password

def update_passwords():
    session = SessionLocal()
    try:
        users = session.query(User).all()
        for user in users:
            # We will set everyone's password to 'Password123!' for testing
            new_hash = hash_password("Password123!")
            user.password_hash = new_hash
            print(f"Updated password for {user.username}")
            
        session.commit()
        print("\n✅ All passwords updated to 'Password123!'")
    except Exception as e:
        session.rollback()
        print(f"Error: {e}")
    finally:
        session.close()

if __name__ == "__main__":
    update_passwords()