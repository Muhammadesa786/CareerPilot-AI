"""
CareerPilot AI - Backend Workflow Demo (Terminal Edition)
Demonstrates all 6 multi-agent stages in sequence.
Run: py -3.12 demo_workflow.py
"""

import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config.settings import TRACKS
from agents.security_guardrail import SecurityGuardrail
from agents.career_planner import CareerPlanner
from agents.skill_gap_analyzer import SkillGapAnalyzer
from agents.job_matcher import JobMatcher
from agents.resume_builder import ResumeBuilder
from agents.application_assistant import ApplicationAssistant
from skills.document_parser import parse_document
from skills.skill_extractor import extract_skills_locally
from mcp.mcp_client import FileSystemMCP, MockBrowserAPI

RESET   = "\033[0m"
BOLD    = "\033[1m"
CYAN    = "\033[96m"
GREEN   = "\033[92m"
YELLOW  = "\033[93m"
MAGENTA = "\033[95m"
RED     = "\033[91m"
DIM     = "\033[2m"
WHITE   = "\033[97m"

def banner(text, color=CYAN):
    w = 76
    print(f"\n{color}{BOLD}{'='*w}{RESET}")
    print(f"{color}{BOLD}  {text}{RESET}")
    print(f"{color}{BOLD}{'='*w}{RESET}\n")

def step(n, agent, action):
    print(f"{MAGENTA}[STEP {n}/6]{RESET} {BOLD}{CYAN}{agent}{RESET}  ->  {action}")

def log(label, message, color=GREEN):
    ts = time.strftime("%H:%M:%S")
    print(f"  [{ts}] {color}>{RESET} {label}: {message}")

def section(title):
    print(f"\n{YELLOW}{BOLD}  --- {title}{RESET}")

def item(key, value, indent=4):
    prefix = " " * indent
    if isinstance(value, list):
        print(f"{prefix}{WHITE}{key}:{RESET}")
        for v in value[:5]:
            print(f"{prefix}  - {v}")
    else:
        display = str(value)
        if len(display) > 120:
            display = display[:117] + "..."
        print(f"{prefix}{WHITE}{key}:{RESET} {display}")

def run_demo():
    banner("CareerPilot AI -- Multi-Agent Workflow Demo", CYAN)

    RESUME_FILE = os.path.join(os.path.dirname(__file__), "sample_resume.txt")
    TARGET_JOB  = "Software Engineer"
    TARGET_LOC  = "Remote"
    TRACK       = "Business"

    print(f"  {WHITE}Resume  :{RESET} {RESUME_FILE}")
    print(f"  {WHITE}Job Goal:{RESET} {TARGET_JOB}")
    print(f"  {WHITE}Location:{RESET} {TARGET_LOC}")
    print(f"  {WHITE}Track   :{RESET} {TRACK} - {TRACKS[TRACK]['focus']}")
    print(f"  {YELLOW}Mode    : MOCK/Fallback (no API key needed){RESET}")

    with open(RESUME_FILE, "rb") as f:
        file_bytes = f.read()

    banner("MCP Services Initialization", YELLOW)
    workspace = os.path.dirname(os.path.abspath(__file__))
    fs_mcp = FileSystemMCP(workspace_path=workspace)
    log("File System MCP", "Storage initialized at ./storage")
    log("Job Database MCP", "Simulated DB active (30 job records)")
    log("Browser Search API", "Market trend endpoint ready")

    total_start = time.time()

    # STAGE 1 - Security Guardrail
    banner("STAGE 1 - Security Guardrail Agent", MAGENTA)
    step(1, "SecurityGuardrail", "Document parsing + PII masking + injection scan")

    raw_text = parse_document(
        file_bytes=file_bytes,
        file_name="sample_resume.txt",
        mime_type="text/plain",
        gemini_client=None
    )
    log("DocumentParser", f"Extracted {len(raw_text)} chars from resume")

    guardrail = SecurityGuardrail(client=None)
    safety_report = guardrail.audit_input(raw_text)

    log("SecurityGuardrail", f"is_safe = {safety_report['is_safe']}")
    section("PII Masking Map")
    for placeholder, original in safety_report.get("pii_mapping", {}).items():
        print(f"    {RED}{original}{RESET}  -->  {GREEN}{placeholder}{RESET}")

    section("Security Warnings")
    warnings = safety_report.get("security_warnings", [])
    if warnings:
        for w in warnings:
            print(f"    {YELLOW}WARNING: {w}{RESET}")
    else:
        print(f"    {GREEN}OK: No injection threats detected{RESET}")

    if not safety_report["is_safe"]:
        print(f"\n{RED}HALTED: Unsafe input. Aborting.{RESET}")
        return

    log("SecurityGuardrail", "Input cleared. Sanitised text forwarded to orchestrator.")
    clean_text = safety_report["clean_text"]

    # STAGE 2 - Career Planner
    banner("STAGE 2 - Career Planner Agent (Orchestrator)", MAGENTA)
    step(2, "CareerPlanner", f"Formulating strategy for '{TARGET_JOB}' on '{TRACK}' track")

    planner = CareerPlanner(client=None)
    strategy = planner.formulate_strategy(
        candidate_text=clean_text,
        target_job=TARGET_JOB,
        target_location=TARGET_LOC,
        track_name=TRACK
    )
    section("Strategy Output")
    for key, value in strategy.items():
        item(key, value)

    # STAGE 3 - Skill Gap Analyzer
    banner("STAGE 3 - Skill Extractor + Gap Analyzer Agent", MAGENTA)
    step(3, "SkillGapAnalyzer", "Extracting skills and comparing vs market trends")

    market_trends    = MockBrowserAPI.get_market_trends(TARGET_JOB)
    candidate_skills = extract_skills_locally(clean_text)

    log("BrowserSearchAPI", f"Trends fetched: {market_trends.get('top_skills_in_demand', [])[:5]}")
    log("SkillExtractor",   f"Candidate skills: {candidate_skills.get('technical_skills', [])}")

    analyzer     = SkillGapAnalyzer(client=None)
    gap_analysis = analyzer.analyze_gaps(
        candidate_skills=candidate_skills,
        target_job=TARGET_JOB,
        track_name=TRACK,
        market_trends=market_trends
    )

    section("Gap Analysis Results")
    item("Timeline",  gap_analysis.get("roadmap_timeline", "N/A"))
    item("Tech Gaps", gap_analysis.get("technical_gaps", []))
    item("Soft Gaps", gap_analysis.get("soft_skill_gaps", []))

    section("Learning Milestones")
    for ms in gap_analysis.get("milestones", [])[:3]:
        print(f"    {CYAN}Milestone {ms.get('milestone_number')}: {ms.get('title')}{RESET}")
        for task in ms.get("tasks", [])[:2]:
            print(f"      - {task}")

    # STAGE 4 - Job Matcher
    banner("STAGE 4 - Job Matcher Agent (MCP Database)", MAGENTA)
    step(4, "JobMatcher", "Querying job DB -> scoring -> ranking matches")

    matcher     = JobMatcher(client=None)
    job_matches = matcher.match_jobs(
        candidate_profile=candidate_skills,
        target_job=TARGET_JOB,
        target_location=TARGET_LOC,
        track_name=TRACK
    )

    section(f"Top {len(job_matches)} Job Matches")
    for i, job in enumerate(job_matches[:5]):
        score = int(str(job.get("match_score", 0)))
        color = GREEN if score >= 80 else YELLOW if score >= 60 else RED
        print(f"    {color}{i+1}. [{score}% match]{RESET} {job.get('title')} @ {job.get('company')}")
        print(f"       Location: {job.get('location')}  |  Salary: {job.get('salary_range')}")
        print(f"       {DIM}{str(job.get('match_rationale',''))[:80]}{RESET}")

    # STAGE 5 - Resume Builder
    banner("STAGE 5 - Resume Builder Agent", MAGENTA)
    step(5, "ResumeBuilder", "Restructuring + ATS keyword injection")

    builder          = ResumeBuilder(client=None)
    optimized_resume = builder.build_resume(
        candidate_text=clean_text,
        target_job=TARGET_JOB,
        planner_instructions=strategy.get("resume_focus", "Optimize keywords"),
        skills_extracted=candidate_skills
    )

    resume_filename = f"resume_{TRACK}_{int(time.time())}.md"
    stored_path     = fs_mcp.write_resume(resume_filename, optimized_resume)

    section("Optimized Resume Preview (first 500 chars)")
    print(f"{DIM}{optimized_resume[:500]}...{RESET}")
    log("FileSystemMCP", f"Resume saved -> {stored_path}")

    # STAGE 6 - Application Assistant
    banner("STAGE 6 - Application Assistant Agent", MAGENTA)
    step(6, "ApplicationAssistant", "Drafting cover letter + interview Q&A prep")

    top_job   = job_matches[0] if job_matches else {"company": "Target Employer", "location": TARGET_LOC}
    assistant = ApplicationAssistant(client=None)
    materials = assistant.generate_materials(
        candidate_name="Candidate Profile",
        candidate_skills=candidate_skills,
        target_job=TARGET_JOB,
        top_job=top_job,
        track_name=TRACK
    )

    cl_filename = f"cover_letter_{TRACK}_{int(time.time())}.md"
    cl_path     = fs_mcp.write_cover_letter(cl_filename, materials.get("cover_letter", ""))

    section("Cover Letter Preview (first 400 chars)")
    print(f"{DIM}{materials.get('cover_letter','')[:400]}...{RESET}")

    section("Interview Q&A (first 3)")
    for i, qa in enumerate(materials.get("interview_qa", [])[:3]):
        print(f"    {CYAN}Q{i+1} [{qa.get('type')}]: {qa.get('question')}{RESET}")
        print(f"    {DIM}A: {str(qa.get('sample_answer',''))[:100]}...{RESET}\n")

    log("FileSystemMCP", f"Cover letter saved -> {cl_path}")

    # SUMMARY
    elapsed = time.time() - total_start
    banner("CareerPilot Workflow Complete!", GREEN)
    print(f"  Total time: {elapsed:.2f}s\n")
    stages = [
        ("1", "SecurityGuardrail", "PII masking + injection detection"),
        ("2", "CareerPlanner",     "Strategy & roadmap orchestration"),
        ("3", "SkillGapAnalyzer",  "Market-aligned competency gaps"),
        ("4", "JobMatcher",        "MCP DB query & weighted ranking"),
        ("5", "ResumeBuilder",     "ATS-optimized resume generation"),
        ("6", "AppAssistant",      "Cover letter & interview prep"),
    ]
    for num, agent, desc in stages:
        print(f"  {GREEN}[OK]{RESET}  Stage {num}: {CYAN}{agent}{RESET} - {desc}")
    print(f"\n  Browser UI: http://localhost:8501\n")

if __name__ == "__main__":
    run_demo()
