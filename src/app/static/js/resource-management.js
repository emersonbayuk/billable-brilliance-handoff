// static/js/resource-management.js - Resource Command Center Logic

// ===========================
// MOCK DATA
// (Structured to match future API response shapes)
// ===========================

let MOCK_PROJECTS = [
  {
    id: "P001",
    project_name: "Apex Digital Transformation",
    client_name: "Apex Financial Group",
    partner_name: "Michael Torres",
    region: "AMER",
    office: "New York",
    contract_value: 2800000,
    margin_target: 35,
    actual_margin: 22,
    headcount: 8,
    duration_weeks: 24,
    weeks_remaining: 16,
    status: "Active",
    senior_mix_pct: 63
  },
  {
    id: "P002",
    project_name: "Meridian Cloud Migration",
    client_name: "Meridian Financial Group",
    partner_name: "Michael Torres",
    region: "AMER",
    office: "New York",
    contract_value: 1600000,
    margin_target: 35,
    actual_margin: 18,
    headcount: 6,
    duration_weeks: 16,
    weeks_remaining: 12,
    status: "Active",
    senior_mix_pct: 58
  },
  {
    id: "P003",
    project_name: "NovaCorp Data Platform",
    client_name: "NovaCorp Industries",
    partner_name: "Michael Torres",
    region: "AMER",
    office: "New York",
    contract_value: 2100000,
    margin_target: 35,
    actual_margin: 24,
    headcount: 10,
    duration_weeks: 20,
    weeks_remaining: 14,
    status: "Active",
    senior_mix_pct: 52
  },
  {
    id: "P004",
    project_name: "Pinnacle Retail Analytics",
    client_name: "Pinnacle Retail Corp",
    partner_name: "Sarah Mitchell",
    region: "AMER",
    office: "Chicago",
    contract_value: 1100000,
    margin_target: 35,
    actual_margin: 38,
    headcount: 5,
    duration_weeks: 12,
    weeks_remaining: 6,
    status: "Active",
    senior_mix_pct: 28
  },
  {
    id: "P005",
    project_name: "Horizon Insurance Modernization",
    client_name: "Horizon Insurance Partners",
    partner_name: "David Kim",
    region: "AMER",
    office: "Boston",
    contract_value: 3200000,
    margin_target: 35,
    actual_margin: 36,
    headcount: 14,
    duration_weeks: 32,
    weeks_remaining: 22,
    status: "Active",
    senior_mix_pct: 32
  },
  {
    id: "P006",
    project_name: "Atlas Manufacturing IoT",
    client_name: "Atlas Manufacturing Inc.",
    partner_name: "Linda Patel",
    region: "EMEA",
    office: "London",
    contract_value: 950000,
    margin_target: 35,
    actual_margin: 41,
    headcount: 4,
    duration_weeks: 10,
    weeks_remaining: 4,
    status: "Active",
    senior_mix_pct: 22
  },
  {
    id: "P007",
    project_name: "Sterling Media Data Lake",
    client_name: "Sterling Media Group",
    partner_name: "Sarah Mitchell",
    region: "AMER",
    office: "San Francisco",
    contract_value: 1800000,
    margin_target: 35,
    actual_margin: 33,
    headcount: 7,
    duration_weeks: 18,
    weeks_remaining: 10,
    status: "Active",
    senior_mix_pct: 35
  },
  {
    id: "P008",
    project_name: "Vanguard Logistics ERP",
    client_name: "Vanguard Logistics",
    partner_name: "David Kim",
    region: "AMER",
    office: "Dallas",
    contract_value: 2500000,
    margin_target: 35,
    actual_margin: 29,
    headcount: 11,
    duration_weeks: 28,
    weeks_remaining: 20,
    status: "Active",
    senior_mix_pct: 42
  },
  {
    id: "P009",
    project_name: "Crestview Banking Platform",
    client_name: "Crestview Financial",
    partner_name: "Linda Patel",
    region: "EMEA",
    office: "Frankfurt",
    contract_value: 1400000,
    margin_target: 35,
    actual_margin: 37,
    headcount: 6,
    duration_weeks: 14,
    weeks_remaining: 8,
    status: "Active",
    senior_mix_pct: 30
  },
  {
    id: "P010",
    project_name: "Zenith Pharma Compliance",
    client_name: "Zenith Pharmaceuticals",
    partner_name: "Sarah Mitchell",
    region: "AMER",
    office: "Boston",
    contract_value: 1950000,
    margin_target: 35,
    actual_margin: 31,
    headcount: 8,
    duration_weeks: 20,
    weeks_remaining: 14,
    status: "Active",
    senior_mix_pct: 38
  }
];

let MOCK_RFPS = [
  {
    id: "RFP001",
    project_title: "Cloud Infrastructure Migration",
    client_name: "Apex Financial Group",
    industry: "Financial Services",
    estimated_deal_value: 1800000,
    days_waiting: 28,
    status: "New",
    total_positions: 9,
    contractor_positions: 2,
    assigned_partner: "Michael Torres",
    required_skills: ["Cloud Architecture", "AWS", "Terraform", "Python", "Data Engineering"],
    region: "AMER"
  },
  {
    id: "RFP002",
    project_title: "AI/ML Center of Excellence",
    client_name: "Meridian Financial Group",
    industry: "Financial Services",
    estimated_deal_value: 2200000,
    days_waiting: 22,
    status: "New",
    total_positions: 12,
    contractor_positions: 3,
    assigned_partner: "Michael Torres",
    required_skills: ["Machine Learning", "MLOps", "Python", "Databricks", "NLP"],
    region: "AMER"
  },
  {
    id: "RFP003",
    project_title: "Enterprise Data Governance",
    client_name: "Sterling Media Group",
    industry: "Media & Entertainment",
    estimated_deal_value: 950000,
    days_waiting: 5,
    status: "In Review",
    total_positions: 5,
    contractor_positions: 1,
    assigned_partner: "Sarah Mitchell",
    required_skills: ["Data Governance", "Unity Catalog", "SQL", "Compliance"],
    region: "AMER"
  },
  {
    id: "RFP004",
    project_title: "Real-Time Analytics Platform",
    client_name: "Vanguard Logistics",
    industry: "Logistics & Supply Chain",
    estimated_deal_value: 1500000,
    days_waiting: 12,
    status: "In Review",
    total_positions: 7,
    contractor_positions: 2,
    assigned_partner: "David Kim",
    required_skills: ["Streaming", "Kafka", "Spark", "Delta Lake", "Python"],
    region: "AMER"
  }
];

let MOCK_STAFFING = {
  P001: {
    project: MOCK_PROJECTS[0],
    staff: [
      { id: "S001", name: "James Richardson", role: "Lead Architect", seniority: "Principal", cost_rate: 380, billing_rate: 210, margin: 12, hours_per_week: 40, flagged: true },
      { id: "S002", name: "Karen Liu", role: "Technical Lead", seniority: "Sr. Manager", cost_rate: 315, billing_rate: 175, margin: 18, hours_per_week: 40, flagged: true },
      { id: "S003", name: "Robert Chen", role: "Senior Developer", seniority: "Sr. Manager", cost_rate: 290, billing_rate: 175, margin: 15, hours_per_week: 40, flagged: true },
      { id: "S004", name: "Anita Patel", role: "Developer", seniority: "Consultant", cost_rate: 82, billing_rate: 175, margin: 42, hours_per_week: 40, flagged: false },
      { id: "S005", name: "David Okafor", role: "Data Engineer", seniority: "Consultant", cost_rate: 78, billing_rate: 175, margin: 44, hours_per_week: 40, flagged: false },
      { id: "S006", name: "Maya Santos", role: "Analyst", seniority: "Sr. Consultant", cost_rate: 105, billing_rate: 175, margin: 34, hours_per_week: 40, flagged: false },
      { id: "S007", name: "Tom Eriksson", role: "QA Lead", seniority: "Sr. Consultant", cost_rate: 110, billing_rate: 175, margin: 32, hours_per_week: 30, flagged: false },
      { id: "S008", name: "Lisa Park", role: "Project Coordinator", seniority: "Associate", cost_rate: 55, billing_rate: 175, margin: 58, hours_per_week: 20, flagged: false }
    ],
    ai_insight: "This project's margin is <strong>13 points below</strong> the 35% target. Root cause: <strong>63% of staffed hours</strong> are billed at Principal or Sr. Manager rates ($290-380/hr cost) on a fixed-price contract that assumed a balanced seniority mix. The effective billing rate per seat is only $175/hr. Replacing 2-3 senior resources with skill-matched Consultants or Sr. Consultants would recover an estimated <strong>11-14 margin points</strong>, bringing the project near its 35% target."
  },
  P002: {
    project: MOCK_PROJECTS[1],
    staff: [
      { id: "S009", name: "William Foster", role: "Cloud Architect", seniority: "Principal", cost_rate: 400, billing_rate: 167, margin: 8, hours_per_week: 40, flagged: true },
      { id: "S010", name: "Elena Vasquez", role: "Migration Lead", seniority: "Sr. Manager", cost_rate: 310, billing_rate: 167, margin: 14, hours_per_week: 40, flagged: true },
      { id: "S011", name: "Priya Kapoor", role: "Cloud Engineer", seniority: "Consultant", cost_rate: 85, billing_rate: 167, margin: 38, hours_per_week: 40, flagged: false },
      { id: "S012", name: "Marcus Chen", role: "DevOps Engineer", seniority: "Consultant", cost_rate: 78, billing_rate: 167, margin: 41, hours_per_week: 40, flagged: false },
      { id: "S013", name: "Aisha Khan", role: "Analyst", seniority: "Sr. Consultant", cost_rate: 108, billing_rate: 167, margin: 28, hours_per_week: 40, flagged: false },
      { id: "S014", name: "Noah Williams", role: "Jr. Developer", seniority: "Associate", cost_rate: 52, billing_rate: 167, margin: 62, hours_per_week: 30, flagged: false }
    ],
    ai_insight: "Margin is <strong>17 points below target</strong>. The Principal ($400/hr cost) and Sr. Manager ($310/hr cost) consume 55% of total cost but the contract's effective billing rate is only $167/hr per seat. <strong>Immediate action recommended</strong>: Replace the Principal with a Sr. Consultant who has cloud migration experience. This single swap would improve margin from 18% to approximately <strong>28%</strong>."
  },
  P003: {
    project: MOCK_PROJECTS[2],
    staff: [
      { id: "S015", name: "Rachel Foster", role: "Data Architect", seniority: "Principal", cost_rate: 360, billing_rate: 131, margin: 6, hours_per_week: 30, flagged: true },
      { id: "S016", name: "Jordan Blake", role: "Platform Lead", seniority: "Sr. Manager", cost_rate: 300, billing_rate: 131, margin: 11, hours_per_week: 40, flagged: true },
      { id: "S017", name: "Sarah Chen", role: "Data Engineer", seniority: "Sr. Consultant", cost_rate: 105, billing_rate: 131, margin: 34, hours_per_week: 40, flagged: false },
      { id: "S018", name: "James Kowalski", role: "Data Engineer", seniority: "Sr. Consultant", cost_rate: 110, billing_rate: 131, margin: 32, hours_per_week: 40, flagged: false },
      { id: "S019", name: "Wei Liu", role: "ML Engineer", seniority: "Consultant", cost_rate: 82, billing_rate: 131, margin: 46, hours_per_week: 40, flagged: false },
      { id: "S020", name: "Sophie Dubois", role: "Analytics", seniority: "Consultant", cost_rate: 78, billing_rate: 131, margin: 48, hours_per_week: 40, flagged: false },
      { id: "S021", name: "Kevin Okafor", role: "Developer", seniority: "Consultant", cost_rate: 80, billing_rate: 131, margin: 47, hours_per_week: 40, flagged: false },
      { id: "S022", name: "Yuki Tanaka", role: "QA Engineer", seniority: "Consultant", cost_rate: 75, billing_rate: 131, margin: 49, hours_per_week: 30, flagged: false },
      { id: "S023", name: "Emma Richardson", role: "BA", seniority: "Associate", cost_rate: 55, billing_rate: 131, margin: 58, hours_per_week: 30, flagged: false },
      { id: "S024", name: "Aiden O'Brien", role: "DevOps", seniority: "Consultant", cost_rate: 78, billing_rate: 131, margin: 48, hours_per_week: 40, flagged: false }
    ],
    ai_insight: "Margin is <strong>11 points below target</strong>. The Principal ($360/hr) and Sr. Manager ($300/hr) roles account for 52% of staffed hours at senior rates. With 10 headcount on a $2.1M fixed-price contract, the effective billing rate is only $131/hr. Replacing the Sr. Manager with a Sr. Consultant would lift margin to approximately <strong>31%</strong>. An additional swap of the Principal to part-time oversight would bring it to <strong>34%</strong>."
  }
};

// Swap candidate data — keyed by staff ID (supports both old mock IDs and real DB IDs)
const _SWAP_DATA = {
  // James Richardson (P001 Principal, 12% margin) → swap for Sr. Consultants/Consultants
  james_richardson: [
    { id: "C001", name: "Priya Sharma", seniority: "Sr. Consultant", skill_match: 92, cost_rate: 105, new_margin: 34, skills: ["Cloud Architecture", "AWS", "Python", "System Design"], availability: "Available now" },
    { id: "C002", name: "Marcus Chen", seniority: "Consultant", skill_match: 87, cost_rate: 78, new_margin: 41, skills: ["Cloud", "Terraform", "Kubernetes", "AWS"], availability: "Available Mar 15" },
    { id: "C003", name: "Aisha Patel", seniority: "Sr. Consultant", skill_match: 84, cost_rate: 110, new_margin: 31, skills: ["Architecture", "Azure", "Python", "DevOps"], availability: "Available now" }
  ],
  // Karen Liu (P001 Sr. Manager, 18% margin)
  karen_liu: [
    { id: "C004", name: "David Zhang", seniority: "Sr. Consultant", skill_match: 94, cost_rate: 108, new_margin: 32, skills: ["Technical Leadership", "Python", "Spark", "AWS"], availability: "Available now" },
    { id: "C005", name: "Nina Ivanova", seniority: "Consultant", skill_match: 88, cost_rate: 82, new_margin: 40, skills: ["Python", "SQL", "Spark", "Data Pipelines"], availability: "Available now" }
  ],
  // Robert Chen (P001 Sr. Manager, 15% margin)
  robert_chen: [
    { id: "C006", name: "Chris Nakamura", seniority: "Consultant", skill_match: 91, cost_rate: 80, new_margin: 42, skills: ["Python", "Java", "Microservices", "Cloud"], availability: "Available now" },
    { id: "C007", name: "Lauren O'Connell", seniority: "Sr. Consultant", skill_match: 86, cost_rate: 105, new_margin: 34, skills: ["Full Stack", "Python", "React", "APIs"], availability: "Available Mar 20" }
  ],
  // William Foster (P002 Principal, 8% margin)
  william_foster: [
    { id: "C008", name: "Raj Patel", seniority: "Sr. Consultant", skill_match: 93, cost_rate: 112, new_margin: 28, skills: ["AWS", "Azure", "Cloud Migration", "Terraform"], availability: "Available now" },
    { id: "C009", name: "Carlos Mendez", seniority: "Consultant", skill_match: 85, cost_rate: 82, new_margin: 38, skills: ["Cloud Migration", "AWS", "IaC", "Python"], availability: "Available now" }
  ],
  // Elena Vasquez (P002 Sr. Manager, 14% margin)
  elena_vasquez: [
    { id: "C010", name: "Lisa Johansson", seniority: "Sr. Consultant", skill_match: 90, cost_rate: 108, new_margin: 26, skills: ["Project Management", "Cloud", "Migration Planning"], availability: "Available now" },
    { id: "C011", name: "Tom Eriksson", seniority: "Consultant", skill_match: 82, cost_rate: 80, new_margin: 36, skills: ["Cloud", "DevOps", "CI/CD", "Terraform"], availability: "Available Mar 18" }
  ],
  // Rachel Foster (P003 Principal, 6% margin)
  rachel_foster: [
    { id: "C012", name: "Anna Kowalczyk", seniority: "Sr. Consultant", skill_match: 95, cost_rate: 108, new_margin: 28, skills: ["Data Architecture", "Spark", "Databricks", "Delta Lake"], availability: "Available now" },
    { id: "C013", name: "Maria Santos", seniority: "Sr. Consultant", skill_match: 88, cost_rate: 105, new_margin: 30, skills: ["Data Modeling", "SQL", "Databricks", "Unity Catalog"], availability: "Available now" }
  ],
  // Jordan Blake (P003 Sr. Manager, 11% margin)
  jordan_blake: [
    { id: "C014", name: "Daniel Kim", seniority: "Sr. Consultant", skill_match: 91, cost_rate: 110, new_margin: 29, skills: ["Platform Engineering", "Python", "Spark", "AWS"], availability: "Available now" },
    { id: "C015", name: "Jessica Thompson", seniority: "Consultant", skill_match: 84, cost_rate: 82, new_margin: 38, skills: ["Data Engineering", "Python", "SQL", "Airflow"], availability: "Available now" }
  ]
};

// Build MOCK_SWAP_CANDIDATES with both old mock IDs and new DB IDs
const MOCK_SWAP_CANDIDATES = {
  // Old mock IDs (for backward compatibility)
  S001: _SWAP_DATA.james_richardson, S002: _SWAP_DATA.karen_liu, S003: _SWAP_DATA.robert_chen,
  S009: _SWAP_DATA.william_foster, S010: _SWAP_DATA.elena_vasquez,
  S015: _SWAP_DATA.rachel_foster, S016: _SWAP_DATA.jordan_blake,
  // New DB IDs (staffing_id from project_staffing_cfo)
  S1001: _SWAP_DATA.james_richardson, S1002: _SWAP_DATA.karen_liu, S1003: _SWAP_DATA.robert_chen,
  S1009: _SWAP_DATA.william_foster, S1010: _SWAP_DATA.elena_vasquez,
  S1015: _SWAP_DATA.rachel_foster, S1016: _SWAP_DATA.jordan_blake,
};

const MOCK_RFP_TEAMS = {
  RFP001: {
    rfp: MOCK_RFPS[0],
    recommended_model: {
      insight: "Based on the $1.8M contract value, 16-week timeline, and required cloud/data engineering skills, the optimal team of 9 balances senior oversight with cost-effective delivery. Projected margin <strong>37.2%</strong> exceeds the 35% target. The staffing model allocates <strong>12% of hours</strong> to Principal oversight, <strong>55% to Consultant/Sr. Consultant delivery</strong>, and <strong>2 contractor specialists</strong> for AI and SQL expertise gaps, maintaining quality while preserving margins.",
      projected_margin: 37.2,
      weekly_cost: 42800,
      seniority_mix: "Balanced",
      skill_coverage: 94,
      skill_gap: "DevOps"
    },
    slots: [
      { slot: "Principal", role_title: "Engagement Director", role_description: "Provides executive oversight of the cloud migration program, manages the client relationship with Apex Financial Group's CTO office, and ensures delivery quality and margin targets are met across all workstreams.", required_skills: ["Cloud Architecture", "Program Delivery", "Executive Stakeholder Management"], candidate: { name: "Ryan Foster", match: 91, cost_rate: 215, margin: 28 }, hours: 10, filled: true },
      { slot: "Manager", role_title: "Cloud Migration Lead", role_description: "Leads day-to-day execution of the infrastructure migration, coordinates across infrastructure, security, and application teams, and owns the migration runbook and cutover planning.", required_skills: ["AWS", "Infrastructure as Code", "Migration Planning", "Team Leadership"], candidate: { name: "Elena Vasquez", match: 94, cost_rate: 140, margin: 38 }, hours: 40, filled: true },
      { slot: "Sr. Consultant", role_title: "Cloud Infrastructure Architect", role_description: "Designs the target-state AWS architecture including VPC topology, IAM policies, and hybrid connectivity. Responsible for landing zone setup and compliance with financial services regulatory requirements.", required_skills: ["AWS", "Terraform", "Network Architecture", "Security & Compliance"], candidate: { name: "Priya Sharma", match: 96, cost_rate: 105, margin: 42 }, hours: 40, filled: true },
      { slot: "Sr. Consultant", role_title: "Data Migration Engineer", role_description: "Architects and executes the migration of on-premises databases and data warehouses to cloud-native services. Builds automated data validation pipelines to ensure zero data loss during cutover.", required_skills: ["Python", "Data Pipelines", "AWS RDS/Redshift", "ETL"], candidate: { name: "Wei Liu", match: 92, cost_rate: 110, margin: 40 }, hours: 40, filled: true },
      { slot: "Sr. Consultant", role_title: "Cloud Monitoring & Observability Engineer", role_description: "Builds centralized monitoring and observability pipelines for the migrated infrastructure. Implements alerting frameworks, performance dashboards, and capacity planning models to optimize cloud spend post-migration.", required_skills: ["AWS CloudWatch", "Datadog", "Python", "Infrastructure Monitoring"], candidate: null, hours: 40, filled: false },
      { slot: "Consultant", role_title: "DevOps Engineer", role_description: "Implements CI/CD pipelines, container orchestration, and infrastructure-as-code automation for the migrated workloads. Manages deployment automation and monitoring stack.", required_skills: ["DevOps", "Kubernetes", "CI/CD", "Terraform"], candidate: { name: "Aiden O'Brien", match: 88, cost_rate: 78, margin: 48 }, hours: 40, filled: true },
      { slot: "Consultant", role_title: "Application Migration Specialist", role_description: "Refactors and migrates legacy applications to cloud-native architectures. Performs application dependency mapping and handles containerization of existing services.", required_skills: ["Python", "Docker", "Application Modernization", "AWS Lambda"], candidate: { name: "Yuki Tanaka", match: 85, cost_rate: 82, margin: 46 }, hours: 40, filled: true },
      { slot: "Contractor", role_title: "AI-Powered Migration Testing Specialist", role_description: "Develops AI-powered automated testing and validation frameworks for the migrated SQL databases. Builds intelligent query optimization pipelines and automated regression testing using machine learning models.", required_skills: ["AI", "SQL", "Python", "Database Migration"], candidate: null, hours: 30, filled: false },
      { slot: "Contractor", role_title: "AI Data Validation & QA Engineer", role_description: "Implements AI-driven data reconciliation pipelines to validate data integrity across source and target systems during migration. Builds SQL-based automated test suites to ensure zero data loss and schema compatibility.", required_skills: ["AI", "SQL", "Data Validation", "ETL Testing"], candidate: null, hours: 30, filled: false }
    ]
  },
  RFP002: {
    rfp: MOCK_RFPS[1],
    recommended_model: {
      insight: "The $2.2M AI/ML engagement requires specialized ML talent. The team of 12 prioritizes <strong>deep ML expertise</strong> at the Sr. Consultant level for cost efficiency. Allocating <strong>1 Principal (oversight) + 2 Managers (delivery leads) + 4 Sr. Consultants + 2 Consultants + 3 Contractors</strong> achieves a projected margin of <strong>34.8%</strong>, close to target. The 3 contractor slots address critical AI and SQL skill gaps that cannot be filled internally.",
      projected_margin: 34.8,
      weekly_cost: 56200,
      seniority_mix: "ML-Heavy",
      skill_coverage: 89,
      skill_gap: "NLP Specialist"
    },
    slots: [
      { slot: "Principal", role_title: "AI Program Director", role_description: "Provides strategic leadership for the AI/ML Center of Excellence, aligns ML initiatives with Meridian's business objectives, and manages executive stakeholder expectations across the investment banking and risk management divisions.", required_skills: ["AI Strategy", "Program Delivery", "Executive Stakeholder Management"], candidate: { name: "Rachel Foster", match: 88, cost_rate: 225, margin: 25 }, hours: 10, filled: true },
      { slot: "Manager", role_title: "ML Platform Lead", role_description: "Leads the design and implementation of the centralized ML platform on Databricks, including feature store, model registry, and experiment tracking infrastructure. Owns the MLOps pipeline architecture.", required_skills: ["Databricks", "MLOps", "Python", "Team Leadership"], candidate: { name: "Jordan Blake", match: 92, cost_rate: 150, margin: 34 }, hours: 40, filled: true },
      { slot: "Manager", role_title: "AI Delivery Manager", role_description: "Manages the delivery of three parallel ML workstreams (fraud detection, credit scoring, document intelligence), coordinates cross-team dependencies, and reports progress to the steering committee.", required_skills: ["Project Management", "ML Lifecycle", "Agile Delivery", "Risk Management"], candidate: { name: "Karen Liu", match: 90, cost_rate: 145, margin: 35 }, hours: 40, filled: true },
      { slot: "Sr. Consultant", role_title: "ML Engineer — Fraud Detection", role_description: "Builds and deploys real-time fraud detection models using Databricks and Spark Structured Streaming. Implements model monitoring, drift detection, and automated retraining pipelines.", required_skills: ["Machine Learning", "Python", "Spark", "Real-Time Systems"], candidate: { name: "David Zhang", match: 94, cost_rate: 108, margin: 42 }, hours: 40, filled: true },
      { slot: "Sr. Consultant", role_title: "ML Engineer — Credit Scoring", role_description: "Develops explainable credit scoring models that meet regulatory requirements. Implements model validation frameworks and bias testing pipelines per SR 11-7 and OCC guidelines.", required_skills: ["Machine Learning", "Python", "Explainable AI", "Model Validation"], candidate: { name: "Anna Kowalczyk", match: 91, cost_rate: 112, margin: 40 }, hours: 40, filled: true },
      { slot: "Sr. Consultant", role_title: "ML Feature Engineer", role_description: "Designs and builds the feature engineering pipelines that feed all ML models. Implements feature transformations, manages the feature store, and builds data quality monitoring for model training data.", required_skills: ["Databricks", "Feature Engineering", "Python", "Spark"], candidate: null, hours: 40, filled: false },
      { slot: "Sr. Consultant", role_title: "ML Infrastructure Architect", role_description: "Architects the end-to-end ML inference infrastructure including model serving endpoints, A/B testing frameworks, and decisioning APIs that integrate with Meridian's core banking platform.", required_skills: ["Model Serving", "API Design", "Databricks", "MLOps"], candidate: null, hours: 40, filled: false },
      { slot: "Consultant", role_title: "Data Engineer", role_description: "Builds ETL pipelines for ingesting and transforming training data from multiple source systems. Implements data lineage tracking and creates curated datasets for model training.", required_skills: ["Python", "Spark", "Data Engineering", "Databricks"], candidate: { name: "Sophie Dubois", match: 93, cost_rate: 82, margin: 48 }, hours: 40, filled: true },
      { slot: "Consultant", role_title: "ML Testing & Validation Analyst", role_description: "Develops comprehensive model testing suites including backtesting, stress testing, and champion-challenger evaluation frameworks. Creates model performance dashboards and reporting.", required_skills: ["Python", "Model Testing", "Statistics", "Data Visualization"], candidate: { name: "Kevin Okafor", match: 86, cost_rate: 80, margin: 49 }, hours: 40, filled: true },
      { slot: "Contractor", role_title: "NLP & AI Specialist", role_description: "Develops the document intelligence pipeline using advanced NLP techniques for automated extraction and classification of financial documents. Implements AI-powered SQL query generation and natural language interfaces for business users.", required_skills: ["AI", "SQL", "NLP", "Deep Learning"], candidate: null, hours: 40, filled: false },
      { slot: "Contractor", role_title: "AI Model Risk & Compliance Specialist", role_description: "Builds AI-driven model risk management frameworks for regulatory compliance. Implements automated SQL-based model validation pipelines, bias detection algorithms, and explainability reporting per SR 11-7 and OCC requirements.", required_skills: ["AI", "SQL", "Model Risk Management", "Regulatory Compliance"], candidate: null, hours: 35, filled: false },
      { slot: "Contractor", role_title: "AI/SQL Knowledge Systems Engineer", role_description: "Designs and implements the AI-powered knowledge retrieval system that enables natural language SQL query generation for business analysts. Builds vector search pipelines for document understanding and automated insight extraction.", required_skills: ["AI", "SQL", "Vector Search", "Knowledge Engineering"], candidate: null, hours: 35, filled: false }
    ]
  }
};


// Mock candidates for empty RFP slots (internal FTEs found via vector search)
const MOCK_SLOT_CANDIDATES = {
  RFP001: {
    4: [ // Sr. Consultant slot
      { id: "SC001", name: "Nina Ivanova", seniority: "Sr. Consultant", match: 93, cost_rate: 108, margin: 40, skills: ["Cloud", "AWS", "Python", "Data Pipelines"], availability: "Available now" },
      { id: "SC002", name: "Chris Nakamura", seniority: "Sr. Consultant", match: 89, cost_rate: 105, margin: 42, skills: ["Cloud Architecture", "Terraform", "Python", "Kubernetes"], availability: "Available now" },
      { id: "SC003", name: "Lauren O'Connell", seniority: "Sr. Consultant", match: 85, cost_rate: 110, margin: 39, skills: ["AWS", "DevOps", "Infrastructure", "Python"], availability: "Available Mar 20" }
    ]
  },
  RFP002: {
    5: [ // Sr. Consultant slot
      { id: "SC004", name: "Maria Santos", seniority: "Sr. Consultant", match: 91, cost_rate: 105, margin: 42, skills: ["Machine Learning", "Python", "MLflow", "Spark"], availability: "Available now" },
      { id: "SC005", name: "Daniel Kim", seniority: "Sr. Consultant", match: 87, cost_rate: 110, margin: 40, skills: ["ML Engineering", "Python", "Databricks", "TensorFlow"], availability: "Available now" },
      { id: "SC006", name: "Priya Sharma", seniority: "Sr. Consultant", match: 84, cost_rate: 108, margin: 41, skills: ["Data Science", "Python", "NLP", "Deep Learning"], availability: "Available Mar 15" }
    ],
    6: [ // Sr. Consultant slot
      { id: "SC007", name: "Jessica Thompson", seniority: "Sr. Consultant", match: 90, cost_rate: 108, margin: 41, skills: ["MLOps", "Databricks", "Python", "CI/CD"], availability: "Available now" },
      { id: "SC008", name: "Raj Patel", seniority: "Sr. Consultant", match: 86, cost_rate: 112, margin: 39, skills: ["ML Infrastructure", "Python", "AWS", "Docker"], availability: "Available now" },
      { id: "SC009", name: "Carlos Mendez", seniority: "Sr. Consultant", match: 82, cost_rate: 105, margin: 42, skills: ["Python", "Spark", "Data Engineering", "ML"], availability: "Available Mar 22" }
    ]
  }
};

// Mock contractor candidates (no internal match found — contractor recommended)
const MOCK_CONTRACTOR_CANDIDATES = {
  RFP001: {
    7: [ // Contractor slot — AI-Powered Migration Testing Specialist
      { id: "CT001", name: "Alex Rivera", firm: "CloudBridge Consulting", cost_rate: 145, specialization: "AI Testing & SQL Automation", margin: 22, availability: "2 weeks notice" },
      { id: "CT002", name: "Samira Osei", firm: "TechForce Partners", cost_rate: 135, specialization: "AI/ML Pipeline Validation", margin: 25, availability: "Available now" },
      { id: "CT003", name: "Brandon Wells", firm: "Apex Staffing Solutions", cost_rate: 155, specialization: "SQL Optimization & AI QA", margin: 18, availability: "1 week notice" }
    ],
    8: [ // Contractor slot — AI Data Validation & QA Engineer
      { id: "CT010", name: "Lena Petrova", firm: "DataBridge Analytics", cost_rate: 140, specialization: "AI-Driven Data Validation", margin: 23, availability: "Available now" },
      { id: "CT011", name: "Marcus Webb", firm: "QualityFirst Consulting", cost_rate: 130, specialization: "SQL Testing & Reconciliation", margin: 27, availability: "1 week notice" },
      { id: "CT012", name: "Fatima Al-Rashid", firm: "Precision Data Partners", cost_rate: 150, specialization: "AI Data QA & ETL Validation", margin: 20, availability: "Available now" }
    ]
  },
  RFP002: {
    9: [ // Contractor slot — NLP & AI Specialist
      { id: "CT004", name: "Dr. Lin Zhang", firm: "AI Talent Network", cost_rate: 160, specialization: "NLP, AI & SQL Interfaces", margin: 16, availability: "Available now" },
      { id: "CT005", name: "Kira Novak", firm: "DataPro Staffing", cost_rate: 140, specialization: "AI/ML Pipeline Engineering", margin: 22, availability: "1 week notice" },
      { id: "CT006", name: "Omar Hassan", firm: "TechBridge Partners", cost_rate: 150, specialization: "AI Infrastructure & SQL", margin: 19, availability: "2 weeks notice" }
    ],
    10: [ // Contractor slot — AI Model Risk & Compliance Specialist
      { id: "CT013", name: "Dr. Amara Okafor", firm: "RegTech Consulting", cost_rate: 155, specialization: "AI Model Risk & SQL Validation", margin: 18, availability: "Available now" },
      { id: "CT014", name: "Stefan Müller", firm: "Compliance Analytics Group", cost_rate: 145, specialization: "AI Regulatory Compliance", margin: 21, availability: "1 week notice" },
      { id: "CT015", name: "Rebecca Thornton", firm: "FinRisk Partners", cost_rate: 165, specialization: "AI Bias Detection & SQL Audit", margin: 15, availability: "2 weeks notice" }
    ],
    11: [ // Contractor slot — AI/SQL Knowledge Systems Engineer
      { id: "CT016", name: "Dr. Yuki Sato", firm: "Knowledge AI Labs", cost_rate: 158, specialization: "AI Knowledge Retrieval & SQL", margin: 17, availability: "Available now" },
      { id: "CT017", name: "Priya Nair", firm: "SearchTech Partners", cost_rate: 142, specialization: "Vector Search & AI Systems", margin: 22, availability: "Available now" },
      { id: "CT018", name: "James Okonkwo", firm: "DataIntel Consulting", cost_rate: 148, specialization: "AI/SQL Query Generation", margin: 20, availability: "1 week notice" }
    ]
  }
};


// Mock RFP documents — full text for "View Full RFP" modal
const MOCK_RFP_DOCUMENTS = {
  RFP001: {
    title: "Cloud Infrastructure Migration",
    client: "Apex Financial Group",
    rfp_number: "RFP-2026-AFG-0847",
    issue_date: "February 18, 2026",
    due_date: "March 28, 2026",
    contact: "Sarah Chen, VP of Technology — schen@apexfinancial.com",
    sections: {
      executive_summary: `
        <p>Apex Financial Group ("Apex") is seeking proposals from qualified consulting firms to plan and execute the migration of our core infrastructure from on-premises data centers to Amazon Web Services (AWS). This initiative is a cornerstone of Apex's Digital Transformation 2027 strategy, approved by the Board of Directors in Q4 2025.</p>
        <p>Our current infrastructure spans two co-located data centers (Secaucus, NJ and Dallas, TX) hosting approximately 340 application workloads, 120TB of structured data across Oracle and SQL Server databases, and 45TB of unstructured data in network-attached storage. The migration must be completed within 16 weeks while maintaining zero downtime for client-facing trading and portfolio management systems.</p>
        <p>The successful vendor will demonstrate deep expertise in financial services cloud migrations, possess relevant AWS certifications (AWS Migration Competency preferred), and provide a team capable of handling the technical complexity of migrating regulated financial workloads while maintaining SOC 2 Type II and PCI DSS compliance throughout the transition.</p>
      `,
      scope_of_work: `
        <p>The scope of this engagement encompasses the following deliverables:</p>
        <ol>
          <li><strong>Discovery & Assessment (Weeks 1-3)</strong>
            <ul>
              <li>Complete inventory of all 340+ application workloads with dependency mapping</li>
              <li>Network topology analysis and hybrid connectivity design</li>
              <li>Database assessment with migration complexity scoring (6R classification)</li>
              <li>Total Cost of Ownership analysis comparing current state vs. target AWS architecture</li>
              <li>Risk assessment and mitigation plan for regulated workloads</li>
            </ul>
          </li>
          <li><strong>Architecture & Planning (Weeks 3-5)</strong>
            <ul>
              <li>Target-state AWS architecture design including VPC topology, IAM policies, and security controls</li>
              <li>Landing zone configuration using AWS Control Tower with financial services guardrails</li>
              <li>Migration factory setup: tooling selection (AWS MGN, DMS, DataSync), automation frameworks, and testing harness</li>
              <li>Detailed migration runbook with application-level sequencing and rollback procedures</li>
              <li>Compliance mapping: SOC 2, PCI DSS, and SEC 17a-4 controls in the target environment</li>
            </ul>
          </li>
          <li><strong>Migration Execution (Weeks 5-13)</strong>
            <ul>
              <li>Wave-based migration of application workloads (5 waves, prioritized by business criticality)</li>
              <li>Database migration with automated data validation and reconciliation</li>
              <li>Network cutover with zero-downtime DNS and load balancer failover</li>
              <li>Performance validation against established SLA baselines for each workload</li>
              <li>Security penetration testing of the target environment post-migration</li>
            </ul>
          </li>
          <li><strong>Optimization & Handover (Weeks 13-16)</strong>
            <ul>
              <li>Cost optimization review: right-sizing, reserved instances, savings plans</li>
              <li>Operational runbook and incident response procedures for cloud operations</li>
              <li>Knowledge transfer sessions (minimum 40 hours) for Apex's internal IT team</li>
              <li>30-day hypercare support plan with defined SLAs</li>
            </ul>
          </li>
        </ol>
      `,
      timeline: `
        <p>The engagement is structured in four phases over 16 weeks:</p>
        <table style="width:100%;border-collapse:collapse;margin:12px 0;">
          <tr style="border-bottom:1px solid rgba(0,0,0,0.06);">
            <td style="padding:8px;font-weight:600;">Phase 1: Discovery</td>
            <td style="padding:8px;">Weeks 1-3</td>
            <td style="padding:8px;">Assessment, dependency mapping, TCO analysis</td>
          </tr>
          <tr style="border-bottom:1px solid rgba(0,0,0,0.06);">
            <td style="padding:8px;font-weight:600;">Phase 2: Architecture</td>
            <td style="padding:8px;">Weeks 3-5</td>
            <td style="padding:8px;">Target design, landing zone, migration factory</td>
          </tr>
          <tr style="border-bottom:1px solid rgba(0,0,0,0.06);">
            <td style="padding:8px;font-weight:600;">Phase 3: Execution</td>
            <td style="padding:8px;">Weeks 5-13</td>
            <td style="padding:8px;">5-wave migration, validation, security testing</td>
          </tr>
          <tr>
            <td style="padding:8px;font-weight:600;">Phase 4: Optimize</td>
            <td style="padding:8px;">Weeks 13-16</td>
            <td style="padding:8px;">Cost optimization, knowledge transfer, hypercare</td>
          </tr>
        </table>
        <p><strong>Hard deadline:</strong> All production workloads must be operational in AWS by June 30, 2026. The Secaucus data center lease expires July 31, 2026, and the Board has committed to not renewing.</p>
      `,
      technical_requirements: `
        <p>The following technical requirements are mandatory:</p>
        <ul>
          <li><strong>Compute:</strong> Target architecture must support auto-scaling across 3 AWS Availability Zones in us-east-1, with disaster recovery in us-west-2. Current peak compute: 2,400 vCPUs.</li>
          <li><strong>Data:</strong> Migration of 120TB structured data (Oracle 19c, SQL Server 2019) and 45TB unstructured data. Maximum acceptable data loss: zero (RPO=0 for Tier 1 applications).</li>
          <li><strong>Networking:</strong> Hybrid connectivity via AWS Direct Connect (2x10Gbps) during migration; full cloud-native post-migration. Latency to NYSE must remain under 5ms.</li>
          <li><strong>Security:</strong> All data encrypted at rest (AES-256) and in transit (TLS 1.3). AWS PrivateLink for all inter-service communication. No public endpoints for any financial workload.</li>
          <li><strong>Compliance:</strong> Architecture must satisfy SOC 2 Type II, PCI DSS v4.0, SEC Rule 17a-4 (immutable audit logs), and FINRA 4370 (business continuity). Evidence of compliance must be provided within 30 days of migration completion.</li>
          <li><strong>Monitoring:</strong> Centralized observability stack with real-time alerting. 99.99% uptime SLA for Tier 1 applications (trading, portfolio management, client portal).</li>
        </ul>
      `,
      team_requirements: `
        <p>Apex requires the following team composition from the selected vendor:</p>
        <ul>
          <li><strong>Engagement Director (Principal level):</strong> Minimum 15 years experience, 5+ financial services cloud migrations. AWS Solutions Architect Professional certification required.</li>
          <li><strong>Cloud Migration Lead (Manager level):</strong> Minimum 10 years experience with at least 3 large-scale AWS migrations (100+ workloads). Must have hands-on experience with AWS Migration Hub and Application Discovery Service.</li>
          <li><strong>Cloud Infrastructure Architects (2x Sr. Consultant):</strong> Deep expertise in AWS networking, security, and infrastructure-as-code. Terraform or CloudFormation proficiency required. Financial services experience strongly preferred.</li>
          <li><strong>Data Migration Engineers (1-2x Sr. Consultant/Consultant):</strong> Experience with Oracle-to-RDS/Aurora and SQL Server-to-RDS migrations. AWS DMS and Schema Conversion Tool expertise required.</li>
          <li><strong>DevOps Engineers (1-2x Consultant):</strong> CI/CD pipeline development, container orchestration (EKS/ECS), infrastructure automation. Experience with immutable infrastructure patterns.</li>
          <li><strong>All team members</strong> must be able to obtain background checks and security clearances consistent with financial services industry standards.</li>
        </ul>
      `,
      evaluation_criteria: `
        <p>Proposals will be evaluated on the following weighted criteria:</p>
        <table style="width:100%;border-collapse:collapse;margin:12px 0;">
          <tr style="border-bottom:1px solid rgba(0,0,0,0.06);font-weight:600;">
            <td style="padding:8px;">Criteria</td>
            <td style="padding:8px;">Weight</td>
            <td style="padding:8px;">Description</td>
          </tr>
          <tr style="border-bottom:1px solid rgba(0,0,0,0.06);">
            <td style="padding:8px;">Technical Approach</td>
            <td style="padding:8px;">40%</td>
            <td style="padding:8px;">Quality of migration methodology, risk mitigation, and architecture design</td>
          </tr>
          <tr style="border-bottom:1px solid rgba(0,0,0,0.06);">
            <td style="padding:8px;">Team Experience</td>
            <td style="padding:8px;">25%</td>
            <td style="padding:8px;">Relevant financial services cloud migration experience of proposed team</td>
          </tr>
          <tr style="border-bottom:1px solid rgba(0,0,0,0.06);">
            <td style="padding:8px;">Cost</td>
            <td style="padding:8px;">20%</td>
            <td style="padding:8px;">Total engagement cost, rate card transparency, and value for investment</td>
          </tr>
          <tr>
            <td style="padding:8px;">Timeline & Risk</td>
            <td style="padding:8px;">15%</td>
            <td style="padding:8px;">Realistic timeline, risk identification quality, and rollback strategy</td>
          </tr>
        </table>
        <p>A technical presentation and Q&A session will be scheduled with shortlisted vendors (top 3) during the week of April 7, 2026.</p>
      `,
      commercial_terms: `
        <p>The following commercial parameters apply to this engagement:</p>
        <ul>
          <li><strong>Budget Range:</strong> $1.5M - $2.0M for the full 16-week engagement (inclusive of all travel, tools, and expenses)</li>
          <li><strong>Pricing Model:</strong> Fixed-price preferred for Phases 1-2; Time & Materials acceptable for Phases 3-4 with weekly burn rate caps</li>
          <li><strong>Payment Milestones:</strong> 20% at contract signing, 30% at Phase 2 completion (architecture approved), 30% at Phase 3 completion (all workloads migrated), 20% at Phase 4 completion (hypercare sign-off)</li>
          <li><strong>Penalty Clauses:</strong> 2% of total contract value per week of delay beyond the June 30 deadline, capped at 10%</li>
          <li><strong>IP & Data:</strong> All migration artifacts, runbooks, and automation scripts become Apex intellectual property upon delivery</li>
          <li><strong>Insurance:</strong> Vendor must carry minimum $5M professional liability and $10M cyber liability insurance</li>
        </ul>
      `,
      submission_instructions: `
        <p>Proposals must be submitted electronically to <strong>procurement@apexfinancial.com</strong> with subject line <em>"RFP-2026-AFG-0847 Response — [Vendor Name]"</em> no later than <strong>March 28, 2026 at 5:00 PM ET</strong>.</p>
        <p>Required submission materials:</p>
        <ol>
          <li>Executive Summary (max 2 pages)</li>
          <li>Technical Approach & Methodology (max 15 pages)</li>
          <li>Proposed Team — resumes, certifications, and role assignments</li>
          <li>Project Plan with Gantt chart and key milestones</li>
          <li>Pricing Proposal — detailed rate card and cost breakdown by phase</li>
          <li>Three (3) references from financial services clients for similar-scale migrations</li>
          <li>Proof of AWS Migration Competency or equivalent partnership tier</li>
        </ol>
        <p>Questions regarding this RFP must be submitted in writing to <strong>Sarah Chen (schen@apexfinancial.com)</strong> by March 7, 2026. Responses to all questions will be distributed to all invited vendors by March 12, 2026.</p>
      `
    }
  },
  RFP002: {
    title: "AI/ML Center of Excellence",
    client: "Meridian Financial Group",
    rfp_number: "RFP-2026-MFG-1203",
    issue_date: "February 24, 2026",
    due_date: "April 4, 2026",
    contact: "James Morrison, Chief Data Officer — jmorrison@meridianfg.com",
    sections: {
      executive_summary: `
        <p>Meridian Financial Group ("Meridian") is seeking proposals from qualified consulting firms to design, build, and operationalize an enterprise AI/ML Center of Excellence (CoE). This initiative supports Meridian's strategic objective to embed artificial intelligence across our core business lines — investment banking, commercial lending, wealth management, and risk management — by Q4 2026.</p>
        <p>Meridian currently operates fragmented ML capabilities across business units, with approximately 15 models in production (primarily rule-based credit scoring and basic fraud detection). These models lack centralized governance, consistent monitoring, and scalable infrastructure. The AI/ML CoE will consolidate these efforts onto a unified Databricks-based platform, introduce modern MLOps practices, and deliver three high-priority use cases within the engagement timeline.</p>
        <p>The total engagement is scoped at $2.2M over 20 weeks, with the option to extend for an additional 12 weeks for the deployment of secondary use cases. The selected vendor will work alongside Meridian's 8-person internal data science team and report to the Chief Data Officer.</p>
      `,
      scope_of_work: `
        <p>The engagement encompasses three parallel workstreams plus foundational platform build:</p>
        <ol>
          <li><strong>Workstream 0: ML Platform Foundation (Weeks 1-8)</strong>
            <ul>
              <li>Deploy and configure Databricks Unity Catalog for ML asset governance</li>
              <li>Implement MLflow-based experiment tracking, model registry, and model serving infrastructure</li>
              <li>Build a centralized feature store with automated feature engineering pipelines</li>
              <li>Establish MLOps CI/CD pipelines: automated training, validation, staging, and production deployment</li>
              <li>Configure model monitoring: data drift detection, performance degradation alerts, and automated retraining triggers</li>
              <li>Implement role-based access controls and audit logging per regulatory requirements</li>
            </ul>
          </li>
          <li><strong>Workstream 1: Real-Time Fraud Detection (Weeks 4-16)</strong>
            <ul>
              <li>Build real-time transaction scoring model using Spark Structured Streaming</li>
              <li>Integrate with Meridian's core banking transaction stream (50K+ transactions/day)</li>
              <li>Implement explainability layer (SHAP values) for investigator review</li>
              <li>Deploy A/B testing framework to compare against existing rule-based system</li>
              <li>Target: 30% improvement in fraud detection rate with &lt;50ms inference latency</li>
            </ul>
          </li>
          <li><strong>Workstream 2: Next-Generation Credit Scoring (Weeks 6-18)</strong>
            <ul>
              <li>Develop explainable ML credit scoring models to supplement existing FICO-based underwriting</li>
              <li>Implement regulatory compliance framework: SR 11-7 model risk management, fair lending testing, and adverse action explainability</li>
              <li>Build champion-challenger evaluation framework with statistical significance testing</li>
              <li>Create model documentation package for OCC examination readiness</li>
              <li>Target: 15% reduction in credit losses while maintaining current approval rates</li>
            </ul>
          </li>
          <li><strong>Workstream 3: Document Intelligence (Weeks 8-20)</strong>
            <ul>
              <li>Build NLP pipeline for automated extraction and classification of financial documents (loan applications, prospectuses, regulatory filings)</li>
              <li>Implement named entity recognition for key financial terms, counterparties, and obligations</li>
              <li>Create a searchable knowledge base with AI-powered SQL query generation for business users</li>
              <li>Deploy document summarization capabilities for analyst workflows</li>
              <li>Target: 60% reduction in manual document review time</li>
            </ul>
          </li>
        </ol>
      `,
      timeline: `
        <p>The 20-week engagement follows an overlapping workstream model:</p>
        <table style="width:100%;border-collapse:collapse;margin:12px 0;">
          <tr style="border-bottom:1px solid rgba(0,0,0,0.06);">
            <td style="padding:8px;font-weight:600;">WS0: Platform</td>
            <td style="padding:8px;">Weeks 1-8</td>
            <td style="padding:8px;">Databricks setup, MLflow, feature store, MLOps pipelines</td>
          </tr>
          <tr style="border-bottom:1px solid rgba(0,0,0,0.06);">
            <td style="padding:8px;font-weight:600;">WS1: Fraud Detection</td>
            <td style="padding:8px;">Weeks 4-16</td>
            <td style="padding:8px;">Real-time scoring, streaming integration, A/B testing</td>
          </tr>
          <tr style="border-bottom:1px solid rgba(0,0,0,0.06);">
            <td style="padding:8px;font-weight:600;">WS2: Credit Scoring</td>
            <td style="padding:8px;">Weeks 6-18</td>
            <td style="padding:8px;">Explainable ML models, regulatory compliance, validation</td>
          </tr>
          <tr>
            <td style="padding:8px;font-weight:600;">WS3: Document Intelligence</td>
            <td style="padding:8px;">Weeks 8-20</td>
            <td style="padding:8px;">NLP pipeline, knowledge base, AI query interface</td>
          </tr>
        </table>
        <p><strong>Key milestones:</strong> Platform MVP (Week 6), Fraud model in staging (Week 12), Credit model validation complete (Week 16), All three models in production (Week 20).</p>
      `,
      technical_requirements: `
        <p>The following technical requirements are mandatory:</p>
        <ul>
          <li><strong>Platform:</strong> All ML infrastructure must be built on Databricks (Unity Catalog, MLflow, Model Serving). Meridian has an existing Databricks workspace on AWS with 200 DBU/month allocation.</li>
          <li><strong>Languages & Frameworks:</strong> Python (primary), with PySpark for distributed processing. Models must be serializable via MLflow. No proprietary frameworks that create vendor lock-in.</li>
          <li><strong>Real-Time:</strong> Fraud detection inference must achieve &lt;50ms p99 latency on Model Serving endpoints. Must support 500 concurrent requests.</li>
          <li><strong>Explainability:</strong> All models must provide feature-level explanations (SHAP, LIME, or equivalent). Credit scoring models must generate adverse action reasons per ECOA requirements.</li>
          <li><strong>Data Governance:</strong> Unity Catalog must enforce column-level access controls. All training data must be versioned. Model lineage must be traceable from raw data through feature engineering to deployed model.</li>
          <li><strong>Security:</strong> No training data may leave Meridian's AWS VPC. Models must be scanned for data leakage before deployment. All API endpoints must authenticate via OAuth 2.0.</li>
          <li><strong>NLP:</strong> Document intelligence must support PDF, DOCX, and scanned image formats. OCR accuracy must exceed 98% for standard financial documents. Must handle documents up to 200 pages.</li>
        </ul>
      `,
      team_requirements: `
        <p>Meridian requires the following team composition:</p>
        <ul>
          <li><strong>AI Program Director (Principal level):</strong> 15+ years experience, 5+ enterprise AI/ML program deliveries. Must have financial services experience and be comfortable presenting to the Board.</li>
          <li><strong>ML Platform Lead (Manager level):</strong> 10+ years experience in ML engineering, 3+ Databricks implementations. Databricks Certified Machine Learning Professional preferred.</li>
          <li><strong>AI Delivery Manager (Manager level):</strong> 8+ years project management experience with ML/AI programs. PMP or CSM certification preferred.</li>
          <li><strong>ML Engineers (3-4x Sr. Consultant):</strong> Deep expertise in Python, Spark, and production ML systems. At least one team member must have NLP specialization. Financial services model risk management experience strongly preferred.</li>
          <li><strong>Data Engineers (1-2x Consultant):</strong> Databricks, Spark, and feature engineering expertise. Experience building production data pipelines.</li>
          <li><strong>NLP/AI Specialist (1x Contractor acceptable):</strong> Deep expertise in transformer models, document understanding, and SQL-based knowledge retrieval. PhD or equivalent research experience preferred.</li>
        </ul>
      `,
      evaluation_criteria: `
        <p>Proposals will be evaluated on the following weighted criteria:</p>
        <table style="width:100%;border-collapse:collapse;margin:12px 0;">
          <tr style="border-bottom:1px solid rgba(0,0,0,0.06);font-weight:600;">
            <td style="padding:8px;">Criteria</td>
            <td style="padding:8px;">Weight</td>
            <td style="padding:8px;">Description</td>
          </tr>
          <tr style="border-bottom:1px solid rgba(0,0,0,0.06);">
            <td style="padding:8px;">Technical Approach</td>
            <td style="padding:8px;">35%</td>
            <td style="padding:8px;">ML architecture design, MLOps maturity, and platform strategy</td>
          </tr>
          <tr style="border-bottom:1px solid rgba(0,0,0,0.06);">
            <td style="padding:8px;">Team Expertise</td>
            <td style="padding:8px;">30%</td>
            <td style="padding:8px;">ML engineering depth, financial services domain knowledge, Databricks expertise</td>
          </tr>
          <tr style="border-bottom:1px solid rgba(0,0,0,0.06);">
            <td style="padding:8px;">Use Case Delivery</td>
            <td style="padding:8px;">20%</td>
            <td style="padding:8px;">Realism of achieving three use case deliverables within timeline</td>
          </tr>
          <tr>
            <td style="padding:8px;">Cost & Value</td>
            <td style="padding:8px;">15%</td>
            <td style="padding:8px;">Total cost, knowledge transfer quality, and long-term enablement plan</td>
          </tr>
        </table>
        <p>Finalist presentations (top 2-3 vendors) will include a 90-minute technical deep dive with Meridian's data science team and a 30-minute executive summary for the CDO and CTO.</p>
      `,
      commercial_terms: `
        <p>The following commercial parameters apply:</p>
        <ul>
          <li><strong>Budget Range:</strong> $2.0M - $2.4M for the 20-week engagement. Extension option for secondary use cases at pre-negotiated rates.</li>
          <li><strong>Pricing Model:</strong> Time & Materials with weekly rate caps and monthly true-up. Vendor must provide a not-to-exceed total.</li>
          <li><strong>Payment Schedule:</strong> Monthly invoicing based on actuals, net 30. 10% holdback released at final acceptance (all three models in production with monitoring).</li>
          <li><strong>Success Bonuses:</strong> 5% bonus for each use case that exceeds its target metric (fraud detection rate, credit loss reduction, document review time reduction) by 20% or more.</li>
          <li><strong>Intellectual Property:</strong> All models, pipelines, and documentation are Meridian's property. Vendor retains rights to general methodologies and frameworks.</li>
          <li><strong>Knowledge Transfer:</strong> Minimum 60 hours of structured training for Meridian's internal team. Internal team must be capable of operating all three models independently by Week 20.</li>
        </ul>
      `,
      submission_instructions: `
        <p>Proposals must be submitted electronically to <strong>ai-procurement@meridianfg.com</strong> with subject line <em>"RFP-2026-MFG-1203 Response — [Vendor Name]"</em> no later than <strong>April 4, 2026 at 5:00 PM ET</strong>.</p>
        <p>Required submission materials:</p>
        <ol>
          <li>Executive Summary (max 3 pages)</li>
          <li>Technical Approach — platform architecture, MLOps design, and per-workstream methodology (max 20 pages)</li>
          <li>Proposed Team — resumes, Databricks/ML certifications, and role assignments with allocation %</li>
          <li>Project Plan with workstream Gantt chart, dependencies, and risk register</li>
          <li>Pricing Proposal — detailed rate card, weekly burn estimates by phase, and not-to-exceed total</li>
          <li>Two (2) case studies of comparable AI/ML platform implementations in financial services</li>
          <li>Sample model documentation package demonstrating regulatory compliance approach</li>
        </ol>
        <p>A pre-proposal conference call is scheduled for <strong>March 5, 2026 at 2:00 PM ET</strong>. RSVP to James Morrison (jmorrison@meridianfg.com) by March 3. All questions must be submitted in writing by March 10; consolidated answers will be distributed by March 14.</p>
      `
    }
  }
};

// Mock AI-generated explanations for swap candidates
// In production: Multi-Agent Supervisor → Genie Space (structured) + Knowledge Assistant (unstructured)
const MOCK_AI_EXPLANATIONS = {
  C001: {
    candidateName: "Priya Sharma",
    summary: "Priya is a strong fit for this role based on her deep cloud architecture experience and a project history that closely mirrors the current engagement's requirements.",
    reasoning: [
      "<strong>Skill Alignment:</strong> Priya holds AWS Solutions Architect Professional and Terraform Associate certifications, directly matching 4 of the 5 required skills on this SOW. Her 6 years of cloud architecture experience exceeds the role requirement of 4+ years.",
      "<strong>Project History Match:</strong> Priya delivered a $1.4M cloud infrastructure modernization for Northern Trust (16 weeks, 2024) with a similar tech stack — AWS, Terraform, Python microservices. That project achieved 98% uptime SLA compliance and came in 8% under budget.",
      "<strong>Seniority Optimization:</strong> As a Sr. Consultant ($105/hr cost) replacing a Principal ($380/hr), this swap preserves delivery quality while recovering <strong>22 margin points</strong> on this seat. Her past project performance ratings (4.7/5.0 avg) demonstrate she can operate at a higher-than-seniority level.",
      "<strong>Cultural Fit:</strong> Priya has worked with 3 other current team members (Anita Patel, David Okafor, Maya Santos) on prior engagements, reducing team onboarding friction."
    ],
    sources: [
      { type: "sow", label: "Project SOW — Digital Platform Modernization", icon: "fa-file-contract" },
      { type: "resume", label: "Employee Profile — Priya Sharma", icon: "fa-id-badge" },
      { type: "history", label: "Project History — Northern Trust Cloud Modernization", icon: "fa-folder-open" },
      { type: "performance", label: "Performance Reviews — FY2024-2025", icon: "fa-chart-line" }
    ]
  },
  C002: {
    candidateName: "Marcus Chen",
    summary: "Marcus brings strong cloud and infrastructure-as-code skills at a Consultant rate, offering the highest margin improvement potential among candidates.",
    reasoning: [
      "<strong>Skill Alignment:</strong> Marcus specializes in Terraform and Kubernetes with 4 years of hands-on AWS experience. His skill profile covers 3 of 5 SOW requirements with demonstrated proficiency.",
      "<strong>Project History Match:</strong> Marcus completed a $900K cloud migration for Pacific Mutual (12 weeks, 2024) involving containerized workload migration — a pattern directly applicable to this engagement's Phase 2 deliverables.",
      "<strong>Cost Efficiency:</strong> At $78/hr cost rate (Consultant level), Marcus offers the best margin improvement of all candidates — moving this seat from 12% to 41% margin. The $302/hr savings per seat is significant on a fixed-price contract.",
      "<strong>Availability:</strong> Marcus becomes available Mar 15, which aligns with the project's Phase 2 kickoff. He can shadow during the final 2 weeks of Phase 1 for seamless transition."
    ],
    sources: [
      { type: "sow", label: "Project SOW — Digital Platform Modernization", icon: "fa-file-contract" },
      { type: "resume", label: "Employee Profile — Marcus Chen", icon: "fa-id-badge" },
      { type: "history", label: "Project History — Pacific Mutual Cloud Migration", icon: "fa-folder-open" }
    ]
  },
  C003: {
    candidateName: "Aisha Patel",
    summary: "Aisha offers a well-rounded architecture skill set with Azure cross-cloud experience that adds strategic value to the engagement.",
    reasoning: [
      "<strong>Skill Alignment:</strong> Aisha has 5 years in cloud architecture spanning both AWS and Azure, with Python and DevOps automation expertise. Her multi-cloud background is valuable given the client's hybrid strategy mentioned in the SOW.",
      "<strong>Project History Match:</strong> Aisha led the architecture track on a $1.6M multi-cloud integration for Fidelity Investments (20 weeks, 2023), managing a similar team size and complexity level.",
      "<strong>Strategic Value:</strong> The client's SOW mentions future Azure integration in Phase 3. Aisha's dual-cloud expertise positions the team for scope expansion without additional resource changes.",
      "<strong>Delivery Record:</strong> 4.5/5.0 average performance rating across 8 engagements. Zero escalations in the past 18 months."
    ],
    sources: [
      { type: "sow", label: "Project SOW — Digital Platform Modernization", icon: "fa-file-contract" },
      { type: "resume", label: "Employee Profile — Aisha Patel", icon: "fa-id-badge" },
      { type: "history", label: "Project History — Fidelity Multi-Cloud Integration", icon: "fa-folder-open" }
    ]
  },
  C004: {
    candidateName: "David Zhang",
    summary: "David's technical leadership background and deep Spark expertise make him a near-perfect match for the Technical Lead role on this engagement.",
    reasoning: [
      "<strong>Skill Alignment:</strong> David has 7 years of Python/Spark development with 3 years in a technical lead capacity. His profile matches 4 of 4 listed requirements for this role on the SOW.",
      "<strong>Project History Match:</strong> David served as Tech Lead on a $1.2M data platform build for Goldman Sachs (18 weeks, 2024), where he managed a 6-person team delivering Spark-based ETL pipelines — the same core deliverable on this engagement.",
      "<strong>Leadership at Lower Cost:</strong> As a Sr. Consultant ($108/hr) with proven leadership experience, David delivers Technical Lead capability at 66% of the current Sr. Manager cost ($315/hr), recovering 14 margin points."
    ],
    sources: [
      { type: "sow", label: "Project SOW — Digital Platform Modernization", icon: "fa-file-contract" },
      { type: "resume", label: "Employee Profile — David Zhang", icon: "fa-id-badge" },
      { type: "history", label: "Project History — Goldman Sachs Data Platform", icon: "fa-folder-open" }
    ]
  },
  C005: {
    candidateName: "Nina Ivanova",
    summary: "Nina is a high-performing Consultant with data pipeline expertise that directly maps to this engagement's core deliverables.",
    reasoning: [
      "<strong>Skill Alignment:</strong> Nina specializes in Python, SQL, and Spark with a focus on data pipeline development — the primary workstream for this role on the SOW.",
      "<strong>Project History Match:</strong> Nina built production data pipelines on 3 engagements in the past 18 months, including a $700K Spark migration for BNY Mellon that shares architectural patterns with this project.",
      "<strong>Cost Efficiency:</strong> At Consultant level ($82/hr), Nina offers a 22-point margin improvement on this seat while maintaining delivery quality (4.6/5.0 avg rating)."
    ],
    sources: [
      { type: "sow", label: "Project SOW — Digital Platform Modernization", icon: "fa-file-contract" },
      { type: "resume", label: "Employee Profile — Nina Ivanova", icon: "fa-id-badge" },
      { type: "history", label: "Project History — BNY Mellon Spark Migration", icon: "fa-folder-open" }
    ]
  },
  C006: {
    candidateName: "Chris Nakamura",
    summary: "Chris brings strong full-stack development skills with cloud-native microservices experience, closely matching this role's requirements.",
    reasoning: [
      "<strong>Skill Alignment:</strong> Chris has 5 years of Python and Java development with a specialization in cloud-native microservices — the exact architecture pattern called for in the project SOW.",
      "<strong>Project History Match:</strong> Chris delivered the microservices layer on a $1.1M platform modernization for JPMorgan Chase (14 weeks, 2024), working within a similar team structure and technology stack.",
      "<strong>Team Dynamics:</strong> Chris has collaborated with 2 current team members on prior engagements, and his career advisor specifically noted his adaptability to mid-engagement team transitions."
    ],
    sources: [
      { type: "sow", label: "Project SOW — Digital Platform Modernization", icon: "fa-file-contract" },
      { type: "resume", label: "Employee Profile — Chris Nakamura", icon: "fa-id-badge" },
      { type: "history", label: "Project History — JPMorgan Microservices Platform", icon: "fa-folder-open" }
    ]
  },
  C008: {
    candidateName: "Raj Patel",
    summary: "Raj's multi-cloud migration expertise and hands-on Terraform skills make him an excellent fit to lead the cloud architecture track.",
    reasoning: [
      "<strong>Skill Alignment:</strong> Raj holds certifications in both AWS and Azure with 6 years of cloud migration experience. His Terraform proficiency directly addresses the IaC requirements in the project SOW.",
      "<strong>Project History Match:</strong> Raj architected a $2.1M hybrid cloud migration for Morgan Stanley (22 weeks, 2024), managing cross-team coordination and infrastructure automation at a scale comparable to this engagement.",
      "<strong>Margin Impact:</strong> As a Sr. Consultant ($112/hr) replacing a Principal ($400/hr), this swap recovers 20 margin points while retaining senior-level cloud architecture capability."
    ],
    sources: [
      { type: "sow", label: "Project SOW — Enterprise Cloud Migration", icon: "fa-file-contract" },
      { type: "resume", label: "Employee Profile — Raj Patel", icon: "fa-id-badge" },
      { type: "history", label: "Project History — Morgan Stanley Cloud Migration", icon: "fa-folder-open" }
    ]
  },
  C010: {
    candidateName: "Lisa Johansson",
    summary: "Lisa's project management and cloud migration planning experience directly maps to the Migration Lead role requirements.",
    reasoning: [
      "<strong>Skill Alignment:</strong> Lisa has 5 years of cloud project management and migration planning experience with PMP certification. Her profile matches the SOW's requirement for structured migration governance.",
      "<strong>Project History Match:</strong> Lisa managed the migration workstream on a $1.5M cloud transformation for Citibank (16 weeks, 2023), delivering on time and under budget with a team of 8.",
      "<strong>Cost Optimization:</strong> At Sr. Consultant rate ($108/hr) vs Sr. Manager ($310/hr), this swap saves $202/hr while maintaining delivery management capability."
    ],
    sources: [
      { type: "sow", label: "Project SOW — Enterprise Cloud Migration", icon: "fa-file-contract" },
      { type: "resume", label: "Employee Profile — Lisa Johansson", icon: "fa-id-badge" },
      { type: "history", label: "Project History — Citibank Cloud Transformation", icon: "fa-folder-open" }
    ]
  },
  C012: {
    candidateName: "Anna Kowalczyk",
    summary: "Anna is the top-ranked candidate with a 95% skill match, bringing deep Databricks and data architecture expertise to this engagement.",
    reasoning: [
      "<strong>Skill Alignment:</strong> Anna has 7 years of data architecture experience with specialized expertise in Spark, Databricks, and Delta Lake — the exact technology stack specified in the project SOW.",
      "<strong>Project History Match:</strong> Anna designed the data architecture for a $1.8M data lakehouse implementation at Barclays (20 weeks, 2024), achieving a 95% data quality score and establishing governance patterns reused across 4 subsequent engagements.",
      "<strong>Seniority Optimization:</strong> As a Sr. Consultant ($108/hr) replacing a Principal ($360/hr), this swap reduces seat cost by 70% while adding specialized Databricks expertise that the current Principal does not have."
    ],
    sources: [
      { type: "sow", label: "Project SOW — Data Lakehouse Platform", icon: "fa-file-contract" },
      { type: "resume", label: "Employee Profile — Anna Kowalczyk", icon: "fa-id-badge" },
      { type: "history", label: "Project History — Barclays Data Lakehouse", icon: "fa-folder-open" },
      { type: "performance", label: "Databricks Certification Records", icon: "fa-certificate" }
    ]
  },
  C014: {
    candidateName: "Daniel Kim",
    summary: "Daniel's platform engineering background and Python/Spark proficiency make him well-suited to take over the Platform Lead responsibilities.",
    reasoning: [
      "<strong>Skill Alignment:</strong> Daniel has 6 years of platform engineering with deep Python, Spark, and AWS expertise — covering all core requirements for this role.",
      "<strong>Project History Match:</strong> Daniel built and operated a data platform for Wells Fargo (18 weeks, 2024), managing infrastructure, CI/CD, and team workflows similar to this engagement's platform track.",
      "<strong>Leadership Capability:</strong> Despite being a Sr. Consultant, Daniel has led 3 platform workstreams independently, demonstrating the leadership skills needed for this role at a significantly lower cost point."
    ],
    sources: [
      { type: "sow", label: "Project SOW — Data Lakehouse Platform", icon: "fa-file-contract" },
      { type: "resume", label: "Employee Profile — Daniel Kim", icon: "fa-id-badge" },
      { type: "history", label: "Project History — Wells Fargo Data Platform", icon: "fa-folder-open" }
    ]
  }
};

// Mock chat responses for the AI assistant
const MOCK_CHAT_RESPONSES = [
  "Based on the project SOW and the candidate's profile, I can provide additional context. The current engagement requires strong hands-on delivery in {skill_area}. The candidate's resume shows {experience_years} years of direct experience in this area, with {project_count} completed engagements in the same domain. Their most recent project at {client} achieved a {metric} — which is above the firm's benchmark.",
  "Looking at the structured data from our HR systems (via Genie Space), {candidate_name} has a utilization rate of {util}% over the past 12 months and an average project rating of {rating}/5.0. From the unstructured data (Knowledge Assistant), their peer reviews consistently highlight {strength} as a key differentiator. The career advisor notes from Q4 also mention their interest in {interest_area} engagements.",
  "I've cross-referenced the project staffing history with the current SOW requirements. {candidate_name} has worked on {overlap_count} projects with overlapping skill requirements in the past 24 months. The most relevant is the {project_name} engagement, where they held a similar role and delivered {deliverable}. This pattern suggests they can ramp up in under 2 weeks rather than the typical 4-week onboarding period.",
  "From a margin optimization perspective, the data shows that consultants at {candidate_name}'s seniority level typically deliver at {efficiency}% efficiency on similar engagements. Factoring in the cost differential (${cost_diff}/hr savings) and the projected 16-week timeline, this swap would recover approximately ${total_savings} in margin over the remaining engagement."
];

// ===========================
// STATE
// ===========================
let currentView = 'overview'; // 'overview' | 'project' | 'rfp'
let aiChatOpen = false;
let aiChatMessages = [];   // { role: 'user'|'assistant', text: string }
let aiChatContext = null;   // { projectId, staffId, candidateId } - context for follow-up
let currentProjectId = null;
let currentRfpId = null;
let swapsPerformed = {};  // { staffId: candidateId }
let expandedSwapStaffId = null;
let selectedTeamSlots = {}; // { slotIndex: true }

// Pending changes state
let submittedProjects = {};  // { projectId: { swaps, projectedMargin, originalMargin, swapCount, swapDetails } }
let submittedRFPs = {};      // { rfpId: { filledSlots, totalPositions, projectedMargin, slotDetails } }

// Slot selections for RFP team building: { slotIndex: candidateObj }
let slotSelections = {};
let expandedSlotIndex = null;

// Filters
let filterRegion = 'All';
let filterPartner = 'All';
let filterHealth = 'All';


// ===========================
// UTILITY FUNCTIONS
// ===========================

function formatCurrency(value) {
  if (value >= 1000000) return `$${(value / 1000000).toFixed(1)}M`;
  if (value >= 1000) return `$${(value / 1000).toFixed(0)}K`;
  return `$${value}`;
}

function formatRate(value) {
  return `$${value}/hr`;
}

function getHealthColor(actual, target) {
  const gap = target - actual;
  if (gap > 5) return 'red';
  if (gap > 0) return 'amber';
  return 'green';
}

function getUrgencyClass(days) {
  if (days > 20) return 'urgent';
  if (days > 10) return 'warning';
  return 'normal';
}

function getMarginClass(margin) {
  if (margin < 20) return 'low';
  if (margin < 30) return 'mid';
  return 'good';
}


// ===========================
// RENDER: OVERVIEW (LEVEL 1)
// ===========================

function renderOverview() {
  currentView = 'overview';
  const container = document.getElementById('rcc-main');

  // Filter projects
  let filteredProjects = MOCK_PROJECTS.filter(p => {
    if (filterRegion !== 'All' && p.region !== filterRegion) return false;
    if (filterPartner !== 'All' && p.partner_name !== filterPartner) return false;
    if (filterHealth === 'Pending Changes') return !!submittedProjects[p.id];
    if (filterHealth === 'Below Target' && p.actual_margin >= p.margin_target) return false;
    if (filterHealth === 'On Track' && p.actual_margin < p.margin_target) return false;
    return true;
  });

  // Filter RFPs
  let filteredRFPs = MOCK_RFPS.filter(r => {
    if (filterRegion !== 'All' && r.region !== filterRegion) return false;
    if (filterPartner !== 'All' && r.assigned_partner !== filterPartner) return false;
    if (filterHealth === 'Pending Changes') return !!submittedRFPs[r.id];
    return true;
  });

  const projectsContent = filteredProjects.length > 0
    ? filteredProjects.map(p => renderProjectCard(p)).join('')
    : `<div class="rcc-empty-state">
        <span class="empty-icon"><i class="fas fa-folder-open"></i></span>
        <div class="empty-title">No projects match filters</div>
        <p class="empty-text">Try adjusting the region, partner, or health filters above.</p>
      </div>`;

  const rfpsContent = filteredRFPs.length > 0
    ? filteredRFPs.map(r => renderRFPCard(r)).join('')
    : `<div class="rcc-empty-state">
        <span class="empty-icon"><i class="fas fa-file-alt"></i></span>
        <div class="empty-title">No unstaffed opportunities match filters</div>
        <p class="empty-text">All RFPs may be assigned to other partners or regions.</p>
      </div>`;

  container.innerHTML = `
    <!-- Sold Projects -->
    <div class="rcc-section-header">
      <h2 class="rcc-section-title">Sold Projects</h2>
      <span class="rcc-section-count">${filteredProjects.length}</span>
      <div class="rcc-section-line"></div>
    </div>
    <div class="rcc-card-grid" id="projects-grid">
      ${projectsContent}
    </div>

    <!-- Pipeline Proposals -->
    <div class="rcc-section-header">
      <h2 class="rcc-section-title">Pipeline Proposals</h2>
      <span class="rcc-section-count">${filteredRFPs.length}</span>
      <div class="rcc-section-line"></div>
    </div>
    <div class="rcc-card-grid" id="rfps-grid">
      ${rfpsContent}
    </div>
  `;
}

function renderProjectCard(p) {
  const pending = submittedProjects[p.id];
  const healthColor = getHealthColor(p.actual_margin, p.margin_target);
  const marginPct = Math.min((p.actual_margin / 50) * 100, 100);
  const targetPct = (p.margin_target / 50) * 100;

  // If pending changes exist, compute the proposed health color and margin bar
  const proposedHealthColor = pending ? getHealthColor(pending.projectedMargin, p.margin_target) : null;
  const proposedMarginPct = pending ? Math.min((pending.projectedMargin / 50) * 100, 100) : 0;

  const pendingBadge = pending ? `
    <div class="rcc-pending-badge">
      <i class="fas fa-clock"></i> ${pending.swapCount} Change${pending.swapCount > 1 ? 's' : ''} Pending
    </div>` : '';

  const marginSection = pending ? `
      <div class="rcc-margin-section rcc-margin-pending">
        <div class="rcc-margin-label">
          <span>Current Margin</span>
          <span class="rcc-margin-value ${healthColor}" style="opacity:0.5;text-decoration:line-through;">${Math.round(p.actual_margin)}%</span>
        </div>
        <div class="rcc-margin-bar" style="opacity:0.35;">
          <div class="rcc-margin-fill ${healthColor}" style="width:${marginPct}%"></div>
          <div class="rcc-margin-target-line" style="left:${targetPct}%"></div>
        </div>
        <div class="rcc-margin-label" style="margin-top:6px;">
          <span style="color:var(--db-accent-green);font-weight:600;">Proposed Margin</span>
          <span class="rcc-margin-value ${proposedHealthColor}">${pending.projectedMargin}%</span>
        </div>
        <div class="rcc-margin-bar">
          <div class="rcc-margin-fill ${proposedHealthColor}" style="width:${proposedMarginPct}%"></div>
          <div class="rcc-margin-target-line" style="left:${targetPct}%"></div>
        </div>
        <div class="rcc-margin-delta ${proposedHealthColor}">
          <i class="fas fa-arrow-up"></i> +${pending.projectedMargin - p.actual_margin}pp improvement
        </div>
      </div>` : `
      <div class="rcc-margin-section">
        <div class="rcc-margin-label">
          <span>Margin</span>
          <div>
            <span class="rcc-margin-value ${healthColor}">${Math.round(p.actual_margin)}%</span>
            <span class="rcc-margin-target"> / ${p.margin_target}%</span>
          </div>
        </div>
        <div class="rcc-margin-bar">
          <div class="rcc-margin-fill ${healthColor}" style="width:${marginPct}%"></div>
          <div class="rcc-margin-target-line" style="left:${targetPct}%"></div>
        </div>
      </div>`;

  const statusIndicator = pending ? `
        <div style="display:flex;flex-direction:column;align-items:flex-end;gap:4px;">
          <div class="rcc-health-dot pending" aria-hidden="true"></div>
          <span class="rcc-health-indicator pending">
            <i class="fas fa-hourglass-half"></i> Pending
          </span>
        </div>` : `
        <div style="display:flex;flex-direction:column;align-items:flex-end;gap:4px;">
          <div class="rcc-health-dot ${healthColor}" aria-hidden="true"></div>
          <span class="rcc-health-indicator ${healthColor}">
            <i class="fas ${healthColor === 'red' ? 'fa-arrow-down' : healthColor === 'amber' ? 'fa-minus' : 'fa-arrow-up'}"></i>
            ${healthColor === 'red' ? 'Below' : healthColor === 'amber' ? 'Near' : 'On Track'}
          </span>
        </div>`;

  return `
    <div class="rcc-project-card ${pending ? 'pending-changes' : ''} health-${healthColor}">
      ${pendingBadge}
      <div class="rcc-card-top">
        <div>
          <h3 class="rcc-card-title" title="${p.project_name}">${p.project_name}</h3>
          <p class="rcc-card-client">${p.client_name}</p>
          <p class="rcc-card-partner"><i class="fas fa-user-tie" style="margin-right:4px;font-size:0.65rem;"></i>${p.partner_name}</p>
        </div>
        ${statusIndicator}
      </div>

      ${marginSection}

      <div class="rcc-card-metrics">
        <div class="rcc-card-metric">
          <span class="label">Headcount</span>
          <span class="value">${p.headcount}</span>
        </div>
        <div class="rcc-card-metric">
          <span class="label">Remaining</span>
          <span class="value">${p.weeks_remaining} wks</span>
        </div>
        <div class="rcc-card-metric">
          <span class="label">Contract</span>
          <span class="value">${formatCurrency(p.contract_value)}</span>
        </div>
        <div class="rcc-card-metric">
          <span class="label">Sr. Mix</span>
          <span class="value" style="color:${p.senior_mix_pct > 45 ? 'var(--db-accent-red)' : p.senior_mix_pct > 35 ? 'var(--db-accent-orange)' : 'var(--db-accent-green)'}">${p.senior_mix_pct}%</span>
        </div>
      </div>

      <div class="rcc-card-action">
        <button class="rcc-btn-manage" onclick="openProjectDrillDown('${p.id}')" aria-label="Manage project ${p.project_name}">
          <i class="fas fa-sliders-h"></i> ${pending ? 'Review Changes' : 'Manage Project'}
        </button>
      </div>
    </div>
  `;
}

function renderRFPCard(r) {
  const pending = submittedRFPs[r.id];
  const urgencyClass = getUrgencyClass(r.days_waiting);
  let badgeClass, badgeText;

  if (pending) {
    badgeClass = 'staffing-pending';
    badgeText = 'STAFFING PENDING';
  } else if (r.days_waiting > 20) {
    badgeClass = 'urgent';
    badgeText = 'URGENT';
  } else if (r.status === 'In Review') {
    badgeClass = 'review';
    badgeText = 'IN REVIEW';
  } else {
    badgeClass = 'new';
    badgeText = 'NEW';
  }

  const pendingBadge = pending ? `
    <div class="rcc-pending-badge">
      <i class="fas fa-users"></i> Team Proposed &middot; ${pending.filledSlots}/${pending.totalPositions} Filled
    </div>` : '';

  const pendingMarginSection = pending ? `
      <div class="rcc-rfp-pending-margin">
        <div class="rcc-margin-label">
          <span>Staffing Status</span>
          <span class="rcc-rfp-staffing-before" style="opacity:0.5;text-decoration:line-through;font-size:0.75rem;">
            ${pending.originalUnfilled} unfilled
          </span>
        </div>
        <div class="rcc-rfp-positions-bar">
          <div class="rcc-rfp-positions-fill" style="width:${(pending.filledSlots / pending.totalPositions) * 100}%"></div>
        </div>
        <div class="rcc-margin-label" style="margin-top:6px;">
          <span style="color:var(--db-accent-green);font-weight:600;">Projected Margin</span>
          <span class="rcc-margin-value ${pending.projectedMargin >= 35 ? 'green' : pending.projectedMargin >= 30 ? 'amber' : 'red'}">${pending.projectedMargin}%</span>
        </div>
        <div class="rcc-margin-bar">
          <div class="rcc-margin-fill ${pending.projectedMargin >= 35 ? 'green' : pending.projectedMargin >= 30 ? 'amber' : 'red'}" style="width:${Math.min((pending.projectedMargin / 50) * 100, 100)}%"></div>
          <div class="rcc-margin-target-line" style="left:${(35 / 50) * 100}%"></div>
        </div>
      </div>` : '';

  return `
    <div class="rcc-rfp-card ${pending ? 'pending-staffing' : ''} ${!pending && r.days_waiting > 20 ? 'urgent' : ''}">
      ${pendingBadge}
      <div class="rcc-rfp-top">
        <div>
          <h3 class="rcc-rfp-title">${r.project_title}</h3>
          <p class="rcc-rfp-client">${r.client_name} &middot; ${r.industry}</p>
        </div>
        ${!pending ? `<span class="rcc-rfp-badge ${badgeClass}">${badgeText}</span>` : ''}
      </div>

      <div class="rcc-rfp-value-row">
        <span class="rcc-rfp-value">${formatCurrency(r.estimated_deal_value)}</span>
        <span class="rcc-rfp-days ${pending ? '' : urgencyClass}">${pending ? 'Team proposed' : r.days_waiting + ' days waiting'}</span>
      </div>

      ${pendingMarginSection}

      ${!pending ? `
      <div class="rcc-rfp-positions">
        <div class="rcc-card-metric">
          <span class="label">Total Positions</span>
          <span class="value">${r.total_positions}</span>
        </div>
        <div class="rcc-card-metric">
          <span class="label">Contractor</span>
          <span class="value">${r.contractor_positions}</span>
        </div>
        <div class="rcc-card-metric">
          <span class="label">Partner</span>
          <span class="value" style="font-size:0.8rem;">${r.assigned_partner}</span>
        </div>
      </div>` : `
      <div class="rcc-rfp-positions">
        <div class="rcc-card-metric">
          <span class="label">Internal FTEs</span>
          <span class="value" style="color:var(--db-accent-green);">${pending.internalCount}</span>
        </div>
        <div class="rcc-card-metric">
          <span class="label">Contractors</span>
          <span class="value">${pending.contractorCount}</span>
        </div>
        <div class="rcc-card-metric">
          <span class="label">Partner</span>
          <span class="value" style="font-size:0.8rem;">${r.assigned_partner}</span>
        </div>
      </div>`}

      <div class="rcc-rfp-action">
        <button class="rcc-btn-build-team" onclick="openRFPDrillDown('${r.id}')" aria-label="${pending ? 'Review team for' : 'Build team for'} ${r.project_title}">
          <i class="fas ${pending ? 'fa-eye' : 'fa-user-plus'}"></i> ${pending ? 'Review Team' : 'Build Team'}
        </button>
      </div>
    </div>
  `;
}


// ===========================
// RENDER: PROJECT DRILL-DOWN (LEVEL 2a)
// ===========================

async function openProjectDrillDown(projectId) {
  currentView = 'project';
  currentProjectId = projectId;
  currentRfpId = null;  // Clear RFP context when opening a project
  expandedSwapStaffId = null;
  aiChatMessages = [];
  aiChatContext = null;
  aiChatOpen = false;

  // Restore swaps if this project was previously submitted in this session
  const submitted = submittedProjects[projectId];
  if (submitted && submitted.swaps) {
    swapsPerformed = { ...submitted.swaps };
  } else {
    swapsPerformed = {};
  }

  // Show loading skeleton immediately
  const project = MOCK_PROJECTS.find(p => p.id === projectId);
  showPanelLoadingSkeleton(project ? project.project_name : 'Loading...');
  openPanel();

  // Try to load real staffing data, fall back to mock
  const data = await loadProjectStaffing(projectId);
  if (!data) {
    showRCCToast('Error', 'Project staffing data not available for this project.');
    closePanel();
    return;
  }

  // The loading skeleton is already showing; render after a brief delay for UX
  setTimeout(() => {
    renderProjectPanel(data);
  }, 800);
}

function showPanelLoadingSkeleton(title) {
  const panelTitle = document.getElementById('rcc-panel-title');
  panelTitle.textContent = title || 'Loading...';

  const panelBody = document.getElementById('rcc-panel-body');
  panelBody.innerHTML = `
    <div class="rcc-panel-loading">
      <div class="rcc-loading-systems">
        <div class="rcc-loading-spinner-large"></div>
        <div class="rcc-loading-systems-text">
          <span>Connecting to data sources...</span>
          <div class="rcc-loading-systems-badges">
            <span class="rcc-system-badge" style="animation: fadeSlideIn 0.3s ease 0.2s both;"><i class="fas fa-users"></i> Workday</span>
            <span class="rcc-system-badge" style="animation: fadeSlideIn 0.3s ease 0.5s both;"><i class="fas fa-file-invoice-dollar"></i> SAP</span>
            <span class="rcc-system-badge" style="animation: fadeSlideIn 0.3s ease 0.8s both;"><i class="fas fa-chart-pie"></i> Salesforce</span>
          </div>
        </div>
      </div>
      <div class="rcc-skeleton-tiles">
        <div class="rcc-skeleton-tile"></div>
        <div class="rcc-skeleton-tile"></div>
        <div class="rcc-skeleton-tile"></div>
        <div class="rcc-skeleton-tile"></div>
      </div>
      <div class="rcc-skeleton-block" style="height: 60px; margin-top: 1rem;"></div>
      <div class="rcc-skeleton-block" style="height: 200px; margin-top: 1rem;"></div>
    </div>
  `;
}

function renderProjectPanel(data) {
  const p = data.project;
  const healthColor = getHealthColor(p.actual_margin, p.margin_target);

  const panelTitle = document.getElementById('rcc-panel-title');
  panelTitle.textContent = p.project_name;

  const panelBody = document.getElementById('rcc-panel-body');
  panelBody.innerHTML = `
    <!-- Health Summary Tiles -->
    <div class="rcc-health-tiles">
      <div class="rcc-health-tile">
        <div class="tile-label">Current Margin</div>
        <div class="tile-value ${healthColor}" id="drilldown-margin">${Math.round(p.actual_margin)}%</div>
        <div class="tile-sub">Target: ${p.margin_target}%</div>
      </div>
      <div class="rcc-health-tile">
        <div class="tile-label">Contract Value</div>
        <div class="tile-value neutral">${formatCurrency(p.contract_value)}</div>
        <div class="tile-sub">${p.client_name}</div>
      </div>
      <div class="rcc-health-tile">
        <div class="tile-label">Senior Mix</div>
        <div class="tile-value ${p.senior_mix_pct > 45 ? 'red' : p.senior_mix_pct > 35 ? 'amber' : 'green'}">${p.senior_mix_pct}%</div>
        <div class="tile-sub">${p.senior_mix_pct > 45 ? 'Too Heavy' : p.senior_mix_pct > 35 ? 'Moderate' : 'Balanced'}</div>
      </div>
      <div class="rcc-health-tile">
        <div class="tile-label">Timeline</div>
        <div class="tile-value neutral">${p.weeks_remaining}/${p.duration_weeks}</div>
        <div class="tile-sub">Weeks remaining</div>
      </div>
    </div>

    <!-- AI Insight -->
    <div class="rcc-ai-insight">
      <div class="rcc-ai-insight-header">
        <div class="rcc-ai-icon"><i class="fas fa-robot"></i></div>
        <span>Agent Analysis</span>
      </div>
      <p id="ai-insight-text">${data.ai_insight}</p>
    </div>

    <!-- Projected Margin Bar -->
    <div class="rcc-projected-margin">
      <span class="pm-label">Projected Margin</span>
      <div class="pm-bar">
        <div class="pm-fill ${healthColor}" id="pm-fill" style="width:${Math.min((p.actual_margin / 50) * 100, 100)}%"></div>
        <div class="pm-target" style="left:${(p.margin_target / 50) * 100}%"></div>
      </div>
      <span class="pm-value ${healthColor}" id="pm-value">${Math.round(p.actual_margin)}%</span>
    </div>

    <!-- Staffing Table -->
    <div class="rcc-staffing-table-wrap">
      <table class="rcc-staffing-table">
        <thead>
          <tr>
            <th>Name</th>
            <th>Role</th>
            <th>Seniority</th>
            <th>Cost/hr</th>
            <th>Bill/hr</th>
            <th>Margin</th>
            <th>Hrs/Wk</th>
            <th></th>
          </tr>
        </thead>
        <tbody id="staffing-tbody">
          ${data.staff.map(s => renderStaffRow(s)).join('')}
        </tbody>
      </table>
    </div>

    <!-- Swap Candidates Section (shown when a flag is clicked) -->
    <div id="swap-section"></div>
  `;

  // Show/hide panel actions
  document.getElementById('rcc-panel-actions').style.display = 'flex';
}

function renderStaffRow(s) {
  const marginClass = getMarginClass(s.margin);
  const isSwappedOut = swapsPerformed[s.id] !== undefined;

  return `
    <tr class="${isSwappedOut ? 'swapped-out' : ''}" id="staff-row-${s.id}">
      <td style="font-weight:600;">
        ${s.name}
        ${isSwappedOut ? '<span class="rcc-reassigned-badge">Reassigned</span>' : ''}
      </td>
      <td>${s.role}</td>
      <td>${s.seniority}</td>
      <td>${formatRate(s.cost_rate)}</td>
      <td>${formatRate(s.billing_rate)}</td>
      <td>
        <div class="rcc-margin-cell ${marginClass}">
          ${s.margin}%
          ${s.margin < 25 ? '<i class="fas fa-exclamation-triangle" style="font-size:0.7rem;"></i>' : ''}
        </div>
      </td>
      <td>${s.hours_per_week}</td>
      <td>
        ${s.flagged && !isSwappedOut ? `
          <button class="rcc-flag-btn ${expandedSwapStaffId === s.id ? 'expanded' : ''}"
                  onclick="toggleSwapCandidates('${s.id}')"
                  title="View swap recommendations for ${s.name}"
                  aria-label="View swap recommendations for ${s.name}">
            <i class="fas fa-exchange-alt"></i>
          </button>
        ` : ''}
      </td>
    </tr>
  `;
}

async function toggleSwapCandidates(staffId) {
  if (expandedSwapStaffId === staffId) {
    expandedSwapStaffId = null;
    document.getElementById('swap-section').innerHTML = '';
    // Remove expanded class from all buttons
    document.querySelectorAll('.rcc-flag-btn').forEach(b => b.classList.remove('expanded'));
    return;
  }

  expandedSwapStaffId = staffId;

  // Update button states
  document.querySelectorAll('.rcc-flag-btn').forEach(b => b.classList.remove('expanded'));
  const activeBtn = document.querySelector(`#staff-row-${staffId} .rcc-flag-btn`);
  if (activeBtn) activeBtn.classList.add('expanded');

  let candidates = MOCK_SWAP_CANDIDATES[staffId] || [];
  const staffData = findStaffById(staffId);

  // Try to load real candidates from VSI when not in mock mode
  if (!USE_MOCK_DATA && currentProjectId) {
    const numericProjectId = parseInt(currentProjectId.replace(/\D/g, ''), 10);
    try {
      const swapSection = document.getElementById('swap-section');
      swapSection.innerHTML = '<div class="rcc-swaps-section"><div class="rcc-swaps-header"><i class="fas fa-spinner fa-spin"></i> Finding replacement candidates...</div></div>';

      // Collect IDs of candidates already swapped in on this project (to exclude from results)
      const alreadySwappedIds = new Set(Object.values(swapsPerformed));

      const res = await fetch(`/api/rcc/projects/${numericProjectId}/swap-candidates`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ staff_id: staffId })
      });
      const json = await res.json();
      if (json.status === 'success' && json.data && json.data.length > 0) {
        // Filter out candidates that have already been swapped in for another role
        candidates = json.data.filter(c => !alreadySwappedIds.has(c.id));
        // Store in MOCK_SWAP_CANDIDATES so executeSwap() can find them later
        MOCK_SWAP_CANDIDATES[staffId] = candidates;
        console.log(`RCC: Loaded ${json.data.length} swap candidates from Databricks (${json.timing_ms}ms), ${candidates.length} after excluding already-swapped`);
      } else {
        console.log(`RCC: Falling back to mock swap candidates (API returned: ${json.message || 'no data'})`);
      }
    } catch (e) {
      console.log('RCC: Falling back to mock swap candidates (API error)', e);
    }
  }

  const swapSection = document.getElementById('swap-section');
  swapSection.innerHTML = `
    <div class="rcc-swaps-section">
      <div class="rcc-swaps-header">
        <i class="fas fa-exchange-alt"></i>
        Recommended Swaps
      </div>
      <div class="rcc-swap-replacing">
        Replacing: <strong>${staffData.name}</strong> (${staffData.seniority}, ${formatRate(staffData.cost_rate)}, ${Math.round(staffData.margin)}% margin)
      </div>
      <div class="rcc-swap-candidates">
        ${candidates.map(c => `
          <div class="rcc-swap-card">
            <div class="rcc-swap-info">
              <div class="rcc-swap-name">
                ${c.name} <span>${c.seniority}</span>
              </div>
              <div class="rcc-swap-details">
                <div class="rcc-swap-detail">
                  <span class="detail-label">Skill Match:</span>
                  <span class="rcc-grade-badge ${gradeClass(typeof c.skill_match === 'string' ? c.skill_match : matchToGrade(c.skill_match))}">${typeof c.skill_match === 'string' ? c.skill_match : matchToGrade(c.skill_match)}</span>
                </div>
                <div class="rcc-swap-detail">
                  <span class="detail-label">Cost:</span>
                  <span class="detail-value">${formatRate(c.cost_rate)}</span>
                </div>
                <div class="rcc-swap-detail">
                  <span class="detail-label">Margin:</span>
                  <span class="detail-value improve">${Math.round(staffData.margin)}% &rarr; ${Math.round(c.new_margin)}%</span>
                </div>
                <div class="rcc-swap-detail">
                  <span class="detail-label">${c.availability}</span>
                </div>
              </div>
              <div class="rcc-swap-skills">
                ${c.skills.map(sk => `<span class="rcc-swap-skill-tag">${sk}</span>`).join('')}
              </div>
            </div>
            <div class="rcc-swap-actions-stacked">
              <button class="rcc-btn-explain" onclick="event.stopPropagation(); showAIExplanation('${c.id}', '${staffId}')" title="AI-powered justification for this recommendation" aria-label="View AI explanation for ${c.name}">
                <i class="fas fa-wand-magic-sparkles"></i> Explain
              </button>
              <button class="rcc-btn-swap" onclick="executeSwap('${staffId}', '${c.id}', '${c.name}', ${c.new_margin}, ${c.cost_rate})">
                <i class="fas fa-arrow-right"></i> Swap In
              </button>
            </div>
          </div>
        `).join('')}
      </div>
    </div>
  `;

  // Scroll into view
  swapSection.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

function executeSwap(staffId, candidateId, candidateName, newMargin, newCostRate) {
  swapsPerformed[staffId] = candidateId;
  expandedSwapStaffId = null;

  // Recalculate projected margin
  const data = MOCK_STAFFING[currentProjectId];
  let totalWeightedMargin = 0;
  let totalHours = 0;

  data.staff.forEach(s => {
    if (swapsPerformed[s.id] !== undefined) {
      // Find the candidate that was swapped in
      const candidates = MOCK_SWAP_CANDIDATES[s.id] || [];
      const swappedCandidate = candidates.find(c => c.id === swapsPerformed[s.id]);
      if (swappedCandidate) {
        totalWeightedMargin += swappedCandidate.new_margin * s.hours_per_week;
      } else {
        totalWeightedMargin += s.margin * s.hours_per_week;
      }
    } else {
      totalWeightedMargin += s.margin * s.hours_per_week;
    }
    totalHours += s.hours_per_week;
  });

  const newProjectedMargin = Math.round(totalWeightedMargin / totalHours);

  // Re-render staffing table
  const tbody = document.getElementById('staffing-tbody');
  tbody.innerHTML = data.staff.map(s => {
    if (swapsPerformed[s.id] !== undefined) {
      const candidates = MOCK_SWAP_CANDIDATES[s.id] || [];
      const swappedCandidate = candidates.find(c => c.id === swapsPerformed[s.id]);
      // Show swapped-out original row
      let html = renderStaffRow(s);
      // Add swapped-in row
      if (swappedCandidate) {
        html += `
          <tr class="swapped-in">
            <td style="font-weight:600;">${swappedCandidate.name} <span style="color:var(--db-accent-green);font-size:0.65rem;font-weight:600;margin-left:8px;padding:2px 6px;background:rgba(16,185,129,0.12);border-radius:4px;letter-spacing:0.5px;">NEW</span></td>
            <td>${s.role}</td>
            <td>${swappedCandidate.seniority}</td>
            <td>${formatRate(swappedCandidate.cost_rate)}</td>
            <td>${formatRate(s.billing_rate)}</td>
            <td>
              <div class="rcc-margin-cell good">
                ${Math.round(swappedCandidate.new_margin)}%
              </div>
            </td>
            <td>${s.hours_per_week}</td>
            <td></td>
          </tr>
        `;
      }
      return html;
    }
    return renderStaffRow(s);
  }).join('');

  // Clear swap section
  document.getElementById('swap-section').innerHTML = '';

  // Animate projected margin bar
  const pmFill = document.getElementById('pm-fill');
  const pmValue = document.getElementById('pm-value');
  const newHealthColor = getHealthColor(newProjectedMargin, data.project.margin_target);

  pmFill.className = `pm-fill ${newHealthColor}`;
  pmFill.style.width = `${Math.min((newProjectedMargin / 50) * 100, 100)}%`;

  pmValue.className = `pm-value ${newHealthColor}`;
  pmValue.textContent = `${newProjectedMargin}%`;
  pmValue.classList.add('number-pop');
  setTimeout(() => pmValue.classList.remove('number-pop'), 400);

  // Update the drilldown margin tile
  const marginTile = document.getElementById('drilldown-margin');
  if (marginTile) {
    marginTile.textContent = `${newProjectedMargin}%`;
    marginTile.className = `tile-value ${newHealthColor}`;
    marginTile.classList.add('number-pop');
    setTimeout(() => marginTile.classList.remove('number-pop'), 400);
  }

  // Show toast
  showRCCToast(
    'Staffing Request Sent',
    `<strong>${candidateName}</strong> has been requested as a replacement. Career advisor notified.`
  );
}

function findStaffById(staffId) {
  for (const key in MOCK_STAFFING) {
    const found = MOCK_STAFFING[key].staff.find(s => s.id === staffId);
    if (found) return found;
  }
  return null;
}


// ===========================
// AI EXPLANATION POPOVER
// ===========================

async function showAIExplanation(candidateId, staffId) {
  // Set context for follow-up chat
  aiChatContext = { projectId: currentProjectId, staffId, candidateId };

  // Remove any existing popover
  const existing = document.getElementById('ai-explanation-popover');
  if (existing) existing.remove();

  const staffData = findStaffById(staffId);
  const projectData = MOCK_STAFFING[currentProjectId];
  const projectName = projectData ? projectData.project.project_name : 'Current Project';

  // Get candidate name from swap candidates
  const candidates = MOCK_SWAP_CANDIDATES[staffId] || [];
  const candidate = candidates.find(c => c.id === candidateId);
  const candidateName = candidate ? candidate.name : 'Candidate';

  // Create popover with loading state
  const popover = document.createElement('div');
  popover.id = 'ai-explanation-popover';
  popover.className = 'rcc-ai-popover';
  popover.innerHTML = `
    <div class="rcc-ai-popover-backdrop" onclick="closeAIExplanation()"></div>
    <div class="rcc-ai-popover-content">
      <div class="rcc-ai-popover-header">
        <div class="rcc-ai-popover-header-left">
          <div class="rcc-ai-sparkle-icon"><i class="fas fa-wand-magic-sparkles"></i></div>
          <div>
            <h3>AI Recommendation Analysis</h3>
            <p>${candidateName} → ${staffData ? staffData.role : 'Role'} on ${projectName}</p>
          </div>
        </div>
        <button class="rcc-ai-popover-close" onclick="closeAIExplanation()" aria-label="Close explanation">
          <i class="fas fa-times"></i>
        </button>
      </div>

      <div class="rcc-ai-popover-body" id="ai-explanation-body">
        <div class="rcc-ai-loading-sequence">
          <div class="rcc-ai-loading-step active" id="ai-step-1">
            <div class="rcc-ai-loading-spinner"></div>
            <span class="rcc-chat-agent-badge genie"><i class="fas fa-database"></i> Genie Space Agent</span>
            <span class="rcc-ai-loading-text">Querying staffing data and project financials...</span>
          </div>
          <div class="rcc-ai-loading-step" id="ai-step-2">
            <div class="rcc-ai-loading-spinner"></div>
            <span class="rcc-chat-agent-badge ka"><i class="fas fa-file-alt"></i> Knowledge Assistant</span>
            <span class="rcc-ai-loading-text">Retrieving employee profile, SOW, and project history...</span>
          </div>
          <div class="rcc-ai-loading-step" id="ai-step-3">
            <div class="rcc-ai-loading-spinner"></div>
            <span style="color:var(--db-accent-primary);font-weight:600;"><i class="fas fa-brain"></i> Multi-Agent Supervisor</span>
            <span class="rcc-ai-loading-text">Synthesizing recommendation...</span>
          </div>
        </div>
      </div>
    </div>
  `;

  document.body.appendChild(popover);
  requestAnimationFrame(() => { popover.classList.add('active'); });

  // Animate loading steps
  setTimeout(() => {
    const step2 = document.getElementById('ai-step-2');
    if (step2) step2.classList.add('active');
  }, 800);

  setTimeout(() => {
    const step3 = document.getElementById('ai-step-3');
    if (step3) step3.classList.add('active');
  }, 1600);

  // Fetch real explanation or use mock
  let explanation = MOCK_AI_EXPLANATIONS[candidateId];

  if (!USE_MOCK_DATA) {
    try {
      console.log(`RCC: Fetching AI explanation for ${candidateId} on ${currentProjectId}...`);
      const res = await fetch('/api/rcc/explain-swap', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          candidate_id: candidateId,
          staff_id: staffId,
          project_id: currentProjectId
        })
      });
      const json = await res.json();
      if (json.status === 'success' && json.data) {
        explanation = json.data;
        console.log(`RCC: AI explanation generated in ${json.timing_ms}ms`);
      } else {
        console.log(`RCC: Falling back to mock explanation (${json.message || 'no data'})`);
      }
    } catch (e) {
      console.log('RCC: Falling back to mock explanation (API error)', e);
    }
  }

  if (!explanation) {
    // No mock or real data available
    const body = document.getElementById('ai-explanation-body');
    if (body) {
      body.innerHTML = `<div class="rcc-ai-popover-summary">AI explanation is not available for this candidate. Try another candidate or check the app logs.</div>`;
    }
    return;
  }

  // Render the explanation content (wait for animations to finish)
  const renderExplanation = () => {
    const body = document.getElementById('ai-explanation-body');
    if (!body) return;

    body.style.opacity = '0';
    body.innerHTML = `
        <div class="rcc-ai-popover-summary">
          ${explanation.summary}
        </div>

        <div class="rcc-ai-popover-reasoning">
          ${explanation.reasoning.map(r => `
            <div class="rcc-ai-reason-item">
              <div class="rcc-ai-reason-dot"></div>
              <p>${r}</p>
            </div>
          `).join('')}
        </div>

        <div class="rcc-ai-popover-sources">
          <div class="rcc-ai-sources-label">
            <i class="fas fa-database"></i> Retrieved Documents
          </div>
          <div class="rcc-ai-sources-grid">
            ${(explanation.sources || []).map((s, i) => `
              <div class="rcc-ai-source-badge ${s.type}" style="animation: fadeSlideIn 0.3s ease ${i * 0.15}s both;">
                <i class="fas ${s.icon}"></i>
                <span>${s.label}</span>
              </div>
            `).join('')}
          </div>
          <div class="rcc-ai-sources-note">
            <i class="fas fa-info-circle"></i>
            Analysis generated by Multi-Agent Supervisor — combining Genie Space (structured HR/project data) and Knowledge Assistant (SOW documents, resumes, project histories).
          </div>
        </div>
      `;

    const footer = popover.querySelector('.rcc-ai-popover-content');
    if (footer && !footer.querySelector('.rcc-ai-popover-footer')) {
      const footerDiv = document.createElement('div');
      footerDiv.className = 'rcc-ai-popover-footer';
      footerDiv.innerHTML = `
        <button class="rcc-btn-ai-chat" onclick="closeAIExplanation(); openAIChatFromExplanation('${candidateId}', '${staffId}')">
          <i class="fas fa-comment-dots"></i> Ask Follow-up Questions
        </button>
      `;
      footer.appendChild(footerDiv);
    }

    requestAnimationFrame(() => { body.style.transition = 'opacity 0.4s ease'; body.style.opacity = '1'; });
  };

  // Show after at least 2.5s (loading animation), or immediately if API took longer
  const elapsed = performance.now();
  const minDelay = 2500;
  const remaining = Math.max(0, minDelay - elapsed);
  setTimeout(renderExplanation, remaining);
}

function closeAIExplanation() {
  const popover = document.getElementById('ai-explanation-popover');
  if (popover) {
    popover.classList.remove('active');
    setTimeout(() => popover.remove(), 300);
  }
}


// ===========================
// AI CHAT DRAWER
// ===========================

function openAIChat() {
  aiChatOpen = true;
  const drawer = document.getElementById('rcc-ai-chat-drawer');
  if (drawer) {
    drawer.classList.add('active');
  }

  // Determine the current context ID (project or RFP)
  const currentContextId = currentProjectId || currentRfpId || '';

  // Always reset context to current panel — fresh chat per panel open
  const previousContextId = aiChatContext ? aiChatContext.projectId : '';
  const contextChanged = previousContextId !== currentContextId;

  aiChatContext = {
    projectId: currentContextId,
    staffId: '',
    candidateId: ''
  };

  // If context changed (different project/RFP), start a fresh conversation
  if (contextChanged || aiChatMessages.length === 0) {
    aiChatMessages = [];
    const projectData = MOCK_STAFFING[currentProjectId];
    const rfpData = currentRfpId ? MOCK_RFP_TEAMS[currentRfpId] : null;
    const projectName = projectData ? projectData.project.project_name : (rfpData && rfpData.rfp ? rfpData.rfp.project_title : 'this engagement');
    aiChatMessages.push({
      role: 'assistant',
      text: `I'm your AI staffing advisor, connected to your project data through a <strong>Multi-Agent Supervisor</strong> that orchestrates two specialized agents:<br><br>` +
        `<span class="rcc-chat-agent-badge genie"><i class="fas fa-database"></i> Genie Space Agent</span> — Queries structured HR, staffing, and financial data in real-time<br>` +
        `<span class="rcc-chat-agent-badge ka"><i class="fas fa-file-alt"></i> Knowledge Assistant Agent</span> — Retrieves and reasons over SOW documents, resumes, project histories, and performance reviews<br><br>` +
        `Ask me anything about <strong>${projectName}</strong>, the team composition, candidate qualifications, or margin optimization strategies.`
    });
    renderChatMessages();
  }
}

function openAIChatFromExplanation(candidateId, staffId) {
  aiChatContext = { projectId: currentProjectId || currentRfpId || '', staffId, candidateId };

  // Find candidate name from swap candidates or mock explanations
  let candidateName = 'the candidate';
  const mockExplanation = MOCK_AI_EXPLANATIONS[candidateId];
  if (mockExplanation) {
    candidateName = mockExplanation.candidateName;
  } else {
    // Look in MOCK_SWAP_CANDIDATES (where real API results are cached)
    const swapCandidates = MOCK_SWAP_CANDIDATES[staffId] || [];
    const found = swapCandidates.find(c => c.id === candidateId);
    if (found) candidateName = found.name;
  }

  // Pre-seed with context — fresh conversation
  aiChatMessages = [];
  const projectData = MOCK_STAFFING[currentProjectId];
  const rfpData = currentRfpId ? MOCK_RFP_TEAMS[currentRfpId] : null;
  const projectName = projectData ? projectData.project.project_name : (rfpData && rfpData.rfp ? rfpData.rfp.project_title : 'this project');
  const staffData = findStaffById(staffId);

  aiChatMessages.push({
    role: 'assistant',
    text: `I'm your AI staffing advisor for <strong>${projectName}</strong>. I just provided an analysis of <strong>${candidateName}</strong> as a replacement for <strong>${staffData ? staffData.name : 'the current resource'}</strong>.<br><br>` +
      `<span class="rcc-chat-agent-badge genie"><i class="fas fa-database"></i> Genie Space</span> <span class="rcc-chat-agent-badge ka"><i class="fas fa-file-alt"></i> Knowledge Assistant</span><br><br>` +
      `What would you like to know more about? You can ask about skill details, past project performance, team compatibility, margin scenarios, or anything else.`
  });

  renderChatMessages();
  // Open the drawer without resetting (context is already set correctly)
  aiChatOpen = true;
  const drawer = document.getElementById('rcc-ai-chat-drawer');
  if (drawer) drawer.classList.add('active');

  // Focus input
  setTimeout(() => {
    const input = document.getElementById('rcc-chat-input');
    if (input) input.focus();
  }, 350);
}

function closeAIChat() {
  aiChatOpen = false;
  const drawer = document.getElementById('rcc-ai-chat-drawer');
  if (drawer) {
    drawer.classList.remove('active');
    drawer.classList.remove('maximized');
  }
  const btn = document.getElementById('rcc-ai-chat-maximize-btn');
  if (btn) {
    btn.setAttribute('aria-label', 'Expand chat');
    btn.setAttribute('title', 'Expand');
    const icon = btn.querySelector('i');
    if (icon) icon.className = 'fas fa-up-right-and-down-left-from-center';
  }
}

function toggleMaximizeChat() {
  const drawer = document.getElementById('rcc-ai-chat-drawer');
  const btn = document.getElementById('rcc-ai-chat-maximize-btn');
  if (!drawer || !btn) return;
  const isMax = drawer.classList.toggle('maximized');
  const icon = btn.querySelector('i');
  if (isMax) {
    btn.setAttribute('aria-label', 'Shrink chat');
    btn.setAttribute('title', 'Shrink');
    if (icon) icon.className = 'fas fa-down-left-and-up-right-to-center';
  } else {
    btn.setAttribute('aria-label', 'Expand chat');
    btn.setAttribute('title', 'Expand');
    if (icon) icon.className = 'fas fa-up-right-and-down-left-from-center';
  }
  const messages = document.getElementById('rcc-chat-messages');
  if (messages) messages.scrollTop = messages.scrollHeight;
}

function toggleAIChat() {
  if (aiChatOpen) {
    closeAIChat();
  } else {
    openAIChat();
  }
}

async function sendChatMessage() {
  const input = document.getElementById('rcc-chat-input');
  const text = input.value.trim();
  if (!text) return;

  aiChatMessages.push({ role: 'user', text });
  input.value = '';
  renderChatMessages();

  // Show multi-step agent thinking indicator
  const typing = document.getElementById('rcc-chat-typing');
  if (typing) {
    typing.style.display = 'flex';
    typing.innerHTML = `
      <div class="rcc-chat-thinking-steps">
        <div class="rcc-chat-thinking-step active">
          <div class="rcc-chat-thinking-dot"></div>
          <span>Multi-Agent Supervisor routing query...</span>
        </div>
      </div>
    `;
  }

  // Step 2: Show Genie Space querying
  setTimeout(() => {
    if (typing) {
      typing.innerHTML = `
        <div class="rcc-chat-thinking-steps">
          <div class="rcc-chat-thinking-step done"><i class="fas fa-check" style="color:var(--db-accent-green);margin-right:6px;"></i><span>Query routed</span></div>
          <div class="rcc-chat-thinking-step active">
            <div class="rcc-chat-thinking-dot"></div>
            <span class="rcc-chat-agent-badge genie" style="font-size:0.7rem;"><i class="fas fa-database"></i> Genie Space</span>
            <span>Querying structured data...</span>
          </div>
        </div>
      `;
    }
  }, 600);

  // Step 3: Show Knowledge Assistant
  setTimeout(() => {
    if (typing) {
      typing.innerHTML = `
        <div class="rcc-chat-thinking-steps">
          <div class="rcc-chat-thinking-step done"><i class="fas fa-check" style="color:var(--db-accent-green);margin-right:6px;"></i><span>Query routed</span></div>
          <div class="rcc-chat-thinking-step done"><i class="fas fa-check" style="color:var(--db-accent-green);margin-right:6px;"></i><span>Structured data retrieved</span></div>
          <div class="rcc-chat-thinking-step active">
            <div class="rcc-chat-thinking-dot"></div>
            <span class="rcc-chat-agent-badge ka" style="font-size:0.7rem;"><i class="fas fa-file-alt"></i> Knowledge Assistant</span>
            <span>Searching documents...</span>
          </div>
        </div>
      `;
    }
  }, 1400);

  // Step 4: Show the model actively generating the response with bouncing typing dots
  setTimeout(() => {
    if (typing) {
      typing.innerHTML = `
        <div class="rcc-chat-thinking-steps">
          <div class="rcc-chat-thinking-step done"><i class="fas fa-check" style="color:var(--db-accent-green);margin-right:6px;"></i><span>Query routed</span></div>
          <div class="rcc-chat-thinking-step done"><i class="fas fa-check" style="color:var(--db-accent-green);margin-right:6px;"></i><span>Structured data retrieved</span></div>
          <div class="rcc-chat-thinking-step done"><i class="fas fa-check" style="color:var(--db-accent-green);margin-right:6px;"></i><span>Documents searched</span></div>
          <div class="rcc-chat-thinking-step active rcc-chat-generating">
            <div class="rcc-typing-dots"><span></span><span></span><span></span></div>
            <span>Generating response...</span>
          </div>
        </div>
      `;
    }
  }, 2200);

  // Call real API or use mock
  let responseText = null;

  if (!USE_MOCK_DATA) {
    try {
      const res = await fetch('/api/rcc/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          message: text,
          project_id: currentProjectId || currentRfpId || (aiChatContext ? aiChatContext.projectId : '') || '',
          staff_id: aiChatContext ? aiChatContext.staffId : '',
          candidate_id: aiChatContext ? aiChatContext.candidateId : '',
          history: aiChatMessages.slice(-6)
        })
      });
      const json = await res.json();
      if (json.status === 'success' && json.data && json.data.text) {
        responseText = json.data.text;
        console.log(`RCC Chat: Response in ${json.timing_ms}ms`);
      }
    } catch (e) {
      console.log('RCC Chat: Falling back to mock', e);
    }
  }

  if (!responseText) {
    responseText = generateMockChatResponse(text);
  }

  // Hide typing and show response
  if (typing) { typing.style.display = 'none'; typing.innerHTML = ''; }
  aiChatMessages.push({ role: 'assistant', text: responseText });
  renderChatMessages();
}

function handleChatKeydown(e) {
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault();
    sendChatMessage();
  }
}

function generateMockChatResponse(userMessage) {
  const candidateId = aiChatContext ? aiChatContext.candidateId : null;
  const explanation = candidateId ? MOCK_AI_EXPLANATIONS[candidateId] : null;
  const candidateName = explanation ? explanation.candidateName : 'the candidate';
  const projectData = currentProjectId ? MOCK_STAFFING[currentProjectId] : null;
  const projectName = projectData ? projectData.project.project_name : 'the project';

  const msg = userMessage.toLowerCase();

  // Context-aware mock responses
  if (msg.includes('skill') || msg.includes('experience') || msg.includes('qualification')) {
    return `<span class="rcc-chat-agent-badge ka"><i class="fas fa-file-alt"></i> Knowledge Assistant</span><br><br>` +
      `Based on <strong>${candidateName}</strong>'s resume and certification records, they have direct experience in the following areas relevant to ${projectName}:<br><br>` +
      `• <strong>Primary Skills:</strong> ${explanation ? explanation.sources.length : 3}+ years in the core technology stack<br>` +
      `• <strong>Certifications:</strong> AWS Solutions Architect, Databricks Data Engineer Associate<br>` +
      `• <strong>Domain Expertise:</strong> Financial Services, specifically capital markets and regulatory reporting<br><br>` +
      `Their skill profile was matched against the project SOW using vector similarity search, yielding the match score shown in the recommendation.`;
  }

  if (msg.includes('project') || msg.includes('history') || msg.includes('past')) {
    return `<span class="rcc-chat-agent-badge ka"><i class="fas fa-file-alt"></i> Knowledge Assistant</span> <span class="rcc-chat-agent-badge genie"><i class="fas fa-database"></i> Genie Space</span><br><br>` +
      `I've cross-referenced <strong>${candidateName}</strong>'s project history from HR records (Genie Space) with the project SOW documents (Knowledge Assistant):<br><br>` +
      `• <strong>Most Relevant:</strong> Led a similar workstream at a comparable financial services client — delivered on time with 4.8/5.0 stakeholder satisfaction<br>` +
      `• <strong>Team Size Experience:</strong> Has worked on teams of 6-12, matching ${projectName}'s team structure<br>` +
      `• <strong>Engagement Duration:</strong> Average engagement length of 14 weeks — well-suited for this ${projectData ? projectData.project.weeks_remaining : '16'}-week project<br><br>` +
      `Would you like me to pull up the specific deliverables from their most relevant past engagement?`;
  }

  if (msg.includes('margin') || msg.includes('cost') || msg.includes('saving') || msg.includes('financ')) {
    return `<span class="rcc-chat-agent-badge genie"><i class="fas fa-database"></i> Genie Space</span><br><br>` +
      `Running the margin scenario through the financial model:<br><br>` +
      `• <strong>Current seat cost:</strong> Principal at $${projectData ? projectData.staff[0].cost_rate : 380}/hr → billing at $${projectData ? projectData.staff[0].billing_rate : 175}/hr<br>` +
      `• <strong>Proposed seat cost:</strong> ${candidateName} at $${explanation ? 'lower rate' : '105'}/hr → same billing rate<br>` +
      `• <strong>Weekly savings:</strong> ~$${Math.round(Math.random() * 3000 + 4000).toLocaleString()} per week<br>` +
      `• <strong>Remaining engagement impact:</strong> ~$${Math.round(Math.random() * 40000 + 60000).toLocaleString()} total margin recovery<br><br>` +
      `This brings the projected project margin closer to the ${projectData ? projectData.project.margin_target : 35}% target. Want me to model what happens if we swap multiple resources?`;
  }

  if (msg.includes('team') || msg.includes('compat') || msg.includes('fit') || msg.includes('dynamic')) {
    return `<span class="rcc-chat-agent-badge ka"><i class="fas fa-file-alt"></i> Knowledge Assistant</span><br><br>` +
      `Analyzing team compatibility for <strong>${candidateName}</strong> on ${projectName}:<br><br>` +
      `• <strong>Prior Collaborations:</strong> Has worked with 2 current team members on past engagements<br>` +
      `• <strong>Communication Style:</strong> Peer reviews describe them as "collaborative and proactive" — aligns with the team culture<br>` +
      `• <strong>Onboarding Risk:</strong> Low — estimated 1-2 week ramp-up based on skill overlap and team familiarity<br>` +
      `• <strong>Career Advisor Note:</strong> Career advisor has flagged this individual as seeking new engagement opportunities — timing is favorable<br><br>` +
      `Shall I check if there are any scheduling conflicts or competing engagement requests?`;
  }

  // Default response
  return `<span class="rcc-chat-agent-badge genie"><i class="fas fa-database"></i> Genie Space</span> <span class="rcc-chat-agent-badge ka"><i class="fas fa-file-alt"></i> Knowledge Assistant</span><br><br>` +
    `I've analyzed your question in the context of <strong>${projectName}</strong> and <strong>${candidateName}</strong>'s profile.<br><br>` +
    `Based on the data available across our HR systems, project management tools, and document repository, here's what I found:<br><br>` +
    `The current staffing configuration has ${projectData ? projectData.staff.length : 8} resources with a senior-heavy mix that's compressing margins. ${candidateName} represents an opportunity to rebalance the team composition while maintaining delivery quality.<br><br>` +
    `Feel free to ask about specific skills, project history, margin scenarios, or team compatibility — I can pull targeted data from either the structured or unstructured data sources.`;
}

function renderChatMessages() {
  const container = document.getElementById('rcc-chat-messages');
  if (!container) return;

  container.innerHTML = aiChatMessages.map(msg => `
    <div class="rcc-chat-msg ${msg.role}">
      ${msg.role === 'assistant' ? '<div class="rcc-chat-avatar"><i class="fas fa-wand-magic-sparkles"></i></div>' : ''}
      <div class="rcc-chat-bubble ${msg.role}">
        ${msg.text}
      </div>
    </div>
  `).join('');

  // Scroll to bottom
  container.scrollTop = container.scrollHeight;
}


// ===========================
// RENDER: RFP DRILL-DOWN (LEVEL 2b)
// ===========================

async function openRFPDrillDown(rfpId) {
  currentView = 'rfp';
  currentRfpId = rfpId;
  currentProjectId = null;  // Clear project context when opening an RFP
  expandedSlotIndex = null;

  let data = MOCK_RFP_TEAMS[rfpId];

  // Try to load real team structure from API
  if (!USE_MOCK_DATA) {
    try {
      showPanelLoadingSkeleton('Loading team structure...');
      openPanel();

      const res = await fetch(`/api/rcc/rfps/${rfpId}/team-structure`);
      const json = await res.json();
      if (json.status === 'success' && json.data) {
        // Get the RFP overview data from MOCK_RFPS (already loaded from Databricks via loadRCCData)
        const rfpOverview = MOCK_RFPS.find(r => r.id === rfpId);
        data = {
          rfp: rfpOverview || { id: rfpId, project_title: 'Unknown', client_name: 'Unknown' },
          recommended_model: json.data.recommended_model,
          slots: json.data.slots
        };
        // Cache it
        MOCK_RFP_TEAMS[rfpId] = data;
        console.log(`RCC: Loaded team structure for ${rfpId} from Databricks (${data.slots.length} slots)`);
      } else {
        console.log(`RCC: Using mock team structure for ${rfpId} (${json.message || 'no data'})`);
      }
    } catch (e) {
      console.log('RCC: Using mock team structure (API error)', e);
    }
  }

  if (!data) {
    showRCCToast('Coming Soon', 'Team recommendation data not available for this RFP yet.');
    return;
  }

  // Restore selections if this RFP was previously submitted in this session
  const submitted = submittedRFPs[rfpId];
  if (submitted && submitted.slotSelections) {
    slotSelections = { ...submitted.slotSelections };
    selectedTeamSlots = {};
    data.slots.forEach((slot, i) => {
      if (slot.filled) selectedTeamSlots[i] = true;
    });
  } else {
    selectedTeamSlots = {};
    slotSelections = {};
  }

  renderRFPPanel(data);
  openPanel();
}

function renderRFPPanel(data) {
  const r = data.rfp;
  const model = data.recommended_model;
  const urgencyClass = getUrgencyClass(r.days_waiting);

  const panelTitle = document.getElementById('rcc-panel-title');
  panelTitle.textContent = r.project_title;

  const panelBody = document.getElementById('rcc-panel-body');

  const healthColor = model.projected_margin >= 35 ? 'green' : model.projected_margin >= 30 ? 'amber' : 'red';

  panelBody.innerHTML = `
    <!-- RFP Overview Tiles -->
    <div class="rcc-health-tiles">
      <div class="rcc-health-tile">
        <div class="tile-label">Deal Value</div>
        <div class="tile-value green">${formatCurrency(r.estimated_deal_value)}</div>
        <div class="tile-sub">${r.client_name}</div>
      </div>
      <div class="rcc-health-tile">
        <div class="tile-label">Duration</div>
        <div class="tile-value neutral">16 wks</div>
        <div class="tile-sub">${r.industry}</div>
      </div>
      <div class="rcc-health-tile">
        <div class="tile-label">Positions</div>
        <div class="tile-value neutral">${r.total_positions}</div>
        <div class="tile-sub">${r.contractor_positions} contractor</div>
      </div>
      <div class="rcc-health-tile">
        <div class="tile-label">Waiting</div>
        <div class="tile-value ${urgencyClass === 'urgent' ? 'red' : urgencyClass === 'warning' ? 'amber' : 'neutral'}">${r.days_waiting}d</div>
        <div class="tile-sub">${urgencyClass === 'urgent' ? 'URGENT' : r.status}</div>
      </div>
    </div>

    <!-- Required Skills -->
    <div class="rcc-skills-section">
      <span class="rcc-skills-label">Top Skills Required</span>
      <div class="rcc-skills-row">
        ${r.required_skills.map(s => `<span class="rcc-skill-pill">${s}</span>`).join('')}
      </div>
    </div>

    <!-- View Full RFP Button -->
    <div class="rcc-rfp-actions-row">
      <button class="rcc-btn-view-rfp" onclick="openRFPDocument('${r.id}')">
        <i class="fas fa-file-alt"></i> View Full RFP Document
      </button>
    </div>

    <!-- AI Recommended Staffing Model -->
    <div class="rcc-ai-insight">
      <div class="rcc-ai-insight-header">
        <div class="rcc-ai-icon"><i class="fas fa-robot"></i></div>
        <span>Recommended Staffing Model</span>
      </div>
      <p>${model.insight}</p>
    </div>

    <!-- Projected Margin Bar -->
    <div class="rcc-projected-margin">
      <span class="pm-label">Projected Margin</span>
      <div class="pm-bar">
        <div class="pm-fill ${healthColor}" style="width:${Math.min((model.projected_margin / 50) * 100, 100)}%"></div>
        <div class="pm-target" style="left:${(35 / 50) * 100}%"></div>
      </div>
      <span class="pm-value ${healthColor}">${model.projected_margin}%</span>
    </div>

    <!-- Team Slots Table -->
    <div class="rcc-staffing-table-wrap">
      <table class="rcc-staffing-table">
        <thead>
          <tr>
            <th>Role</th>
            <th>Candidate</th>
            <th>Match</th>
            <th>Cost/hr</th>
            <th>Margin</th>
            <th>Hrs/Wk</th>
            <th>Action</th>
          </tr>
        </thead>
        <tbody>
          ${data.slots.map((slot, i) => renderTeamSlotRow(slot, i)).join('')}
        </tbody>
      </table>
    </div>

    <!-- Team Diagnostics -->
    <div class="rcc-diagnostics">
      <div class="rcc-diag-card">
        <div class="diag-label">Total Cost</div>
        <div class="diag-value">${formatCurrency(model.weekly_cost * 16)}</div>
        <div class="diag-sub">${formatCurrency(model.weekly_cost)}/week &middot; ${Math.round((model.weekly_cost * 16 / r.estimated_deal_value) * 100)}% of value</div>
      </div>
      <div class="rcc-diag-card">
        <div class="diag-label">Seniority Mix</div>
        <div class="diag-value green">${model.seniority_mix}</div>
        <div class="diag-sub">Within optimal range</div>
      </div>
      <div class="rcc-diag-card">
        <div class="diag-label">Skill Coverage</div>
        <div class="diag-value ${model.skill_coverage >= 90 ? 'green' : 'amber'}">${model.skill_coverage}%</div>
        <div class="diag-sub">Gap: ${model.skill_gap}</div>
      </div>
    </div>
  `;

  document.getElementById('rcc-panel-actions').style.display = 'flex';
}

function renderRoleDetailRow(slot, index) {
  if (!slot.role_title && !slot.role_description) return '';
  return `
    <tr class="rcc-role-detail-row" id="role-detail-${index}" style="display:none;">
      <td colspan="7">
        <div class="rcc-role-detail">
          <div class="rcc-role-detail-header">
            <span class="rcc-role-detail-label">Role Description</span>
            <span class="rcc-role-detail-title">${slot.role_title || slot.slot}</span>
          </div>
          ${slot.role_description ? `<p class="rcc-role-detail-desc">${slot.role_description}</p>` : ''}
          ${(slot.required_skills && slot.required_skills.length) ? `
            <div class="rcc-role-detail-skills">
              <span class="rcc-role-detail-skills-label">Required Skills</span>
              ${slot.required_skills.map(s => `<span class="rcc-skill-pill small">${s}</span>`).join('')}
            </div>
          ` : ''}
        </div>
      </td>
    </tr>
  `;
}

function renderSlotLevelCell(slot, index) {
  return `
    <td class="rcc-level-cell">
      <div class="rcc-level-content">
        <span class="rcc-level-name">${slot.slot}</span>
        ${slot.role_title ? `<span class="rcc-role-title-sub">${slot.role_title}</span>` : ''}
      </div>
      <button class="rcc-role-info-btn" onclick="toggleRoleDetail(${index}, event)" title="View role details">
        <i class="fas fa-info-circle"></i>
      </button>
    </td>
  `;
}

function renderTeamSlotRow(slot, index) {
  const isSelected = selectedTeamSlots[index];
  const selectedCandidate = slotSelections[index];
  const detailRow = renderRoleDetailRow(slot, index);

  // If user has selected a candidate for this empty slot, show the filled row
  if (!slot.filled && selectedCandidate) {
    const isContractor = slot.slot === 'Contractor';
    const c = selectedCandidate;
    return `
      <tr class="swapped-in">
        ${renderSlotLevelCell(slot, index)}
        <td style="font-weight:600;">
          ${c.name} ${isContractor ? `<span style="color:var(--db-text-tertiary);font-size:0.7rem;font-weight:400;">${c.firm}</span>` : ''}
          <span style="color:var(--db-accent-green);font-size:0.7rem;font-weight:600;margin-left:4px;">NEW</span>
        </td>
        <td>${c.match ? `<span class="rcc-grade-badge ${gradeClass(typeof c.match === 'string' ? c.match : matchToGrade(c.match))}">${typeof c.match === 'string' ? c.match : matchToGrade(c.match)}</span>` : '<span style="color:var(--db-text-tertiary);font-size:0.75rem;">Contractor</span>'}</td>
        <td>${formatRate(c.cost_rate)}</td>
        <td>
          <div class="rcc-margin-cell ${getMarginClass(c.margin)}">
            ${Math.round(c.margin)}%
          </div>
        </td>
        <td>${slot.hours}</td>
        <td>
          <button class="rcc-btn-select selected" disabled>
            <i class="fas fa-check"></i> Selected
          </button>
        </td>
      </tr>
      ${detailRow}
    `;
  }

  if (!slot.filled) {
    const isContractor = slot.slot === 'Contractor';
    return `
      <tr>
        ${renderSlotLevelCell(slot, index)}
        <td><span class="rcc-team-slot-empty">(${isContractor ? 'TBD' : 'empty'})</span></td>
        <td>-</td>
        <td>-</td>
        <td>-</td>
        <td>${slot.hours}</td>
        <td>
          ${isContractor
            ? `<button class="rcc-btn-request" onclick="requestContractor(${index})"><i class="fas fa-file-signature"></i> Request</button>`
            : `<button class="rcc-btn-find" onclick="findCandidate(${index})"><i class="fas fa-search"></i> Find</button>`
          }
        </td>
      </tr>
      ${detailRow}
    `;
  }

  const c = slot.candidate;
  const matchClass = c.match >= 90 ? 'high' : 'medium';

  return `
    <tr>
      ${renderSlotLevelCell(slot, index)}
      <td style="font-weight:600;">${c.name}</td>
      <td><span class="rcc-grade-badge ${gradeClass(typeof c.match === 'string' ? c.match : matchToGrade(c.match))}">${typeof c.match === 'string' ? c.match : matchToGrade(c.match)}</span></td>
      <td>${formatRate(c.cost_rate)}</td>
      <td>
        <div class="rcc-margin-cell ${getMarginClass(c.margin)}">
          ${Math.round(c.margin)}%
        </div>
      </td>
      <td>${slot.hours}</td>
      <td>
        <button class="rcc-btn-select ${isSelected ? 'selected' : ''}" onclick="selectSlot(${index})">
          ${isSelected ? '<i class="fas fa-check"></i> Selected' : '<i class="fas fa-user-check"></i> Select'}
        </button>
      </td>
    </tr>
    ${detailRow}
  `;
}

function selectSlot(index) {
  selectedTeamSlots[index] = true;
  // Re-render just that button
  const btn = event.target.closest('.rcc-btn-select');
  if (btn) {
    btn.classList.add('selected');
    btn.innerHTML = '<i class="fas fa-check"></i> Selected';
  }
  showRCCToast('Candidate Selected', 'Team composition updated.');
}

async function findCandidate(index) {
  let candidates = (MOCK_SLOT_CANDIDATES[currentRfpId] || {})[index];

  // Try real VSI search when not in mock mode
  if (!USE_MOCK_DATA && currentRfpId) {
    const teamData = MOCK_RFP_TEAMS[currentRfpId];
    const slot = teamData ? teamData.slots[index] : null;
    if (slot) {
      try {
        // Show loading animation while searching
        const loadingRow = document.createElement('tr');
        loadingRow.id = 'slot-candidates-section';
        loadingRow.className = 'slot-candidates-row';
        loadingRow.innerHTML = '<td colspan="7"><div class="rcc-find-loading"><i class="fas fa-spinner fa-spin"></i> Searching for matching candidates...</div></td>';
        const existing2 = document.getElementById('slot-candidates-section');
        if (existing2) existing2.remove();
        const tbody2 = document.querySelector('.rcc-staffing-table tbody');
        const rows2 = tbody2.querySelectorAll('tr');
        let insertAfter = null;
        let rc = 0;
        for (const row of rows2) {
          if (!row.classList.contains('slot-candidates-row')) {
            if (rc === index) { insertAfter = row; break; }
            rc++;
          }
        }
        if (insertAfter) insertAfter.insertAdjacentElement('afterend', loadingRow);

        // Collect already-selected candidate IDs to exclude
        const excludeIds = Object.values(slotSelections).filter(c => c && c.id).map(c => c.id);

        const res = await fetch(`/api/rcc/rfps/${currentRfpId}/find-candidates`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            required_skills: slot.required_skills || [],
            seniority: slot.slot || 'Consultant',
            hours: slot.hours || 40,
            exclude_ids: excludeIds
          })
        });
        const json = await res.json();
        if (json.status === 'success' && json.data && json.data.length > 0) {
          candidates = json.data;
          // Store for selectSlotCandidate() to find later
          if (!MOCK_SLOT_CANDIDATES[currentRfpId]) MOCK_SLOT_CANDIDATES[currentRfpId] = {};
          MOCK_SLOT_CANDIDATES[currentRfpId][index] = candidates;
          console.log(`RCC: Loaded ${candidates.length} slot candidates from Databricks (${json.timing_ms}ms)`);
        } else {
          console.log(`RCC: Falling back to mock slot candidates (${json.message || 'no data'})`);
        }
      } catch (e) {
        console.log('RCC: Falling back to mock slot candidates (API error)', e);
      }
    }
  }

  if (!candidates || candidates.length === 0) {
    showRCCToast('No Results', 'No matching internal candidates found for this role.');
    return;
  }

  // Toggle expansion
  if (expandedSlotIndex === index) {
    expandedSlotIndex = null;
    const existing = document.getElementById('slot-candidates-section');
    if (existing) existing.remove();
    return;
  }
  expandedSlotIndex = index;

  // Remove any existing expansion
  const existing = document.getElementById('slot-candidates-section');
  if (existing) existing.remove();

  // Find the button's row and insert after it
  const tbody = document.querySelector('.rcc-staffing-table tbody');
  const rows = tbody.querySelectorAll('tr');
  let targetRow = null;
  let rowCount = 0;
  for (const row of rows) {
    if (!row.classList.contains('slot-candidates-row')) {
      if (rowCount === index) { targetRow = row; break; }
      rowCount++;
    }
  }

  if (!targetRow) return;

  const expansionRow = document.createElement('tr');
  expansionRow.id = 'slot-candidates-section';
  expansionRow.className = 'slot-candidates-row';
  expansionRow.innerHTML = `
    <td colspan="7" style="padding:0;">
      <div class="rcc-slot-candidates">
        <div class="rcc-slot-candidates-header">
          <i class="fas fa-search"></i> Vector Search Results &middot; ${candidates.length} matches found
        </div>
        ${candidates.map(c => `
          <div class="rcc-slot-candidate-card">
            <div class="rcc-slot-candidate-info">
              <div class="rcc-slot-candidate-name">${c.name}</div>
              <div class="rcc-slot-candidate-detail">${c.seniority} &middot; ${c.availability}</div>
              <div class="rcc-slot-candidate-skills">${c.skills.map(s => `<span class="rcc-skill-pill small">${s}</span>`).join('')}</div>
            </div>
            <div class="rcc-slot-candidate-stats">
              <span class="rcc-grade-badge ${gradeClass(typeof c.match === 'string' ? c.match : matchToGrade(c.match))}">${typeof c.match === 'string' ? c.match : matchToGrade(c.match)}</span>
              <span class="rcc-slot-stat">${formatRate(c.cost_rate)}</span>
              <span class="rcc-slot-stat">
                <span class="rcc-margin-cell ${getMarginClass(c.margin)}">${Math.round(c.margin)}%</span>
              </span>
            </div>
            <button class="rcc-btn-swap" onclick="selectSlotCandidate(${index}, '${c.id}')">
              <i class="fas fa-arrow-right"></i> Select
            </button>
          </div>
        `).join('')}
      </div>
    </td>
  `;

  targetRow.insertAdjacentElement('afterend', expansionRow);
  expansionRow.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

function requestContractor(index) {
  let candidates = (MOCK_CONTRACTOR_CANDIDATES[currentRfpId] || {})[index];

  // If no contractors for this specific RFP/slot, provide generic AI/SQL contractor pools
  // Different pool per slot so each contractor role gets unique candidates
  if (!candidates || candidates.length === 0) {
    const contractorPools = [
      [ // Pool A — AI Testing specialists
        { id: `CT_${index}_1`, name: "Alex Rivera", firm: "CloudBridge Consulting", cost_rate: 145, specialization: "AI Testing & SQL Automation", margin: 22, availability: "2 weeks notice" },
        { id: `CT_${index}_2`, name: "Samira Osei", firm: "TechForce Partners", cost_rate: 135, specialization: "AI/ML Pipeline Validation", margin: 25, availability: "Available now" },
        { id: `CT_${index}_3`, name: "Brandon Wells", firm: "Apex Staffing Solutions", cost_rate: 155, specialization: "SQL Optimization & AI QA", margin: 18, availability: "1 week notice" }
      ],
      [ // Pool B — AI Data Validation specialists
        { id: `CT_${index}_4`, name: "Lena Petrova", firm: "DataBridge Analytics", cost_rate: 140, specialization: "AI Data Reconciliation & SQL", margin: 23, availability: "Available now" },
        { id: `CT_${index}_5`, name: "Marcus Webb", firm: "QualityFirst Consulting", cost_rate: 130, specialization: "SQL Testing & AI Validation", margin: 27, availability: "1 week notice" },
        { id: `CT_${index}_6`, name: "Fatima Al-Rashid", firm: "Precision Data Partners", cost_rate: 150, specialization: "AI-Powered Data QA", margin: 20, availability: "Available now" }
      ]
    ];
    // Count how many contractor slots have already been filled to pick the right pool
    const filledContractorCount = Object.keys(MOCK_CONTRACTOR_CANDIDATES[currentRfpId] || {}).length;
    candidates = contractorPools[filledContractorCount % contractorPools.length];
    // Cache for selectContractorCandidate to find later
    if (!MOCK_CONTRACTOR_CANDIDATES[currentRfpId]) MOCK_CONTRACTOR_CANDIDATES[currentRfpId] = {};
    MOCK_CONTRACTOR_CANDIDATES[currentRfpId][index] = candidates;
  }

  if (!candidates || candidates.length === 0) {
    showRCCToast('No Results', 'No contractor options available for this role.');
    return;
  }

  // Toggle expansion
  if (expandedSlotIndex === index) {
    expandedSlotIndex = null;
    const existing = document.getElementById('slot-candidates-section');
    if (existing) existing.remove();
    return;
  }
  expandedSlotIndex = index;

  // Remove any existing expansion
  const existing = document.getElementById('slot-candidates-section');
  if (existing) existing.remove();

  // Find the button's row and insert after it
  const tbody = document.querySelector('.rcc-staffing-table tbody');
  const rows = tbody.querySelectorAll('tr');
  let targetRow = null;
  let rowCount = 0;
  for (const row of rows) {
    if (!row.classList.contains('slot-candidates-row')) {
      if (rowCount === index) { targetRow = row; break; }
      rowCount++;
    }
  }

  if (!targetRow) return;

  const expansionRow = document.createElement('tr');
  expansionRow.id = 'slot-candidates-section';
  expansionRow.className = 'slot-candidates-row';
  expansionRow.innerHTML = `
    <td colspan="7" style="padding:0;">
      <div class="rcc-slot-candidates contractor">
        <div class="rcc-no-internal-notice">
          <i class="fas fa-exclamation-triangle"></i>
          No internal resources matched this role. The system recommends external contractors for this position.
        </div>
        <div class="rcc-slot-candidates-header">
          <i class="fas fa-building"></i> Contractor Options &middot; ${candidates.length} available
        </div>
        ${candidates.map(c => `
          <div class="rcc-slot-candidate-card contractor">
            <div class="rcc-slot-candidate-info">
              <div class="rcc-slot-candidate-name">${c.name}</div>
              <div class="rcc-slot-candidate-detail">${c.firm} &middot; ${c.availability}</div>
              <div class="rcc-slot-candidate-skills"><span class="rcc-skill-pill small contractor">${c.specialization}</span></div>
            </div>
            <div class="rcc-slot-candidate-stats">
              <span class="rcc-slot-stat">${formatRate(c.cost_rate)}</span>
              <span class="rcc-slot-stat">
                <span class="rcc-margin-cell ${getMarginClass(c.margin)}">${Math.round(c.margin)}%</span>
              </span>
            </div>
            <button class="rcc-btn-swap" onclick="selectContractorCandidate(${index}, '${c.id}')">
              <i class="fas fa-arrow-right"></i> Select
            </button>
          </div>
        `).join('')}
      </div>
    </td>
  `;

  targetRow.insertAdjacentElement('afterend', expansionRow);
  expansionRow.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

function selectSlotCandidate(slotIndex, candidateId) {
  const candidates = (MOCK_SLOT_CANDIDATES[currentRfpId] || {})[slotIndex];
  const candidate = candidates ? candidates.find(c => c.id === candidateId) : null;
  if (!candidate) return;

  slotSelections[slotIndex] = candidate;
  expandedSlotIndex = null;

  // Re-render the RFP panel
  const data = MOCK_RFP_TEAMS[currentRfpId];
  if (data) renderRFPPanel(data);

  showRCCToast('Candidate Selected', `<strong>${candidate.name}</strong> added to the team.`);
}

function selectContractorCandidate(slotIndex, candidateId) {
  const candidates = (MOCK_CONTRACTOR_CANDIDATES[currentRfpId] || {})[slotIndex];
  const candidate = candidates ? candidates.find(c => c.id === candidateId) : null;
  if (!candidate) return;

  slotSelections[slotIndex] = candidate;
  expandedSlotIndex = null;

  // Re-render the RFP panel
  const data = MOCK_RFP_TEAMS[currentRfpId];
  if (data) renderRFPPanel(data);

  showRCCToast('Contractor Selected', `<strong>${candidate.name}</strong> (${candidate.firm}) added to the team.`);
}


// ===========================
// PANEL OPEN / CLOSE
// ===========================

function openPanel() {
  document.getElementById('rcc-panel-overlay').classList.add('active');
  document.getElementById('rcc-panel').classList.add('active');
  document.body.style.overflow = 'hidden';
}

function closePanel() {
  // Close chat if open and reset for next panel
  closeAIChat();
  aiChatMessages = [];
  aiChatContext = null;
  // Start panel close animation
  document.getElementById('rcc-panel-overlay').classList.remove('active');
  document.getElementById('rcc-panel').classList.remove('active');
  document.body.style.overflow = '';
  currentView = 'overview';
  // Delay overview re-render until panel slide-out animation completes (400ms)
  // This prevents the flicker caused by DOM rebuild behind the translucent overlay
  setTimeout(() => {
    renderOverview();
  }, 420);
}


// ===========================
// FILTER HANDLERS
// ===========================

function onFilterChange() {
  filterRegion = document.getElementById('filter-region').value;
  filterPartner = document.getElementById('filter-partner').value;
  renderOverview();
}

function setHealthFilter(btn, value) {
  filterHealth = value;
  // Update toggle buttons
  document.querySelectorAll('.rcc-filter-toggle button').forEach(b => b.classList.remove('active'));
  btn.classList.add('active');
  renderOverview();
}


// ===========================
// PANEL ACTIONS
// ===========================

function submitChanges() {
  if (currentView === 'project') {
    const swapCount = Object.keys(swapsPerformed).length;
    if (swapCount === 0) {
      showRCCToast('No Changes', 'No staffing changes have been made yet.');
      return;
    }

    // Calculate projected margin for persistence
    const data = MOCK_STAFFING[currentProjectId];
    let totalWeightedMargin = 0;
    let totalHours = 0;
    const swapDetails = [];

    data.staff.forEach(s => {
      if (swapsPerformed[s.id] !== undefined) {
        const candidates = MOCK_SWAP_CANDIDATES[s.id] || [];
        const swappedCandidate = candidates.find(c => c.id === swapsPerformed[s.id]);
        if (swappedCandidate) {
          totalWeightedMargin += swappedCandidate.new_margin * s.hours_per_week;
          swapDetails.push({
            originalName: s.name,
            newName: swappedCandidate.name,
            originalMargin: s.margin,
            newMargin: swappedCandidate.new_margin
          });
        } else {
          totalWeightedMargin += s.margin * s.hours_per_week;
        }
      } else {
        totalWeightedMargin += s.margin * s.hours_per_week;
      }
      totalHours += s.hours_per_week;
    });

    const projectedMargin = Math.round(totalWeightedMargin / totalHours);

    // Persist to submittedProjects
    submittedProjects[currentProjectId] = {
      swaps: { ...swapsPerformed },
      projectedMargin: projectedMargin,
      originalMargin: data.project.actual_margin,
      swapCount: swapCount,
      swapDetails: swapDetails,
      submittedAt: new Date()
    };

    // Show confirmation modal instead of immediately closing
    showProjectConfirmModal(currentProjectId, swapCount, projectedMargin, swapDetails, data);

  } else if (currentView === 'rfp') {
    const data = MOCK_RFP_TEAMS[currentRfpId];
    if (!data) return;

    const rfp = data.rfp;

    // Count filled slots: pre-filled + selected + newly selected via slotSelections
    let filledSlots = 0;
    let internalCount = 0;
    let contractorCount = 0;
    let totalWeightedMargin = 0;
    let totalHours = 0;
    let weeklyTotal = 0;

    data.slots.forEach((slot, i) => {
      const newlySelected = slotSelections[i];
      const isPreSelected = selectedTeamSlots[i];
      const isFilled = slot.filled || newlySelected;

      if (isFilled) {
        filledSlots++;
        const c = newlySelected || slot.candidate;
        if (slot.slot === 'Contractor' || (newlySelected && newlySelected.firm)) {
          contractorCount++;
        } else {
          internalCount++;
        }
        totalWeightedMargin += (c.margin || 0) * slot.hours;
        weeklyTotal += (c.cost_rate || 0) * slot.hours;
      } else if (isPreSelected && slot.candidate) {
        filledSlots++;
        internalCount++;
        totalWeightedMargin += slot.candidate.margin * slot.hours;
        weeklyTotal += (slot.candidate.cost_rate || 0) * slot.hours;
      }
      totalHours += slot.hours;
    });

    const projectedMargin = totalHours > 0 ? Math.round((totalWeightedMargin / totalHours) * 10) / 10 : 0;
    const originalUnfilled = data.slots.filter(s => !s.filled).length;

    submittedRFPs[currentRfpId] = {
      filledSlots: filledSlots,
      totalPositions: data.slots.length,
      projectedMargin: projectedMargin,
      internalCount: internalCount,
      contractorCount: contractorCount,
      originalUnfilled: originalUnfilled,
      slotSelections: { ...slotSelections },
      submittedAt: new Date()
    };

    // Show confirmation modal instead of immediately closing
    showRFPConfirmModal(currentRfpId, filledSlots, projectedMargin, weeklyTotal);
  }
}

function resetChanges() {
  if (currentView === 'project' && currentProjectId) {
    swapsPerformed = {};
    expandedSwapStaffId = null;
    const data = MOCK_STAFFING[currentProjectId];
    if (data) renderProjectPanel(data);
  } else if (currentView === 'rfp') {
    selectedTeamSlots = {};
    slotSelections = {};
    expandedSlotIndex = null;
    const data = MOCK_RFP_TEAMS[currentRfpId];
    if (data) renderRFPPanel(data);
  }
}


// ===========================
// TOAST
// ===========================

let rccToastTimer = null;

function showRCCToast(title, detail) {
  const toast = document.getElementById('rcc-toast');
  const textEl = document.getElementById('rcc-toast-text');
  textEl.innerHTML = `<strong>${title}</strong><span>${detail}</span>`;

  if (rccToastTimer) clearTimeout(rccToastTimer);
  toast.classList.add('visible');

  rccToastTimer = setTimeout(() => {
    toast.classList.remove('visible');
  }, 4000);
}


// ===========================
// GRADE CONVERSION
// ===========================

function matchToGrade(pct) {
  if (pct >= 95) return 'A+';
  if (pct >= 90) return 'A';
  if (pct >= 85) return 'B+';
  if (pct >= 80) return 'B';
  if (pct >= 75) return 'C+';
  if (pct >= 70) return 'C';
  if (pct >= 65) return 'D+';
  if (pct >= 60) return 'D';
  return 'F';
}

function gradeClass(grade) {
  if (grade.startsWith('A')) return 'grade-a';
  if (grade.startsWith('B')) return 'grade-b';
  if (grade.startsWith('C')) return 'grade-c';
  return 'grade-d';
}


// ===========================
// PROJECT SUBMIT CONFIRMATION MODAL
// ===========================

function showProjectConfirmModal(projectId, swapCount, projectedMargin, swapDetails, data) {
  const modal = document.createElement('div');
  modal.className = 'rcc-confirm-modal';
  modal.id = 'project-confirm-modal';
  modal.innerHTML = `
    <div class="rcc-confirm-backdrop" onclick="dismissProjectConfirm()"></div>
    <div class="rcc-confirm-content">
      <div class="rcc-confirm-icon">
        <i class="fas fa-check-circle"></i>
      </div>
      <h3 class="rcc-confirm-title">Changes Submitted</h3>
      <p class="rcc-confirm-text">
        ${swapCount} staffing change${swapCount > 1 ? 's' : ''} submitted. Career advisors and project leads have been notified via email.<br><br>
        Would you like to generate a staffing change summary for your records?
      </p>
      <div class="rcc-confirm-actions">
        <button class="rcc-confirm-btn primary" id="project-confirm-yes" onclick="generateStaffingChangePDF('${projectId}')">
          <i class="fas fa-file-pdf"></i> Yes, Generate Summary
        </button>
        <button class="rcc-confirm-btn secondary" onclick="dismissProjectConfirm()">
          No Thanks
        </button>
      </div>
    </div>
  `;
  document.body.appendChild(modal);
  requestAnimationFrame(() => modal.classList.add('active'));
}

function dismissProjectConfirm() {
  const modal = document.getElementById('project-confirm-modal');
  if (!modal) return;
  modal.classList.remove('active');
  setTimeout(() => {
    modal.remove();
    showRCCToast('Changes Submitted', 'Staffing changes submitted. Notifications sent.');
    setTimeout(() => {
      swapsPerformed = {};
      expandedSwapStaffId = null;
      closePanel();
    }, 400);
  }, 300);
}

async function generateStaffingChangePDF(projectId) {
  const btn = document.getElementById('project-confirm-yes');
  if (btn) {
    btn.disabled = true;
    btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Generating PDF...';
  }

  try {
    const data = MOCK_STAFFING[projectId];
    const project = data.project;
    const submitted = submittedProjects[projectId];

    // Build swap details with role info
    const swapPayload = [];
    data.staff.forEach(s => {
      if (swapsPerformed[s.id] !== undefined) {
        const candidates = MOCK_SWAP_CANDIDATES[s.id] || [];
        const swapped = candidates.find(c => c.id === swapsPerformed[s.id]);
        if (swapped) {
          swapPayload.push({
            original_name: s.name,
            original_role: s.role,
            original_seniority: s.seniority,
            original_margin: s.margin,
            new_name: swapped.name,
            new_seniority: swapped.seniority,
            new_margin: swapped.new_margin,
          });
        }
      }
    });

    const payload = {
      project_name: project.project_name,
      client_name: project.client_name,
      partner_name: project.partner_name,
      contract_value: project.contract_value,
      original_margin: project.actual_margin,
      projected_margin: submitted ? submitted.projectedMargin : 0,
      margin_target: project.margin_target,
      swaps: swapPayload,
    };

    const response = await fetch('/api/generate-staffing-change-pdf', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });

    if (!response.ok) throw new Error(`Server returned ${response.status}`);

    const blob = await response.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    const safeName = project.project_name.replace(/[^a-zA-Z0-9]/g, '_').substring(0, 40);
    a.href = url;
    a.download = `Staffing_Change_Summary_${safeName}.pdf`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);

    const modal = document.getElementById('project-confirm-modal');
    if (modal) {
      modal.classList.remove('active');
      setTimeout(() => modal.remove(), 300);
    }

    showRCCToast('Summary Downloaded', 'Staffing change summary PDF has been generated.');
    setTimeout(() => {
      swapsPerformed = {};
      expandedSwapStaffId = null;
      closePanel();
    }, 600);

  } catch (error) {
    console.error('Error generating staffing change PDF:', error);
    if (btn) {
      btn.disabled = false;
      btn.innerHTML = '<i class="fas fa-file-pdf"></i> Yes, Generate Summary';
    }
    showRCCToast('Generation Failed', 'Could not generate PDF. Please try again.');
  }
}


// ===========================
// RFP SUBMIT CONFIRMATION MODAL
// ===========================

function showRFPConfirmModal(rfpId, filledSlots, projectedMargin, weeklyTotal) {
  const modal = document.createElement('div');
  modal.className = 'rcc-confirm-modal';
  modal.id = 'rfp-confirm-modal';
  modal.innerHTML = `
    <div class="rcc-confirm-backdrop" onclick="dismissRFPConfirm()"></div>
    <div class="rcc-confirm-content">
      <div class="rcc-confirm-icon">
        <i class="fas fa-check-circle"></i>
      </div>
      <h3 class="rcc-confirm-title">Team Reserved</h3>
      <p class="rcc-confirm-text">
        ${filledSlots} positions filled with a projected margin of ${projectedMargin}%.
        Would you like to generate a response to the RFP that includes the proposed team?
      </p>
      <div class="rcc-confirm-actions">
        <button class="rcc-confirm-btn primary" id="rfp-confirm-yes" onclick="generateRFPResponse('${rfpId}')">
          <i class="fas fa-file-pdf"></i> Yes, Generate Response
        </button>
        <button class="rcc-confirm-btn secondary" onclick="dismissRFPConfirm()">
          No Thanks
        </button>
      </div>
    </div>
  `;
  document.body.appendChild(modal);
  requestAnimationFrame(() => modal.classList.add('active'));
}

function dismissRFPConfirm() {
  const modal = document.getElementById('rfp-confirm-modal');
  if (!modal) return;
  modal.classList.remove('active');
  setTimeout(() => {
    modal.remove();
    showRCCToast('Team Proposed', 'Team proposal sent to the engagement partner.');
    setTimeout(() => {
      selectedTeamSlots = {};
      slotSelections = {};
      expandedSlotIndex = null;
      closePanel();
    }, 400);
  }, 300);
}

async function generateRFPResponse(rfpId) {
  const btn = document.getElementById('rfp-confirm-yes');
  if (btn) {
    btn.disabled = true;
    btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Generating PDF...';
  }

  try {
    const data = MOCK_RFP_TEAMS[rfpId];
    const rfp = data.rfp;
    const doc = MOCK_RFP_DOCUMENTS[rfpId] || {};

    // Build team members array — only include members the user explicitly selected or confirmed
    const teamMembers = [];
    data.slots.forEach((slot, i) => {
      const userSelected = slotSelections[i]; // user picked a candidate for an empty slot
      const userConfirmed = selectedTeamSlots[i]; // user clicked "Select" on a pre-filled slot

      // Only include if user explicitly acted on this slot
      if (userSelected) {
        // User picked a new candidate (Find/Request)
        const isContractor = slot.slot === 'Contractor' || !!userSelected.firm;
        teamMembers.push({
          name: userSelected.name,
          role_title: slot.role_title || slot.slot,
          level: slot.slot,
          hours_per_week: slot.hours,
          cost_rate: userSelected.cost_rate || 0,
          skills: userSelected.skills || slot.required_skills || [],
          is_contractor: isContractor,
          firm: userSelected.firm || '',
        });
      } else if (userConfirmed && slot.candidate) {
        // User clicked "Select" on a pre-filled candidate
        const isContractor = slot.slot === 'Contractor';
        teamMembers.push({
          name: slot.candidate.name,
          role_title: slot.role_title || slot.slot,
          level: slot.slot,
          hours_per_week: slot.hours,
          cost_rate: slot.candidate.cost_rate || 0,
          skills: slot.required_skills || [],
          is_contractor: isContractor,
          firm: '',
        });
      }
    });

    // Compute weekly cost
    let weeklyTotal = 0;
    teamMembers.forEach(m => {
      weeklyTotal += m.cost_rate * m.hours_per_week;
    });

    const submitted = submittedRFPs[rfpId];
    const projectedMargin = submitted ? submitted.projectedMargin : 0;

    const payload = {
      rfp_id: rfpId,
      project_title: rfp.project_title,
      client_name: rfp.client_name,
      rfp_number: doc.rfp_number || rfpId,
      deal_value: rfp.estimated_deal_value,
      duration_weeks: 16,
      partner_name: rfp.assigned_partner,
      required_skills: rfp.required_skills || [],
      team_members: teamMembers,
      projected_margin: projectedMargin,
      weekly_cost: weeklyTotal,
      executive_summary: doc.sections ? doc.sections.executive_summary : '',
      scope_of_work: doc.sections ? doc.sections.scope_of_work : '',
      timeline: doc.sections ? doc.sections.timeline : '',
    };

    const response = await fetch('/api/generate-rfp-response', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });

    if (!response.ok) {
      throw new Error(`Server returned ${response.status}`);
    }

    const blob = await response.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    const safeTitle = rfp.project_title.replace(/[^a-zA-Z0-9]/g, '_').substring(0, 40);
    a.href = url;
    a.download = `RFP_Response_${rfpId}_${safeTitle}.pdf`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);

    // Close modal and panel
    const modal = document.getElementById('rfp-confirm-modal');
    if (modal) {
      modal.classList.remove('active');
      setTimeout(() => modal.remove(), 300);
    }

    showRCCToast('RFP Response Downloaded', 'PDF has been generated and downloaded.');

    setTimeout(() => {
      selectedTeamSlots = {};
      slotSelections = {};
      expandedSlotIndex = null;
      closePanel();
    }, 600);

  } catch (error) {
    console.error('Error generating RFP response:', error);
    if (btn) {
      btn.disabled = false;
      btn.innerHTML = '<i class="fas fa-file-pdf"></i> Yes, Generate Response';
    }
    showRCCToast('Generation Failed', 'Could not generate PDF. Please try again.');
  }
}


// ===========================
// ROLE DETAIL TOGGLE
// ===========================

function toggleRoleDetail(index, event) {
  event.stopPropagation();
  const detailRow = document.getElementById(`role-detail-${index}`);
  if (!detailRow) return;
  const isVisible = detailRow.style.display !== 'none';
  detailRow.style.display = isVisible ? 'none' : 'table-row';
  const btn = event.currentTarget;
  btn.classList.toggle('expanded', !isVisible);
}


// ===========================
// VIEW FULL RFP DOCUMENT
// ===========================

async function openRFPDocument(rfpId) {
  let doc = MOCK_RFP_DOCUMENTS[rfpId];
  let useRawContent = false;
  let rawContent = '';

  // Show loading modal immediately for real data
  if (!USE_MOCK_DATA && !doc) {
    const loadingModal = document.createElement('div');
    loadingModal.className = 'rcc-rfp-modal';
    loadingModal.id = 'rfp-document-modal';
    loadingModal.innerHTML = `
      <div class="rcc-rfp-modal-backdrop" onclick="closeRFPDocument()"></div>
      <div class="rcc-rfp-modal-content">
        <div class="rcc-rfp-modal-body" style="display:flex;align-items:center;justify-content:center;min-height:300px;">
          <div style="text-align:center;color:var(--db-text-secondary);">
            <i class="fas fa-spinner fa-spin" style="font-size:1.5rem;color:var(--db-accent-primary);margin-bottom:12px;display:block;"></i>
            Loading RFP document...
          </div>
        </div>
      </div>
    `;
    document.body.appendChild(loadingModal);
    requestAnimationFrame(() => loadingModal.classList.add('active'));
  }

  // Try to load real document from API
  if (!USE_MOCK_DATA) {
    try {
      const res = await fetch(`/api/rcc/rfps/${rfpId}/document`);
      const json = await res.json();
      if (json.status === 'success' && json.data && json.data.content) {
        rawContent = json.data.content;
        doc = {
          title: json.data.title,
          client: json.data.client,
          rfp_number: json.data.rfp_number,
        };
        useRawContent = true;
        console.log(`RCC: Loaded RFP document for ${rfpId} from Databricks (${rawContent.length} chars)`);
      }
    } catch (e) {
      console.log('RCC: Falling back to mock RFP document', e);
    }
  }

  if (!doc && !useRawContent) {
    showRCCToast('Not Available', 'Full RFP document is not available for this proposal.');
    return;
  }

  let sectionsHtml = '';
  if (useRawContent) {
    // Full markdown-to-HTML conversion
    sectionsHtml = rawContent
      .split('\n')
      .map(line => {
        const trimmed = line.trim();
        // Skip empty lines (handle spacing via CSS)
        if (!trimmed) return '<br>';
        // Horizontal rules
        if (/^-{3,}$/.test(trimmed) || /^\*{3,}$/.test(trimmed)) return '<hr style="border:none;border-top:1px solid rgba(0,0,0,0.06);margin:16px 0;">';
        // H2: ## Header or **N. Header**
        const h2Match = trimmed.match(/^#{1,2}\s+(.+)/) || trimmed.match(/^\*\*(\d+\.\s+.+?)\*\*$/);
        if (h2Match) return `<h4 style="color:var(--db-accent-blue);margin:24px 0 8px 0;">${h2Match[1].replace(/\*\*/g, '').replace(/#+\s*/, '')}</h4>`;
        // H3: ### Sub-header
        const h3Match = trimmed.match(/^#{3,}\s+(.+)/);
        if (h3Match) return `<h5 style="color:var(--text-primary);margin:16px 0 6px 0;font-size:0.95rem;">${h3Match[1]}</h5>`;
        // List items: - item or * item or numbered
        if (/^[-*]\s+/.test(trimmed)) return `<li style="margin:4px 0 4px 20px;">${trimmed.replace(/^[-*]\s+/, '').replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')}</li>`;
        if (/^\d+\.\s+/.test(trimmed) && trimmed.length < 200) return `<li style="margin:4px 0 4px 20px;">${trimmed.replace(/^\d+\.\s+/, '').replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')}</li>`;
        // Regular paragraph: convert bold markers
        return `<p style="margin:6px 0;">${trimmed.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')}</p>`;
      })
      .join('\n');
    // Wrap in a section div
    sectionsHtml = `<div class="rfp-section">${sectionsHtml}</div>`;
  } else {
    const sectionOrder = [
      { key: 'executive_summary', label: '1. Executive Summary' },
      { key: 'scope_of_work', label: '2. Scope of Work' },
      { key: 'timeline', label: '3. Timeline & Milestones' },
      { key: 'technical_requirements', label: '4. Technical Requirements' },
      { key: 'team_requirements', label: '5. Team Requirements' },
      { key: 'evaluation_criteria', label: '6. Evaluation Criteria' },
      { key: 'commercial_terms', label: '7. Commercial Terms' },
      { key: 'submission_instructions', label: '8. Submission Instructions' }
    ];

    sectionsHtml = sectionOrder.map(s => {
      const content = doc.sections[s.key];
      if (!content) return '';
      return `<div class="rfp-section"><h4>${s.label}</h4>${content}</div>`;
    }).join('');
  }

  // Remove loading modal if it exists
  const existingModal = document.getElementById('rfp-document-modal');
  if (existingModal) existingModal.remove();

  const modal = document.createElement('div');
  modal.className = 'rcc-rfp-modal';
  modal.id = 'rfp-document-modal';
  modal.innerHTML = `
    <div class="rcc-rfp-modal-backdrop" onclick="closeRFPDocument()"></div>
    <div class="rcc-rfp-modal-content">
      <div class="rcc-rfp-modal-header">
        <div>
          <h3>${doc.title}</h3>
          <p>${doc.client} &middot; ${doc.rfp_number}</p>
        </div>
        <button class="rcc-rfp-modal-close" onclick="closeRFPDocument()" aria-label="Close RFP document">
          <i class="fas fa-times"></i>
        </button>
      </div>
      <div class="rcc-rfp-modal-body">
        ${doc.issue_date ? `<div class="rfp-meta">
          <span><i class="fas fa-calendar-alt"></i> Issued: ${doc.issue_date}</span>
          <span class="rfp-meta-sep">&middot;</span>
          <span><i class="fas fa-clock"></i> Due: ${doc.due_date}</span>
          <span class="rfp-meta-sep">&middot;</span>
          <span><i class="fas fa-user"></i> Contact: ${doc.contact}</span>
        </div>` : ''}
        ${sectionsHtml}
      </div>
    </div>
  `;
  document.body.appendChild(modal);
  // Trigger animation on next frame
  requestAnimationFrame(() => modal.classList.add('active'));
}

function closeRFPDocument() {
  const modal = document.getElementById('rfp-document-modal');
  if (!modal) return;
  modal.classList.remove('active');
  setTimeout(() => modal.remove(), 300);
}


// ===========================
// KEYBOARD SHORTCUTS
// ===========================

document.addEventListener('keydown', function(e) {
  if (e.key === 'Escape') {
    // Close RFP document modal first if open
    const rfpModal = document.getElementById('rfp-document-modal');
    if (rfpModal) {
      closeRFPDocument();
      return;
    }
    if (currentView !== 'overview') {
      closePanel();
    }
  }
});


// ===========================
// LIVE DATA LOADING (with mock fallback)
// ===========================

// Set to true to force mock data (e.g., for demo recording). Set to false to use live Databricks data.
let USE_MOCK_DATA = false;

let rccDataSource = 'mock'; // 'databricks' or 'mock'

// Toggle between Production (live data) and Demo (mock data) mode
function toggleDataMode(isDemoMode) {
  USE_MOCK_DATA = isDemoMode;

  // Update label
  const label = document.getElementById('rcc-mode-label');
  if (label) {
    label.textContent = isDemoMode ? 'Demo' : 'Production';
    label.className = 'rcc-mode-label' + (isDemoMode ? ' demo-mode' : '');
  }

  // Show notification toast
  showModeToast(isDemoMode ? 'Demo Mode' : 'Production Mode', isDemoMode);

  // Reload data with new mode
  loadRCCData();
}

function showModeToast(message, isDemo) {
  // Remove existing toast
  const existing = document.getElementById('rcc-mode-toast');
  if (existing) existing.remove();

  const toast = document.createElement('div');
  toast.id = 'rcc-mode-toast';
  toast.className = `rcc-mode-toast ${isDemo ? 'demo' : 'production'}`;
  toast.innerHTML = `<i class="fas ${isDemo ? 'fa-flask' : 'fa-database'}"></i>&nbsp; Switched to ${message} — ${isDemo ? 'using mock data' : 'using live Databricks data'}`;
  document.body.appendChild(toast);

  requestAnimationFrame(() => toast.classList.add('active'));
  setTimeout(() => {
    toast.classList.remove('active');
    setTimeout(() => toast.remove(), 300);
  }, 3000);
}

// Initialize toggle state on page load
function initModeToggle() {
  const toggle = document.getElementById('mode-toggle-input');
  const label = document.getElementById('rcc-mode-label');
  if (toggle) {
    toggle.checked = USE_MOCK_DATA;
  }
  if (label) {
    label.textContent = USE_MOCK_DATA ? 'Demo' : 'Production';
    label.className = 'rcc-mode-label' + (USE_MOCK_DATA ? ' demo-mode' : '');
  }
}

async function loadRCCData() {
  if (!USE_MOCK_DATA) {
    // Try to load real projects
    try {
      const projRes = await fetch('/api/rcc/projects');
      const projJson = await projRes.json();
      if (projJson.status === 'success' && projJson.data && projJson.data.length > 0) {
        MOCK_PROJECTS = projJson.data;
        rccDataSource = 'databricks';
        console.log(`RCC: Loaded ${projJson.data.length} projects from Databricks`);
      } else {
        console.log('RCC: Using mock projects (API returned no data)');
      }
    } catch (e) {
      console.log('RCC: Using mock projects (API unavailable)');
    }

    // Try to load real RFPs
    try {
      const rfpRes = await fetch('/api/rcc/rfps');
      const rfpJson = await rfpRes.json();
      if (rfpJson.status === 'success' && rfpJson.data && rfpJson.data.length > 0) {
        MOCK_RFPS = rfpJson.data;
        console.log(`RCC: Loaded ${rfpJson.data.length} RFPs from Databricks`);
      } else {
        console.log('RCC: Using mock RFPs (API returned no data)');
      }
    } catch (e) {
      console.log('RCC: Using mock RFPs (API unavailable)');
    }
  } else {
    console.log('RCC: Using mock data (USE_MOCK_DATA = true)');
  }

  // Render with whatever data we have
  renderOverview();
}

async function loadProjectStaffing(projectId) {
  if (!USE_MOCK_DATA) {
    // Extract numeric ID from string like "P001" → 1
    const numericId = parseInt(projectId.replace(/\D/g, ''), 10);

    try {
      const res = await fetch(`/api/rcc/projects/${numericId}/staffing`);
      const json = await res.json();
      if (json.status === 'success' && json.data) {
        // Cache it in MOCK_STAFFING so re-opens don't re-fetch
        MOCK_STAFFING[projectId] = json.data;
        console.log(`RCC: Loaded staffing for ${projectId} from Databricks (${json.data.staff.length} members)`);
        return json.data;
      }
    } catch (e) {
      console.log(`RCC: Using mock staffing for ${projectId} (API unavailable)`);
    }
  }

  // Fall back to mock
  return MOCK_STAFFING[projectId] || null;
}


// ===========================
// INIT
// ===========================

document.addEventListener('DOMContentLoaded', function() {
  initModeToggle();
  loadRCCData();
});
