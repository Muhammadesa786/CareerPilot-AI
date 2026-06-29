import re
from typing import Dict, Any

def validate_cover_letter_structure(text: str) -> Dict[str, Any]:
    """
    Validates that a generated cover letter contains proper business letter structures.
    Returns a report with check marks.
    """
    report = {
        "has_salutation": False,
        "has_closing": False,
        "has_body": False,
        "is_valid": False,
        "score": 0
    }
    
    if not text:
        return report
        
    text_lower = text.lower()
    
    # Salutation checks
    salutations = ["dear", "to the hiring committee", "to the hiring manager", "respected"]
    if any(sal in text_lower for sal in salutations):
        report["has_salutation"] = True
        report["score"] += 30
        
    # Closing checks
    closings = ["sincerely", "best regards", "warm regards", "respectfully yours", "thank you for your time"]
    if any(cl in text_lower for cl in closings):
        report["has_closing"] = True
        report["score"] += 30
        
    # Body length check
    word_count = len(re.findall(r'\w+', text))
    if word_count > 120:
        report["has_body"] = True
        report["score"] += 40
        
    report["is_valid"] = report["score"] == 100
    return report

def get_fallback_cover_letter(
    candidate_name: str,
    target_job: str,
    company: str,
    location: str,
    skills: list,
    track: str
) -> str:
    """
    Generates a structured, professional cover letter based on templates.
    Used if API calls fail or as a baseline starting point.
    """
    skills_str = ", ".join(skills[:4]) if skills else "relevant technical solutions"
    
    if track.lower() == "business":
        return f"""Dear Hiring Team at {company},

I am writing to express my enthusiastic interest in the {target_job} position. With a strong track record of delivering technical solutions and driving operational efficiency, I am confident in my ability to generate immediate ROI for your team.

Throughout my career, I have leveraged my expertise in {skills_str} to solve complex problems, streamline pipelines, and lead high-performing initiatives. I specialize in aligning engineering efforts directly with commercial business objectives, ensuring that every deployment translates into measurable growth and stability.

I am particularly drawn to {company} due to your market leadership and focus on scalable technology. I look forward to the opportunity to discuss how my skill set can support your company's expansion plans.

Thank you for your time and consideration.

Sincerely,
{candidate_name}
"""
    else: # Social Good track
        return f"""Dear Hiring Team at {company},

I am writing to express my strong interest in the {target_job} position. I am deeply motivated by your organization's mission and am eager to apply my technical background to drive positive community and societal impact.

My experience with {skills_str} has equipped me to tackle challenging problems with empathy, structure, and collaborative energy. I believe that technology is at its best when it serves to expand accessibility, support transitions, and provide sustainable tools for public welfare.

I am drawn to {company}'s commitment to social impact, ethical responsibility, and public wellness. I am excited about the prospect of contributing to projects that improve lives and support underrepresented groups.

Thank you for your dedication to these values, and for reviewing my application.

Sincerely,
{candidate_name}
"""
