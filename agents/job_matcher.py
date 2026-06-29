import json
import logging
from typing import Dict, Any, List
from config.settings import SYSTEM_INSTRUCTION_JOB_MATCHER
from agents.base_agent import BaseAgent
from mcp.mcp_client import JobDatabaseMCP
from skills.job_ranking import calculate_local_match_score

logger = logging.getLogger("job_matcher")

class JobMatcher(BaseAgent):
    """
    Job Matcher Agent.
    Interfaces with JobDatabaseMCP to find, rank, and explain matches for the candidate.
    """
    def __init__(self, client: Any = None):
        super().__init__(
            client=client,
            system_instruction=SYSTEM_INSTRUCTION_JOB_MATCHER,
            model_name="gemini-2.5-flash"
        )

    def match_jobs(
        self,
        candidate_profile: Dict[str, Any],
        target_job: str,
        target_location: str,
        track_name: str
    ) -> List[Dict[str, Any]]:
        """
        Queries and ranks job listings.
        Uses local scoring to filter the database first, then Gemini to review the top fits.
        """
        # 1. Query the MCP database with broad filters
        listings = JobDatabaseMCP.query_jobs(
            title_query=target_job,
            location_query=target_location,
            track_query=track_name
        )
        
        # If no strict matches, broaden search (ignore location and track strictly)
        if len(listings) < 3:
            logger.info("Broadening search parameters to populate recommendations.")
            listings = JobDatabaseMCP.query_jobs(title_query=target_job)
            
        if not listings:
            # Fallback to general list
            listings = JobDatabaseMCP.query_jobs()

        # 2. Local heuristic scoring to find the top 5
        scored_listings = []
        for job in listings:
            score = calculate_local_match_score(
                candidate_profile=candidate_profile,
                job=job,
                target_title=target_job,
                target_location=target_location,
                track=track_name
            )
            scored_listings.append((score, job))
            
        # Sort by score descending and take top 5
        scored_listings.sort(key=lambda x: x[0], reverse=True)
        top_candidates = [job for _, job in scored_listings[:5]]

        # 3. Gemini deep semantic evaluation
        if self.mock_mode or not self.client:
            # Return locally scored top 3 directly in mock mode
            mock_results = []
            for score, job in scored_listings[:3]:
                mock_results.append({
                    "job_id": job["job_id"],
                    "title": job["title"],
                    "company": job["company"],
                    "location": job["location"],
                    "salary_range": job["salary_range"],
                    "match_score": score,
                    "match_rationale": f"High keyword and skill alignment with {job['company']}. Matches skills like {', '.join(job['skills_required'][:3])}.",
                    "key_skills_requested": job["skills_required"],
                    "track_suitability": f"Fits {track_name} track criteria ({job['track_suitability']})."
                })
            return mock_results

        prompt = f"""
        Candidate Details:
        Skills: {", ".join(candidate_profile.get("technical", []) + candidate_profile.get("soft", []))}
        Target Role: {target_job}
        Target Location: {target_location}
        Kaggle Track: {track_name}
        
        Candidate Job Openings to Evaluate:
        {json.dumps(top_candidates, indent=2)}
        """
        
        try:
            raw_response = self.call_gemini(
                prompt=prompt,
                temperature=0.2,
                response_mime_type="application/json"
            )
            
            results = json.loads(raw_response)
            if isinstance(results, list):
                # Ensure they are sorted by score descending
                results.sort(key=lambda x: x.get("match_score", 0), reverse=True)
                return results
            return results.get("matches", results) # handle nested lists if any
        except Exception as e:
            logger.error(f"JobMatcher semantic evaluation failed: {e}. Returning local scoring.")
            # Local fallback format matching the JSON schema
            fallback_results = []
            for score, job in scored_listings[:3]:
                fallback_results.append({
                    "job_id": job["job_id"],
                    "title": job["title"],
                    "company": job["company"],
                    "location": job["location"],
                    "salary_range": job["salary_range"],
                    "match_score": score,
                    "match_rationale": f"Algorithmic match score based on technical keyword overlap. Required skills: {', '.join(job['skills_required'])}.",
                    "key_skills_requested": job["skills_required"],
                    "track_suitability": f"Role belongs to the {job['track_suitability']} sector."
                })
            return fallback_results
