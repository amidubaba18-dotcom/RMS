from sqlalchemy.orm import Session
from core.models import User
from core.security import verify_password
from datetime import datetime

class AuthService:
    @staticmethod
    def login(session: Session, username: str, plain_password: str):
        """
        Attempts to log a user in. 
        Returns the User object if successful, or an error string if it fails.
        """
        # 1. Find the user by username
        user = session.query(User).filter(User.username == username).first()
        
        # 2. Check if user exists
        if not user:
            return None, "Invalid username or password."
            
        # 3. Check if account is active
        if not user.is_active:
            return None, "This account has been deactivated. Contact the Administrator."
            
        # 4. Verify the password
        if not verify_password(plain_password, user.password_hash):
            return None, "Invalid username or password."
            
        # 5. Success! Return the user object.
        return user, None