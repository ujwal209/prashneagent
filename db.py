import os
import logging
from supabase import create_client, Client
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger("db")

# Initialize Supabase
url = os.getenv("SUPABASE_URL")
key = os.getenv("SUPABASE_SERVICE_ROLE_KEY")

if not url or not key:
    raise ValueError("❌ Missing SUPABASE_URL or SUPABASE_SERVICE_ROLE_KEY in .env")

supabase: Client = create_client(url, key)

def fetch_interview_context(session_id: str):
    """
    Fetches Job and Candidate details using the Session ID (Room Name).
    """
    try:
        # We need to know WHO we are talking to and WHAT the job is
        response = supabase.table("interview_sessions").select(
            "*, jobs(title, description, requirements), resumes(candidate_name, skills, experience_years)"
        ).eq("id", session_id).single().execute()
        
        if not response.data:
            logger.error(f"Session {session_id} not found in DB.")
            return None
            
        data = response.data
        return {
            "candidate_name": data['resumes'].get('candidate_name', 'Candidate'),
            "job_title": data['jobs'].get('title', 'Role'),
            "requirements": data['jobs'].get('requirements', []),
            "job_description": data['jobs'].get('description', '')
        }
    except Exception as e:
        logger.error(f"DB Error: {e}")
        return None