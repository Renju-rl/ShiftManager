from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

from pymongo import MongoClient

from dotenv import load_dotenv
import os


# Load environment variables
load_dotenv()


# -----------------------------
# MYSQL CONNECTION
# -----------------------------

MYSQL_HOST = os.getenv("MYSQL_HOST")
MYSQL_USER = os.getenv("MYSQL_USER")
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD")
MYSQL_DATABASE = os.getenv("MYSQL_DATABASE")


# MySQL connection URL
DATABASE_URL = (
    f"mysql+pymysql://{MYSQL_USER}:{MYSQL_PASSWORD}"
    f"@{MYSQL_HOST}/{MYSQL_DATABASE}"
)


# Create MySQL engine
engine = create_engine(DATABASE_URL)


# Create database session
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


# Create base for database models
Base = declarative_base()


# Function to get MySQL database session
def get_db():

    db = SessionLocal()

    try:
        yield db

    finally:
        db.close()


# -----------------------------
# MONGODB CONNECTION
# -----------------------------

# MongoDB connection
MONGO_URL = os.getenv("MONGO_URL")

mongo_client = MongoClient(MONGO_URL)

# Select database
mongo_db = mongo_client["employee_management"]

# Select collection
shift_history = mongo_db["shift_history"]

# Check connection
try:
    mongo_client.admin.command("ping")
    print("MongoDB Connected Successfully!")

except Exception as e:
    print("MongoDB Connection Failed:", e)


print("MySQL and MongoDB connections configured successfully!")