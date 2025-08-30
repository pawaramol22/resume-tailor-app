from config.database import engine
from models.job_posting import Base as JobPostingBase
from models.resume import Base as ResumeBase

def create_tables():
    """Create all database tables"""
    print("Creating database tables...")
    # Create tables for all models
    JobPostingBase.metadata.create_all(bind=engine)
    ResumeBase.metadata.create_all(bind=engine)
    from models.user import User, Base as UserBase
    UserBase.metadata.create_all(bind=engine)
    print("Database tables created successfully!")

if __name__ == "__main__":
    create_tables()
