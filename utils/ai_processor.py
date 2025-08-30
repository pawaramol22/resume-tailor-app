import json
import re
import os
import asyncio
import openai
import anthropic
import google.generativeai as genai
from typing import Dict, Any, Optional

from config.settings import get_settings


class AIProcessor:
    def __init__(self, model: str):
        self.model = model
        self.settings = get_settings()
        self._setup_client()
    
    def _setup_client(self):

        # Temporarily clear proxy settings for client initialization
        proxy_vars = ['HTTP_PROXY', 'HTTPS_PROXY', 'http_proxy', 'https_proxy', 'NO_PROXY', 'no_proxy', 'ALL_PROXY', 'all_proxy']
        original_proxy_values = {}
        for var in proxy_vars:
            if var in os.environ:
                original_proxy_values[var] = os.environ[var]
                del os.environ[var]

        """Setup AI client based on selected model"""
        if self.model == "openai":
            if not self.settings.openai_api_key:
                raise ValueError("OpenAI API key not found")
            # Don't initialize OpenAI client here - we'll create it fresh each time
            # to avoid any proxy configuration issues
        elif self.model == "claude":
            if not self.settings.anthropic_api_key:
                raise ValueError("Anthropic API key not found")
            
            try:
                self.claude_client = anthropic.Anthropic(
                    api_key=self.settings.anthropic_api_key
                )
            finally:
                # Restore original proxy environment variables
                for var, value in original_proxy_values.items():
                    os.environ[var] = value
        elif self.model == "gemini":
            if not self.settings.google_api_key:
                raise ValueError("Google API key not found")

            try:
                genai.configure(api_key=self.settings.google_api_key)
                self.gemini_model = genai.GenerativeModel('gemini-pro')
            finally:
                # Restore original proxy environment variables
                for var, value in original_proxy_values.items():
                    os.environ[var] = value
    
    async def process_resume(
        self, 
        resume_data: Dict[str, Any], 
        job_description: str, 
        additional_instructions: Optional[str] = None
    ) -> Dict[str, Any]:
        """Process resume with AI to tailor it for the job"""
        
        prompt = self._create_prompt(resume_data, job_description, additional_instructions)
        
        if self.model == "openai":
            return await self._process_with_openai(prompt)
        elif self.model == "claude":
            return await self._process_with_claude(prompt)
        elif self.model == "gemini":
            return await self._process_with_gemini(prompt)
        else:
            raise ValueError(f"Unsupported model: {self.model}")
    
    def _create_prompt(self, resume_data: Dict[str, Any], job_description: str, additional_instructions: Optional[str]) -> str:
        """Create AI prompt for resume tailoring"""
        
        base_prompt = f"""
You are an expert resume writer and ATS (Applicant Tracking System) specialist. Your task is to tailor a resume to match a specific job description while maintaining ATS compatibility.

ORIGINAL RESUME DATA:
{self._format_resume_data(resume_data)}

JOB DESCRIPTION:
{job_description}

ADDITIONAL INSTRUCTIONS:
{additional_instructions or "None provided"}

Please provide a tailored resume that:
1. Optimize for ATS by naturally incorporating important keywords and phrases from the job description.
2. Keep the resume professional, concise (1–2 pages), and achievement-focused.
3. Use a clean format (no tables, images, headers/footers, or graphics).
4. Highlight measurable results (percentages, numbers, outcomes) where possible.
5. Ensure the tone is confident and aligns with the seniority of the role.
6. Include a tailored professional summary at the top that matches the role.
7. Follows the additional instructions if provided

Return the response in the following JSON format:
{{
    "contact": {{
        "name": "Full Name",
        "email": "email@example.com",
        "phone": "phone number",
        "linkedin": "linkedin profile",
        "location": "city, state"
    }},
    "summary": "Tailored professional summary (2-3 sentences)",
    "experience": [
        {{
            "company": "Company Name",
            "position": "Job Title",
            "duration": "Start Date - End Date",
            "description": "Tailored job description with relevant achievements and keywords"
        }}
    ],
    "education": "Education details",
    "skills": ["Relevant", "Skills", "List"],
    "certifications": "Certifications if any",
    "projects": "Relevant projects if any"
}}

Focus on making the resume ATS-compatible by:
- Using standard section headers
- Including relevant keywords from the job description
- Quantifying achievements where possible
- Using action verbs
- Maintaining consistent formatting
"""
        
        return base_prompt
    
    def _format_resume_data(self, resume_data: Dict[str, Any]) -> str:
        """Format resume data for the prompt"""
        formatted = ""
        
        if resume_data.get('contact'):
            formatted += "CONTACT INFORMATION:\n"
            for key, value in resume_data['contact'].items():
                formatted += f"- {key.title()}: {value}\n"
            formatted += "\n"
        
        if resume_data.get('summary'):
            formatted += f"SUMMARY:\n{resume_data['summary']}\n\n"
        
        if resume_data.get('experience'):
            formatted += "EXPERIENCE:\n"
            for exp in resume_data['experience']:
                formatted += f"- {exp.get('position', '')} at {exp.get('company', '')} ({exp.get('duration', '')})\n"
            formatted += "\n"
        
        if resume_data.get('education'):
            formatted += f"EDUCATION:\n{resume_data['education']}\n\n"
        
        if resume_data.get('skills'):
            formatted += f"SKILLS:\n{', '.join(resume_data['skills'])}\n\n"
        
        return formatted
    
    async def _process_with_openai(self, prompt: str) -> Dict[str, Any]:
        """Process with OpenAI GPT"""
        try:


            # Use the older OpenAI API (0.28.1) in a thread pool
            def make_openai_call():
                import openai as openai_sync
                
                # Set API key for the older version
                openai_sync.api_key = self.settings.openai_api_key
                
                # Use the older ChatCompletion API
                response = openai_sync.ChatCompletion.create(
                    model="gpt-4o-mini",
                    messages=[
                        {"role": "system", "content": "You are an expert resume writer and ATS specialist."},
                        {"role": "user", "content": prompt}
                    ],
                    max_tokens=self.settings.max_tokens,
                    temperature=self.settings.temperature
                )
                return response
            
            # Run the synchronous call in a thread pool
            loop = asyncio.get_event_loop()
            response = await loop.run_in_executor(None, make_openai_call)
            
            content = response.choices[0].message.content
            return self._parse_ai_response(content)
            
        except Exception as e:
            raise Exception(f"OpenAI processing error: {str(e)}")
        
    
    async def _process_with_claude(self, prompt: str) -> Dict[str, Any]:
        """Process with Anthropic Claude (async wrapper)"""
        try:
            proxy_vars = ['HTTP_PROXY', 'HTTPS_PROXY', 'http_proxy', 'https_proxy', 'NO_PROXY', 'no_proxy', 'ALL_PROXY', 'all_proxy']
            original_proxy_values = {}
            for var in proxy_vars:
                if var in os.environ:
                    original_proxy_values[var] = os.environ[var]
                    del os.environ[var]

            def claude_call():
                response = self.claude_client.messages.create(
                    model="claude-sonnet-4-20250514",
                    max_tokens=self.settings.max_tokens,
                    temperature=self.settings.temperature,
                    system="You are an expert resume writer and ATS specialist.",
                    messages=[
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ]
                )
                return response

            loop = asyncio.get_event_loop()
            response = await loop.run_in_executor(None, claude_call)
            content = response.content[0].text
            return self._parse_ai_response(content)

        except Exception as e:
            raise Exception(f"Claude processing error: {str(e)}")

        finally:
            for var, value in original_proxy_values.items():
                os.environ[var] = value
        
    
    async def _process_with_gemini(self, prompt: str) -> Dict[str, Any]:
        """Process with Google Gemini"""
        try:
            # Temporarily clear all proxy-related environment variables
            proxy_vars = ['HTTP_PROXY', 'HTTPS_PROXY', 'http_proxy', 'https_proxy', 'NO_PROXY', 'no_proxy', 'ALL_PROXY', 'all_proxy']
            original_proxy_values = {}
            for var in proxy_vars:
                if var in os.environ:
                    original_proxy_values[var] = os.environ[var]
                    del os.environ[var]
            
            # Run the synchronous generate_content in a thread pool
            loop = asyncio.get_event_loop()
            response = await loop.run_in_executor(
                None,
                lambda: self.gemini_model.generate_content(
                    prompt,
                    generation_config=genai.types.GenerationConfig(
                        max_output_tokens=self.settings.max_tokens,
                        temperature=self.settings.temperature
                    )
                )
            )
            content = response.text
            return self._parse_ai_response(content)
        except Exception as e:
            raise Exception(f"Gemini processing error: {str(e)}")
        finally:
            # Restore original proxy environment variables
            for var, value in original_proxy_values.items():
                os.environ[var] = value
        
    
    def _parse_ai_response(self, content: str) -> Dict[str, Any]:
        """Parse AI response and extract structured data"""

        # Try to extract JSON from the response
        json_match = re.search(r'\{.*\}', content, re.DOTALL)
        if json_match:
            try:
                return json.loads(json_match.group())
            except json.JSONDecodeError:
                pass
        
        # Fallback: return the raw content wrapped in a structure
        return {
            "raw_content": content,
            "contact": {},
            "summary": "",
            "experience": [],
            "education": "",
            "skills": [],
            "certifications": "",
            "projects": ""
        }
