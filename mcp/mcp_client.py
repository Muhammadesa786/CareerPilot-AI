import os
import json
import logging
from typing import List, Dict, Any, Optional

logger = logging.getLogger("mcp_client")
logging.basicConfig(level=logging.INFO)

# Mock Job Database
MOCK_JOB_LISTINGS: List[Dict[str, Any]] = [
    {
        "job_id": "job_001",
        "title": "Senior AI Software Engineer",
        "company": "NeuroTech Analytics",
        "location": "San Francisco, CA",
        "salary_range": "$180,000 - $220,000",
        "description": "Develop and deploy large language models (LLMs) for enterprise data analytics. Lead optimization pipelines and scale model inference.",
        "skills_required": ["Python", "PyTorch", "LLMs", "Docker", "Cloud Architecture"],
        "sector": "Technology",
        "track_suitability": "Business",
        "benefits": "Competitive equity, performance bonuses, premium healthcare."
    },
    {
        "job_id": "job_002",
        "title": "Machine Learning Engineer (Climate & Sustainability)",
        "company": "EarthGuard Labs",
        "location": "Seattle, WA (Remote Friendly)",
        "salary_range": "$140,000 - $165,000",
        "description": "Design ML models to analyze global climate datasets and predict deforestation patterns. Contribute to open-source environmental tools.",
        "skills_required": ["Python", "Scikit-Learn", "GIS Data", "TensorFlow", "Data Engineering"],
        "sector": "Environmental Tech",
        "track_suitability": "Good",
        "benefits": "Flexible hours, 4-day work week, annual volunteering stipend."
    },
    {
        "job_id": "job_003",
        "title": "Quantitative Trading Analyst",
        "company": "AlphaCapital Management",
        "location": "New York, NY",
        "salary_range": "$220,000 - $275,000",
        "description": "Create and optimize algorithmic trading models for high-frequency trading platforms. Analyze market microstructure datasets.",
        "skills_required": ["Python", "C++", "Quantitative Finance", "SQL", "Machine Learning"],
        "sector": "Finance",
        "track_suitability": "Business",
        "benefits": "High performance-based bonuses, premium penthouse office access."
    },
    {
        "job_id": "job_004",
        "title": "Healthcare Product Manager",
        "company": "CareConnect Systems",
        "location": "Chicago, IL",
        "salary_range": "$130,000 - $155,000",
        "description": "Drive development of user-friendly telehealth applications to bridge care gaps in underserved rural communities.",
        "skills_required": ["Product Management", "HIPAA Compliance", "Agile", "User Experience", "Healthcare"],
        "sector": "Healthcare",
        "track_suitability": "Good",
        "benefits": "Comprehensive medical/dental, remote-first option, mission-driven team."
    },
    {
        "job_id": "job_005",
        "title": "Educational Tech Architect",
        "company": "OpenLearning Solutions",
        "location": "Austin, TX (Remote)",
        "salary_range": "$145,000 - $170,000",
        "description": "Architect accessible e-learning portals and interactive curriculum modules for K-12 public schools.",
        "skills_required": ["React", "Node.js", "WCAG Accessibility", "AWS", "SQL"],
        "sector": "Education",
        "track_suitability": "Good",
        "benefits": "Generous PTO, student loan repayment support, work-life balance focus."
    },
    {
        "job_id": "job_006",
        "title": "VP of Engineering",
        "company": "HyperScale Ventures",
        "location": "Austin, TX",
        "salary_range": "$250,000 - $300,000",
        "description": "Direct and scale a fast-growing engineering team focused on building SaaS billing products. Report directly to the CEO.",
        "skills_required": ["Leadership", "SaaS", "System Design", "Cloud Infrastructure", "Agile Management"],
        "sector": "Technology",
        "track_suitability": "Business",
        "benefits": "Stock options, executive retreat access, unlimited PTO."
    },
    {
        "job_id": "job_007",
        "title": "Public Health Data Scientist",
        "company": "Municipal Health Alliance",
        "location": "Boston, MA",
        "salary_range": "$110,000 - $130,000",
        "description": "Analyze municipal disease transmission vectors and build interactive tracking dashboards for civic decision-makers.",
        "skills_required": ["R", "Python", "Tableau", "Epidemiology", "Data Visualization"],
        "sector": "Healthcare",
        "track_suitability": "Good",
        "benefits": "Public service loan forgiveness eligibility, stable pension plan."
    },
    {
        "job_id": "job_008",
        "title": "Lead Blockchain Architect",
        "company": "TokenTrust Systems",
        "location": "Miami, FL",
        "salary_range": "$200,000 - $240,000",
        "description": "Design smart contract architectures and decentralization layers for fintech institutions. Focus on high transaction speeds.",
        "skills_required": ["Solidity", "Rust", "Cryptography", "Go", "Distributed Systems"],
        "sector": "Finance",
        "track_suitability": "Business",
        "benefits": "Token allocations, remote flexibility, annual tech budgets."
    },
    {
        "job_id": "job_009",
        "title": "Non-Profit Operations Director",
        "company": "Global Shelter Project",
        "location": "Denver, CO",
        "salary_range": "$95,000 - $115,000",
        "description": "Coordinate logistics, donation distribution, and volunteer networks across multiple regional emergency shelters.",
        "skills_required": ["Logistics", "Operations Management", "Budgeting", "Volunteer Coordination", "Communication"],
        "sector": "Non-Profit Org",
        "track_suitability": "Good",
        "benefits": "Wellness stipends, full health coverage, highly collaborative workspace."
    },
    {
        "job_id": "job_010",
        "title": "DevOps Engineer",
        "company": "CloudSprint Commerce",
        "location": "Seattle, WA",
        "salary_range": "$150,000 - $180,000",
        "description": "Implement automated CI/CD pipelines, container orchestration, and multi-region high availability architectures.",
        "skills_required": ["Kubernetes", "Terraform", "AWS", "CI/CD", "Bash"],
        "sector": "Technology",
        "track_suitability": "Business",
        "benefits": "Competitive equity, training stipends, wellness programs."
    },
    {
        "job_id": "job_011",
        "title": "Renewable Grid Analyst",
        "company": "VoltWind Energy",
        "location": "Portland, OR",
        "salary_range": "$115,000 - $135,000",
        "description": "Analyze power grid integration models for wind and solar farms. Develop forecast models for power distribution optimization.",
        "skills_required": ["Python", "MATLAB", "Power Systems", "Data Analysis", "SQL"],
        "sector": "Environmental Tech",
        "track_suitability": "Good",
        "benefits": "Eco-commute benefits, green energy discounts, competitive health benefits."
    },
    {
        "job_id": "job_012",
        "title": "M&A Financial Associate",
        "company": "Summit Synergy Partners",
        "location": "New York, NY",
        "salary_range": "$160,000 - $190,000",
        "description": "Conduct valuation analysis, due diligence, and financial modeling for mid-market corporate acquisitions.",
        "skills_required": ["Financial Modeling", "Excel", "Corporate Finance", "Due Diligence", "Presentation Skills"],
        "sector": "Finance",
        "track_suitability": "Business",
        "benefits": "Subsidized gym, performance bonuses, premium office food."
    },
    {
        "job_id": "job_013",
        "title": "Special Education Technology Specialist",
        "company": "EduAccess Collaborative",
        "location": "Philadelphia, PA (Remote)",
        "salary_range": "$90,000 - $110,000",
        "description": "Configure and customize assistive technologies and specialized learning software for schools catering to neurodiverse students.",
        "skills_required": ["Assistive Tech", "Special Education", "User Customization", "Collaboration", "Training"],
        "sector": "Education",
        "track_suitability": "Good",
        "benefits": "Health/dental insurance, remote workspace setup budget, warm team culture."
    },
    {
        "job_id": "job_014",
        "title": "Senior Cybersecurity Specialist",
        "company": "SecureSphere Inc.",
        "location": "Washington, DC",
        "salary_range": "$175,000 - $210,000",
        "description": "Lead intrusion detection, penetration testing, and security posture reviews for government-adjacent enterprises.",
        "skills_required": ["Penetration Testing", "SIEM", "Linux", "Network Security", "Compliance"],
        "sector": "Technology",
        "track_suitability": "Business",
        "benefits": "Relocation assistance, strict clearance bonuses, top-tier retirement plan match."
    },
    {
        "job_id": "job_015",
        "title": "Social Enterprise Program Lead",
        "company": "Empower Ventures",
        "location": "Atlanta, GA",
        "salary_range": "$100,000 - $120,000",
        "description": "Coordinate incubator programs helping underrepresented founders start business ventures that address community needs.",
        "skills_required": ["Program Management", "Mentorship", "Community Outreach", "Fundraising", "Business Strategy"],
        "sector": "Non-Profit Org",
        "track_suitability": "Good",
        "benefits": "Flexible work setup, personal coaching sessions, strong social mission."
    },
    {
        "job_id": "job_016",
        "title": "Lead Data Engineer",
        "company": "DataStream Holdings",
        "location": "San Jose, CA",
        "salary_range": "$190,000 - $230,000",
        "description": "Design high-volume distributed data pipelines using Spark and Snowflake. Optimize query execution speeds across petabytes of logs.",
        "skills_required": ["Apache Spark", "Snowflake", "SQL", "Python", "Data Warehousing"],
        "sector": "Technology",
        "track_suitability": "Business",
        "benefits": "Unlimited PTO, ESPP program, catered gourmet lunches."
    },
    {
        "job_id": "job_017",
        "title": "Mental Health Platform Engineer",
        "company": "MindWell Technologies",
        "location": "Los Angeles, CA (Remote)",
        "salary_range": "$140,000 - $160,000",
        "description": "Implement privacy-preserving chat services and client management portals for licensed mental health therapists.",
        "skills_required": ["Python", "Django", "Cryptography", "HIPAA Compliance", "PostgreSQL"],
        "sector": "Healthcare",
        "track_suitability": "Good",
        "benefits": "Mental health stipends, remote equipment allowance, flexible working hours."
    },
    {
        "job_id": "job_018",
        "title": "Corporate Strategy Consultant",
        "company": "Apex Growth Group",
        "location": "San Francisco, CA",
        "salary_range": "$170,000 - $210,000",
        "description": "Help Fortune 500 tech companies evaluate market entry strategies, strategic partnerships, and structural reorganizations.",
        "skills_required": ["Market Research", "Financial Analysis", "PowerPoint", "Strategic Planning", "Client Relations"],
        "sector": "Corporate Management",
        "track_suitability": "Business",
        "benefits": "Premium travel points, comprehensive lifestyle allowances, executive mentoring."
    },
    {
        "job_id": "job_019",
        "title": "E-Learning Instructional Designer",
        "company": "Academy for Tomorrow",
        "location": "Remote",
        "salary_range": "$85,000 - $105,000",
        "description": "Design interactive, accessible learning paths for remote adult learning platforms. Author visual modules and assessments.",
        "skills_required": ["Instructional Design", "Articulate Storyline", "LMS", "Curriculum Design", "Writing"],
        "sector": "Education",
        "track_suitability": "Good",
        "benefits": "100% remote workspace, learning allowance, wellness resources."
    },
    {
        "job_id": "job_020",
        "title": "Chief Information Officer (CIO)",
        "company": "Apex Retail Brands",
        "location": "Dallas, TX",
        "salary_range": "$280,000 - $350,000",
        "description": "Overhaul enterprise core infrastructure across dozens of regional distribution centers. Lead a division of 200+ IT professionals.",
        "skills_required": ["IT Strategy", "Enterprise Architecture", "Executive Leadership", "Budgeting", "Vendor Management"],
        "sector": "Corporate Management",
        "track_suitability": "Business",
        "benefits": "Car allowance, executive performance bonuses, corporate equity grants."
    },
    {
        "job_id": "job_021",
        "title": "Community Clinic Administrator",
        "company": "Metro Health Clinic",
        "location": "Detroit, MI",
        "salary_range": "$90,000 - $110,000",
        "description": "Oversee daily operations, medical staffing, and budget allocations for a high-volume community healthcare center.",
        "skills_required": ["Healthcare Management", "Budgeting", "Staff Scheduling", "Community Relations", "Regulatory Compliance"],
        "sector": "Healthcare",
        "track_suitability": "Good",
        "benefits": "Excellent local health network benefits, stable public service pension."
    },
    {
        "job_id": "job_022",
        "title": "Machine Learning Engineer (Advertising)",
        "company": "AdPulse Media",
        "location": "Los Angeles, CA",
        "salary_range": "$170,000 - $200,000",
        "description": "Optimize recommendation algorithms to maximize click-through-rates (CTR) and advertising monetization policies.",
        "skills_required": ["Python", "TensorFlow", "Spark", "Recommendation Systems", "A/B Testing"],
        "sector": "Technology",
        "track_suitability": "Business",
        "benefits": "Rooftop deck office, flexible work schedules, modern device budgets."
    },
    {
        "job_id": "job_023",
        "title": "Wildlife Tech Coordinator",
        "company": "WildEarth Preservation",
        "location": "Bozeman, MT (Hybrid)",
        "salary_range": "$85,000 - $100,000",
        "description": "Install, configure, and maintain sensor systems and camera traps to track migratory wildlife populations. Manage satellite telemetry streams.",
        "skills_required": ["Python", "Embedded Systems", "Hardware Maintenance", "Data Processing", "GIS Data"],
        "sector": "Environmental Tech",
        "track_suitability": "Good",
        "benefits": "Generous outdoor gear discounts, scenic office location, environmental conservation work."
    },
    {
        "job_id": "job_024",
        "title": "Senior Portfolio Manager",
        "company": "Vanguard Peak Wealth",
        "location": "Boston, MA",
        "salary_range": "$240,000 - $290,000",
        "description": "Direct investment portfolios for ultra-high-net-worth clients, allocating assets dynamically based on quantitative indicators.",
        "skills_required": ["Portfolio Management", "Asset Allocation", "Macroeconomics", "Client Management", "Financial Strategy"],
        "sector": "Finance",
        "track_suitability": "Business",
        "benefits": "Executive wellness coaching, high margin commission, retirement matching."
    },
    {
        "job_id": "job_025",
        "title": "Water Resource Engineer",
        "company": "ClearWater Systems",
        "location": "Phoenix, AZ",
        "salary_range": "$110,000 - $130,000",
        "description": "Model water reservoir distributions and design sustainable recycling networks for high-drought municipal areas.",
        "skills_required": ["Hydraulic Modeling", "CAD", "Environmental Regulations", "Project Management", "Data Analytics"],
        "sector": "Environmental Tech",
        "track_suitability": "Good",
        "benefits": "Gym subsidies, comprehensive family health plans, professional engineering licensing support."
    },
    {
        "job_id": "job_026",
        "title": "SaaS Product Owner",
        "company": "WorkFlow Automation",
        "location": "Seattle, WA (Remote Friendly)",
        "salary_range": "$140,000 - $170,000",
        "description": "Lead product backlog refinement and feature roadmaps for a popular developer operations platform.",
        "skills_required": ["Product Management", "Agile", "Jira", "Technical Communication", "UX Design"],
        "sector": "Technology",
        "track_suitability": "Business",
        "benefits": "Remote stipend, quarterly team gatherings, training allocation."
    },
    {
        "job_id": "job_027",
        "title": "Adult Literacy Program Coordinator",
        "company": "City Library Alliance",
        "location": "Dallas, TX",
        "salary_range": "$80,000 - $95,000",
        "description": "Manage adult literacy initiatives, tutor training frameworks, and community learning workshops across municipal library branches.",
        "skills_required": ["Program Coordination", "Teaching", "Curriculum Planning", "Volunteer Recruitment", "Community Engagement"],
        "sector": "Education",
        "track_suitability": "Good",
        "benefits": "Government-level pension and wellness support, 35-hour work week."
    },
    {
        "job_id": "job_028",
        "title": "Quantitative Developer",
        "company": "Optimus Trading",
        "location": "Chicago, IL",
        "salary_range": "$210,000 - $260,000",
        "description": "Implement low-latency connection layers and parsing systems to capture real-time market data feeds.",
        "skills_required": ["C++", "Python", "Linux", "Multithreading", "Network Protocols"],
        "sector": "Finance",
        "track_suitability": "Business",
        "benefits": "Performance bonuses, premium city-center office gym and meals."
    },
    {
        "job_id": "job_029",
        "title": "Healthcare Compliance Auditor",
        "company": "National Care Integrity",
        "location": "Washington, DC",
        "salary_range": "$105,000 - $125,000",
        "description": "Perform legal compliance audits on hospitals to ensure alignment with patient data protection and medical billing guidelines.",
        "skills_required": ["Auditing", "HIPAA Compliance", "Legal Regulations", "Medical Coding", "Report Writing"],
        "sector": "Healthcare",
        "track_suitability": "Good",
        "benefits": "Flexible hybrid schedule, extensive training programs, corporate retirement plan."
    },
    {
        "job_id": "job_030",
        "title": "Corporate Sustainability Director",
        "company": "EcoGrowth Enterprises",
        "location": "San Francisco, CA",
        "salary_range": "$160,000 - $190,000",
        "description": "Develop and implement corporate Carbon Offset and ESG strategy guidelines for a global consumer product company.",
        "skills_required": ["ESG Strategy", "Carbon Accounting", "Project Management", "Stakeholder Engagement", "Public Relations"],
        "sector": "Corporate Management",
        "track_suitability": "Business",
        "benefits": "High growth potential, equity shares, sustainable travel packages."
    }
]


class JobDatabaseMCP:
    """Simulates an MCP Server providing access to a Job Listings Database."""

    @staticmethod
    def query_jobs(
        title_query: Optional[str] = None,
        location_query: Optional[str] = None,
        track_query: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Query job listings using filtering parameters.
        Returns a list of matching job listings.
        """
        logger.info(f"MCP Query: title='{title_query}', location='{location_query}', track='{track_query}'")
        
        filtered = MOCK_JOB_LISTINGS.copy()

        if track_query:
            # Filter strictly by track suitability: Business or Good
            filtered = [j for j in filtered if j["track_suitability"].lower() == track_query.lower()]

        if title_query:
            t_query = title_query.lower()
            # Score matches based on title overlap or description overlap
            filtered = [
                j for j in filtered
                if t_query in j["title"].lower() 
                or t_query in j["description"].lower()
                or any(t_query in skill.lower() for skill in j["skills_required"])
            ]

        if location_query:
            loc_query = location_query.lower()
            filtered = [
                j for j in filtered
                if loc_query in j["location"].lower()
                or "remote" in j["location"].lower() and "remote" in loc_query
            ]

        return filtered


class FileSystemMCP:
    """Simulates an MCP Server interacting with the local filesystem storage."""

    def __init__(self, workspace_path: str):
        self.storage_dir = os.path.join(workspace_path, "storage")
        os.makedirs(self.storage_dir, exist_ok=True)
        os.makedirs(os.path.join(self.storage_dir, "resumes"), exist_ok=True)
        os.makedirs(os.path.join(self.storage_dir, "cover_letters"), exist_ok=True)
        os.makedirs(os.path.join(self.storage_dir, "security_logs"), exist_ok=True)
        logger.info(f"MCP FileSystem Storage initialized at {self.storage_dir}")

    def write_resume(self, filename: str, content: str) -> str:
        """Writes optimized resume markdown to storage."""
        path = os.path.join(self.storage_dir, "resumes", filename)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        logger.info(f"MCP FileSystem Saved Resume: {path}")
        return path

    def write_cover_letter(self, filename: str, content: str) -> str:
        """Writes cover letter markdown to storage."""
        path = os.path.join(self.storage_dir, "cover_letters", filename)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        logger.info(f"MCP FileSystem Saved Cover Letter: {path}")
        return path

    def write_security_log(self, log_id: str, log_data: Dict[str, Any]) -> str:
        """Writes security scan logs as JSON files."""
        path = os.path.join(self.storage_dir, "security_logs", f"{log_id}.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(log_data, f, indent=4)
        logger.info(f"MCP FileSystem Saved Security Log: {path}")
        return path

    def read_file(self, relative_path: str) -> str:
        """Reads files from the storage folder."""
        path = os.path.join(self.storage_dir, relative_path)
        if not os.path.exists(path):
            raise FileNotFoundError(f"File not found at {path}")
        with open(path, "r", encoding="utf-8") as f:
            return f.read()


class MockBrowserAPI:
    """Simulates a Search Engine/Browser tool querying active career markets."""

    @staticmethod
    def get_market_trends(job_title: str) -> Dict[str, Any]:
        """Returns mock industry trends based on job title."""
        logger.info(f"Mock Browser API searching market trends for '{job_title}'")
        job_lower = job_title.lower()

        if "software" in job_lower or "engineer" in job_lower or "developer" in job_lower or "architect" in job_lower or "ai" in job_lower or "ml" in job_lower:
            return {
                "demand": "High",
                "salary_trend": "Increasing (+4.5% YoY)",
                "critical_skills": ["Python", "Cloud Systems", "LLM Fine-tuning", "APIs", "Generative AI Architectures"],
                "hot_locations": ["San Francisco, CA", "Seattle, WA", "Austin, TX", "Remote"]
            }
        elif "data" in job_lower or "analyst" in job_lower or "scientist" in job_lower or "quantitative" in job_lower:
            return {
                "demand": "High",
                "salary_trend": "Stable (+3.2% YoY)",
                "critical_skills": ["SQL", "Python", "Data Visualizations (Tableau/PowerBI)", "Statistical Modeling", "Big Data (Spark)"],
                "hot_locations": ["New York, NY", "Chicago, IL", "Boston, MA", "Remote"]
            }
        elif "healthcare" in job_lower or "clinic" in job_lower or "health" in job_lower:
            return {
                "demand": "Very High",
                "salary_trend": "Increasing (+5.1% YoY)",
                "critical_skills": ["HIPAA Compliance", "Healthcare systems", "Interpersonal Communication", "Data Analytics", "Electronic Health Records"],
                "hot_locations": ["Chicago, IL", "Houston, TX", "Philadelphia, PA", "Boston, MA"]
            }
        else:
            return {
                "demand": "Medium",
                "salary_trend": "Steady (+2.0% YoY)",
                "critical_skills": ["Project Management", "Communication", "Data Analysis", "Agile Methodologies", "Problem Solving"],
                "hot_locations": ["Remote", "Denver, CO", "Atlanta, GA", "Dallas, TX"]
            }
