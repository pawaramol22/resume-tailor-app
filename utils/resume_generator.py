import os
from pathlib import Path
from typing import Dict, Any, Optional
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT
import asyncio

class ResumeGenerator:
    def __init__(self):
        self.output_dir = Path("app/outputs")
        self.output_dir.mkdir(exist_ok=True)
    
    async def generate_resume(
        self, 
        resume_data: Dict[str, Any], 
        session_id: str, 
        original_filename: str,
        output_format: str = "pdf"
    ) -> str:
        """Generate resume in specified format"""
        
        if output_format.lower() == "pdf":
            return await self._generate_pdf(resume_data, session_id, original_filename)
        elif output_format.lower() in ["docx", "doc", "word"]:
            return await self._generate_docx(resume_data, session_id, original_filename)
        else:
            raise ValueError(f"Unsupported output format: {output_format}")
    
    async def _generate_pdf(self, resume_data: Dict[str, Any], session_id: str, original_filename: str) -> str:
        """Generate PDF resume"""
        filename = f"{session_id}_tailored_resume.pdf"
        filepath = self.output_dir / filename
        
        # Create PDF document
        doc = SimpleDocTemplate(str(filepath), pagesize=letter, 
                              rightMargin=0.75*inch, leftMargin=0.75*inch,
                              topMargin=0.75*inch, bottomMargin=0.75*inch)
        
        # Get styles
        styles = getSampleStyleSheet()
        
        # Create custom styles
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=18,
            spaceAfter=6,
            alignment=TA_CENTER,
            textColor=colors.darkblue
        )
        
        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=12,
            spaceAfter=6,
            spaceBefore=12,
            textColor=colors.darkblue,
            fontName='Helvetica-Bold'
        )
        
        normal_style = ParagraphStyle(
            'CustomNormal',
            parent=styles['Normal'],
            fontSize=10,
            spaceAfter=6,
            leading=12
        )
        
        contact_style = ParagraphStyle(
            'Contact',
            parent=styles['Normal'],
            fontSize=10,
            spaceAfter=6,
            alignment=TA_CENTER
        )
        
        # Build content
        story = []
        
        # Contact Information
        contact = resume_data.get('contact', {})
        if contact.get('name'):
            story.append(Paragraph(contact['name'], title_style))
            story.append(Spacer(1, 6))
        
        # Contact details
        contact_info = []
        if contact.get('email'):
            contact_info.append(contact['email'])
        if contact.get('phone'):
            contact_info.append(contact['phone'])
        if contact.get('location'):
            contact_info.append(contact['location'])
        if contact.get('linkedin'):
            contact_info.append(contact['linkedin'])
        
        if contact_info:
            story.append(Paragraph(" | ".join(contact_info), contact_style))
            story.append(Spacer(1, 12))
        
        # Professional Summary
        if resume_data.get('summary'):
            story.append(Paragraph("PROFESSIONAL SUMMARY", heading_style))
            story.append(Paragraph(resume_data['summary'], normal_style))
            story.append(Spacer(1, 6))
        
        # Experience
        if resume_data.get('experience'):
            story.append(Paragraph("PROFESSIONAL EXPERIENCE", heading_style))
            for exp in resume_data['experience']:
                # Job title and company
                job_info = f"<b>{exp.get('position', '')}</b>"
                if exp.get('company'):
                    job_info += f" - {exp.get('company', '')}"
                if exp.get('duration'):
                    job_info += f" | {exp.get('duration', '')}"
                
                story.append(Paragraph(job_info, normal_style))
                
                # Job description
                if exp.get('description'):
                    story.append(Paragraph(exp['description'], normal_style))
                
                story.append(Spacer(1, 6))
        
        # Education
        if resume_data.get('education'):
            story.append(Paragraph("EDUCATION", heading_style))
            story.append(Paragraph(resume_data['education'], normal_style))
            story.append(Spacer(1, 6))
        
        # Skills
        if resume_data.get('skills'):
            story.append(Paragraph("SKILLS", heading_style))
            skills_text = " • ".join(resume_data['skills'])
            story.append(Paragraph(skills_text, normal_style))
            story.append(Spacer(1, 6))
        
        # Certifications
        if resume_data.get('certifications'):
            story.append(Paragraph("CERTIFICATIONS", heading_style))
            story.append(Paragraph(resume_data['certifications'], normal_style))
            story.append(Spacer(1, 6))
        
        # Projects
        if resume_data.get('projects'):
            story.append(Paragraph("PROJECTS", heading_style))
            story.append(Paragraph(resume_data['projects'], normal_style))
        
        # Build PDF
        doc.build(story)
        
        return str(filepath)
    
    async def _generate_docx(self, resume_data: Dict[str, Any], session_id: str, original_filename: str) -> str:
        """Generate Word document resume"""
        filename = f"{session_id}_tailored_resume.docx"
        filepath = self.output_dir / filename
        
        # Create document
        doc = Document()
        
        # Set up styles
        self._setup_docx_styles(doc)
        
        # Contact Information
        contact = resume_data.get('contact', {})
        if contact.get('name'):
            name_para = doc.add_paragraph(contact['name'])
            name_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            name_para.style = 'Heading 1'
        
        # Contact details
        contact_info = []
        if contact.get('email'):
            contact_info.append(contact['email'])
        if contact.get('phone'):
            contact_info.append(contact['phone'])
        if contact.get('location'):
            contact_info.append(contact['location'])
        if contact.get('linkedin'):
            contact_info.append(contact['linkedin'])
        
        if contact_info:
            contact_para = doc.add_paragraph(" | ".join(contact_info))
            contact_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        # Professional Summary
        if resume_data.get('summary'):
            doc.add_heading('PROFESSIONAL SUMMARY', level=2)
            doc.add_paragraph(resume_data['summary'])
        
        # Experience
        if resume_data.get('experience'):
            doc.add_heading('PROFESSIONAL EXPERIENCE', level=2)
            for exp in resume_data['experience']:
                # Job title and company
                job_info = f"{exp.get('position', '')}"
                if exp.get('company'):
                    job_info += f" - {exp.get('company', '')}"
                if exp.get('duration'):
                    job_info += f" | {exp.get('duration', '')}"
                
                job_para = doc.add_paragraph(job_info)
                job_para.style = 'List Bullet'
                
                # Job description
                if exp.get('description'):
                    desc_para = doc.add_paragraph(exp['description'])
                    desc_para.style = 'Normal'
        
        # Education
        if resume_data.get('education'):
            doc.add_heading('EDUCATION', level=2)
            doc.add_paragraph(resume_data['education'])
        
        # Skills
        if resume_data.get('skills'):
            doc.add_heading('SKILLS', level=2)
            skills_text = " • ".join(resume_data['skills'])
            doc.add_paragraph(skills_text)
        
        # Certifications
        if resume_data.get('certifications'):
            doc.add_heading('CERTIFICATIONS', level=2)
            doc.add_paragraph(resume_data['certifications'])
        
        # Projects
        if resume_data.get('projects'):
            doc.add_heading('PROJECTS', level=2)
            doc.add_paragraph(resume_data['projects'])
        
        # Save document
        doc.save(str(filepath))
        
        return str(filepath)
    
    def _setup_docx_styles(self, doc: Document):
        """Setup custom styles for Word document"""
        styles = doc.styles
        
        # Create heading style
        if 'Custom Heading' not in [style.name for style in styles]:
            heading_style = styles.add_style('Custom Heading', WD_STYLE_TYPE.PARAGRAPH)
            heading_style.font.name = 'Arial'
            heading_style.font.size = Pt(12)
            heading_style.font.bold = True
            heading_style.paragraph_format.space_before = Pt(12)
            heading_style.paragraph_format.space_after = Pt(6)
