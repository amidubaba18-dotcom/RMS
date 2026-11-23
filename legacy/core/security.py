import bcrypt

def hash_password(plain_password: str) -> str:
    """Takes a plain text password and returns a secure hash."""
    # Convert string to bytes
    password_bytes = plain_password.encode('utf-8')
    # Generate a salt and hash the password
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password_bytes, salt)
    # Return as a string so it can be saved in MySQL
    return hashed.decode('utf-8')

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Checks if the plain password matches the stored hash."""
    try:
        return bcrypt.checkpw(
            plain_password.encode('utf-8'), 
            hashed_password.encode('utf-8')
        )
    except ValueError:
        # If the hash in DB is invalid (e.g., 'placeholder_hash'), return False
        return False