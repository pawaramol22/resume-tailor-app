import PyPDF2
from docx import Document
import re
from typing import Dict, List, Any
import os

class ResumeParser:
    def __init__(self):
        self.supported_formats = ['.pdf', '.docx', '.doc']
    
    def parse_resume(self, file_path: str) -> Dict[str, Any]:
        """Parse resume file and extract structured data"""
        file_ext = os.path.splitext(file_path)[1].lower()
        
        if file_ext == '.pdf':
            return self._parse_pdf(file_path)
        elif file_ext in ['.docx', '.doc']:
            return self._parse_docx(file_path)
        else:
            raise ValueError(f"Unsupported file format: {file_ext}")
    
    def _parse_pdf(self, file_path: str) -> Dict[str, Any]:
        """Parse PDF resume"""
        text = ""
        with open(file_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
        
        return self._extract_resume_sections(text)
    
    def _parse_docx(self, file_path: str) -> Dict[str, Any]:
        """Parse Word document resume"""
        doc = Document(file_path)
        text = ""
        for paragraph in doc.paragraphs:
            text += paragraph.text + "\n"
        
        return self._extract_resume_sections(text)
    
    def _extract_resume_sections(self, text: str) -> Dict[str, Any]:
        """Extract structured information from resume text"""
        # Clean and normalize text
        text = re.sub(r'\s+', ' ', text.strip())
        
        # Extract contact information
        contact_info = self._extract_contact_info(text)
        
        # Extract sections
        sections = {
            'contact': contact_info,
            'summary': self._extract_section(text, ['summary', 'objective', 'profile']),
            'experience': self._extract_experience(text),
            'education': self._extract_section(text, ['education', 'academic']),
            'skills': self._extract_skills(text),
            'certifications': self._extract_section(text, ['certifications', 'certificates']),
            'projects': self._extract_section(text, ['projects', 'portfolio']),
            'raw_text': text
        }
        
        return sections
    
    def _extract_contact_info(self, text: str) -> Dict[str, str]:
        """Extract contact information"""
        contact = {}
        
        # Email
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        email_match = re.search(email_pattern, text)
        if email_match:
            contact['email'] = email_match.group()
        
        # Phone
        phone_pattern = r'(\+?1[-.\s]?)?\(?([0-9]{3})\)?[-.\s]?([0-9]{3})[-.\s]?([0-9]{4})'
        phone_match = re.search(phone_pattern, text)
        if phone_match:
            contact['phone'] = phone_match.group()
        
        # LinkedIn
        linkedin_pattern = r'linkedin\.com/in/[\w-]+'
        linkedin_match = re.search(linkedin_pattern, text, re.IGNORECASE)
        if linkedin_match:
            contact['linkedin'] = linkedin_match.group()
        
        return contact
    
    def _extract_section(self, text: str, section_names: List[str]) -> str:
        """Extract a specific section from resume text"""
        for section_name in section_names:
            pattern = rf'{section_name}[:\s]*([^#\n]*(?:\n(?!\s*[A-Z][A-Z\s]*:)[^#\n]*)*)'
            match = re.search(pattern, text, re.IGNORECASE | re.MULTILINE)
            if match:
                return match.group(1).strip()
        return ""
    
    def _extract_experience(self, text: str) -> List[Dict[str, str]]:
        """Extract work experience"""
        experience = []
        
        # Look for common experience patterns
        exp_pattern = r'([A-Z][^.\n]*(?:Company|Corp|Inc|LLC|Ltd)[^.\n]*)\s*([^.\n]*)\s*([^.\n]*(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec|\d{4})[^.\n]*)'
        matches = re.finditer(exp_pattern, text, re.IGNORECASE | re.MULTILINE)
        
        for match in matches:
            experience.append({
                'company': match.group(1).strip(),
                'position': match.group(2).strip(),
                'duration': match.group(3).strip()
            })
        
        return experience
    
    def _extract_skills(self, text: str) -> List[str]:
        """Extract skills section"""
        skills_section = self._extract_section(text, ['skills', 'technical skills', 'core competencies'])
        
        if skills_section:
            # Split by common delimiters
            skills = re.split(r'[,;•\n]', skills_section)
            return [skill.strip() for skill in skills if skill.strip()]
        
        return []
