import json
import logging
from typing import Dict, Any, List
from config.settings import SYSTEM_INSTRUCTION_SKILL_GAP_ANALYZER
from agents.base_agent import BaseAgent

logger = logging.getLogger("skill_gap_analyzer")

class SkillGapAnalyzer(BaseAgent):
    """
    Skill Gap Analyzer Agent.
    Identifies capability deficits and compiles a structured learning roadmap.
    """
    def __init__(self, client: Any = None):
        super().__init__(
            client=client,
            system_instruction="",  # Dynamic based on track
            model_name="gemini-2.5-flash"
        )

    def analyze_gaps(
        self,
        candidate_skills: Dict[str, List[str]],
        target_job: str,
        track_name: str,
        market_trends: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Runs skill comparison and compiles a developmental learning roadmap.
        """
        self.system_instruction = SYSTEM_INSTRUCTION_SKILL_GAP_ANALYZER.format(
            track_name=track_name
        )
        
        prompt = f"""
        Target Role: {target_job}
        Kaggle Track: {track_name}
        
        Candidate Current Skills:
        Technical: {", ".join(candidate_skills.get("technical", []))}
        Soft: {", ".join(candidate_skills.get("soft", []))}
        
        Active Market Trends (from browser research):
        Critical Skills: {", ".join(market_trends.get("critical_skills", []))}
        Demand Level: {market_trends.get("demand", "N/A")}
        Salary Trajectory: {market_trends.get("salary_trend", "N/A")}
        """
        
        try:
            raw_response = self.call_gemini(
                prompt=prompt,
                temperature=0.2,
                response_mime_type="application/json"
            )
            return json.loads(raw_response)
        except Exception as e:
            logger.error(f"SkillGapAnalyzer execution failed: {e}. Returning mock roadmap.")
            return self.get_mock_roadmap(candidate_skills, target_job, track_name, market_trends)

    def get_mock_roadmap(
        self,
        candidate_skills: Dict[str, List[str]],
        target_job: str,
        track_name: str,
        market_trends: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Fallback roadmap compilation when offline."""
        critical_skills = market_trends.get("critical_skills", ["Cloud Architectures", "Modern APIs", "Security Compliance"])
        current_tech = {s.lower() for s in candidate_skills.get("technical", [])}
        
        # Calculate missing skills from critical list
        missing_tech = [s for s in critical_skills if s.lower() not in current_tech]
        if not missing_tech:
            missing_tech = ["Advanced System Design", "Production Docker / Kubernetes Scaling"]
            
        missing_soft = ["Strategic Stakeholder Presentation"] if track_name == "Business" else ["Cross-functional Community Mentorship"]
        
        return {
            "technical_gaps": missing_tech,
            "soft_skill_gaps": missing_soft,
            "roadmap_timeline": "3 Months Plan",
            "milestones": [
                {
                    "milestone_number": 1,
                    "title": "Establish Core Foundations",
                    "description": "Close immediate technical gaps in standard framework protocols.",
                    "tasks": [
                        f"Complete specialized introductory courses covering: {', '.join(missing_tech[:2])}",
                        "Build 2 small-scale prototypes implementing basic APIs and setup scripts."
                    ]
                },
                {
                    "milestone_number": 2,
                    "title": "Intermediate Integrations",
                    "description": "Develop full-stack or end-to-end features.",
                    "tasks": [
                        "Configure docker container orchestrations locally.",
                        "Establish standard test scripts and log aggregations for local services."
                    ]
                },
                {
                    "milestone_number": 3,
                    "title": "Capstone Deployment",
                    "description": f"Publish a comprehensive project modeling {target_job} requirements.",
                    "tasks": [
                        "Deploy a public Github repository showing functional implementations.",
                        "Author a technical blog post detailing architecture constraints and challenges."
                    ]
                }
            ],
            "resources": [
                {
                    "name": "Coursera / Udacity Specialist Certificates",
                    "type": "Online Course",
                    "url_or_ref": "https://www.coursera.org"
                },
                {
                    "name": "Gemini Developer Guides",
                    "type": "Technical Documentation",
                    "url_or_ref": "https://ai.google.dev"
                }
            ],
            "suggested_projects": [
                {
                    "title": f"{target_job.replace(' ', '')} Automation Dashboard",
                    "description": "A centralized dashboard compiling real-time tracking, utilizing containerized microservices and automated metrics.",
                    "technologies_to_use": missing_tech + ["Docker", "Git"]
                }
            ]
        }
