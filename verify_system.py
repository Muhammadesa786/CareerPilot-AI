import sys
import logging
from typing import Dict, Any

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger("system_verify")

def run_system_verification():
    logger.info("Initializing CareerPilot AI Integration & Unit Verification...")
    
    # ----------------- 1. Imports Validation -----------------
    try:
        from config.settings import TRACKS
        from agents.security_guardrail import SecurityGuardrail
        from agents.career_planner import CareerPlanner
        from agents.resume_builder import ResumeBuilder
        from agents.skill_gap_analyzer import SkillGapAnalyzer
        from agents.job_matcher import JobMatcher
        from agents.application_assistant import ApplicationAssistant
        from skills.document_parser import parse_document
        from skills.skill_extractor import extract_skills_locally
        from skills.job_ranking import calculate_local_match_score
        from skills.cover_letter_gen import validate_cover_letter_structure
        from mcp.mcp_client import FileSystemMCP
        logger.info("✅ All modules, agents, and skills successfully imported.")
    except ImportError as e:
        logger.error(f"❌ Module Import Failure: {e}")
        sys.exit(1)

    # ----------------- Test Inputs -----------------
    test_resume_txt = """
    Jane Doe
    Email: janedoe@example.com
    Phone: (555) 019-2834
    SSN: 000-12-3456
    
    Professional Experience:
    Senior Engineer at Enterprise Devs (2022 - Present).
    - Made custom database wrappers.
    - Worked on AWS deployments.
    - Led teams of 4 engineers.
    
    Skills: Python, AWS, SQL, Git, Collaboration, Leadership.
    """
    target_role = "Senior AI Software Engineer"
    target_location = "San Francisco, CA"
    track_name = "Business"
    
    # ----------------- 2. Security Guardrail & PII Masking Test -----------------
    logger.info("Step 2: Testing Security Guardrail locally...")
    guardrail = SecurityGuardrail(client=None) # Mock mode
    safety_report = guardrail.audit_input(test_resume_txt)
    
    assert safety_report["is_safe"] is True, "Security Guardrail flagged safe input as unsafe."
    assert "[MASKED_EMAIL_1]" in safety_report["clean_text"], "Email was not masked."
    assert "[MASKED_PHONE_1]" in safety_report["clean_text"], "Phone was not masked."
    assert "[MASKED_ID_1]" in safety_report["clean_text"], "ID/SSN was not masked."
    assert "janedoe@example.com" in safety_report["pii_mapping"].values(), "Email original value not stored."
    
    logger.info("✅ Security Guardrail local masking verified. PII securely replaced.")

    # ----------------- 3. Local Skill Extraction Test -----------------
    logger.info("Step 3: Testing Local Skill Extractor...")
    skills = extract_skills_locally(safety_report["clean_text"])
    
    assert "Python" in skills["technical"], "Failed to extract Python from skills list."
    assert "AWS" in skills["technical"], "Failed to extract AWS from skills list."
    assert "SQL" in skills["technical"], "Failed to extract SQL."
    assert "Leadership" in skills["soft"], "Failed to extract soft skills."
    
    logger.info("✅ Skill Extractor verified. Extracted skills successfully.")

    # ----------------- 4. Career Planner (Orchestrator) Strategy Test -----------------
    logger.info("Step 4: Testing Career Planner Strategy formulation...")
    planner = CareerPlanner(client=None)
    strategy = planner.formulate_strategy(
        candidate_text=safety_report["clean_text"],
        target_job=target_role,
        target_location=target_location,
        track_name=track_name
    )
    
    assert "candidate_summary" in strategy, "Orchestrator did not return candidate summary."
    assert "resume_focus" in strategy, "Orchestrator did not return resume instruction block."
    
    logger.info("✅ Career Planner Orchestrator strategy generation verified.")

    # ----------------- 5. Job Matcher & MCP Query Test -----------------
    logger.info("Step 5: Testing Job Matcher and MCP DB interaction...")
    matcher = JobMatcher(client=None)
    job_matches = matcher.match_jobs(
        candidate_profile=skills,
        target_job=target_role,
        target_location=target_location,
        track_name=track_name
    )
    
    assert len(job_matches) > 0, "No job matches returned by Matcher."
    assert job_matches[0]["match_score"] >= job_matches[-1]["match_score"], "Job Matcher results are not sorted descending."
    
    logger.info(f"✅ Job Matcher verified. Top job found: {job_matches[0]['title']} at {job_matches[0]['company']} (Score: {job_matches[0]['match_score']}%).")

    # ----------------- 6. Resume Builder Test -----------------
    logger.info("Step 6: Testing Resume Builder generation...")
    builder = ResumeBuilder(client=None)
    optimized_resume = builder.build_resume(
        candidate_text=safety_report["clean_text"],
        target_job=target_role,
        planner_instructions=strategy["resume_focus"],
        skills_extracted=skills
    )
    
    assert "#" in optimized_resume, "Resume Markdown structure looks incorrect."
    assert "[MASKED_EMAIL_1]" in optimized_resume, "Resume did not retain masked PII placeholders."
    
    logger.info("✅ Resume Builder optimization verified.")

    # ----------------- 7. Application Assistant & Cover Letter Test -----------------
    logger.info("Step 7: Testing Application Assistant & Cover Letter validation...")
    assistant = ApplicationAssistant(client=None)
    materials = assistant.generate_materials(
        candidate_name="Jane Doe",
        candidate_skills=skills,
        target_job=target_role,
        top_job=job_matches[0],
        track_name=track_name
    )
    
    assert "cover_letter" in materials, "Cover letter was not generated."
    assert len(materials["interview_qa"]) == 5, "Failed to generate exactly 5 interview questions."
    
    # Check structure
    cl_report = validate_cover_letter_structure(materials["cover_letter"])
    assert cl_report["has_closing"] is True, "Cover letter has no formal closing."
    
    logger.info("✅ Application Assistant and cover letter structure verified.")

    logger.info("🎉 Verification Complete! CareerPilot AI system is fully functional and ready for production.")

if __name__ == "__main__":
    run_system_verification()
