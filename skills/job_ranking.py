import re
from typing import List, Dict, Any

def calculate_jaccard_similarity(set_a: set, set_b: set) -> float:
    """Calculates Jaccard similarity between two sets."""
    if not set_a or not set_b:
        return 0.0
    intersection = set_a.intersection(set_b)
    union = set_a.union(set_b)
    return len(intersection) / len(union)

def calculate_skill_overlap(candidate_skills: List[str], required_skills: List[str]) -> float:
    """
    Calculates the proportion of required skills that the candidate has.
    Returns a float between 0.0 and 1.0.
    """
    if not required_skills:
        return 1.0 # If job requires no skills, it's a default match
        
    cand_set = {s.lower().strip() for s in candidate_skills}
    req_set = {s.lower().strip() for s in required_skills}
    
    # Calculate how many of the required skills the candidate has
    matched = cand_set.intersection(req_set)
    return len(matched) / len(req_set)

def calculate_local_match_score(
    candidate_profile: Dict[str, Any],
    job: Dict[str, Any],
    target_title: str,
    target_location: str,
    track: str
) -> int:
    """
    Heuristically calculates a job match score (0-100) based on:
    - Skill overlap (50%)
    - Job Title alignment (25%)
    - Location fit (15%)
    - Track suitability (10%)
    """
    candidate_skills = candidate_profile.get("technical", []) + candidate_profile.get("soft", [])
    required_skills = job.get("skills_required", [])
    
    # 1. Skill Score (0-50 points)
    skill_ratio = calculate_skill_overlap(candidate_skills, required_skills)
    skill_score = skill_ratio * 50.0
    
    # 2. Title Score (0-25 points)
    title_score = 0.0
    t_target = target_title.lower()
    t_job = job.get("title", "").lower()
    
    # Exact or substring match check
    if t_target == t_job:
        title_score = 25.0
    elif t_target in t_job or t_job in t_target:
        title_score = 20.0
    else:
        # Check token overlaps
        target_tokens = set(re.findall(r'\w+', t_target))
        job_tokens = set(re.findall(r'\w+', t_job))
        token_overlap = len(target_tokens.intersection(job_tokens))
        if token_overlap > 0:
            title_score = min(15.0, token_overlap * 7.5)
            
    # 3. Location Score (0-15 points)
    location_score = 0.0
    l_target = target_location.lower()
    l_job = job.get("location", "").lower()
    
    if l_target in l_job or l_job in l_target:
        location_score = 15.0
    elif "remote" in l_job and "remote" in l_target:
        location_score = 15.0
    elif "remote" in l_job:
        location_score = 10.0 # Remote jobs are highly flexible
        
    # 4. Track Suitability Score (0-10 points)
    track_score = 0.0
    job_track = job.get("track_suitability", "").lower()
    if job_track == track.lower():
        track_score = 10.0
    elif job_track == "any":
        track_score = 8.0
    else:
        track_score = 4.0 # Mismatched but still readable
        
    total_score = skill_score + title_score + location_score + track_score
    return min(100, max(0, int(round(total_score))))
