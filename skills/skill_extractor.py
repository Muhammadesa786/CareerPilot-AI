import re
import json
import logging
from typing import List, Dict, Any, Optional
from google import genai
from google.genai import types

logger = logging.getLogger("skill_extractor")

COMMON_TECH_SKILLS = [
    "python", "pytorch", "tensorflow", "scikit-learn", "keras", "sql", "mysql", "postgresql",
    "docker", "kubernetes", "aws", "azure", "gcp", "react", "vue", "angular", "node.js", "nodejs",
    "express", "django", "flask", "fastapi", "html", "css", "javascript", "typescript", "c++", "c#",
    "java", "rust", "solidity", "go", "golang", "git", "linux", "snowflake", "spark", "hadoop",
    "tableau", "powerbi", "power bi", "excel", "gis", "cad", "solidworks", "matlab", "r", "bash",
    "terraform", "ci/cd", "jenkins", "github actions", "cryptography", "solidity", "nlp", "llm",
    "computer vision", "bert", "gpt", "rag", "langchain", "llamaindex", "scrum", "agile", "jira",
    "product management", "system design", "microservices", "nosql", "mongodb", "redis"
]

COMMON_SOFT_SKILLS = [
    "leadership", "communication", "collaboration", "mentorship", "problem solving",
    "problem-solving", "critical thinking", "creativity", "time management", "organization",
    "empathy", "negotiation", "conflict resolution", "adaptability", "teamwork", "public speaking",
    "presentation", "interpersonal skills", "active listening", "emotional intelligence",
    "decision making", "decision-making", "project management", "budgeting", "logistics"
]

def extract_skills_locally(text: str) -> Dict[str, List[str]]:
    """
    Scans the text using regex for a predefined list of technical and soft skills.
    Serves as a high-speed fallback.
    """
    text_lower = text.lower()
    
    extracted_tech = []
    for skill in COMMON_TECH_SKILLS:
        # Match boundaries or exact phrases
        pattern = r'\b' + re.escape(skill) + r'\b'
        if re.search(pattern, text_lower):
            # Normalize casing from the original list item
            matched_name = [s for s in COMMON_TECH_SKILLS if s == skill][0]
            # Capitalize standard names
            name_map = {
                "python": "Python", "pytorch": "PyTorch", "tensorflow": "TensorFlow", "scikit-learn": "Scikit-Learn",
                "aws": "AWS", "gcp": "GCP", "azure": "Azure", "react": "React", "nodejs": "Node.js", "node.js": "Node.js",
                "django": "Django", "flask": "Flask", "fastapi": "FastAPI", "c++": "C++", "c#": "C#", "java": "Java",
                "javascript": "JavaScript", "typescript": "TypeScript", "sql": "SQL", "postgresql": "PostgreSQL",
                "mysql": "MySQL", "git": "Git", "docker": "Docker", "kubernetes": "Kubernetes", "linux": "Linux",
                "snowflake": "Snowflake", "spark": "Apache Spark", "tableau": "Tableau", "powerbi": "PowerBI",
                "power bi": "PowerBI", "html": "HTML", "css": "CSS", "gis": "GIS", "cad": "CAD", "r": "R",
                "solidity": "Solidity", "rust": "Rust", "go": "Go", "golang": "Go", "nlp": "NLP", "llm": "LLMs",
                "ci/cd": "CI/CD", "terraform": "Terraform", "jira": "Jira", "agile": "Agile", "scrum": "Scrum"
            }
            extracted_tech.append(name_map.get(matched_name, matched_name.title()))
            
    extracted_soft = []
    for skill in COMMON_SOFT_SKILLS:
        pattern = r'\b' + re.escape(skill) + r'\b'
        if re.search(pattern, text_lower):
            extracted_soft.append(skill.title().replace("-", " "))
            
    return {
        "technical": sorted(list(set(extracted_tech))),
        "soft": sorted(list(set(extracted_soft)))
    }

def extract_skills_gemini(
    text: str,
    gemini_client: genai.Client,
    model: str = "gemini-2.5-flash"
) -> Dict[str, List[str]]:
    """
    Queries Gemini to parse and categorize technical and soft skills from the resume.
    """
    logger.info("Extracting skills via Gemini API...")
    
    prompt = f"""
    Analyze the following resume content and extract all technical and soft skills.
    
    Resume Content:
    {text}
    
    Return your analysis in valid JSON format with the following keys:
    - "technical": A list of technical skills, technologies, tools, and methodologies (e.g., Python, AWS, Docker, Git).
    - "soft": A list of soft skills, interpersonal abilities, leadership qualities, and functional skills (e.g., Leadership, Mentorship, Communication).
    """
    
    try:
        response = gemini_client.models.generate_content(
            model=model,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                temperature=0.1
            )
        )
        data = json.loads(response.text)
        
        # Verify schema
        tech = data.get("technical", [])
        soft = data.get("soft", [])
        
        # Clean potential type mismatches
        if not isinstance(tech, list):
            tech = [str(tech)]
        if not isinstance(soft, list):
            soft = [str(soft)]
            
        return {
            "technical": sorted(list(set([str(s).strip() for s in tech if s]))),
            "soft": sorted(list(set([str(s).strip() for s in soft if s])))
        }
    except Exception as e:
        logger.error(f"Gemini skill extraction failed: {e}. Falling back to local extraction.")
        return extract_skills_locally(text)
