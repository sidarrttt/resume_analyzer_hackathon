# ============================================================
# constants.py
# ------------------------------------------------------------
# Central place for all project-wide constants.
# Importing from here keeps every other module clean and
# avoids "magic strings/numbers" scattered across files.
# ============================================================

# ── Supported file types ────────────────────────────────────
SUPPORTED_EXTENSIONS = {"pdf", "docx"}

# ── Resume sections we try to detect ───────────────────────
# Keys  → internal name used throughout the project
# Values → regex pattern matched against resume text
SECTION_PATTERNS: dict[str, str] = {
    "education":      r"\b(education|academic|qualification|degree|university|college)\b",
    "experience":     r"\b(experience|work history|employment|career|internship|job)\b",
    "skills":         r"\b(skills|technologies|tools|competencies|expertise|proficiencies)\b",
    "projects":       r"\b(projects|portfolio|personal projects|academic projects)\b",
    "certifications": r"\b(certifications?|certificates?|licenses?|credentials?)\b",
    "summary":        r"\b(summary|objective|profile|about me|overview)\b",
    "achievements":   r"\b(achievements?|awards?|honors?|accomplishments?|recognition)\b",
    "languages":      r"\b(languages?|spoken languages?)\b",
}

# ── Stop words removed before keyword matching ──────────────
STOP_WORDS: set[str] = {
    # ── Articles & prepositions ──────────────────────────────
    "a", "an", "the", "in", "on", "at", "to", "for", "of", "with",
    "by", "from", "into", "through", "during", "including", "across",
    "about", "up", "between", "among", "around", "along", "within",
    "without", "against", "toward", "towards", "upon", "per", "via",
    "onto", "out", "off", "over", "under", "above", "below", "near",

    # ── Conjunctions & connectors ────────────────────────────
    "and", "or", "but", "nor", "so", "yet", "both", "either", "neither",
    "as", "if", "while", "although", "because", "since", "until", "unless",
    "also", "just", "than", "then", "however", "therefore", "moreover",
    "furthermore", "nevertheless", "otherwise", "meanwhile", "thus", "hence",

    # ── Pronouns ─────────────────────────────────────────────
    "i", "me", "my", "we", "our", "us", "you", "your", "yours",
    "he", "she", "his", "her", "hers", "it", "its", "they", "their",
    "them", "theirs", "who", "whom", "whose", "which", "what",

    # ── Auxiliary & modal verbs ──────────────────────────────
    "is", "are", "was", "were", "be", "been", "being",
    "have", "has", "had", "do", "does", "did",
    "will", "would", "could", "should", "may", "might",
    "shall", "can", "need", "dare", "ought", "used",

    # ── Common action verbs (overused in JDs, carry no signal) ──
    "use", "using", "used", "uses",
    "work", "working", "works", "worked",
    "make", "making", "makes", "made",
    "build", "building", "builds", "built",
    "develop", "developing", "develops", "developed",
    "create", "creating", "creates", "created",
    "design", "designing", "designs", "designed",
    "implement", "implementing", "implements", "implemented",
    "deliver", "delivering", "delivers", "delivered",
    "manage", "managing", "manages", "managed",
    "support", "supporting", "supports", "supported",
    "lead", "leading", "leads", "led",
    "write", "writing", "writes", "written",
    "maintain", "maintaining", "maintains", "maintained",
    "ensure", "ensuring", "ensures", "ensured",
    "follow", "following", "follows", "followed",
    "collaborate", "collaborating", "collaborates", "collaborated",
    "communicate", "communicating", "communicates", "communicated",
    "provide", "providing", "provides", "provided",
    "define", "defining", "defines", "defined",
    "identify", "identifying", "identifies", "identified",
    "improve", "improving", "improves", "improved",
    "understand", "understanding", "understands", "understood",
    "apply", "applying", "applies", "applied",
    "help", "helping", "helps", "helped",
    "join", "joining", "joins", "joined",
    "drive", "driving", "drives", "drove",
    "grow", "growing", "grows", "grew",
    "learn", "learning", "learns", "learned",
    "take", "taking", "takes", "took",
    "bring", "bringing", "brings", "brought",
    "get", "getting", "gets", "got",
    "set", "setting", "sets",
    "run", "running", "runs", "ran",

    # ── JD filler adjectives & adverbs ──────────────────────
    "new", "best", "good", "great", "strong", "excellent", "highly",
    "well", "fast", "efficient", "dynamic", "modern", "clean", "clear",
    "key", "core", "main", "primary", "general", "specific", "various",
    "multiple", "different", "relevant", "related", "required", "preferred",
    "ideal", "ideally", "real", "full", "high", "low", "large", "small",
    "cross", "global", "local", "remote", "current", "next", "first",
    "last", "other", "all", "any", "each", "every", "some", "many",
    "more", "most", "own", "same", "able", "ready", "open", "right",

    # ── Demonstratives & determiners ─────────────────────────
    "this", "that", "these", "those", "such", "certain", "both",

    # ── Question & relative words ────────────────────────────
    "how", "when", "where", "why", "not", "no",

    # ── JD boilerplate nouns (zero keyword signal) ───────────
    "job", "role", "position", "candidate", "applicant", "application",
    "looking", "seeking", "require", "requirement", "requirements",
    "must", "ability", "experience", "experiences", "background",
    "opportunity", "responsibilities", "responsibility", "duties",
    "qualification", "qualifications", "benefit", "benefits",
    "team", "teams", "member", "members", "colleague", "colleagues",
    "company", "organization", "organisation", "employer", "employee",
    "product", "products", "project", "projects", "solution", "solutions",
    "system", "systems", "platform", "platforms", "environment", "environments",
    "application", "applications", "service", "services", "process", "processes",
    "user", "users", "client", "clients", "customer", "customers",
    "business", "businesses", "partner", "partners", "stakeholder", "stakeholders",

    # ── Generic tech nouns (too vague to be keywords) ────────
    "tool", "tools", "technology", "technologies", "framework", "frameworks",
    "language", "languages", "library", "libraries", "package", "packages",
    "interface", "interfaces", "feature", "features", "component", "components",
    "module", "modules", "model", "models", "code", "codebase",
    "software", "hardware", "web", "app", "application", "data",
    "database", "front", "back", "end", "side", "stack",

    # ── Seniority & job title words (not skills) ─────────────
    "senior", "junior", "mid", "lead", "principal", "staff",
    "engineer", "engineering", "developer", "architect", "manager",
    "director", "specialist", "analyst", "consultant", "coordinator",
    "intern", "associate", "graduate",

    # ── Time & quantity words ─────────────────────────────────
    "year", "years", "month", "months", "day", "days",
    "time", "times", "plus", "least", "level", "levels",

    # ── Misc connective words ─────────────────────────────────
    "etc", "e.g", "i.e", "vs", "including", "included",
    "based", "related", "like", "such", "bonus", "extra",
    "knowledge", "understanding", "awareness", "familiarity",
}

# ── Score thresholds ────────────────────────────────────────
SCORE_EXCELLENT  = 70   # >= 70  → great match
SCORE_AVERAGE    = 40   # >= 40  → moderate match
                        # <  40  → weak match

# ── Max keywords shown in UI ────────────────────────────────
MAX_DISPLAY_KEYWORDS = 30

# ── ATS tip rules ───────────────────────────────────────────
# Each rule is a dict:
#   "check"  → callable(sections, score, missing) → bool
#   "tip"    → string shown to the user when check is True
ATS_RULES: list[dict] = [
    {
        "check": lambda sections, score, missing: not sections.get("summary"),
        "tip":   "Add a professional Summary or Objective section at the top of your resume.",
    },
    {
        "check": lambda sections, score, missing: not sections.get("skills"),
        "tip":   "Add a dedicated Skills section listing your technical and soft skills clearly.",
    },
    {
        "check": lambda sections, score, missing: not sections.get("experience"),
        "tip":   "Add a Work Experience section with job titles, company names, and dates.",
    },
    {
        "check": lambda sections, score, missing: not sections.get("education"),
        "tip":   "Add an Education section with your degree, institution, and graduation year.",
    },
    {
        "check": lambda sections, score, missing: not sections.get("certifications"),
        "tip":   "Consider adding a Certifications section if you have relevant credentials.",
    },
    {
        "check": lambda sections, score, missing: score < SCORE_AVERAGE,
        "tip":   "Your match score is low — add more keywords from the job description.",
    },
    {
        "check": lambda sections, score, missing: SCORE_AVERAGE <= score < SCORE_EXCELLENT,
        "tip":   "Good start! Weave missing keywords naturally into your experience bullets.",
    },
    {
        "check": lambda sections, score, missing: len(missing) > 10,
        "tip":   "Many keywords are missing — focus on relevant technical terms from the job description.",
    },
    {
        "check": lambda sections, score, missing: True,   # always shown
        "tip":   "Save your resume as a PDF to preserve formatting across all ATS systems.",
    },
    {
        "check": lambda sections, score, missing: True,
        "tip":   "Use standard headings (Experience, Education, Skills) so ATS can parse them.",
    },
    {
        "check": lambda sections, score, missing: True,
        "tip":   "Avoid tables, columns, or text boxes — ATS software often cannot read them.",
    },
    {
        "check": lambda sections, score, missing: True,
        "tip":   "Use consistent date formats like 'Jan 2022 – Mar 2024' throughout.",
    },
]
