import os
import time
import base64
import streamlit as st
from google import genai

# Import system modules
from config.settings import TRACKS
from agents.security_guardrail import SecurityGuardrail
from agents.career_planner import CareerPlanner
from agents.resume_builder import ResumeBuilder
from agents.skill_gap_analyzer import SkillGapAnalyzer
from agents.job_matcher import JobMatcher
from agents.application_assistant import ApplicationAssistant
from skills.document_parser import parse_document
from skills.skill_extractor import extract_skills_locally, extract_skills_gemini
from skills.resume_writing import calculate_keyword_density
from mcp.mcp_client import FileSystemMCP, MockBrowserAPI

# ─── PAGE CONFIG ─────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="CareerPilot AI — Multi-Agent Placement Platform",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Load professional dark logo
def get_logo_src():
    logo_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ai_agent_dark_bg.png")
    if os.path.exists(logo_path):
        try:
            with open(logo_path, "rb") as f:
                b64 = base64.b64encode(f.read()).decode()
                return f"data:image/png;base64,{b64}"
        except Exception:
            pass
    return "https://img.magnific.com/premium-photo/friendly-looking-ai-agent-as-logo-white-background-style-raw-job-id-46affbb8a10a4e9196375b977bd1_343960-69672.jpg"

LOGO_SRC = get_logo_src()

# ─── PREMIUM CSS ─────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=Space+Grotesk:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

/* ── Reset & Base ── */
*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
    font-size: 17px;
    font-weight: 500;
    color: #e2e8f0;
}

/* ── Dark Background ── */
.stApp {
    background: radial-gradient(ellipse at 20% 50%, rgba(6,182,212,0.06) 0%, transparent 60%),
                radial-gradient(ellipse at 80% 20%, rgba(99,102,241,0.08) 0%, transparent 60%),
                linear-gradient(180deg, #040712 0%, #070d1f 50%, #040712 100%);
    min-height: 100vh;
}

/* ── Hide Streamlit Defaults ── */
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding: 0 2rem 4rem 2rem !important; max-width: 1400px !important; }

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: #0d1117; }
::-webkit-scrollbar-thumb { background: #1e3a5f; border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: #06b6d4; }

/* ── SIDEBAR ── */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #070d1f 0%, #0a1628 100%) !important;
    border-right: 1px solid rgba(6,182,212,0.15) !important;
    box-shadow: 4px 0 24px rgba(0,0,0,0.5);
    padding-top: 0 !important;
}
section[data-testid="stSidebar"] > div { padding-top: 0 !important; }

/* ── Sidebar Logo Panel ── */
.sidebar-brand {
    background: linear-gradient(135deg, rgba(6,182,212,0.12) 0%, rgba(99,102,241,0.08) 100%);
    border-bottom: 1px solid rgba(6,182,212,0.2);
    padding: 20px 16px 16px;
    text-align: center;
    position: relative;
    overflow: hidden;
}
.sidebar-brand::before {
    content: '';
    position: absolute;
    top: -50%;
    left: -50%;
    width: 200%;
    height: 200%;
    background: conic-gradient(from 0deg, transparent, rgba(6,182,212,0.05), transparent);
    animation: rotate 10s linear infinite;
}
@keyframes rotate { to { transform: rotate(360deg); } }

.sidebar-logo-img {
    width: 86px;
    height: 86px;
    border-radius: 50%;
    border: 3px solid rgba(6,182,212,0.7);
    box-shadow: 0 0 24px rgba(6,182,212,0.45), 0 0 60px rgba(6,182,212,0.15);
    object-fit: cover;
    object-position: center center;
    background: transparent;
    position: relative;
    z-index: 1;
    display: block;
    margin: 0 auto;
    overflow: hidden;
}
.sidebar-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.25rem;
    font-weight: 800;
    color: #ffffff;
    margin-top: 10px;
    letter-spacing: 0.02em;
    position: relative;
    z-index: 1;
}
.sidebar-subtitle {
    font-size: 0.8rem;
    font-weight: 700;
    color: #06b6d4;
    letter-spacing: 0.15em;
    text-transform: uppercase;
    margin-top: 4px;
    position: relative;
    z-index: 1;
}

/* ── Sidebar Section Labels ── */
.sidebar-section-label {
    font-size: 0.8rem;
    font-weight: 800;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: #64748b;
    padding: 16px 16px 6px;
    border-top: 1px solid rgba(255,255,255,0.05);
    margin-top: 4px;
}

/* ── Sidebar Status Dots ── */
.mcp-status-row {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 7px 0;
    font-size: 0.92rem;
    font-weight: 600;
    color: #94a3b8;
}
.dot {
    width: 8px; height: 8px; border-radius: 50%; flex-shrink: 0;
}
.dot-green { background:#10b981; box-shadow: 0 0 8px #10b981; animation: blink 2s ease-in-out infinite; }
.dot-yellow { background:#f59e0b; box-shadow: 0 0 8px #f59e0b; }
.dot-red    { background:#ef4444; box-shadow: 0 0 8px #ef4444; }
@keyframes blink { 0%,100%{opacity:1} 50%{opacity:0.5} }

/* ── Terminal Log Box ── */
.terminal-log {
    font-family: 'JetBrains Mono', monospace;
    background: #020508;
    border: 1px solid rgba(6,182,212,0.15);
    border-radius: 8px;
    padding: 12px 14px;
    font-size: 0.82rem;
    font-weight: 500;
    max-height: 180px;
    overflow-y: auto;
    color: #22d3ee;
    line-height: 1.7;
}

/* ── Track Badge ── */
.track-badge {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 6px 14px;
    border-radius: 20px;
    font-size: 0.88rem;
    font-weight: 700;
    margin-bottom: 10px;
}
.track-business { background: rgba(99,102,241,0.15); color: #818cf8; border: 1px solid rgba(99,102,241,0.3); }
.track-good     { background: rgba(16,185,129,0.15); color: #34d399; border: 1px solid rgba(16,185,129,0.3); }

/* ── HERO SECTION ── */
.hero-section {
    padding: 48px 0 32px;
    position: relative;
}
.hero-section::after {
    content: '';
    position: absolute;
    bottom: 0; left: 50%; transform: translateX(-50%);
    width: 60%; height: 1px;
    background: linear-gradient(90deg, transparent, rgba(6,182,212,0.4), transparent);
}
.hero-eyebrow {
    font-size: 0.72rem;
    font-weight: 800;
    letter-spacing: 0.2em;
    text-transform: uppercase;
    color: #06b6d4;
    margin-bottom: 14px;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 10px;
}
.hero-eyebrow::before, .hero-eyebrow::after {
    content: '';
    display: inline-block;
    width: 28px; height: 3px;
    background: #06b6d4;
    border-radius: 2px;
}
.hero-h1 {
    font-family: 'Space Grotesk', sans-serif;
    font-size: clamp(2.4rem, 4.5vw, 3.8rem);
    font-weight: 800;
    line-height: 1.08;
    letter-spacing: -0.02em;
    background: linear-gradient(135deg, #ffffff 0%, #cbd5e1 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin-bottom: 16px;
    text-align: center;
}
.hero-h1 span {
    background: linear-gradient(135deg, #06b6d4 0%, #818cf8 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
}
.hero-sub {
    font-size: 0.85rem;
    font-weight: 400;
    color: #64748b;
    max-width: 520px;
    line-height: 1.7;
    margin: 0 auto 12px auto;
    text-align: center;
}

/* ── Stats Row ── */
.stats-row {
    display: flex;
    gap: 36px;
    margin-top: 32px;
    flex-wrap: wrap;
    justify-content: center;
}
.stat-item { text-align: left; }
.stat-number {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 2rem;
    font-weight: 800;
    color: #ffffff;
    line-height: 1;
}
.stat-label {
    font-size: 0.85rem;
    font-weight: 700;
    color: #64748b;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    margin-top: 4px;
}
.stat-divider {
    width: 1px;
    background: rgba(255,255,255,0.08);
    align-self: stretch;
}

/* ── Upload + Input Cards ── */
.input-card {
    background: rgba(255,255,255,0.02);
    border: 1px solid rgba(255,255,255,0.06);
    border-radius: 16px;
    padding: 24px;
    transition: border-color 0.3s ease, box-shadow 0.3s ease;
    height: 100%;
    position: relative;
    overflow: hidden;
}
.input-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 2px;
    background: linear-gradient(90deg, transparent, rgba(6,182,212,0.6), transparent);
    opacity: 0;
    transition: opacity 0.3s;
}
.input-card:hover { border-color: rgba(6,182,212,0.2); box-shadow: 0 8px 32px rgba(6,182,212,0.06); }
.input-card:hover::before { opacity: 1; }
.card-icon {
    width: 48px; height: 48px;
    background: rgba(6,182,212,0.1);
    border: 1px solid rgba(6,182,212,0.2);
    border-radius: 12px;
    display: flex; align-items: center; justify-content: center;
    font-size: 1.4rem;
    margin-bottom: 16px;
}
.card-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.15rem;
    font-weight: 800;
    color: #ffffff;
    margin-bottom: 6px;
}
.card-desc { font-size: 0.92rem; font-weight: 500; color: #64748b; margin-bottom: 18px; }

/* ── Pipeline Steps ── */
.pipeline-container {
    display: flex;
    align-items: center;
    gap: 0;
    padding: 36px 0 28px;
    overflow-x: auto;
    width: 100%;
}
.pipeline-step {
    display: flex;
    flex-direction: column;
    align-items: center;
    flex: 1;
    min-width: 130px;
    position: relative;
}
.step-connector {
    position: absolute;
    top: 36px; /* Half of 72px circle */
    left: 50%;
    width: 100%;
    height: 4px;
    background: rgba(255,255,255,0.06);
    z-index: 1;
}
.step-connector.done {
    background: linear-gradient(90deg, #10b981, #06b6d4) !important;
    box-shadow: 0 0 10px rgba(16,185,129,0.3);
}
.step-connector.active {
    background: linear-gradient(90deg, #06b6d4, rgba(6,182,212,0.1)) !important;
}
.pipeline-step:last-child .step-connector {
    display: none;
}
.step-icon-wrap {
    width: 72px;
    height: 72px;
    border-radius: 50%;
    border: 3px solid rgba(6,182,212,0.3);
    background: rgba(6,182,212,0.08);
    display: flex; align-items: center; justify-content: center;
    position: relative;
    z-index: 2;
    transition: all 0.4s ease;
    color: #4b5e78;
}
.step-icon-wrap.active {
    border-color: #06b6d4;
    background: rgba(6,182,212,0.2);
    box-shadow: 0 0 24px rgba(6,182,212,0.5);
    color: #06b6d4;
}
.step-icon-wrap.done {
    border-color: #10b981;
    background: rgba(16,185,129,0.15);
    box-shadow: 0 0 16px rgba(16,185,129,0.4);
    color: #10b981;
}
.step-svg {
    width: 28px;
    height: 28px;
    stroke: currentColor;
    display: block;
}
.step-check-badge {
    position: absolute;
    bottom: -2px;
    right: -2px;
    width: 22px;
    height: 22px;
    border-radius: 50%;
    background: #10b981;
    border: 2px solid #040712;
    display: flex;
    align-items: center;
    justify-content: center;
    color: white;
    font-size: 11px;
    font-weight: 900;
    box-shadow: 0 2px 6px rgba(16,185,129,0.4);
}
.step-label {
    font-size: 0.92rem;
    font-weight: 800;
    color: #4b5e78;
    text-align: center;
    margin-top: 14px;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    max-width: 120px;
    line-height: 1.4;
}
.pipeline-step.active .step-label {
    color: #22d3ee !important;
}
.pipeline-step.done .step-label {
    color: #e2e8f0 !important;
}

/* ── CTA Button ── */
div[data-testid="stButton"] > button {
    width: 100% !important;
    background: linear-gradient(135deg, #0891b2 0%, #6366f1 100%) !important;
    color: white !important;
    font-family: 'Space Grotesk', sans-serif !important;
    font-size: 1.15rem !important;
    font-weight: 800 !important;
    border: none !important;
    border-radius: 14px !important;
    padding: 18px 36px !important;
    box-shadow: 0 4px 28px rgba(6,182,212,0.35) !important;
    transition: all 0.3s ease !important;
    letter-spacing: 0.03em !important;
    cursor: pointer !important;
}
div[data-testid="stButton"] > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 32px rgba(6,182,212,0.5) !important;
}
div[data-testid="stButton"] > button:active { transform: translateY(0) !important; }

/* ── Results Section ── */
.results-header {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.9rem;
    font-weight: 800;
    color: #ffffff;
    margin-bottom: 6px;
}
.results-sub { font-size: 1rem; font-weight: 600; color: #64748b; margin-bottom: 28px; }

/* ── Tab Bar ── */
.stTabs [data-baseweb="tab-list"] {
    gap: 4px !important;
    background: rgba(255,255,255,0.03) !important;
    border-radius: 14px !important;
    padding: 5px !important;
    border: 1px solid rgba(255,255,255,0.07) !important;
}
.stTabs [data-baseweb="tab"] {
    border-radius: 10px !important;
    padding: 11px 22px !important;
    font-size: 0.95rem !important;
    font-weight: 700 !important;
    color: #64748b !important;
    border: none !important;
    background: transparent !important;
    transition: all 0.2s !important;
}
.stTabs [data-baseweb="tab"]:hover { color: #e2e8f0 !important; }
.stTabs [aria-selected="true"] {
    background: rgba(6,182,212,0.15) !important;
    color: #06b6d4 !important;
    font-weight: 800 !important;
}
.stTabs [data-baseweb="tab-highlight"] { display: none !important; }

/* ── Result Cards ── */
.result-card {
    background: rgba(255,255,255,0.02);
    border: 1px solid rgba(255,255,255,0.06);
    border-radius: 16px;
    padding: 28px;
    margin-bottom: 16px;
    position: relative;
    overflow: hidden;
}
.result-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0; height: 2px;
    background: linear-gradient(90deg, #06b6d4, #6366f1);
}
.result-card-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.25rem;
    font-weight: 800;
    color: #ffffff;
    margin-bottom: 20px;
    display: flex;
    align-items: center;
    gap: 10px;
}

/* ── Job Match Card ── */
.job-card {
    background: rgba(255,255,255,0.02);
    border: 1px solid rgba(255,255,255,0.06);
    border-radius: 14px;
    padding: 20px 24px;
    margin-bottom: 12px;
    display: flex;
    align-items: flex-start;
    gap: 20px;
    transition: border-color 0.3s, box-shadow 0.3s;
}
.job-card:hover { border-color: rgba(6,182,212,0.2); box-shadow: 0 4px 20px rgba(6,182,212,0.06); }
.job-score-ring {
    width: 64px; height: 64px; flex-shrink: 0;
    border-radius: 50%;
    border: 3px solid;
    display: flex; align-items: center; justify-content: center;
    flex-direction: column;
}
.job-score-ring.high  { border-color: #10b981; background: rgba(16,185,129,0.08); }
.job-score-ring.mid   { border-color: #f59e0b; background: rgba(245,158,11,0.08); }
.job-score-ring.low   { border-color: #ef4444; background: rgba(239,68,68,0.08); }
.score-number {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.3rem; font-weight: 800; line-height: 1;
}
.score-pct { font-size: 0.65rem; font-weight: 700; color: #64748b; text-transform: uppercase; }
.job-info { flex: 1; }
.job-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.15rem; font-weight: 800; color: #ffffff; margin-bottom: 6px;
}
.job-meta { font-size: 0.92rem; font-weight: 600; color: #64748b; margin-bottom: 12px; display: flex; gap: 16px; flex-wrap: wrap; }
.job-rationale { font-size: 0.95rem; font-weight: 500; color: #94a3b8; line-height: 1.7; margin-bottom: 12px; }

/* ── Skill Badges ── */
.badge-row { display: flex; flex-wrap: wrap; gap: 8px; }
.badge {
    display: inline-flex; align-items: center;
    padding: 5px 14px;
    border-radius: 20px;
    font-size: 0.85rem; font-weight: 700;
}
.badge-cyan    { background: rgba(6,182,212,0.12);  color: #22d3ee; border: 1px solid rgba(6,182,212,0.25); }
.badge-purple  { background: rgba(99,102,241,0.12); color: #a5b4fc; border: 1px solid rgba(99,102,241,0.25); }
.badge-green   { background: rgba(16,185,129,0.12); color: #6ee7b7; border: 1px solid rgba(16,185,129,0.25); }
.badge-amber   { background: rgba(245,158,11,0.12); color: #fcd34d; border: 1px solid rgba(245,158,11,0.25); }
.badge-red     { background: rgba(239,68,68,0.12);  color: #fca5a5; border: 1px solid rgba(239,68,68,0.25); }

/* ── Gap Roadmap ── */
.milestone-card {
    background: rgba(255,255,255,0.015);
    border: 1px solid rgba(255,255,255,0.06);
    border-left: 3px solid #06b6d4;
    border-radius: 10px;
    padding: 16px 20px;
    margin-bottom: 12px;
}
.milestone-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.05rem; font-weight: 800; color: #06b6d4; margin-bottom: 8px;
}
.milestone-desc { font-size: 0.92rem; font-weight: 500; color: #64748b; margin-bottom: 12px; }
.milestone-task {
    font-size: 0.9rem; font-weight: 500; color: #94a3b8;
    display: flex; align-items: flex-start; gap: 10px;
    margin-bottom: 6px; line-height: 1.6;
}
.task-bullet {
    width: 18px; height: 18px; flex-shrink: 0;
    border: 2px solid rgba(6,182,212,0.5); border-radius: 4px;
    margin-top: 2px;
}

/* ── Metric Pill ── */
.metric-pill {
    background: rgba(255,255,255,0.03);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 12px;
    padding: 16px 20px;
    text-align: center;
}
.metric-value {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.7rem; font-weight: 800; color: #06b6d4; line-height: 1;
}
.metric-label { font-size: 0.82rem; font-weight: 700; color: #64748b; margin-top: 6px; text-transform: uppercase; letter-spacing: 0.08em; }

/* ── Execution Trace ── */
.trace-line {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.88rem;
    font-weight: 500;
    color: #22d3ee;
    padding: 4px 0;
    border-bottom: 1px solid rgba(255,255,255,0.04);
    line-height: 1.7;
}
.trace-container {
    background: #020508;
    border: 1px solid rgba(6,182,212,0.12);
    border-radius: 10px;
    padding: 14px 16px;
    max-height: 320px;
    overflow-y: auto;
}

/* ── Streamlit Overrides ── */
.stTextInput > div > div > input {
    background: rgba(255,255,255,0.04) !important;
    border: 1px solid rgba(255,255,255,0.08) !important;
    border-radius: 10px !important;
    color: #e2e8f0 !important;
    font-size: 1rem !important;
    font-weight: 500 !important;
    padding: 12px 16px !important;
    transition: border-color 0.2s !important;
}
.stTextInput > div > div > input:focus {
    border-color: rgba(6,182,212,0.5) !important;
    box-shadow: 0 0 0 3px rgba(6,182,212,0.08) !important;
    outline: none !important;
}
.stTextInput > label {
    font-size: 0.88rem !important;
    font-weight: 800 !important;
    color: #64748b !important;
    text-transform: uppercase !important;
    letter-spacing: 0.08em !important;
    margin-bottom: 8px !important;
}
.stSelectbox > div > div {
    background: rgba(255,255,255,0.04) !important;
    border: 1px solid rgba(255,255,255,0.08) !important;
    border-radius: 10px !important;
    color: #e2e8f0 !important;
    font-size: 1rem !important;
    font-weight: 500 !important;
}
.stSelectbox > label {
    font-size: 0.88rem !important;
    font-weight: 800 !important;
    color: #64748b !important;
    text-transform: uppercase !important;
    letter-spacing: 0.08em !important;
}
.stFileUploader {
    background: rgba(255,255,255,0.02) !important;
    border: 2px dashed rgba(6,182,212,0.2) !important;
    border-radius: 12px !important;
    transition: border-color 0.3s !important;
}
.stFileUploader:hover { border-color: rgba(6,182,212,0.4) !important; }

/* ── Toggle ── */
.stToggle { margin-top: 4px; }

/* ── Progress Bar ── */
.stProgress > div > div > div {
    background: linear-gradient(90deg, #06b6d4, #6366f1) !important;
    border-radius: 4px !important;
}
.stProgress > div > div { background: rgba(255,255,255,0.05) !important; border-radius: 4px !important; }

/* ── Expander ── */
.stExpander {
    background: rgba(255,255,255,0.02) !important;
    border: 1px solid rgba(255,255,255,0.06) !important;
    border-radius: 12px !important;
}
.stExpander summary {
    font-size: 1rem !important;
    font-weight: 700 !important;
    color: #94a3b8 !important;
}

/* ── Download Button ── */
.stDownloadButton > button {
    background: transparent !important;
    border: 1px solid rgba(6,182,212,0.3) !important;
    color: #06b6d4 !important;
    border-radius: 10px !important;
    font-size: 0.95rem !important;
    font-weight: 700 !important;
    padding: 10px 20px !important;
    transition: all 0.2s !important;
}
.stDownloadButton > button:hover {
    background: rgba(6,182,212,0.08) !important;
    border-color: #06b6d4 !important;
}

/* ── Markdown content in cards ── */
.result-card h1,.result-card h2,.result-card h3 {
    font-family: 'Space Grotesk', sans-serif;
    color: #ffffff !important;
    margin-top: 1.2em;
    margin-bottom: 0.6em;
    font-weight: 800;
}
.result-card h1 { font-size: 1.5rem !important; }
.result-card h2 { font-size: 1.25rem !important; color: #e2e8f0 !important; }
.result-card h3 { font-size: 1.1rem !important; color: #94a3b8 !important; }
.result-card p, .result-card li { font-size: 1rem; font-weight: 500; color: #94a3b8; line-height: 1.9; }
.result-card strong { color: #e2e8f0; font-weight: 700; }
.result-card code {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.9rem;
    background: rgba(6,182,212,0.1);
    border: 1px solid rgba(6,182,212,0.15);
    border-radius: 4px;
    padding: 2px 8px;
    color: #22d3ee;
}

/* ── Alert / info box ── */
.info-chip {
    display: inline-flex; align-items: center; gap: 8px;
    background: rgba(6,182,212,0.08);
    border: 1px solid rgba(6,182,212,0.2);
    border-radius: 10px;
    padding: 10px 18px;
    font-size: 0.95rem; font-weight: 600; color: #67e8f9;
    margin-top: 10px;
}

/* ── Separator ── */
.fancy-sep {
    height: 1px;
    background: linear-gradient(90deg, transparent, rgba(6,182,212,0.3), transparent);
    margin: 32px 0;
}

/* ── Sidebar inputs ── */
section[data-testid="stSidebar"] .stTextInput > div > div > input {
    background: rgba(0,0,0,0.3) !important;
    border-color: rgba(255,255,255,0.06) !important;
    font-size: 0.92rem !important;
    font-weight: 500 !important;
}
section[data-testid="stSidebar"] .stSelectbox > div > div {
    background: rgba(0,0,0,0.3) !important;
    border-color: rgba(255,255,255,0.06) !important;
    font-size: 0.92rem !important;
    font-weight: 500 !important;
}
</style>
""", unsafe_allow_html=True)


# ─── SESSION STATE ────────────────────────────────────────────────────────────
for key, default in [
    ("mcp_logs", []),
    ("workflow_logs", []),
    ("results", None),
    ("pipeline_stage", 0),
]:
    if key not in st.session_state:
        st.session_state[key] = default


def add_mcp_log(server: str, msg: str, status: str = "green"):
    ts = time.strftime("%H:%M:%S")
    icon = "●" if status == "green" else "◐" if status == "yellow" else "✕"
    st.session_state.mcp_logs.append(f"[{ts}] {icon} {server}: {msg}")


# ─── SIDEBAR ─────────────────────────────────────────────────────────────────
with st.sidebar:

    # Brand panel without logo image (so it doesn't stay fixed when scrolling down)
    st.markdown("""
    <div class="sidebar-brand" style="padding: 24px 16px;">
        <div class="sidebar-title" style="margin-top: 0;">CareerPilot AI</div>
        <div class="sidebar-subtitle">Multi-Agent Placement System</div>
    </div>
    """, unsafe_allow_html=True)

    # ── Credentials ──
    st.markdown('<div class="sidebar-section-label">🔑 API Credentials</div>', unsafe_allow_html=True)
    api_key = st.text_input("Gemini API Key", type="password",
                            placeholder="AIzaSy...",
                            help="Optional. Leave blank to run in local mock mode.")

    gemini_client = None
    if api_key:
        try:
            gemini_client = genai.Client(api_key=api_key)
            add_mcp_log("Gemini SDK", "Connected — live inference active", "green")
        except Exception as e:
            add_mcp_log("Gemini SDK", f"Error: {e}", "red")
    else:
        add_mcp_log("Gemini SDK", "No key — running in Mock/Fallback mode", "yellow")

    workspace_dir = os.path.dirname(os.path.abspath(__file__))
    fs_mcp = FileSystemMCP(workspace_path=workspace_dir)
    add_mcp_log("FileSystem MCP", "Local storage initialised", "green")
    add_mcp_log("Job Database MCP", "30 curated records loaded", "green")
    add_mcp_log("Browser Search API", "Market trend endpoint ready", "green")

    # ── Track Selection ──
    st.markdown('<div class="sidebar-section-label">🏁 Kaggle Track</div>', unsafe_allow_html=True)
    selected_track = st.selectbox(
        "Optimization Track",
        options=["Business", "Good"],
        help="Business: salary & ROI focus. Good: impact & flexibility focus."
    )

    track_cls = "track-business" if selected_track == "Business" else "track-good"
    track_icon = "💼" if selected_track == "Business" else "🌱"
    st.markdown(f"""
    <div class="track-badge {track_cls}">{track_icon} {selected_track} Track</div>
    <div style="font-size:0.75rem; color:#4b5e78; line-height:1.6; padding:0 2px;">
        {TRACKS[selected_track]['focus']}<br/>
        <strong style="color:#64748b;">Sectors:</strong> {", ".join(TRACKS[selected_track]['sectors'][:3])}…
    </div>
    """, unsafe_allow_html=True)

    # ── MCP Status ──
    st.markdown('<div class="sidebar-section-label">🔌 MCP Services</div>', unsafe_allow_html=True)
    g_dot = "dot-green" if api_key else "dot-yellow"
    st.markdown(f"""
    <div class="mcp-status-row"><span class="dot dot-green"></span>FileSystem MCP — Active</div>
    <div class="mcp-status-row"><span class="dot dot-green"></span>Job Database MCP — Active</div>
    <div class="mcp-status-row"><span class="dot {g_dot}"></span>Gemini API — {'Live' if api_key else 'Mock Mode'}</div>
    <div class="mcp-status-row"><span class="dot dot-green"></span>Browser Search API — Ready</div>
    """, unsafe_allow_html=True)

    # ── Terminal Log ──
    st.markdown('<div class="sidebar-section-label">📡 Connection Log</div>', unsafe_allow_html=True)
    log_lines = "\n".join(st.session_state.mcp_logs[-20:][::-1])
    st.markdown(f'<div class="terminal-log">{log_lines}</div>', unsafe_allow_html=True)

    st.markdown("<br/>", unsafe_allow_html=True)
    st.markdown("""
    <div style="font-size:0.78rem; font-weight:600; color:#2d4a6a; text-align:center; padding: 0 8px;">
        Powered by Google Gemini 2.5 Flash<br/>
        Orchestrator-Agent Architecture · MCP Protocol
    </div>
    """, unsafe_allow_html=True)


# ─── HERO ────────────────────────────────────────────────────────────────────
st.markdown(f"""
<div style="text-align: center; padding-top: 24px;">
    <div style="
        display: inline-flex;
        justify-content: center;
        align-items: center;
        margin-bottom: 20px;
    ">
        <div style="
            width: 220px;
            height: 220px;
            border-radius: 50%;
            overflow: hidden;
            border: 3px solid rgba(6,182,212,0.6);
            box-shadow: 0 0 40px rgba(6,182,212,0.3), 0 0 80px rgba(6,182,212,0.1);
            flex-shrink: 0;
        ">
            <img
                src="{LOGO_SRC}"
                style="
                    width: 100%;
                    height: 100%;
                    object-fit: cover;
                    object-position: center top;
                    display: block;
                "
                alt="CareerPilot AI Agent"
            />
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero-section" style="padding-top: 10px;">
    <div class="hero-eyebrow">Employment Intelligence Platform</div>
    <div class="hero-h1">Career placement,<br/><span>powered by AI agents</span></div>
    <div class="hero-sub">
        A production-grade multi-agent system that analyzes your resume,
        maps skill gaps, matches top jobs, and generates personalized
        application materials — all in one automated pipeline.
    </div>
    <div class="stats-row">
        <div class="stat-item">
            <div class="stat-number">6</div>
            <div class="stat-label">AI Agents</div>
        </div>
        <div class="stat-divider"></div>
        <div class="stat-item">
            <div class="stat-number">30+</div>
            <div class="stat-label">Job Records</div>
        </div>
        <div class="stat-divider"></div>
        <div class="stat-item">
            <div class="stat-number">2</div>
            <div class="stat-label">Career Tracks</div>
        </div>
        <div class="stat-divider"></div>
        <div class="stat-item">
            <div class="stat-number">100%</div>
            <div class="stat-label">ATS Optimized</div>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

# ─── PIPELINE VISUALIZER ─────────────────────────────────────────────────────
stage = st.session_state.pipeline_stage
stages_config = [
    ("🛡️", "Security<br/>Guardrail"),
    ("🗺️", "Career<br/>Planner"),
    ("🔍", "Skill Gap<br/>Analyzer"),
    ("💼", "Job<br/>Matcher"),
    ("📄", "Resume<br/>Builder"),
    ("✈️", "Application<br/>Assistant"),
]

steps_html = '<div class="pipeline-container">'
for i, (icon, label) in enumerate(stages_config):
    state = "done" if i < stage else ("active" if i == stage else "")
    conn  = "done" if i < stage - 1 else ("active" if i == stage - 1 else "")
    badge = '<div class="step-check-badge">&#10003;</div>' if i < stage else ""
    disp  = "&#10003;" if i < stage else icon
    # Build compact single-line HTML per step — no indentation (avoids markdown code-block triggering)
    steps_html += (
        f'<div class="pipeline-step {state}">'
        f'<div class="step-icon-wrap {state}">'
        f'<span style="font-size:1.8rem;line-height:1;">{disp}</span>'
        f'{badge}'
        f'</div>'
        f'<div class="step-label">{label}</div>'
        f'<div class="step-connector {conn}"></div>'
        f'</div>'
    )
steps_html += '</div>'
st.markdown(steps_html, unsafe_allow_html=True)

st.markdown('<div class="fancy-sep"></div>', unsafe_allow_html=True)

# ─── INPUT SECTION ───────────────────────────────────────────────────────────
col1, col2 = st.columns([1, 1], gap="large")

with col1:
    st.markdown("""
    <div class="input-card">
        <div class="card-icon">📁</div>
        <div class="card-title">Resume Upload</div>
        <div class="card-desc">Upload your resume — PDF, image, or plain text. Scanned docs are parsed via Gemini Vision.</div>
    </div>
    """, unsafe_allow_html=True)
    uploaded_file = st.file_uploader(
        "Drop your resume file here",
        type=["pdf", "png", "jpg", "jpeg", "txt"],
        label_visibility="collapsed",
        help="Supports PDF, PNG, JPG, JPEG, TXT. Max 10 MB."
    )
    if uploaded_file:
        st.markdown(f"""
        <div class="info-chip">
            ✅ &nbsp; <strong>{uploaded_file.name}</strong> — {uploaded_file.size // 1024} KB ready
        </div>
        """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div class="input-card">
        <div class="card-icon">🎯</div>
        <div class="card-title">Target Preferences</div>
        <div class="card-desc">Define your ideal role and location to tailor the pipeline output.</div>
    </div>
    """, unsafe_allow_html=True)
    target_job = st.text_input(
        "Target Job Title",
        value="Software Engineer",
        placeholder="e.g. Senior ML Engineer, Product Manager…"
    )
    target_location = st.text_input(
        "Target Location",
        value="Remote",
        placeholder="e.g. Remote, New York NY, London UK…"
    )

st.markdown("<br/>", unsafe_allow_html=True)

# ─── LAUNCH BUTTON ───────────────────────────────────────────────────────────
_, btn_col, _ = st.columns([1, 2, 1])
with btn_col:
    process_clicked = st.button("🚀 Launch CareerPilot Placement Engine", use_container_width=True)

st.markdown("<br/>", unsafe_allow_html=True)

# ─── ORCHESTRATION ENGINE ────────────────────────────────────────────────────
if process_clicked:
    if not uploaded_file:
        st.error("⚠️ Please upload a resume file to begin the pipeline.")
    else:
        st.session_state.workflow_logs = []
        st.session_state.pipeline_stage = 0
        st.session_state.results = None

        progress_placeholder = st.empty()
        status_placeholder   = st.empty()

        def log_step(agent: str, message: str, stage_num: int = None):
            ts = time.strftime("%H:%M:%S")
            st.session_state.workflow_logs.append(f"[{ts}]  {agent}  ›  {message}")
            status_placeholder.markdown(
                f"<div class='info-chip'>⚡ <strong>{agent}</strong> — {message}</div>",
                unsafe_allow_html=True
            )
            if stage_num is not None:
                st.session_state.pipeline_stage = stage_num

        try:
            file_bytes = uploaded_file.read()
            file_name  = uploaded_file.name
            mime_type  = uploaded_file.type

            # Stage 1 — Security Guardrail
            log_step("Security Guardrail", "Initializing zero-trust audit…", 0)
            progress_placeholder.progress(8)
            guardrail = SecurityGuardrail(client=gemini_client)

            log_step("Document Parser", f"Extracting content from {file_name}…")
            raw_text = parse_document(
                file_bytes=file_bytes, file_name=file_name,
                mime_type=mime_type, gemini_client=gemini_client
            )
            if raw_text.startswith("Error"):
                st.error(raw_text); st.stop()

            log_step("Security Guardrail", "Scanning for PII and prompt injection…")
            time.sleep(0.4)
            safety_report = guardrail.audit_input(raw_text)
            fs_mcp.write_security_log("sec_" + str(int(time.time())), safety_report)

            if not safety_report["is_safe"]:
                st.error("🛑 Security Exception: Prompt injection detected. Pipeline halted.")
                st.json(safety_report["security_warnings"])
                st.stop()

            log_step("Security Guardrail", "✅ Cleared — PII masked and input sanitized.", 1)
            progress_placeholder.progress(20)

            # Stage 2 — Career Planner
            log_step("Career Planner", f"Formulating '{selected_track}' track strategy for '{target_job}'…", 1)
            time.sleep(0.4)
            planner  = CareerPlanner(client=gemini_client)
            strategy = planner.formulate_strategy(
                candidate_text=safety_report["clean_text"],
                target_job=target_job, target_location=target_location,
                track_name=selected_track
            )
            log_step("Career Planner", "✅ Strategic roadmap generated.", 2)
            progress_placeholder.progress(38)

            # Stage 3 — Skill Gap Analyzer
            log_step("Skill Gap Analyzer", "Fetching market trends and extracting candidate skills…", 2)
            time.sleep(0.4)
            market_trends = MockBrowserAPI.get_market_trends(target_job)
            candidate_skills = (
                extract_skills_gemini(safety_report["clean_text"], gemini_client)
                if gemini_client else
                extract_skills_locally(safety_report["clean_text"])
            )
            analyzer     = SkillGapAnalyzer(client=gemini_client)
            gap_analysis = analyzer.analyze_gaps(
                candidate_skills=candidate_skills, target_job=target_job,
                track_name=selected_track, market_trends=market_trends
            )
            log_step("Skill Gap Analyzer", "✅ Competency gaps identified and roadmap built.", 3)
            progress_placeholder.progress(55)

            # Stage 4 — Job Matcher
            log_step("Job Matcher", "Querying MCP job database and ranking matches…", 3)
            time.sleep(0.4)
            matcher     = JobMatcher(client=gemini_client)
            job_matches = matcher.match_jobs(
                candidate_profile=candidate_skills, target_job=target_job,
                target_location=target_location, track_name=selected_track
            )
            log_step("Job Matcher", f"✅ Top {len(job_matches)} positions ranked.", 4)
            progress_placeholder.progress(70)

            # Stage 5 — Resume Builder
            log_step("Resume Builder", "Restructuring and injecting ATS keywords…", 4)
            time.sleep(0.4)
            builder          = ResumeBuilder(client=gemini_client)
            optimized_resume = builder.build_resume(
                candidate_text=safety_report["clean_text"], target_job=target_job,
                planner_instructions=strategy.get("resume_focus", "Optimize keywords"),
                skills_extracted=candidate_skills
            )
            resume_fn   = f"resume_{selected_track}_{int(time.time())}.md"
            fs_mcp.write_resume(resume_fn, optimized_resume)
            log_step("Resume Builder", f"✅ ATS resume saved: {resume_fn}", 5)
            progress_placeholder.progress(85)

            # Stage 6 — Application Assistant
            log_step("Application Assistant", "Drafting cover letter and interview Q&As…", 5)
            time.sleep(0.4)
            top_job   = job_matches[0] if job_matches else {"company": "Target Employer", "location": target_location}
            assistant = ApplicationAssistant(client=gemini_client)
            materials = assistant.generate_materials(
                candidate_name="Candidate Profile", candidate_skills=candidate_skills,
                target_job=target_job, top_job=top_job, track_name=selected_track
            )
            cl_fn = f"cover_letter_{selected_track}_{int(time.time())}.md"
            fs_mcp.write_cover_letter(cl_fn, materials.get("cover_letter", ""))
            log_step("Application Assistant", f"✅ Materials generated: {cl_fn}", 6)
            progress_placeholder.progress(100)

            status_placeholder.markdown(
                "<div class='info-chip'>🎉 &nbsp;<strong>All 6 agents completed successfully!</strong></div>",
                unsafe_allow_html=True
            )

            st.session_state.results = {
                "original_resume":  raw_text,
                "optimized_resume": optimized_resume,
                "strategy":         strategy,
                "gap_analysis":     gap_analysis,
                "job_matches":      job_matches,
                "cover_letter":     materials.get("cover_letter", ""),
                "interview_qa":     materials.get("interview_qa", []),
                "pii_mapping":      safety_report["pii_mapping"],
            }

        except Exception as err:
            st.error(f"❌ Orchestration failure: {err}")
            st.exception(err)
            st.stop()


# ─── RESULTS ─────────────────────────────────────────────────────────────────
if st.session_state.results:
    res = st.session_state.results

    def reconstruct(text: str, mapping: dict) -> str:
        for placeholder, original in mapping.items():
            text = text.replace(placeholder, original)
        return text

    st.markdown('<div class="fancy-sep"></div>', unsafe_allow_html=True)
    st.markdown("""
    <div class="results-header">📊 Placement & Optimization Outputs</div>
    <div class="results-sub">All six agents have completed their analysis. Review results across the tabs below.</div>
    """, unsafe_allow_html=True)

    # PII toggle (global)
    reveal_pii = st.toggle("🔓 Reveal Personal Information (PII)", value=False,
                           help="Restores original email and phone locally for printing only.")

    # Execution Trace
    with st.expander("⚙️  Execution Trace — Multi-Agent Communications Log"):
        st.markdown('<div class="trace-container">', unsafe_allow_html=True)
        for line in st.session_state.workflow_logs:
            st.markdown(f'<div class="trace-line">{line}</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    # ── Tabs ──
    tab1, tab2, tab3, tab4 = st.tabs([
        "📄  ATS Resume",
        "🎯  Skill Gap Roadmap",
        "💼  Matched Jobs",
        "✉️  Cover Letter & Q&A",
    ])

    # ── Tab 1: Resume ──
    with tab1:
        resume_display = res["optimized_resume"]
        if reveal_pii and res["pii_mapping"]:
            resume_display = reconstruct(resume_display, res["pii_mapping"])

        col_left, col_right = st.columns([3, 1])
        with col_left:
            st.markdown('<div class="result-card">', unsafe_allow_html=True)
            st.markdown('<div class="result-card-title">📄 ATS-Optimized Resume</div>', unsafe_allow_html=True)
            st.markdown(resume_display)
            st.markdown('</div>', unsafe_allow_html=True)
        with col_right:
            st.markdown('<div class="metric-pill"><div class="metric-value">ATS</div><div class="metric-label">Compliant Format</div></div>', unsafe_allow_html=True)
            st.markdown("<br/>", unsafe_allow_html=True)
            st.download_button(
                "⬇️  Download Resume (.md)",
                data=resume_display,
                file_name="optimized_resume.md",
                mime="text/markdown",
                use_container_width=True,
            )
            if res["pii_mapping"]:
                st.markdown("<br/>", unsafe_allow_html=True)
                st.markdown("""
                <div style="font-size:0.75rem; color:#4b5e78; background:rgba(239,68,68,0.05); border:1px solid rgba(239,68,68,0.1); border-radius:8px; padding:10px 12px;">
                🔐 <strong style="color:#94a3b8;">PII Protected</strong><br/>
                Personal data is masked. Use the toggle above to reveal for printing.
                </div>
                """, unsafe_allow_html=True)

    # ── Tab 2: Skill Gap ──
    with tab2:
        gap = res["gap_analysis"]
        m1, m2, m3 = st.columns(3)
        m1.markdown(f"""
        <div class="metric-pill">
            <div class="metric-value">{gap.get('roadmap_timeline', '—')}</div>
            <div class="metric-label">Learning Timeline</div>
        </div>""", unsafe_allow_html=True)
        tech_gaps = gap.get("technical_gaps", [])
        soft_gaps = gap.get("soft_skill_gaps", [])
        m2.markdown(f"""
        <div class="metric-pill">
            <div class="metric-value">{len(tech_gaps)}</div>
            <div class="metric-label">Tech Skill Gaps</div>
        </div>""", unsafe_allow_html=True)
        m3.markdown(f"""
        <div class="metric-pill">
            <div class="metric-value">{len(soft_gaps)}</div>
            <div class="metric-label">Soft Skill Gaps</div>
        </div>""", unsafe_allow_html=True)

        st.markdown("<br/>", unsafe_allow_html=True)

        g1, g2 = st.columns(2)
        with g1:
            st.markdown('<div class="result-card">', unsafe_allow_html=True)
            st.markdown('<div class="result-card-title">⚡ Technical Competency Gaps</div>', unsafe_allow_html=True)
            if tech_gaps:
                badges = "".join([f'<span class="badge badge-red">{g}</span>' for g in tech_gaps])
                st.markdown(f'<div class="badge-row">{badges}</div>', unsafe_allow_html=True)
            else:
                st.markdown('<span class="badge badge-green">✓ All core technical criteria met</span>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)
        with g2:
            st.markdown('<div class="result-card">', unsafe_allow_html=True)
            st.markdown('<div class="result-card-title">🤝 Leadership & Soft Skills Gaps</div>', unsafe_allow_html=True)
            if soft_gaps:
                badges = "".join([f'<span class="badge badge-amber">{g}</span>' for g in soft_gaps])
                st.markdown(f'<div class="badge-row">{badges}</div>', unsafe_allow_html=True)
            else:
                st.markdown('<span class="badge badge-green">✓ All soft skills criteria met</span>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

        st.markdown("#### 🗂️  Learning Milestones")
        for ms in gap.get("milestones", []):
            st.markdown(f"""
            <div class="milestone-card">
                <div class="milestone-title">Milestone {ms.get('milestone_number')}: {ms.get('title')}</div>
                <div class="milestone-desc">{ms.get('description', '')}</div>
            """, unsafe_allow_html=True)
            for task in ms.get("tasks", []):
                st.markdown(f"""
                <div class="milestone-task">
                    <div class="task-bullet"></div>
                    <span>{task}</span>
                </div>""", unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

        projs = gap.get("suggested_projects", [])
        if projs:
            st.markdown("#### 🛠️  Recommended Capstone Projects")
            for proj in projs:
                st.markdown(f'<div class="result-card"><div class="result-card-title">🔨 {proj.get("title","Project")}</div>', unsafe_allow_html=True)
                st.markdown(f'<p style="font-size:0.82rem;color:#94a3b8;">{proj.get("description","")}</p>', unsafe_allow_html=True)
                tech_badges = "".join([f'<span class="badge badge-cyan">{t}</span>' for t in proj.get("technologies_to_use",[])])
                st.markdown(f'<div class="badge-row" style="margin-top:10px">{tech_badges}</div></div>', unsafe_allow_html=True)

        resources = gap.get("resources", [])
        if resources:
            st.markdown("#### 📚  Learning Resources")
            st.markdown('<div class="result-card">', unsafe_allow_html=True)
            for rsc in resources:
                url = rsc.get("url_or_ref", "#")
                st.markdown(f'- **{rsc.get("name","Resource")}** `{rsc.get("type","Course")}` — [{url[:50]}]({url})', unsafe_allow_html=False)
            st.markdown('</div>', unsafe_allow_html=True)

    # ── Tab 3: Jobs ──
    with tab3:
        matches = res["job_matches"]
        if not matches:
            st.markdown('<div class="info-chip">No matching jobs in current database for this profile.</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<p style="font-size:0.82rem;color:#4b5e78;margin-bottom:16px;">{len(matches)} positions ranked by weighted match score</p>', unsafe_allow_html=True)
            for idx, job in enumerate(matches):
                score = int(str(job.get("match_score", 0)))
                ring_cls = "high" if score >= 75 else "mid" if score >= 50 else "low"
                score_color = "#10b981" if score >= 75 else "#f59e0b" if score >= 50 else "#ef4444"
                skills_html = "".join([f'<span class="badge badge-cyan">{s}</span>' for s in job.get("key_skills_requested", [])[:6]])

                st.markdown(f"""
                <div class="job-card">
                    <div class="job-score-ring {ring_cls}">
                        <div class="score-number" style="color:{score_color}">{score}</div>
                        <div class="score-pct">%</div>
                    </div>
                    <div class="job-info">
                        <div class="job-title">#{idx+1} — {job.get('title')} <span style="color:#64748b;font-weight:400">@ {job.get('company')}</span></div>
                        <div class="job-meta">
                            <span>📍 {job.get('location')}</span>
                            <span>💰 {job.get('salary_range')}</span>
                        </div>
                        <div class="job-rationale">{job.get('match_rationale','')}</div>
                        <div class="badge-row">{skills_html}</div>
                        <div style="margin-top:10px; font-size:0.75rem; color:#4b5e78;">
                            Track fit: <span style="color:#94a3b8">{job.get('track_suitability','')}</span>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)

    # ── Tab 4: Cover Letter & Q&A ──
    with tab4:
        cl_display = res["cover_letter"]
        if reveal_pii and res["pii_mapping"]:
            cl_display = reconstruct(cl_display, res["pii_mapping"])

        cl_col, qa_col = st.columns([1, 1], gap="large")

        with cl_col:
            st.markdown('<div class="result-card">', unsafe_allow_html=True)
            st.markdown('<div class="result-card-title">✉️ Tailored Cover Letter</div>', unsafe_allow_html=True)
            st.markdown(cl_display)
            st.markdown('</div>', unsafe_allow_html=True)
            st.download_button(
                "⬇️  Download Cover Letter (.md)",
                data=cl_display,
                file_name="cover_letter.md",
                mime="text/markdown",
                use_container_width=True,
            )

        with qa_col:
            st.markdown('<div class="result-card" style="padding-bottom:12px;">', unsafe_allow_html=True)
            st.markdown('<div class="result-card-title">🎤 Interview Q&A Practice</div>', unsafe_allow_html=True)
            for idx, qa in enumerate(res.get("interview_qa", [])):
                badge_cls = "badge-purple" if qa.get("type") == "Behavioral" else "badge-cyan"
                with st.expander(f"Q{idx+1}: {qa.get('question','')}"):
                    st.markdown(f'<span class="badge {badge_cls}">{qa.get("type","")}</span>', unsafe_allow_html=True)
                    st.markdown("<br/>", unsafe_allow_html=True)
                    st.markdown(qa.get("sample_answer", ""))
            st.markdown('</div>', unsafe_allow_html=True)
