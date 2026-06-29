import json
import logging
from typing import Dict, Any
from config.settings import SYSTEM_INSTRUCTION_CAREER_PLANNER, TRACKS
from agents.base_agent import BaseAgent

logger = logging.getLogger("career_planner")

class CareerPlanner(BaseAgent):
    """
    Career Planner (Orchestrator).
    Analyzes profile data and designs a tailored execution strategy based on the Kaggle Track.
    """
    def __init__(self, client: Any = None):
        super().__init__(
            client=client,
            system_instruction="",  # Formatted dynamically on run
            model_name="gemini-2.5-flash"
        )

    def formulate_strategy(
        self,
        candidate_text: str,
        target_job: str,
        target_location: str,
        track_name: str
    ) -> Dict[str, Any]:
        """
        Formulates a career transition or growth strategy.
        Outputs a JSON payload guiding the subsequent agents.
        """
        track_info = TRACKS.get(track_name, TRACKS["Business"])
        track_focus = track_info["focus"]
        
        # Populate system instructions with dynamic track parameters
        self.system_instruction = SYSTEM_INSTRUCTION_CAREER_PLANNER.format(
            track_name=track_name,
            track_focus=track_focus
        )
        
        prompt = f"""
        Candidate Raw Profile / Resume:
        {candidate_text}
        
        Target Role: {target_job}
        Target Location: {target_location}
        Kaggle Capstone Track: {track_name} (Priority: {track_info['metric_priority']})
        """
        
        try:
            raw_response = self.call_gemini(
                prompt=prompt,
                temperature=0.3,
                response_mime_type="application/json"
            )
            return json.loads(raw_response)
        except Exception as e:
            logger.error(f"CareerPlanner strategies generation failed: {e}. Returning mock fallback strategy.")
            return self.get_mock_strategy(candidate_text, target_job, target_location, track_name)

    def get_mock_strategy(
        self,
        candidate_text: str,
        target_job: str,
        target_location: str,
        track_name: str
    ) -> Dict[str, Any]:
        """Fallback strategy creation when offline."""
        track_info = TRACKS.get(track_name, TRACKS["Business"])
        
        return {
            "candidate_summary": f"Candidate targeting the {target_job} role in {target_location}.",
            "track_alignment_strategy": f"Strategy aligned with the {track_name} Capstone track. Focus on {track_info['focus']}",
            "resume_focus": "Restructure sections to highlight leadership, modern software engineering stacks, and cloud architectures. Align keywords with ATS standards.",
            "skill_gap_focus": f"Compare current capabilities against modern requirements for {target_job}.",
            "job_matching_criteria": f"Prioritize listings with target locations or remote options matching {track_name} values."
        }
