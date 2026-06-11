import os
from dotenv import load_dotenv

load_dotenv()

def get_gemini_key():
    key = os.getenv("GEMINI_API_KEY")
    if not key:
        raise ValueError("GEMINI_API_KEY not found in .env file")
    return key

def get_serpapi_key():
    key = os.getenv("SERPAPI_KEY")
    if not key:
        raise ValueError("SERPAPI_KEY not found in .env file")
    return key