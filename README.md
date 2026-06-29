# CareerPilot AI: Multi-Agent Placement Platform

CareerPilot AI is a production-ready, multi-agent AI system designed to automate career planning, optimize resumes for Applicant Tracking Systems (ATS), map skills against market demands, and generate tailored application materials. The platform integrates **Google GenAI SDK (Gemini)**, simulated **Model Context Protocol (MCP)** server APIs, and a high-fidelity **Streamlit UI**. 

This system is built as a submission for the Kaggle Career Capstone project, showcasing an advanced implementation of agentic workflows under strict safety guardrails.

---

## 1. System Architecture & Workflow

CareerPilot AI leverages a collaborative, zero-trust multi-agent design consisting of 6 specialized agents, each operating with specific system prompts, scope boundaries, and execution models.

### Multi-Agent Interaction Flow
```mermaid
graph TD
    A[User Raw Profile / PDF Upload] --> B(Security Guardrail Agent)
    B -- Sanitized & Masked Profile --> C(Career Planner Orchestrator)
    C -- Strategy & Target Directives --> D[Parallel Sub-Agents]
    
    D --> D1(Skill Gap Analyzer)
    D --> D2(Job Matcher)
    D --> D3(Resume Builder)
    
    D1 -- Learning Gaps & Roadmap --> E(Application Assistant)
    D2 -- Selected Top Matches --> E
    D3 -- Optimized ATS Resume --> E
    
    E -- Cover Letter & Interview prep --> F[Streamlit Tabs UI]
    B -- PII Restoration Key --> F
```

### The 6 Core Agents

1. **Security Guardrail Agent (Zero-Trust)**
   - **Role**: Gatekeeper and privacy preserver.
   - **Operations**: Runs a local high-performance regex engine to search, redact, and mask PII (Emails, Phones, SSN/ID) before payloads are sent to remote APIs. It then sends the redacted text to Gemini to detect prompt injection attempts, ensuring safety against jailbreaks.
   
2. **Career Planner Agent (Orchestrator)**
   - **Role**: Strategic coordinator.
   - **Operations**: Takes the target job title, location, and the selected Kaggle Track. It formulates a specific career strategy and delegates precise optimization directives to the Resume Builder, Skill Gap Analyzer, and Job Matcher.

3. **Skill Gap Analyzer Agent**
   - **Role**: Market capability compiler.
   - **Operations**: Compares the candidate's active skills against target market-standard demands. It generates lists of technical and soft skill deficits and builds a structured, timeline-based learning roadmap complete with online resources and suggested capstone project ideas.

4. **Job Matcher Agent**
   - **Role**: Employment ranking specialist.
   - **Operations**: Interfaces with the mock Job Database MCP. It uses a hybrid approach—scoring listings locally first based on skill overlap and title similarity, and then sending the top matches to Gemini for deep semantic review, scoring, and track suitability alignment.

5. **Resume Builder Agent**
   - **Role**: Document optimization expert.
   - **Operations**: Rewrites the raw resume text into ATS-friendly Markdown. It optimizes responsibilities into action-oriented bullet points, highlights target keywords, and aligns the formatting tone with the selected track.

6. **Application Assistant Agent**
   - **Role**: Placement materials publisher.
   - **Operations**: Generates a tailored Cover Letter addressed to the top matched employer and prepares 5 custom interview preparation Q&As (STAR-formatted behavioral questions and technical situational exercises).

---

## 2. Kaggle Tracks & Strategic Customization

The platform features a selector for the two primary Kaggle Capstone Tracks, customizing the agents' internal instructions, weighting systems, and copy-writing priorities:

### A. Business Track (Wage & Commercial ROI Optimization)
- **Strategic Direction**: Tailored for high-growth corporate sectors (Tech, Finance, Corporate Strategy).
- **Resume Focus**: Prioritizes numerical impact metrics (e.g., revenue growth %, cloud cost savings, team scale, pipeline speed improvements).
- **Cover Letter Focus**: Emphasizes efficiency gains, technological capabilities, competitiveness, and direct ROI contributions.
- **Job Matching Priority**: Evaluates companies based on comp ranges, career growth speed, and corporate prestige.

### B. Social Good Track (Accessibility & Community Transition)
- **Strategic Direction**: Tailored for purpose-driven careers (Healthcare, Education, Environmental Tech, Non-Profits).
- **Resume Focus**: Highlights transferable skill sets, mentorship, community involvement, public service, and collaborative execution.
- **Cover Letter Focus**: Focuses on organizational mission alignment, empathy, ethical responsibility, and community impact.
- **Job Matching Priority**: Evaluates companies based on work-life balance, hybrid/remote flexibility, public sector loan benefits, and social sustainability scores.

---

## 3. Integration of MCP Components & ADK Skills

CareerPilot AI bridges local resources and remote intelligence by simulating **Model Context Protocol (MCP)** connections:

- **Job Listings Database MCP**: Houses a curated database of 30+ highly detailed job openings spanning technology, healthcare, finance, environmental science, and public education.
- **File System Storage MCP**: Automates local persistence of all generated materials. Optimized resumes, tailored cover letters, and JSON security logs are saved directly in subfolders of the `storage/` directory.
- **Mock Browser Search API**: Simulates live internet searches to retrieve active market trends, average salary trajectories, and hot skills for the candidate's target job, feeding fresh context into the Skill Gap Analyzer.
- **Multimodal Document Parser Skill**: Seamlessly handles selected PDFs (using `pypdf`) and fallback scanned images (PNG, JPG, WebP) by loading the bytes directly into Gemini's multimodal window to extract structural details without loss.

---

## 4. Key Performance & Evaluation Metrics

Kaggle evaluation is measured along four key dimensions:

| Metric Category | Target Objective | Platform Approach |
| :--- | :--- | :--- |
| **Placement Accuracy** | > 85% skill alignment match | Hybrid scoring filters job database listings based on exact skill sets before semantic ranking. |
| **ATS Compatibility** | 100% parseable markdown | Replaces weak verbs with strong action verbs and exports clean, standard Markdown structure. |
| **Privacy Compliance** | Zero leakage of real PII | Local regex masks emails, phones, and IDs before sending any data to external LLMs. |
| **Token Efficiency** | < 10,000 tokens per execution cycle | Local skill extraction and pre-filtering job DB listings limit the context window payloads. |

---

## 5. Directory Structure

```text
capston_project/
├── config/
│   ├── __init__.py
│   └── settings.py             # Global settings, system instructions, and tracks
├── agents/
│   ├── __init__.py
│   ├── base_agent.py          # Gemini Client connector and Mock/Fallback mode
│   ├── security_guardrail.py  # Safety verification and local PII masking
│   ├── career_planner.py      # Orchestrator directing sub-agent instructions
│   ├── resume_builder.py      # ATS resume re-writer
│   ├── skill_gap_analyzer.py  # Skill mapping and roadmap generator
│   └── application_assistant.py # Cover letter and Q&A prep generator
├── skills/
│   ├── __init__.py
│   ├── document_parser.py     # Local PDF reader and Multimodal Vision OCR
│   ├── resume_writing.py      # Keyword density and action verb helpers
│   ├── skill_extractor.py     # Regex and LLM-based skill extractors
│   ├── job_ranking.py         # Local scoring algorithm weights
│   └── cover_letter_gen.py    # Cover letter validators and templates
├── mcp/
│   ├── __init__.py
│   └── mcp_client.py          # Simulated MCP clients (Database, Files, Browser)
├── storage/                    # Created automatically by File System MCP
│   ├── resumes/               # Stored markdown resumes
│   ├── cover_letters/         # Stored cover letters
│   └── security_logs/         # Stored safety JSON reports
├── app.py                     # Streamlit single-page UI
├── verify_system.py           # Integration testing harness script
└── requirements.txt           # Package dependencies list
```

---

## 6. Local Setup & Execution

### Prerequisites
Make sure you have **Python 3.9+** installed on your system.

### Installation
1. Clone the repository and navigate to the project directory:
   ```bash
   cd capston_project
   ```
2. Install the required libraries:
   ```bash
   python -m pip install -r requirements.txt
   ```

### Execution

#### 1. Run Integration Tests
Verify that all 6 agents and skills operate correctly in mock/offline mode (doesn't require a Gemini API Key):
```bash
python verify_system.py
```

#### 2. Launch the Streamlit App
Start the dashboard locally:
```bash
streamlit run app.py
```
Open [http://localhost:8501](http://localhost:8501) in your browser.

- Provide a Google Gemini API Key in the sidebar to run live, high-fidelity agentic workflows.
- Leave the key blank to evaluate the system's robust mock-logic processing.
#   C a r e e r P i l o t - A I  
 #   c a r  
 