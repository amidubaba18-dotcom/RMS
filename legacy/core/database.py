from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# --- DATABASE CONFIGURATION ---
# Change 'YourStrongPassword' to the password you set earlier!
DB_USER = "root"
DB_PASSWORD = "Baba7592" 
DB_HOST = "localhost"
DB_PORT = "3306"
DB_NAME = "records_db"

# The connection string format for MySQL with PyMySQL
DATABASE_URL = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

# 1. Create the Engine (the physical connection to MySQL)
engine = create_engine(DATABASE_URL, echo=False)

# 2. Create a SessionLocal class (each user request gets its own session)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 3. Create a Base class (all our database models will inherit from this)
Base = declarative_base()