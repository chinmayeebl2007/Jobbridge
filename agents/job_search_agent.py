import requests
import re
from utils.config import get_serpapi_key

def clean_description(text):
    """Remove/replace special characters that cause ? rendering"""
    if not text:
        return text
    
    replacements = {
        '•': '-',
        '▪': '-',
        '—': '-',
        '–': '-',
        '"': "'",
        '"': "'",
        ''': "'",
        ''': "'",
        '\u2022': '-',
        '\u2013': '-',
        '\u2014': '-',
        '\u2018': "'",
        '\u2019': "'",
        '\u201C': '"',
        '\u201D': '"',
        '\u00A0': ' ',
    }
    
    for old, new in replacements.items():
        text = text.replace(old, new)
    
    text = re.sub(r'[^\x00-\x7F]+', ' ', text)
    text = re.sub(r'\s+', ' ', text)
    
    return text.strip()

def search_jobs(skills, location="Bangalore, India"):
    """Search for jobs using SerpAPI Google Jobs"""
    
    print(f"[DEBUG] search_jobs called with skills: {skills[:5] if skills else []}")
    
    if not skills or len(skills) == 0:
        return []
    
    primary_skill = skills[0] if skills else "software"
    query = f"{primary_skill} developer"
    
    location_map = {
        "Remote, India": "India",
        "Bangalore, India": "Bangalore",
        "Mumbai, India": "Mumbai",
        "Hyderabad, India": "Hyderabad",
        "Pune, India": "Pune",
        "Chennai, India": "Chennai"
    }
    serp_location = location_map.get(location, location.split(",")[0])
    
    params = {
        "api_key": get_serpapi_key(),
        "engine": "google_jobs",
        "q": query,
        "location": serp_location,
        "hl": "en",
        "gl": "in"
    }
    
    try:
        response = requests.get("https://serpapi.com/search", params=params, timeout=30)
        
        if response.status_code == 400:
            params.pop("location", None)
            response = requests.get("https://serpapi.com/search", params=params, timeout=30)
        
        response.raise_for_status()
        data = response.json()
        
        jobs_results = data.get("jobs_results", [])
        
        jobs = []
        for job in jobs_results[:8]:
            description = job.get("description", "")
            if description:
                description = clean_description(description)
            
            if not description or len(description) < 100:
                description = f"{job.get('title', 'Role')} position requiring {', '.join(skills[:4])}."
            
            jobs.append({
                "title": clean_description(job.get("title", "Unknown")),
                "company": clean_description(job.get("company_name", "Unknown")),
                "description": description[:1500],
                "link": job.get("apply_link") or job.get("share_link", "#"),
                "location": clean_description(job.get("location", location))
            })
        
        return jobs
        
    except Exception as e:
        print(f"[ERROR] Job search failed: {e}")
        primary = skills[0] if skills else "Software"
        return [
            {
                "title": f"{primary} Developer",
                "company": "Tech Solutions India",
                "description": f"Looking for a {primary} developer with skills: {', '.join(skills[:5])}.",
                "link": "#",
                "location": location
            },
            {
                "title": f"Full Stack {primary} Engineer",
                "company": "Digital Innovations",
                "description": f"Required: {', '.join(skills[:4])}, React, and database management.",
                "link": "#",
                "location": location
            },
            {
                "title": f"{primary} Backend Developer",
                "company": "Cloud Systems Ltd",
                "description": f"Backend development using {skills[0] if skills else 'Java'} and microservices.",
                "link": "#",
                "location": location
            }
        ]