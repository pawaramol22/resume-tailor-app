from fastapi import FastAPI, File, UploadFile, Form, HTTPException, Request, Depends
from fastapi.responses import HTMLResponse, FileResponse, JSONResponse, RedirectResponse
from starlette.requests import Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.security import OAuth2PasswordBearer, HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
from datetime import datetime, timedelta
from pathlib import Path
import aiofiles
import os
import uuid
from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from passlib.context import CryptContext

from utils.resume_parser import ResumeParser
from utils.ai_processor import AIProcessor
from utils.resume_generator import ResumeGenerator
from utils.email_sender import EmailSender
from config.settings import get_settings
from config.database import get_db, init_db
from models.job_posting import JobPosting
from models.resume import Resume
from models.user import User

# JWT settings
SECRET_KEY = "your_secret_key_here"  # Change to a secure value!
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60


def create_access_token(data: dict, expires_delta: timedelta = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def get_token(request: Request) -> Optional[str]:
    auth = request.headers.get("Authorization")
    if auth and auth.startswith("Bearer "):
        return auth[7:]
    token = request.cookies.get("access_token")
    return token

def get_current_user(token: Optional[str] = Depends(get_token), db: Session = Depends(get_db)):
    if token is None:
        raise HTTPException(
            status_code=401,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    credentials_exception = HTTPException(
        status_code=401,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        user_id: int = payload.get("user_id")
        if username is None or user_id is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    user = db.query(User).filter(User.user_id == user_id).first()
    if user is None:
        raise credentials_exception
    return user

def get_current_user_optional(token: Optional[str] = Depends(get_token), db: Session = Depends(get_db)) -> Optional[User]:
    if token is None:
        return None
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        user_id: int = payload.get("user_id")
        if username is None or user_id is None:
            return None
    except JWTError:
        return None
    user = db.query(User).filter(User.user_id == user_id).first()
    return user

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def get_password_hash(password):
    return pwd_context.hash(password)

app = FastAPI(title="Resume Tailor", description="AI-powered resume tailoring application")

# Mount static files
app.mount("/static", StaticFiles(directory="app/static"), name="static")

# Templates
templates = Jinja2Templates(directory="app/templates")

# Settings
settings = get_settings()

# Initialize database
init_db()

# ...existing code...
@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

# Signup page route
@app.get("/signup", response_class=HTMLResponse)
async def signup_page(request: Request):
    return templates.TemplateResponse("signup.html", {"request": request})

# Forgot password page route
@app.get("/forgot-password", response_class=HTMLResponse)
async def forgot_password_page(request: Request):
    return templates.TemplateResponse("forgot_password.html", {"request": request})

# Reset password page route
@app.get("/reset-password/{token}", response_class=HTMLResponse)
async def reset_password_page(request: Request, token: str):
    return templates.TemplateResponse("reset_password.html", {"request": request, "token": token})

# User signup endpoint
@app.post("/api/signup")
async def signup(
    username: str = Form(...),
    password: str = Form(...),
    first_name: str = Form(...),
    last_name: str = Form(...),
    email: str = Form(...),
    db: Session = Depends(get_db)
):
    password_hash = get_password_hash(password)
    user = User(
        username=username,
        password_hash=password_hash,
        first_name=first_name,
        last_name=last_name,
        email=email
    )
    db.add(user)
    try:
        db.commit()
        db.refresh(user)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Username or email already exists")
    return {"message": "User created successfully", "user_id": user.user_id}

# User login endpoint
@app.post("/api/login")
async def login(
    username: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.username == username).first()
    if not user or not pwd_context.verify(password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid username or password")
    access_token = create_access_token(
        data={"sub": user.username, "user_id": user.user_id}
    )
    response = JSONResponse(content={
        "access_token": access_token,
        "token_type": "bearer",
        "user_id": user.user_id,
        "username": user.username,
        "first_name": user.first_name,
        "last_name": user.last_name,
        "email": user.email
    })
    response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,
        secure=False,  # Set to True in production with HTTPS
        samesite="lax",
        max_age=ACCESS_TOKEN_EXPIRE_MINUTES * 60
    )
    return response

# Forgot password endpoint
@app.post("/api/forgot-password")
async def forgot_password(
    email: str = Form(...),
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.email == email).first()
    if not user:
        # Return success even if user doesn't exist to prevent email enumeration
        return {"message": "If an account with this email exists, a password reset link has been sent."}

    # Create password reset token (expires in 15 minutes for security)
    reset_token = create_access_token(
        data={"sub": user.username, "user_id": user.user_id, "type": "password_reset"},
        expires_delta=timedelta(minutes=15)
    )

    # Generate reset link
    reset_link = f"http://localhost:8000/reset-password/{reset_token}"

    # Send email with reset link
    email_sender = EmailSender()
    user_name = f"{user.first_name} {user.last_name}" if user.first_name and user.last_name else user.username
    email_sent = email_sender.send_password_reset_email(user.email, reset_link, user_name)

    if not email_sent:
        # Log the error but still return success to prevent email enumeration
        print(f"Failed to send password reset email to {user.email}")

    return {"message": "If an account with this email exists, a password reset link has been sent."}

# Reset password endpoint
@app.post("/api/reset-password")
async def reset_password(
    token: str = Form(...),
    new_password: str = Form(...),
    db: Session = Depends(get_db)
):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        token_type = payload.get("type")
        user_id = payload.get("user_id")

        if token_type != "password_reset" or user_id is None:
            raise HTTPException(status_code=400, detail="Invalid reset token")

        user = db.query(User).filter(User.user_id == user_id).first()
        if not user:
            raise HTTPException(status_code=400, detail="User not found")

        # Update password
        user.password_hash = get_password_hash(new_password)
        db.commit()

        return {"message": "Password updated successfully"}

    except JWTError:
        raise HTTPException(status_code=400, detail="Invalid or expired reset token")

# Ensure directories exist
os.makedirs("app/uploads", exist_ok=True)
os.makedirs("app/outputs", exist_ok=True)

@app.post("/api/resumes/upload")
async def upload_resume(
    resume_file: UploadFile = File(...),
    name: str = Form(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Upload a new resume"""
    if not resume_file.filename.lower().endswith(('.pdf', '.docx', '.doc')):
        raise HTTPException(status_code=400, detail="Only PDF and Word documents are allowed")
    resume_id = str(uuid.uuid4())
    resume_path = f"app/uploads/{resume_id}_{resume_file.filename}"
    async with aiofiles.open(resume_path, 'wb') as f:
        content = await resume_file.read()
        await f.write(content)
    resume = Resume(
        id=resume_id,
        name=name,
        user_id=str(current_user.user_id),
        file_path=resume_path
    )
    db.add(resume)
    db.commit()
    return resume.to_dict()

@app.get("/api/resumes", response_model=List[dict])
async def list_resumes(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Get list of all uploaded resumes for current user"""
    resumes = db.query(Resume).filter(Resume.user_id == str(current_user.user_id)).order_by(Resume.created_at.desc()).all()
    return [resume.to_dict() for resume in resumes]

@app.delete("/api/resumes/{resume_id}")
async def delete_resume(resume_id: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Delete a resume"""
    resume = db.query(Resume).filter(Resume.id == resume_id, Resume.user_id == str(current_user.user_id)).first()
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")
    if os.path.exists(resume.file_path):
        os.remove(resume.file_path)
    db.delete(resume)
    db.commit()
    return {"message": "Resume deleted successfully"}

@app.delete("/api/job-history/{job_id}")
async def delete_job_history(job_id: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Delete a job history entry and its generated resume"""
    job_posting = db.query(JobPosting).filter(JobPosting.id == job_id, JobPosting.user_id == str(current_user.user_id)).first()
    if not job_posting:
        raise HTTPException(status_code=404, detail="Job posting not found")
    output_dir = Path("app/outputs")
    files = list(output_dir.glob(f"{job_id}*"))
    for file in files:
        if os.path.exists(file):
            os.remove(file)
    db.delete(job_posting)
    db.commit()
    return {"message": "Job history entry deleted successfully"}

@app.get("/api/job-history", response_model=List[dict])
async def get_job_history(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Get list of all job postings and their generated resumes for current user"""
    job_postings = db.query(JobPosting).filter(JobPosting.user_id == str(current_user.user_id)).order_by(JobPosting.created_at.desc()).all()
    return [posting.to_dict() for posting in job_postings]

@app.get("/api/job-posting/{job_id}")
async def get_job_posting(job_id: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Get details of a specific job posting"""
    job_posting = db.query(JobPosting).filter(JobPosting.id == job_id, JobPosting.user_id == str(current_user.user_id)).first()
    if not job_posting:
        raise HTTPException(status_code=404, detail="Job posting not found")
    return job_posting.to_dict()

@app.get("/", response_class=HTMLResponse)
async def home(request: Request, current_user: Optional[User] = Depends(get_current_user_optional)):
    """Home page with upload form"""
    if current_user is None:
        return RedirectResponse("/login")
    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "first_name": current_user.first_name,
            "last_name": current_user.last_name
        }
    )

@app.post("/upload")
async def upload_files(
    resume_id: str = Form(...),
    job_description: str = Form(...),
    company_name: Optional[str] = Form(None),
    job_title: Optional[str] = Form(None),
    job_url: Optional[str] = Form(None),
    ai_model: str = Form(...),
    output_format: str = Form("docx"),
    additional_instructions: Optional[str] = Form(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Upload resume and job description, then generate tailored resume"""
    session_id = str(uuid.uuid4())
    resume = db.query(Resume).filter(Resume.id == resume_id).first()
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")
    resume_path = resume.file_path
    try:
        parser = ResumeParser()
        resume_data = parser.parse_resume(resume_path)
        ai_processor = AIProcessor(ai_model)
        tailored_content = await ai_processor.process_resume(
            resume_data, 
            job_description, 
            additional_instructions
        )
        generator = ResumeGenerator()
        output_path = await generator.generate_resume(
            tailored_content, 
            session_id, 
            os.path.basename(resume_path),
            output_format
        )
        job_posting = JobPosting(
            id=session_id,
            company_name=company_name,
            job_title=job_title,
            job_description=job_description,
            job_url=job_url,
            ai_model=ai_model,
            resume_id=resume_id,
            user_id=str(current_user.user_id)
        )
        db.add(job_posting)
        db.commit()
        return {
            "success": True,
            "session_id": session_id,
            "download_url": f"/download/{session_id}",
            "message": "Resume generated successfully!"
        }
    except Exception as e:
        if os.path.exists(resume_path):
            os.remove(resume_path)
        raise HTTPException(status_code=500, detail=f"Error processing resume: {str(e)}")

@app.get("/download/{session_id}")
async def download_resume(session_id: str):
    """Download generated resume"""
    output_dir = Path("app/outputs")
    files = list(output_dir.glob(f"{session_id}*"))
    if not files:
        raise HTTPException(status_code=404, detail="Resume not found")
    latest_file = max(files, key=os.path.getctime)
    return FileResponse(
        path=latest_file,
        filename=latest_file.name,
        media_type='application/octet-stream'
    )

@app.post("/api/logout")
async def logout():
    """Logout endpoint to clear the authentication cookie"""
    response = JSONResponse(content={"message": "Logged out successfully"})
    response.delete_cookie(key="access_token")
    return response

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
