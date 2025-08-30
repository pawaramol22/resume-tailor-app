from sqlalchemy import Column, String, DateTime
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime
import uuid

Base = declarative_base()

class Resume(Base):
    __tablename__ = 'resumes'

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(255), nullable=False)  # Display name for the resume
    file_path = Column(String(1000), nullable=False)  # Path to stored resume file
    created_at = Column(DateTime, default=datetime.utcnow)
    user_id = Column(String(36), nullable=False)  # Foreign key to User
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'file_path': self.file_path,
            'created_at': self.created_at.isoformat()
        }
