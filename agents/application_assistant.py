import json
import logging
from typing import Dict, Any, List
from config.settings import SYSTEM_INSTRUCTION_APPLICATION_ASSISTANT
from agents.base_agent import BaseAgent
from skills.cover_letter_gen import get_fallback_cover_letter, validate_cover_letter_structure

logger = logging.getLogger("application_assistant")

class ApplicationAssistant(BaseAgent):
    """
    Application Assistant Agent.
    Generates customized cover letters and tailored behavioral/technical interview questions.
    """
    def __init__(self, client: Any = None):
        super().__init__(
            client=client,
            system_instruction=SYSTEM_INSTRUCTION_APPLICATION_ASSISTANT,
            model_name="gemini-2.5-flash"
        )

    def generate_materials(
        self,
        candidate_name: str,
        candidate_skills: Dict[str, List[str]],
        target_job: str,
        top_job: Dict[str, Any],
        track_name: str
    ) -> Dict[str, Any]:
        """
        Generates cover letter and interview Q&As tailored to the job and candidate profile.
        """
        company_name = top_job.get("company", "Target Company")
        job_location = top_job.get("location", "Remote")
        
        prompt = f"""
        Candidate Name: {candidate_name}
        Candidate Skills:
        Technical: {", ".join(candidate_skills.get("technical", []))}
        Soft: {", ".join(candidate_skills.get("soft", []))}
        
        Target Job Details:
        Title: {target_job}
        Company: {company_name}
        Location: {job_location}
        Salary/Comp: {top_job.get("salary_range", "N/A")}
        Description: {top_job.get("description", "N/A")}
        Key Skills Required: {", ".join(top_job.get("key_skills_requested", []))}
        
        Kaggle Track: {track_name}
        """
        
        try:
            raw_response = self.call_gemini(
                prompt=prompt,
                temperature=0.3,
                response_mime_type="application/json"
            )
            data = json.loads(raw_response)
            
            # Basic structural verification on the cover letter
            cl_text = data.get("cover_letter", "")
            val_report = validate_cover_letter_structure(cl_text)
            
            if not val_report["is_valid"]:
                logger.warning("Generated cover letter structural validation check failed. Enhancing letter using fallback.")
                # We can replace or append to make sure it's valid
                if len(cl_text) < 100:
                    data["cover_letter"] = get_fallback_cover_letter(
                        candidate_name=candidate_name,
                        target_job=target_job,
                        company=company_name,
                        location=job_location,
                        skills=candidate_skills.get("technical", []),
                        track=track_name
                    )
            
            return data
            
        except Exception as e:
            logger.error(f"ApplicationAssistant run failed: {e}. Generating fallback materials.")
            return self.get_mock_materials(candidate_name, candidate_skills, target_job, top_job, track_name)

    def get_mock_materials(
        self,
        candidate_name: str,
        candidate_skills: Dict[str, List[str]],
        target_job: str,
        top_job: Dict[str, Any],
        track_name: str
    ) -> Dict[str, Any]:
        """Fallback cover letter and Q&A content when offline."""
        company_name = top_job.get("company", "Target Company")
        job_location = top_job.get("location", "Remote")
        
        cl = get_fallback_cover_letter(
            candidate_name=candidate_name,
            target_job=target_job,
            company=company_name,
            location=job_location,
            skills=candidate_skills.get("technical", []),
            track=track_name
        )
        
        interview_qas = [
            {
                "question": f"Why do you want to join {company_name} as a {target_job}?",
                "type": "Behavioral",
                "sample_answer": f"**Situation**: I have been looking for opportunities where I can apply my skills in technical engineering to build real-world systems.\n**Task**: I wanted to join {company_name} specifically due to your focus on track alignment.\n**Action**: I reviewed your platform and mapped my background directly to your core requirements.\n**Result**: This allows me to hit the ground running on day one, delivering immediate value to your project teams."
            },
            {
                "question": "Tell me about a time you had to resolve a complex technical challenge with minimal guidelines.",
                "type": "Behavioral",
                "sample_answer": "**Situation**: At my previous tech engagement, our legacy ingestion scripts were experiencing database locks due to concurrency spikes.\n**Task**: I was tasked with refactoring the code without altering the underlying database schema.\n**Action**: I implemented a local queuing broker and retries using exponential backoffs.\n**Result**: This fully eliminated locks and reduced script crashes to zero, maximizing data consistency."
            },
            {
                "question": "How do you handle working under tight deadlines with competing priorities?",
                "type": "Behavioral",
                "sample_answer": f"**Situation**: We had to release a patch for a critical client while midway through a major API upgrade.\n**Task**: Coordinate tasks to complete the patch without delaying the release cycle.\n**Action**: I established clear scope boundaries, deferred minor features, and focused on core components.\n**Result**: The patch went out on time, and our main upgrade timeline only shifted by two business days."
            },
            {
                "question": "How would you design a scalable data processing pipeline for this position?",
                "type": "Technical",
                "sample_answer": "I would design a decoupled system using a message queue (like RabbitMQ or AWS SQS) to ingestion nodes. These nodes would process batches asynchronously, writing results to an optimized storage layer (PostgreSQL or Snowflake) with indices matching our query patterns. I'd ensure monitoring is built-in with standard logging and alert triggers."
            },
            {
                "question": "What is your approach to ensuring data privacy and security in your application logic?",
                "type": "Technical",
                "sample_answer": "I adhere to a zero-trust design philosophy. All inputs are strictly sanitized at the gateway. Sensitive data is masked or encrypted in transit using TLS and at rest using standard AES-256. Access control is role-based, ensuring that services only access resources absolutely necessary for their operation (principle of least privilege)."
            }
        ]
        
        return {
            "cover_letter": cl,
            "interview_qa": interview_qas
        }
