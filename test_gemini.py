import google.generativeai as genai
from dotenv import load_dotenv
import os

load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
model = genai.GenerativeModel('models/gemini-2.5-flash')

resume_text = """Chinmayee B L
chinmayeebl27@gmail.com
Skills: Python, SQL, Machine Learning, Data Science, Artificial Intelligence"""

prompt = f"""
Extract name, email, and skills from this resume. Return ONLY JSON: {{"name": "...", "email": "...", "skills": [...]}}

Resume: {resume_text}
"""

response = model.generate_content(prompt)
print(response.text)