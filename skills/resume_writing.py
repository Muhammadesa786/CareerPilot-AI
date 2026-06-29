import re
from typing import List, Dict, Tuple

ACTION_VERB_SUGGESTIONS = {
    "made": ["created", "engineered", "built", "authored", "formulated"],
    "worked": ["collaborated", "participated", "contributed", "engaged"],
    "led": ["spearheaded", "directed", "orchestrated", "guided", "championed"],
    "managed": ["administered", "steered", "coordinated", "oversaw", "conducted"],
    "helped": ["assisted", "supported", "facilitated", "mentored", "empowered"],
    "improved": ["optimized", "enhanced", "streamlined", "amplified", "refined"],
    "used": ["utilized", "leveraged", "implemented", "deployed", "applied"],
    "got": ["acquired", "attained", "secured", "realized", "yielded"],
    "fixed": ["resolved", "debugged", "rectified", "remediated", "troubleshot"]
}

def calculate_keyword_density(text: str, keywords: List[str]) -> Dict[str, float]:
    """
    Calculates the density of specific keywords in the text.
    Returns a dictionary mapping keywords to their percentage frequencies.
    """
    if not text or not keywords:
        return {}
    
    text_lower = text.lower()
    words = re.findall(r'\b\w+\b', text_lower)
    total_words = len(words)
    
    if total_words == 0:
        return {kw: 0.0 for kw in keywords}
        
    density_map = {}
    for kw in keywords:
        kw_lower = kw.lower()
        # Find single words or multiple words occurrences
        if " " in kw_lower:
            occurrences = len(re.findall(re.escape(kw_lower), text_lower))
        else:
            occurrences = len(re.findall(r'\b' + re.escape(kw_lower) + r'\b', text_lower))
            
        percentage = (occurrences / total_words) * 100
        density_map[kw] = round(percentage, 2)
        
    return density_map

def suggest_action_verbs(bullet_point: str) -> List[str]:
    """
    Scans a bullet point for weak verbs and returns suggestions for improvements.
    """
    suggestions = []
    bullet_lower = bullet_point.lower()
    
    for weak_verb, strong_alternatives in ACTION_VERB_SUGGESTIONS.items():
        # Match word boundaries for the weak verb
        if re.search(r'\b' + re.escape(weak_verb) + r'\b', bullet_lower):
            suggestions.append(f"Replace '{weak_verb}' with: {', '.join(strong_alternatives)}")
            
    return suggestions

def clean_markdown_resume(markdown_text: str) -> str:
    """
    Ensures that standard markdown formatting for headers and lists is clean.
    Removes stray formatting or double-headers.
    """
    # Remove any system artifacts or extra instructions if LLM leaked them
    cleaned = re.sub(r'```markdown\s*', '', markdown_text)
    cleaned = re.sub(r'\s*```', '', cleaned)
    
    # Ensure header lines have proper linebreaks before and after
    lines = cleaned.split("\n")
    processed_lines = []
    for idx, line in enumerate(lines):
        if line.strip().startswith("#"):
            if idx > 0 and processed_lines[-1].strip() != "":
                processed_lines.append("")
            processed_lines.append(line.strip())
            if idx < len(lines) - 1 and lines[idx+1].strip() != "":
                processed_lines.append("")
        else:
            processed_lines.append(line)
            
    return "\n".join(processed_lines)
