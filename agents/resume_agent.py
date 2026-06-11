import pdfplumber
import io
import re

def extract_text_from_pdf(pdf_file):
    """Extract text from uploaded PDF file"""
    text = ""
    with pdfplumber.open(io.BytesIO(pdf_file.getvalue())) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    return text

def extract_text_from_txt(txt_file):
    """Extract text from uploaded TXT file"""
    return txt_file.getvalue().decode("utf-8")

def clean_pdf_text(text):
    """Remove PDF artifacts like (cid:xxx) and extra whitespace"""
    text = re.sub(r'\(cid:\d+\)', '', text)
    text = re.sub(r'[^\x00-\x7F]+', ' ', text)
    text = re.sub(r'\n\s*\n', '\n', text)
    return text.strip()

def filter_technical_skills(skills):
    """Keep only technical skills, remove soft skills"""
    technical_keywords = {
        "python", "java", "javascript", "typescript", "c", "c++", "c#", "sql",
        "mongodb", "postgresql", "mysql", "html", "css", "react", "angular",
        "vue", "node", "django", "flask", "spring", "tensorflow", "pytorch",
        "pandas", "numpy", "sklearn", "aws", "azure", "gcp", "docker", "kubernetes",
        "git", "github", "gitlab", "rest", "api", "graphql", "linux", "bash",
        "excel", "tableau", "power bi", "scrum", "agile", "oop", "data structure",
        "algorithm", "machine learning", "artificial intelligence", "data science",
        "deep learning", "nlp", "computer vision", "html5", "css3", "bootstrap",
        "jquery", "php", "ruby", "swift", "kotlin", "flutter", "react native",
        "firebase", "redis", "rabbitmq", "kafka", "jenkins", "terraform", "ansible"
    }
    
    filtered = []
    seen = set()
    for skill in skills:
        skill_lower = skill.lower().strip()
        skill_clean = re.sub(r'[^a-z\s]', '', skill_lower)
        
        if skill_lower in technical_keywords or skill_clean in technical_keywords:
            if skill_lower not in seen:
                filtered.append(skill)
                seen.add(skill_lower)
        elif any(keyword in skill_lower for keyword in ['programming', 'development', 'framework', 'database']):
            if skill_lower not in seen:
                filtered.append(skill)
                seen.add(skill_lower)
    
    return filtered[:15]

def extract_resume_data(uploaded_file, model):
    """Extract name, email, and skills from resume using Gemini"""
    
    # Extract raw text based on file type
    if uploaded_file.type == "text/plain":
        resume_text = extract_text_from_txt(uploaded_file)
    else:
        resume_text = extract_text_from_pdf(uploaded_file)
        resume_text = clean_pdf_text(resume_text)
    
    print(f"[DEBUG] Extracted text length: {len(resume_text)}")
    print(f"[DEBUG] First 500 chars: {resume_text[:500]}")
    
    if not resume_text or len(resume_text.strip()) < 50:
        return {
            "name": "Not found",
            "email": "Not found", 
            "skills": [],
            "error": f"Text too short. Length: {len(resume_text)}"
        }
    
    # Improved prompt for better name extraction
    prompt = f"""
    Extract from this resume. Return ONLY valid JSON. No other text.
    
    Resume text:
    {resume_text[:3500]}
    
    Required JSON format:
    {{
        "name": "full name of candidate (usually at the top of resume, often the first line)",
        "email": "email address if found, otherwise null",
        "skills": ["skill1", "skill2", "skill3"]
    }}
    
    The name is typically the FIRST LINE of the resume. Look for a name pattern like "First Last".
    If you see a name like "Chinmayee B L" or "Chinmayee BL", extract that as the name.
    Only include technical skills (programming languages, frameworks, tools).
    """
    
    try:
        response = model.generate_content(prompt)
        import json
        clean_response = response.text.strip()
        
        # Clean markdown
        if clean_response.startswith("```json"):
            clean_response = clean_response[7:]
        if clean_response.startswith("```"):
            clean_response = clean_response[3:]
        if clean_response.endswith("```"):
            clean_response = clean_response[:-3]
        clean_response = clean_response.strip()
        
        data = json.loads(clean_response)
        
        if not isinstance(data.get("skills"), list):
            data["skills"] = []
        
        data["skills"] = filter_technical_skills(data["skills"])
        
        # Force name extraction from first line if still null or too short
        if not data.get("name") or data.get("name") == "null" or data.get("name") == "Candidate" or len(data.get("name", "")) < 3:
            lines = resume_text.strip().split('\n')
            for line in lines[:5]:
                line = line.strip()
                # Look for name pattern: 2-4 words, no special chars, no email
                if (len(line) > 5 and len(line) < 50 and 
                    not '@' in line and 
                    not 'http' in line and 
                    not ':' in line and
                    not '•' in line and
                    not line.startswith('Skills') and
                    not line.startswith('Experience')):
                    
                    # Check if it looks like a name (has letters and spaces)
                    words = line.split()
                    if 2 <= len(words) <= 4 and all(word[0].isalpha() for word in words if word):
                        data["name"] = line
                        break
        
        # If still no name, try to find by pattern (Indian name pattern: two letters followed by letter)
        if not data.get("name") or len(data.get("name", "")) < 3:
            lines = resume_text.strip().split('\n')
            for line in lines[:5]:
                line = line.strip()
                # Pattern for "Chinmayee B L" or similar (Name Initial Initial)
                if re.match(r'^[A-Z][a-z]+ [A-Z] [A-Z]$', line):
                    data["name"] = line
                    break
                # Pattern for "Chinmayee BL" (Name Initials)
                elif re.match(r'^[A-Z][a-z]+ [A-Z]{2,}$', line):
                    data["name"] = line
                    break
        
        # Final fallback
        if not data.get("name") or len(data.get("name", "")) < 3:
            data["name"] = "Candidate"
        
        print(f"[DEBUG] Extracted name: {data.get('name')}")
        print(f"[DEBUG] Extracted skills: {data['skills']}")
        
        return data
        
    except Exception as e:
        print(f"[ERROR] Gemini extraction failed: {e}")
        import traceback
        traceback.print_exc()
        
        # Extract email using regex
        email_match = re.search(r'[\w\.-]+@[\w\.-]+\.\w+', resume_text)
        email = email_match.group(0) if email_match else None
        
        # Extract name from first line of text
        lines = resume_text.strip().split('\n')
        name = "Candidate"
        for line in lines[:5]:
            line = line.strip()
            # Skip lines that look like emails, URLs, or common headers
            if (len(line) > 5 and len(line) < 50 and 
                not '@' in line and 
                not 'http' in line and 
                not ':' in line and
                not line.startswith('Skills') and
                not line.startswith('Experience') and
                not line.startswith('Education')):
                name = line
                break
        
        # Extract skills using keyword matching
        skill_patterns = ['Python', 'Java', 'JavaScript', 'SQL', 'HTML', 'CSS', 
                         'MongoDB', 'Git', 'React', 'Angular', 'Node', 'Django',
                         'C++', 'C#', 'PHP', 'Ruby', 'Swift', 'Kotlin']
        found_skills = [s for s in skill_patterns if s.lower() in resume_text.lower()]
        
        return {
            "name": name,
            "email": email,
            "skills": found_skills if found_skills else ["Java", "SQL", "JavaScript"],
            "error": str(e)
        }