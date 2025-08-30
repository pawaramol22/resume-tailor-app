from sqlalchemy.orm import Session
from config.database import SessionLocal
from models.user import User
from models.resume import Resume
from models.job_posting import JobPosting
from passlib.context import CryptContext

# Create user 'yashwita' if not exists
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
username = "yashwita"
password = "yashwita"
first_name = "Yashwita"
last_name = "Mishra"
email = "yashwita@example.com"

with SessionLocal() as db:
    user = db.query(User).filter(User.username == username).first()
    if not user:
        user = User(
            username=username,
            password_hash=pwd_context.hash(password),
            first_name=first_name,
            last_name=last_name,
            email=email
        )
        db.add(user)
        db.commit()
        db.refresh(user)
    user_id = str(user.user_id)

    # Assign all resumes to user
    resumes = db.query(Resume).all()
    for resume in resumes:
        resume.user_id = user_id
    db.commit()

    # Assign all job postings to user
    jobs = db.query(JobPosting).all()
    for job in jobs:
        job.user_id = user_id
    db.commit()

print("Migration complete. All data assigned to user 'yashwita'.")
