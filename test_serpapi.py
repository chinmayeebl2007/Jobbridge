import requests
from utils.config import get_serpapi_key

api_key = get_serpapi_key()
print(f"API key starts with: {api_key[:10]}...")

params = {
    "api_key": api_key,
    "engine": "google_jobs",
    "q": "Java developer",
    "location": "Bangalore, India",
}

try:
    response = requests.get("https://serpapi.com/search", params=params, timeout=30)
    print(f"Status code: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        jobs = data.get("jobs_results", [])
        print(f"Jobs found: {len(jobs)}")
        if jobs:
            print(f"First job: {jobs[0].get('title')} at {jobs[0].get('company_name')}")
    else:
        print(f"Error: {response.text[:500]}")
        
except Exception as e:
    print(f"Exception: {e}")