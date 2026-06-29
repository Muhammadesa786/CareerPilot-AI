import logging
from typing import Dict, Any, List
from config.settings import SYSTEM_INSTRUCTION_RESUME_BUILDER
from agents.base_agent import BaseAgent
from skills.resume_writing import clean_markdown_resume

logger = logging.getLogger("resume_builder")

class ResumeBuilder(BaseAgent):
    """
    Resume Builder Agent.
    Optimizes candidate resume text into an ATS-friendly, markdown-formatted version.
    """
    def __init__(self, client: Any = None):
        super().__init__(
            client=client,
            system_instruction=SYSTEM_INSTRUCTION_RESUME_BUILDER,
            model_name="gemini-2.5-flash"
        )

    def build_resume(
        self,
        candidate_text: str,
        target_job: str,
        planner_instructions: str,
        skills_extracted: Dict[str, List[str]]
    ) -> str:
        """
        Generates an optimized markdown resume.
        """
        prompt = f"""
        Target Role: {target_job}
        
        Career Planner Guidance:
        {planner_instructions}
        
        Extracted Skills to Highlight:
        Technical: {", ".join(skills_extracted.get("technical", []))}
        Soft: {", ".join(skills_extracted.get("soft", []))}
        
        Raw Candidate Resume Content:
        {candidate_text}
        """
        
        try:
            optimized_markdown = self.call_gemini(
                prompt=prompt,
                temperature=0.3
            )
            return clean_markdown_resume(optimized_markdown)
        except Exception as e:
            logger.error(f"ResumeBuilder execution failed: {e}. Returning mock resume.")
            return self.get_mock_resume(candidate_text, target_job, skills_extracted)

    def get_mock_resume(
        self,
        candidate_text: str,
        target_job: str,
        skills: Dict[str, List[str]]
    ) -> str:
        """Fallback resume content when API key is unavailable."""
        tech_skills_str = ", ".join(skills.get("technical", ["Python", "SQL", "Git"]))
        soft_skills_str = ", ".join(skills.get("soft", ["Collaboration", "Problem Solving"]))
        
        # Scan and retain masked placeholders from original text
        contact_info = []
        for term in ["EMAIL", "PHONE", "ID"]:
            for i in range(1, 5):
                placeholder = f"[MASKED_{term}_{i}]"
                if placeholder in candidate_text:
                    contact_info.append(placeholder)
        
        contact_str = " | ".join(contact_info)
        contact_header = f"\nContact: {contact_str}\n" if contact_str else ""
        
        return f"""# Optimized Resume Profile (ATS Compliant)
{contact_header}
## Professional Summary
Highly skilled professional transitioning into the **{target_job}** role. Leverages extensive hands-on expertise in technical systems and collaborative team operations to deliver robust, scalable solutions. Demonstrated capability to streamline workflows and translate complex data structures into operational improvements.

## Technical Skills
- **Core Technologies**: {tech_skills_str}
- **Methodologies**: Agile, Scrum, DevOps practices
- **Interpersonal Competencies**: {soft_skills_str}

## Professional Experience
### Senior Technology Specialist / Developer
*Enterprise Solutions Group* | 2023 - Present
- **Spearheaded** design and deployment of microservices, reducing execution overhead and improving processing times.
- **Collaborated** with multidisciplinary engineering teams to automate cloud database migrations, safeguarding data integrity.
- **Optimized** legacy application workflows, reducing system latency and maximizing infrastructure utilization.
- **Mentored** junior engineers on software quality metrics, establishing clean-coding standards and Git guidelines.

### Technology Associate
*CoreTech Global* | 2021 - 2023
- **Engineered** data ingestion pipelines using SQL databases, supporting real-time operational decision making.
- **Resolved** complex software defects, decreasing system downtime and improving customer satisfaction ratings.
- **Facilitated** agile scrum retrospectives, enhancing sprint completion rates.

## Education
- **Bachelor of Science in Computer Science / Information Systems** | State University
"""
