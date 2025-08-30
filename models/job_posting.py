from sqlalchemy import Column, String, DateTime, Text, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime
import uuid
from models.resume import Base, Resume

class JobPosting(Base):
    __tablename__ = 'job_postings'

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    company_name = Column(String(255))
    job_title = Column(String(255))
    job_description = Column(Text, nullable=False)
    job_url = Column(String(1000))
    ai_model = Column(String(50), default='openai')  # Store which AI model was used
    resume_id = Column(String(36), ForeignKey('resumes.id'), nullable=False)
    user_id = Column(String(36), nullable=False)  # Foreign key to User
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationship with Resume model
    resume = relationship("Resume")
    
    def to_dict(self):
        return {
            'id': self.id,
            'company_name': self.company_name,
            'job_title': self.job_title,
            'job_description': self.job_description,
            'job_url': self.job_url,
            'ai_model': self.ai_model,
            'resume_id': self.resume_id,
            'resume': self.resume.to_dict() if self.resume else None,
            'created_at': self.created_at.isoformat()
        }
