import streamlit as st
import google.generativeai as genai
from utils.config import get_gemini_key
from agents.resume_agent import extract_resume_data
from agents.job_search_agent import search_jobs
from agents.gap_agent import analyze_gap

st.set_page_config(page_title="JobBridge", page_icon="🌉", layout="wide")

st.title("🌉 JobBridge")
st.caption("AI that finds jobs and analyzes your skill gaps")

# Initialize Gemini
try:
    genai.configure(api_key=get_gemini_key())
    model = genai.GenerativeModel('models/gemini-2.5-flash')
except Exception as e:
    st.error(f"❌ Gemini connection failed: {e}")
    st.stop()

# Session state
if "resume_data" not in st.session_state:
    st.session_state.resume_data = None
if "jobs" not in st.session_state:
    st.session_state.jobs = None
if "gap_analysis" not in st.session_state:
    st.session_state.gap_analysis = {}

# File uploader
uploaded_file = st.file_uploader("Upload your resume (PDF or TXT)", type=["pdf", "txt"])

if uploaded_file is not None:
    with st.spinner("Extracting skills from your resume..."):
        resume_data = extract_resume_data(uploaded_file, model)
        st.session_state.resume_data = resume_data
    
    # Display extracted info
    st.divider()
    st.subheader("📄 Extracted Information")
    
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Name", resume_data.get("name", "Not found"))
        st.metric("Email", resume_data.get("email", "Not found"))
    with col2:
        st.metric("Skills Found", len(resume_data.get("skills", [])))
    
    st.subheader("🔧 Your Technical Skills")
    skills = resume_data.get("skills", [])  # ← DEFINED HERE
    if skills:
        st.write(", ".join(skills))
    else:
        st.warning("No technical skills detected. Try a different resume format.")
    
    # Job Search Section
    if skills:
        st.divider()
        st.subheader("🔍 Job Search")
        
        # Location options
        location_options = ["Bangalore, India", "Remote, India", "Mumbai, India", "Hyderabad, India", "Pune, India", "Chennai, India"]
        location = st.selectbox("Job location", location_options, index=0)
        
        if st.button("🔎 Find Jobs for Me", type="primary"):
            with st.spinner(f"Searching for jobs matching your skills in {location}..."):
                jobs = search_jobs(skills, location)
                st.session_state.jobs = jobs
            
            if jobs and len(jobs) > 0:
                st.success(f"✅ Found {len(jobs)} jobs")
                
                # Gap analysis for each job
                with st.spinner("Analyzing skill gaps for each job..."):
                    for job in jobs:
                        gap = analyze_gap(skills, job["description"], job["title"], model)
                        st.session_state.gap_analysis[job["title"]] = gap
                
                # Display jobs
                for i, job in enumerate(jobs):
                    gap = st.session_state.gap_analysis.get(job["title"], {})
                    match_pct = gap.get("match_percentage", 0)
                    
                    if match_pct >= 70:
                        color = "🟢"
                    elif match_pct >= 40:
                        color = "🟡"
                    else:
                        color = "🔴"
                    
                    with st.expander(f"{color} {i+1}. {job['title']} at {job['company']} — {match_pct}% Match"):
                        st.write(f"**Location:** {job['location']}")
                        st.write(f"**Description:** {job['description'][:400]}...")
                        
                        st.subheader("📊 Skill Gap Analysis")
                        
                        req_skills = gap.get("required_skills", [])[:8]
                        missing_skills = gap.get("missing_skills", [])[:5]
                        
                        if req_skills:
                            st.write(f"**Required Skills:** {', '.join(req_skills)}")
                        else:
                            st.write("**Required Skills:** (Not specified in job posting)")
                        
                        if missing_skills:
                            st.write(f"**Missing Skills:** {', '.join(missing_skills)}")
                            st.info("💡 Consider learning these skills to improve your match")
                        else:
                            st.success("✅ No missing skills detected — good match!")
                        
                        st.write(f"**Analysis:** {gap.get('match_reason', 'No analysis available')}")
                        st.write(f"**[Apply Here]({job['link']})**")
            else:
                st.warning("No jobs found. Try a different location or add more skills to your resume.")
    else:
        st.info("👆 Upload a resume with technical skills first")

# Sidebar with instructions
with st.sidebar:
    st.subheader("📌 How to use")
    st.markdown("""
    1. Upload your resume (PDF or TXT)
    2. Review extracted skills
    3. Select job location
    4. Click "Find Jobs for Me"
    5. See match percentages and skill gaps
    """)
    
    if st.session_state.resume_data:
        st.divider()
        st.subheader("📊 Your Stats")
        st.metric("Technical Skills", len(st.session_state.resume_data.get("skills", [])))
        if st.session_state.jobs:
            st.metric("Jobs Found", len(st.session_state.jobs))