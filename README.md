# Resume Tailor - AI-Powered Resume Customization

A FastAPI-based web application that uses AI to tailor resumes for specific job descriptions, ensuring ATS (Applicant Tracking System) compatibility.

## Features

- **Multi-format Support**: Upload PDF or Word documents
- **AI Model Selection**: Choose between OpenAI GPT, Claude, or Google Gemini
- **ATS Optimization**: AI ensures resumes are formatted for ATS systems
- **Keyword Matching**: Extracts and incorporates relevant keywords from job descriptions
- **Multiple Output Formats**: Download tailored resumes in PDF or Word format
- **Custom Instructions**: Provide additional instructions for resume customization
- **Modern UI**: Responsive, user-friendly interface with drag-and-drop file upload

## Setup Instructions

### Option 1: Docker (Recommended)

#### Prerequisites
- Docker and Docker Compose installed on your system

#### 1. Clone and Configure

```bash
git clone <repository-url>
cd resume-tailor-app
```

#### 2. Configure Environment Variables

Copy the example environment file and add your API keys:

```bash
cp .env.example .env
```

Edit `.env` with your API keys:

```env
# OpenAI API Key (for GPT models)
OPENAI_API_KEY=your_openai_api_key_here

# Anthropic API Key (for Claude models)
ANTHROPIC_API_KEY=your_anthropic_api_key_here

# Google API Key (for Gemini models)
GOOGLE_API_KEY=your_google_api_key_here

# Email Configuration (optional)
SMTP_USERNAME=your_email@gmail.com
SMTP_PASSWORD=your_app_password
FROM_EMAIL=your_email@gmail.com
```

#### 3. Run with Docker Compose

```bash
docker-compose up --build
```

The application will be available at `http://localhost:8000`

#### 4. Stop the Application

```bash
docker-compose down
```

### Option 2: Local Development

#### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

#### 2. Configure API Keys

Create a `.env` file in the project root with your API keys:

```env
# OpenAI API Key (for GPT models)
# Get your API key from: https://platform.openai.com/api-keys
OPENAI_API_KEY=your_openai_api_key_here

# Anthropic API Key (for Claude models)
# Get your API key from: https://console.anthropic.com/
ANTHROPIC_API_KEY=your_anthropic_api_key_here

# Google API Key (for Gemini models)
# Get your API key from: https://makersuite.google.com/app/apikey
GOOGLE_API_KEY=your_google_api_key_here

# Application Settings (optional - defaults are provided)
# MAX_FILE_SIZE=10485760  # 10MB in bytes
# DEFAULT_MODEL=openai
# MAX_TOKENS=4000
# TEMPERATURE=0.7
```

#### 3. Run the Application

```bash
python main.py
```

The application will be available at `http://localhost:8000`

## Usage

1. **Upload Resume**: Drag and drop or select your resume file (PDF or Word)
2. **Enter Job Description**: Paste the job description you're applying for
3. **Choose AI Model**: Select between OpenAI GPT, Claude, or Google Gemini
4. **Select Output Format**: Choose PDF or Word document format
5. **Add Instructions** (Optional): Provide specific customization instructions
6. **Generate**: Click "Generate Tailored Resume" to process your resume
7. **Download**: Download your tailored resume once processing is complete

## API Endpoints

- `GET /` - Home page with upload form
- `POST /upload` - Upload resume and generate tailored version
- `GET /download/{session_id}` - Download generated resume
- `GET /health` - Health check endpoint

## File Structure

```
resume-tailor-app/
├── app/
│   ├── static/
│   │   ├── css/
│   │   │   └── style.css
│   │   └── js/
│   │       └── app.js
│   ├── templates/
│   │   └── index.html
│   ├── uploads/          # Temporary storage for uploaded files
│   └── outputs/          # Generated resume files
├── config/
│   ├── __init__.py
│   └── settings.py       # Application configuration
├── utils/
│   ├── __init__.py
│   ├── ai_processor.py   # AI model integration
│   ├── resume_generator.py # PDF/Word generation
│   └── resume_parser.py  # Resume parsing logic
├── main.py              # FastAPI application
├── requirements.txt     # Python dependencies
└── README.md           # This file
```

## Supported File Formats

### Input
- PDF (.pdf)
- Microsoft Word (.doc, .docx)

### Output
- PDF (.pdf)
- Microsoft Word (.docx)

## AI Models

### OpenAI GPT
- Model: gpt-3.5-turbo
- Best for: General resume optimization and keyword matching

### Anthropic Claude
- Model: claude-3-sonnet-20240229
- Best for: Detailed analysis and professional writing

### Google Gemini
- Model: gemini-pro
- Best for: Creative formatting and comprehensive optimization

## Configuration

The application can be configured through environment variables:

- `MAX_FILE_SIZE`: Maximum file size in bytes (default: 10MB)
- `DEFAULT_MODEL`: Default AI model (default: openai)
- `MAX_TOKENS`: Maximum tokens for AI responses (default: 4000)
- `TEMPERATURE`: AI response creativity (default: 0.7)

## Security Notes

- API keys are stored in environment variables
- Uploaded files are temporarily stored and cleaned up after processing
- Generated files are stored with unique session IDs
- No user data is permanently stored

## Troubleshooting

### Common Issues

1. **API Key Errors**: Ensure your API keys are correctly set in the `.env` file
2. **File Upload Issues**: Check file size (max 10MB) and format (PDF/Word only)
3. **Generation Failures**: Verify job description is at least 50 characters long

### Error Messages

- "API key not found": Check your `.env` file configuration
- "File size too large": Reduce file size or increase MAX_FILE_SIZE setting
- "Unsupported file format": Use PDF or Word documents only

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is open source and available under the MIT License.
