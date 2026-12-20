"""Generate 6 domain-tailored, ATS-friendly, editorial-styled PDF resumes synced with live portfolio data."""
from __future__ import annotations

import json
from pathlib import Path
import shutil

from pypdf import PdfReader
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.pdfmetrics import registerFontFamily
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    HRFlowable,
    KeepTogether,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

# Register cross-platform ATS-safe font family (Calibri on Windows, Liberation/DejaVu on Linux)
FONT_CANDIDATES = [
    ("Calibri", "Calibri-Bold", "Calibri-Italic", "Calibri-BoldItalic", [
        r"C:\Windows\Fonts\calibri.ttf",
        r"C:\Windows\Fonts\calibrib.ttf",
        r"C:\Windows\Fonts\calibrii.ttf",
        r"C:\Windows\Fonts\calibriz.ttf",
    ]),
    ("LiberationSans", "LiberationSans-Bold", "LiberationSans-Italic", "LiberationSans-BoldItalic", [
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Italic.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-BoldItalic.ttf",
    ]),
    ("DejaVuSans", "DejaVuSans-Bold", "DejaVuSans-Oblique", "DejaVuSans-BoldOblique", [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-BoldOblique.ttf",
    ]),
]

FONT_REGULAR = "Helvetica"
FONT_BOLD = "Helvetica-Bold"
FONT_ITALIC = "Helvetica-Oblique"

for _reg, _bold, _ital, _bi, _paths in FONT_CANDIDATES:
    if all(Path(p).exists() for p in _paths):
        pdfmetrics.registerFont(TTFont(_reg, _paths[0]))
        pdfmetrics.registerFont(TTFont(_bold, _paths[1]))
        pdfmetrics.registerFont(TTFont(_ital, _paths[2]))
        pdfmetrics.registerFont(TTFont(_bi, _paths[3]))
        registerFontFamily(_reg, normal=_reg, bold=_bold, italic=_ital, boldItalic=_bi)
        FONT_REGULAR, FONT_BOLD, FONT_ITALIC = _reg, _bold, _ital
        break

ROOT = Path(__file__).resolve().parent.parent
SITE_DIR = ROOT
OUT_DIR = ROOT / "resumes"
SITE_RESUMES_DIR = OUT_DIR
PORTFOLIO_JSON = ROOT / "data" / "portfolio.json"
OUT_DIR.mkdir(parents=True, exist_ok=True)

# Palette aligned with hiak-harsha.github.io (Quiet Editorial + Forest Slate)
INK = colors.HexColor("#1C1B19")
BODY = colors.HexColor("#262420")
MUTED = colors.HexColor("#5C5953")
ACCENT = colors.HexColor("#2F4F4F")
LINK = colors.HexColor("#1D4E5F")
RULE = colors.HexColor("#2F4F4F")
SUBTLE = colors.HexColor("#E4E0D8")


def load_live_telemetry() -> dict:
    fallback = {
        "contributions_1y": 994,
        "public_repos": 30,
        "leetcode": {"username": "HIAK_HARSHA", "total": 133, "easy": 75, "medium": 46, "hard": 12, "streak": 6, "activeDays": 29},
        "external_prs": [],
    }
    if not PORTFOLIO_JSON.exists():
        return fallback
    try:
        data = json.loads(PORTFOLIO_JSON.read_text(encoding="utf-8"))
        return {
            "contributions_1y": data.get("profile", {}).get("contributions_1y", 994),
            "public_repos": len(data.get("repos", [])) or 30,
            "leetcode": data.get("leetcode", fallback["leetcode"]),
            "external_prs": data.get("external_prs", []),
        }
    except Exception:
        return fallback


def build_styles(compact: bool = False) -> dict[str, ParagraphStyle]:
    s = 0.90 if compact else 1.0
    return {
        "name": ParagraphStyle(
            "name",
            fontName=FONT_BOLD,
            fontSize=19.5 if not compact else 17.5,
            leading=22 if not compact else 19.5,
            alignment=TA_CENTER,
            textColor=INK,
            spaceAfter=2,
        ),
        "subtitle": ParagraphStyle(
            "subtitle",
            fontName=FONT_BOLD,
            fontSize=10.0 * s if not compact else 9.0,
            leading=12.5 if not compact else 11.0,
            alignment=TA_CENTER,
            textColor=ACCENT,
            spaceAfter=2,
        ),
        "contact": ParagraphStyle(
            "contact",
            fontName=FONT_REGULAR,
            fontSize=9.1 if not compact else 8.3,
            leading=12.2 if not compact else 10.6,
            alignment=TA_CENTER,
            textColor=MUTED,
            spaceAfter=3 if not compact else 2,
        ),
        "section": ParagraphStyle(
            "section",
            fontName=FONT_BOLD,
            fontSize=10.3 if not compact else 9.2,
            leading=12.8 if not compact else 11.0,
            textColor=ACCENT,
            spaceBefore=7 if not compact else 4.5,
            spaceAfter=1.5 if not compact else 1.0,
        ),
        "body": ParagraphStyle(
            "body",
            fontName=FONT_REGULAR,
            fontSize=9.6 if not compact else 8.5,
            leading=12.7 if not compact else 10.8,
            textColor=BODY,
            alignment=TA_LEFT,
            spaceAfter=2 if not compact else 1,
        ),
        "skill": ParagraphStyle(
            "skill",
            fontName=FONT_REGULAR,
            fontSize=9.4 if not compact else 8.3,
            leading=12.3 if not compact else 10.4,
            textColor=BODY,
            spaceAfter=1.5 if not compact else 0.9,
        ),
        "entry_title": ParagraphStyle(
            "entry_title",
            fontName=FONT_BOLD,
            fontSize=10.0 if not compact else 8.8,
            leading=12.6 if not compact else 10.8,
            textColor=INK,
        ),
        "entry_right": ParagraphStyle(
            "entry_right",
            fontName=FONT_REGULAR,
            fontSize=8.8 if not compact else 7.8,
            leading=12.0 if not compact else 10.2,
            alignment=TA_RIGHT,
            textColor=LINK,
        ),
        "entry_right_muted": ParagraphStyle(
            "entry_right_muted",
            fontName=FONT_REGULAR,
            fontSize=9.0 if not compact else 8.0,
            leading=12.0 if not compact else 10.2,
            alignment=TA_RIGHT,
            textColor=MUTED,
        ),
        "tech": ParagraphStyle(
            "tech",
            fontName=FONT_ITALIC,
            fontSize=8.9 if not compact else 7.9,
            leading=11.4 if not compact else 9.6,
            textColor=MUTED,
            spaceAfter=1.6 if not compact else 0.8,
        ),
        "bullet": ParagraphStyle(
            "bullet",
            fontName=FONT_REGULAR,
            fontSize=9.4 if not compact else 8.2,
            leading=12.4 if not compact else 10.2,
            textColor=BODY,
            leftIndent=10,
            firstLineIndent=-7.5,
            spaceAfter=1.5 if not compact else 0.8,
        ),
    }


def add_section(story: list, title: str, st: dict[str, ParagraphStyle], compact: bool = False) -> None:
    story.append(Paragraph(title.upper(), st["section"]))
    story.append(
        HRFlowable(
            width="100%",
            thickness=0.85,
            color=RULE,
            spaceBefore=0,
            spaceAfter=3.5 if not compact else 2.0,
        )
    )


def two_col_row(
    left_html: str,
    right_html: str,
    st: dict[str, ParagraphStyle],
    width: float,
    muted_right: bool = False,
) -> Table:
    r_style = st["entry_right_muted"] if muted_right else st["entry_right"]
    tbl = Table(
        [[Paragraph(left_html, st["entry_title"]), Paragraph(right_html, r_style)]],
        colWidths=[width * 0.62, width * 0.38],
    )
    tbl.setStyle(
        TableStyle(
            [
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                ("TOPPADDING", (0, 0), (-1, -1), 1.5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 0.5),
                ("VALIGN", (0, 0), (-1, -1), "BASELINE"),
            ]
        )
    )
    return tbl


def add_project(
    story: list,
    proj: dict,
    st: dict[str, ParagraphStyle],
    width: float,
    max_bullets: int | None = None,
    compact: bool = False,
    ats_strict: bool = False,
) -> None:
    links = [f'<a href="https://{proj["url"]}" color="#1D4E5F">{proj["url"]}</a>']
    if proj.get("live"):
        live_label = "Live Demo"
        links.insert(0, f'<a href="{proj["live"]}" color="#15803D">{live_label}</a>')
    right_html = " | ".join(links)

    title_html = proj["title"]
    if ats_strict:
        title_html = (
            title_html.replace("  [Flagship · PyPI]", " (PyPI)")
            .replace("  [Flagship]", "")
            .replace("  [PyPI]", " (PyPI)")
        )
    else:
        title_html = title_html.replace(" · ", " | ")

    block = [
        two_col_row(title_html, right_html, st, width),
        Paragraph(proj["tech"], st["tech"]),
    ]
    bullets = proj["bullets"][:max_bullets] if max_bullets else proj["bullets"]
    for b in bullets:
        clean_b = b.replace("&rarr;", "to").replace(" &middot; ", " | ").replace("&middot;", "|")
        block.append(Paragraph(f"-&nbsp;&nbsp;{clean_b}" if ats_strict else f"&bull;&nbsp;&nbsp;{clean_b}", st["bullet"]))
    block.append(Spacer(1, 1.5 if compact else 2.2))
    story.append(KeepTogether(block))


# --- Verified Project Catalog ---
PROJECTS = {
    "QuantAlpha": {
        "title": "Quant Alpha Engine — Multi-Market Quantitative Intelligence &amp; Backtesting  [Flagship]",
        "url": "github.com/Hiak-Harsha/Quant-Alpha-Engine",
        "tech": "Python, PyTorch/LightGBM/XGBoost, Optuna, hmmlearn, FastAPI, React, TradingView Charts, SQLite, Docker",
        "bullets": [
            "Built a multi-market (India NSE/BSE &amp; US NYSE/NASDAQ) quantitative research and paper-trading platform with 200+ strictly causal features (Parkinson/Garman-Klass volatility, expanding GARCH(1,1), forward-filtered GaussianHMM regimes, geopolitical shock &amp; 1-lag FRED macro).",
            "Implemented leakage-resistant Purged Walk-Forward CV, untouched chronological holdout, Optuna hyperparameter isolation, and a 7-model zoo evaluated via HAC t-stat, Deflated Sharpe Ratio, and Spearman Rank IC.",
            "Modeled statutory Indian STT/Stamp/DP and US transaction costs with automatic NO EDGE / GATED signal gating; shipped a FastAPI backend, TradingView Lightweight Charts UI across 10 workspaces, and automated pytest suite.",
        ],
    },
    "DualModel": {
        "title": "Dynamic Dual-Mode LLM — Multi-Provider Runtime &amp; MCP  [Flagship · PyPI]",
        "url": "github.com/Hiak-Harsha/dynamic-dual-model",
        "live": "https://pypi.org/project/dynamic-dual-model/",
        "tech": "Python, OpenAI / Anthropic / Gemini / Ollama SDKs, HTTP/SSE Gateway, MCP, Pytest",
        "bullets": [
            "Architected an orthogonal multi-axis router and 4-tier execution engine pairing deterministic Muscle Memory with deliberative Full Brain reasoning via structured HandoffState continuations across 6 LLM provider adapters.",
            "Built an OpenAI/Anthropic-compatible HTTP/SSE gateway, stdio MCP server (4 tools), and SHA-256 disk-freshness tracking; verified with 251 passing pytest test cases and live local Ollama validation.",
        ],
    },
    "ProjectDock": {
        "title": "ProjectDock — Software Infrastructure, Deployment &amp; Lifecycle Platform",
        "url": "github.com/Hiak-Harsha/ProjectDock",
        "tech": "Python, FastAPI, Next.js 15, TypeScript, Tauri v2 (Rust), SQLAlchemy 2.0, Alembic, Docker, Ollama",
        "bullets": [
            "Architected a centralized deployment and process-supervision control plane (FastAPI :8742, Next.js 15 dashboard with 7 operational views, and a Tauri v2 Rust Windows system-tray companion) managing local and cloud services.",
            "Built automated project discovery, portable Dockerfile/CI generation, Render &amp; Vercel REST API deployers, 1-click release rollbacks, and HMAC-SHA256 GitHub webhook gates backed by RBAC and a Fernet-encrypted secret vault.",
            "Implemented detached Windows background supervision (psutil telemetry, crash recovery, logon tasks) and a bounded Ollama AI ops agent with prompt-injection delimiters, deterministic fallback, and automated pytest coverage.",
        ],
    },
    "PersonaUI": {
        "title": "PERSONA UI — Design Intelligence, Preference ML &amp; MCP Server  [PyPI]",
        "url": "github.com/Hiak-Harsha/persona-ui",
        "tech": "Python, FastAPI, React, TypeScript, Playwright, Scikit-learn/TF-IDF, MCP Server, PyPI",
        "bullets": [
            "Published a PyPI-distributed UI/UX engineering infrastructure using per-option Bradley–Terry pairwise preference learning across 9 visual/UX dimensions and 5-layer profile inheritance to synthesize ranked design directions.",
            "Engineered a hybrid TF-IDF + character trigram retrieval engine over 20+ Design DNAs, deterministic WCAG AA/AAA contrast validators, and multi-viewport Playwright Chromium audits (1280px, 768px, 375px) with SSRF guards.",
            "Exposed a 13-tool Model Context Protocol server (persona-ui-mcp) and CLI/REST API outputting portable CSS/Tailwind design contracts and engineering recommendations.",
        ],
    },
    "OSSMaintainer": {
        "title": "OSS Maintainer OS — Repository Governance &amp; Contribution Intelligence",
        "url": "github.com/Hiak-Harsha/oss-maintainer-os",
        "tech": "Python, FastAPI, SQLAlchemy 2.0, Alembic, React, TypeScript, GitHub REST/Webhooks, Ollama",
        "bullets": [
            "Built an API-first technical co-maintainer overseeing GitHub repositories via ETag sync, Python AST complexity analysis, a 14-criterion readiness auditor, and 6 organization governance checkpoints.",
            "Implemented a 4-tier permissioned GitHub bot (Observe &rarr; Recommend &rarr; Prepare &rarr; Execute) gated by explicit maintainer approval, audit logging, bounded Ollama agents, and integration with OpenSource Pulse &amp; GSoC Navigator OS.",
        ],
    },
    "TableTennis": {
        "title": "Table Tennis Academy — Operations &amp; Payments Platform",
        "url": "github.com/Hiak-Harsha/Table-Tennis-Academy",
        "live": "https://table-tennis-academy.vercel.app",
        "tech": "Next.js 16 (App Router), React 19, TypeScript, PostgreSQL, Prisma ORM, Razorpay/UPI, SSE, Vitest, Playwright",
        "bullets": [
            "Engineered a multi-role academy portal with integer-paise financial ledgers, Razorpay/UPI HMAC-SHA256 webhook reconciliation, Zod validation, and real-time coach-athlete chat over Server-Sent Events (SSE).",
            "Hardened with HS256 JWT __Host- cookies, Bcrypt (cost 12), sliding-window rate limiters, CSP/HSTS headers, and 210 automated tests across Vitest unit/integration suites and Playwright E2E coverage.",
        ],
    },
    "CareerGraph": {
        "title": "Career Graph — Evidence-Backed Career Intelligence &amp; Living Portfolio",
        "url": "github.com/Hiak-Harsha/Career-Graph",
        "tech": "Python, FastAPI, Next.js 16.3, React 19.2, TypeScript, D3/SVG, Framer Motion, SQLite, Pytest, Vitest",
        "bullets": [
            "Built a living career intelligence platform transforming GitHub repositories, commits, and PRs into an interactive knowledge graph, calibrated skill progression view, and live LeetCode-synced portfolio.",
            "Engineered a role-tailored Resume Intelligence Engine with an anti-fabrication fact validator, 15-second recruiter fast-skim mode, and automated pytest + Vitest suites.",
        ],
    },
    "RAILOPTX": {
        "title": "RAILOPT-X — Railway Traffic Optimization &amp; OCC (SIH 25022)",
        "url": "github.com/Hiak-Harsha/RAIL_OPT",
        "live": "https://rail-opt-rho.vercel.app",
        "tech": "Python, FastAPI, Google OR-Tools (CP-SAT), React, TypeScript, Three.js, WebSockets",
        "bullets": [
            "Built an AI-assisted railway Operations Control Center digital twin combining a discrete-event physics simulator with Google OR-Tools CP-SAT constraint optimization for real-time train dispatch.",
            "Implemented an explainable-AI WhyPanel, 3D WebGL (Three.js) &amp; 2D SVG interlocking synced over WebSockets, RBAC, a SHA-256 tamper-evident audit trail, and 165 automated test cases.",
        ],
    },
    "GeoCell": {
        "title": "GeoCell-Engine — Consent-Based Mobile Network Geolocation Research Platform",
        "url": "github.com/Hiak-Harsha/GeoCell-Engine",
        "tech": "Python 3.12, FastAPI, PyProj, NumPy, SciPy, scikit-learn, XGBoost, Android (Kotlin), React, Docker",
        "bullets": [
            "Designed a consent-based cellular positioning engine using crowd-calibrated radio mapping, differential RSRP/RSRQ cross-device normalisation, and physics-informed RF/XGBoost residual correction in local projected metres.",
            "Wrapped position estimates in Split Conformal Prediction for calibrated error radii, explicit OOD abstention, and DPDP Act 2023-aligned provenance/consent auditing.",
        ],
    },
    "SocietyVault": {
        "title": "SocietyVault — Auditable Cooperative Financial &amp; Loan Platform",
        "url": "github.com/Hiak-Harsha/Society-Vault",
        "tech": "Next.js, React, TypeScript, Prisma ORM, SQLite, Razorpay, Stripe, AES-256-GCM",
        "bullets": [
            "Engineered a financial platform handling member contributions, loan applications, witness approvals, and repayments with AES-256-GCM field encryption, strict access control, and full auditability.",
            "Integrated Razorpay and Stripe for multi-step payment workflows and modeled the relational loan/fund ledger in Prisma and SQLite.",
        ],
    },
    "FormPulse": {
        "title": "FormPulse AI — On-Device Computer Vision Gym Form Coach PWA",
        "url": "github.com/Hiak-Harsha/Formpulse-AI",
        "tech": "React 19, TypeScript, Vite, MediaPipe PoseLandmarker, Web Speech API, Vitest",
        "bullets": [
            "Shipped a privacy-first PWA running MediaPipe PoseLandmarker 100% in-browser to track joint angles, eccentric tempo, and movement faults with zero server video upload.",
            "Built a pose-embedding prototype classifier separating Press, Pulldown, Row, Curl, and Squat, paired with a form-gated (&ge;85% clean form) double-progression engine and 16 Vitest suites.",
        ],
    },
}


def build_configs(telemetry: dict) -> list[dict]:
    lc = telemetry["leetcode"]
    lc_line = f"{lc['total']} LeetCode ({lc['easy']}E/{lc['medium']}M/{lc['hard']}H)"
    contribs = telemetry["contributions_1y"]
    repos_n = telemetry["public_repos"]

    return [
        {
            "filename": "Harsha_Sri_Vardhan_Lalam_Resume_FullStack_AIML.pdf",
            "subtitle": "Software Engineering  |  Full-Stack Systems  |  Applied AI &amp; Machine Learning",
            "target_pages": 2,
            "summary": (
                f"Pre-final-year B.Tech Computer Science and Engineering student (CGPA 8.58/10, no backlogs) seeking "
                f"Software Development and AI/ML Engineering internships. Shipped {repos_n} public repositories—including "
                "a PyPI-published dual-mode LLM runtime, multi-market quant backtesting terminal, live client e-commerce, "
                f"and merged/open upstream PRs across SymPy, MDAnalysis, SunPy, and Scikit-HEP ({contribs:,} GitHub contributions in 1y)."
            ),
            "skills": [
                ("Languages", "Python, TypeScript, JavaScript, C++, Java, Kotlin, SQL, PowerShell"),
                ("Backend &amp; Infra", "FastAPI, Node.js, REST APIs, WebSockets, SSE, MCP, RBAC, Tauri v2 (Rust), Docker, GitHub Actions CI"),
                ("Frontend", "React 19, Next.js 16, Vite, Tailwind CSS, Three.js, D3.js, Framer Motion, TradingView Charts"),
                ("AI, ML &amp; Quant", "PyTorch, Scikit-learn, LightGBM, XGBoost, Optuna, MediaPipe, Google OR-Tools (CP-SAT), Ollama"),
                ("Data &amp; Security", "PostgreSQL, DuckDB, SQLite, SQLAlchemy 2.0, Alembic, Prisma ORM, Fernet Vault, HMAC-SHA256, JWT"),
                ("Testing &amp; CS", f"Pytest, Vitest, Playwright E2E, DSA (<a href='https://leetcode.com/u/HIAK_HARSHA/' color='#1D4E5F'>{lc_line}</a>), OS, Networks, DBMS"),
            ],
            "projects": ["QuantAlpha", "DualModel", "ProjectDock", "TableTennis", "PersonaUI", "CareerGraph"],
            "additional": [
                "<b>RAILOPT-X</b> (<a href='https://rail-opt-rho.vercel.app' color='#1D4E5F'>rail-opt-rho.vercel.app</a>) — SIH 25022 railway traffic optimization &amp; 3D OCC digital twin (OR-Tools, Three.js, 165 tests).",
                "<b>OSS Maintainer OS</b> (<a href='https://github.com/Hiak-Harsha/oss-maintainer-os' color='#1D4E5F'>github.com/Hiak-Harsha/oss-maintainer-os</a>) — GitHub governance, AST analyzer &amp; 4-tier permissioned bot.",
                "<b>GeoCell-Engine</b> (<a href='https://github.com/Hiak-Harsha/GeoCell-Engine' color='#1D4E5F'>github.com/Hiak-Harsha/GeoCell-Engine</a>) — Consent-based cellular geolocation with conformal uncertainty (FastAPI, XGBoost, Kotlin).",
            ],
        },
        {
            "filename": "Harsha_Sri_Vardhan_Lalam_Resume_SDE.pdf",
            "subtitle": "Software Development Engineer  |  Backend &amp; Full-Stack Systems  |  Developer Infrastructure",
            "target_pages": 2,
            "summary": (
                "Pre-final-year B.Tech Computer Science and Engineering student (CGPA 8.58/10, no backlogs) seeking "
                "Software Development Engineer (SDE) internships. Experienced in designing fault-tolerant backends, "
                "atomic financial ledgers, deployment control planes, and developer tooling across Python, TypeScript, "
                "FastAPI, Next.js, and PostgreSQL—validated by automated unit, integration, and Playwright E2E suites."
            ),
            "skills": [
                ("Languages", "Python, TypeScript, JavaScript, C++, Java, Kotlin, SQL, PowerShell"),
                ("Backend &amp; APIs", "FastAPI, Node.js, REST APIs, WebSockets, Server-Sent Events (SSE), MCP, RBAC, HMAC Webhooks"),
                ("Frontend &amp; Desktop", "React 19, Next.js 16 (App Router), Vite, Tailwind CSS, Tauri v2 (Rust), Three.js, D3.js"),
                ("Databases &amp; ORMs", "PostgreSQL, SQLite, DuckDB, SQLAlchemy 2.0, Alembic Migrations, Prisma ORM, Zod Validation"),
                ("DevOps &amp; Security", "Docker, GitHub Actions CI, Vercel, Render, Fernet Vault, AES-256-GCM, JWT __Host- Cookies, Bcrypt"),
                ("Testing &amp; Core CS", f"Pytest, Vitest, Playwright E2E, DSA (<a href='https://leetcode.com/u/HIAK_HARSHA/' color='#1D4E5F'>{lc_line}</a>), OS, Networks, DBMS"),
            ],
            "projects": ["ProjectDock", "TableTennis", "DualModel", "OSSMaintainer", "RAILOPTX", "CareerGraph"],
            "additional": [
                "<b>SocietyVault</b> (<a href='https://github.com/Hiak-Harsha/Society-Vault' color='#1D4E5F'>github.com/Hiak-Harsha/Society-Vault</a>) — AES-256-GCM auditable loan &amp; fund platform (Prisma, Razorpay, Stripe).",
                "<b>PERSONA UI</b> (<a href='https://github.com/Hiak-Harsha/persona-ui' color='#1D4E5F'>github.com/Hiak-Harsha/persona-ui</a>) — PyPI-published UI/UX engineering &amp; Playwright audit infrastructure (13-tool MCP).",
                "<b>SessionVault</b> (<a href='https://github.com/Hiak-Harsha/SessionVault' color='#1D4E5F'>github.com/Hiak-Harsha/SessionVault</a>) — Windows workspace preservation &amp; crash-recovery daemon with CI.",
            ],
        },
        {
            "filename": "Harsha_Sri_Vardhan_Lalam_Resume_AIML.pdf",
            "subtitle": "Applied AI &amp; Machine Learning Engineer  |  LLM Agent Systems  |  Statistical Modeling",
            "target_pages": 2,
            "summary": (
                "Pre-final-year B.Tech Computer Science and Engineering student (CGPA 8.58/10, no backlogs) seeking "
                "AI/ML and Applied Research internships. Built multi-provider LLM runtimes, leakage-resistant time-series "
                "pipelines, Bradley–Terry preference learning, conformal uncertainty estimation, and in-browser computer "
                "vision systems with strict empirical evaluation and deterministic fallbacks."
            ),
            "skills": [
                ("ML &amp; Deep Learning", "PyTorch, Scikit-learn, LightGBM, XGBoost, ExtraTrees, MediaPipe PoseLandmarker"),
                ("Statistical &amp; XAI", "Optuna, GARCH(1,1), GaussianHMM, Split Conformal Prediction, Isolation Forest, Bradley–Terry"),
                ("LLM &amp; Agent Systems", "OpenAI / Anthropic / Gemini / Ollama SDKs, Model Context Protocol (MCP), SSE Gateways, Hybrid TF-IDF"),
                ("Data &amp; Optimization", "Pandas, NumPy, PyProj, DuckDB, Google OR-Tools (CP-SAT), Causal Feature Engineering, Ablations"),
                ("Engineering Stack", "Python, TypeScript, FastAPI, Next.js, React, Docker, Pytest, Vitest, GitHub Actions CI"),
                ("Math &amp; CS Foundations", f"Linear Algebra, Probability &amp; Statistics, Calculus, DSA (<a href='https://leetcode.com/u/HIAK_HARSHA/' color='#1D4E5F'>{lc_line}</a>)"),
            ],
            "projects": ["QuantAlpha", "DualModel", "GeoCell", "PersonaUI", "FormPulse", "RAILOPTX"],
            "additional": [
                "<b>Career Graph</b> (<a href='https://github.com/Hiak-Harsha/Career-Graph' color='#1D4E5F'>github.com/Hiak-Harsha/Career-Graph</a>) — Evidence-backed career graph &amp; anti-fabrication resume engine.",
                "<b>OSS Maintainer OS</b> (<a href='https://github.com/Hiak-Harsha/oss-maintainer-os' color='#1D4E5F'>github.com/Hiak-Harsha/oss-maintainer-os</a>) — Bounded Ollama governance agents with deterministic fallbacks.",
                "<b>Movie Recommendation</b> (<a href='https://movie-recommendation-delta-ten.vercel.app' color='#1D4E5F'>movie-recommendation-delta-ten.vercel.app</a>) — CineMatch hybrid recommender with FastAPI &amp; Next.js.",
            ],
        },
        {
            "filename": "Harsha_Sri_Vardhan_Lalam_Resume_Quant.pdf",
            "subtitle": "Quantitative &amp; Financial Systems Engineer  |  Algorithmic Modeling  |  Backtesting",
            "target_pages": 2,
            "summary": (
                "Pre-final-year B.Tech Computer Science and Engineering student (CGPA 8.58/10, no backlogs) seeking "
                "Quantitative Engineering, Financial Technology, and Data Systems internships. Experienced in causal "
                "alpha-factor research, purged walk-forward validation, integer-precision financial ledgers, constraint "
                "optimization, and reproducible DuckDB/PostgreSQL pipelines."
            ),
            "skills": [
                ("Quant &amp; Econometrics", "Purged Walk-Forward CV, GARCH(1,1), GaussianHMM, HAC t-stat, Deflated Sharpe Ratio, Spearman Rank IC"),
                ("ML &amp; Optimization", "LightGBM, XGBoost, Ridge/Isotonic, Optuna, Google OR-Tools (CP-SAT), Split Conformal Prediction"),
                ("Financial Systems", "Integer-Paise Ledgers, Atomic SQL Concurrency, Statutory Cost Modeling (STT/Stamp/DP), Razorpay/Stripe HMAC"),
                ("Data &amp; Languages", "Python, C++, SQL, TypeScript, DuckDB, PostgreSQL, SQLite, Pandas, NumPy, TradingView Lightweight Charts"),
                ("Backend &amp; Security", "FastAPI, SQLAlchemy 2.0, Alembic, Prisma ORM, AES-256-GCM, SHA-256 Audit Chains, Docker"),
                ("Math &amp; Problem Solving", f"Probability &amp; Statistics, Linear Algebra, Stochastic Modeling, DSA (<a href='https://leetcode.com/u/HIAK_HARSHA/' color='#1D4E5F'>{lc_line}</a>)"),
            ],
            "projects": ["QuantAlpha", "RAILOPTX", "TableTennis", "SocietyVault", "GeoCell", "DualModel"],
            "additional": [
                "<b>ProjectDock</b> (<a href='https://github.com/Hiak-Harsha/ProjectDock' color='#1D4E5F'>github.com/Hiak-Harsha/ProjectDock</a>) — FastAPI + Tauri v2 (Rust) infrastructure &amp; process-supervision control plane.",
                "<b>Career Graph</b> (<a href='https://github.com/Hiak-Harsha/Career-Graph' color='#1D4E5F'>github.com/Hiak-Harsha/Career-Graph</a>) — Graph-led portfolio &amp; calibrated skill verification engine.",
                "<b>Open-Source Scientific Python</b> — Active contributor across SymPy, SunPy, MDAnalysis, and Scikit-HEP/vector.",
            ],
        },
        {
            "filename": "Harsha_Sri_Vardhan_Lalam_Resume_OSS_Systems.pdf",
            "subtitle": "Open-Source Contributor  |  Developer Tools &amp; Infrastructure  |  GSoC Candidate",
            "target_pages": 2,
            "summary": (
                "Pre-final-year B.Tech Computer Science and Engineering student (CGPA 8.58/10, no backlogs) actively "
                "contributing bug fixes, typing improvements, and deprecations to scientific Python ecosystems "
                "(SymPy, MDAnalysis, SunPy, Scikit-HEP/vector). Builds developer infrastructure, AST governance tools, "
                "MCP servers, and cross-platform automation with rigorous automated testing."
            ),
            "skills": [
                ("Languages", "Python, TypeScript, JavaScript, C++, Kotlin, SQL, PowerShell"),
                ("Open-Source Ecosystem", "SymPy, MDAnalysis, SunPy, Scikit-HEP (vector), Git, Rebasing, Pytest, Typing/MyPy, Numba"),
                ("DevTools &amp; Agents", "Model Context Protocol (MCP), GitHub REST/GraphQL/Webhooks, AST Analysis, Ollama, ETag Sync"),
                ("Backend &amp; Desktop", "FastAPI, SQLAlchemy 2.0, Alembic, Tauri v2 (Rust), Docker, GitHub Actions CI/CD"),
                ("Web &amp; UI", "React 19, Next.js 16, Vite, Playwright E2E, Vitest, HTML/CSS"),
                ("Core CS &amp; DSA", f"DSA (<a href='https://leetcode.com/u/HIAK_HARSHA/' color='#1D4E5F'>{lc_line}</a>), Operating Systems, Computer Networks, DBMS, Software Architecture"),
            ],
            "projects": ["DualModel", "OSSMaintainer", "ProjectDock", "PersonaUI", "CareerGraph", "QuantAlpha"],
            "additional": [
                "<b>OpenSource Pulse</b> (<a href='https://github.com/Hiak-Harsha/opensource-pulse' color='#1D4E5F'>github.com/Hiak-Harsha/opensource-pulse</a>) — Real-time OSS repository telemetry, Discourse/RSS ingestion &amp; webhooks.",
                "<b>GSoC Navigator OS</b> (<a href='https://github.com/Hiak-Harsha/gsoc-navigator-os' color='#1D4E5F'>github.com/Hiak-Harsha/gsoc-navigator-os</a>) — Intelligent open-source &amp; GSoC preparation workspace.",
                "<b>SessionVault</b> (<a href='https://github.com/Hiak-Harsha/SessionVault' color='#1D4E5F'>github.com/Hiak-Harsha/SessionVault</a>) &amp; <b>win-touchpad-fix</b> — Windows recovery &amp; I2C HID driver utilities.",
            ],
        },
        {
            "filename": "Harsha_Sri_Vardhan_Lalam_Resume_ATS_1Page.pdf",
            "subtitle": "Software Engineer  |  AI Systems  |  Open-Source Contributor",
            "target_pages": 1,
            "compact": True,
            "summary": (
                f"B.Tech CSE student at GITAM University (2028, CGPA 8.58/10) building AI runtimes, quantitative "
                f"backtesting engines, and full-stack software. {repos_n} public repos, {contribs:,} GitHub contributions (1y), "
                f"merged/open PRs in SymPy, MDAnalysis, SunPy &amp; Scikit-HEP, and {lc_line}."
            ),
            "skills": [
                ("Languages &amp; Core CS", f"Python, TypeScript, C++, Java, Kotlin, SQL, PowerShell  |  DSA (<a href='https://leetcode.com/u/HIAK_HARSHA/' color='#1D4E5F'>{lc_line}</a>), OS, DBMS, Networks"),
                ("Frameworks &amp; AI", "FastAPI, Next.js 16, React 19, PyTorch, LightGBM, XGBoost, Optuna, OR-Tools, MCP, Docker, GitHub Actions"),
                ("Data &amp; Testing", "PostgreSQL, DuckDB, SQLite, SQLAlchemy, Prisma, Pytest, Vitest, Playwright E2E, Razorpay HMAC"),
            ],
            "projects": ["QuantAlpha", "DualModel", "ProjectDock", "TableTennis"],
            "max_bullets": 2,
            "additional": [],
        },
    ]


def make_footer(total_pages: int):
    def draw_footer(canvas, doc):
        if total_pages == 1:
            return
        canvas.saveState()
        canvas.setFont(FONT_REGULAR, 7.8)
        canvas.setFillColor(MUTED)
        canvas.drawRightString(
            LETTER[0] - 0.46 * inch,
            0.25 * inch,
            f"Lalam Harsha Sri Vardhan | Page {doc.page} of {total_pages}",
        )
        canvas.restoreState()

    return draw_footer


def generate_pdf(cfg: dict, telemetry: dict) -> tuple[Path, int]:
    compact = bool(cfg.get("compact", False))
    ats_strict = compact
    target_pages = int(cfg.get("target_pages", 2))
    out_path = OUT_DIR / cfg["filename"]
    margin_x = 0.46 * inch
    margin_top = 0.34 * inch if not compact else 0.30 * inch
    margin_bottom = 0.40 * inch if not compact else 0.30 * inch
    usable_w = LETTER[0] - 2 * margin_x

    doc = SimpleDocTemplate(
        str(out_path),
        pagesize=LETTER,
        leftMargin=margin_x,
        rightMargin=margin_x,
        topMargin=margin_top,
        bottomMargin=margin_bottom,
        title=f"Lalam Harsha Sri Vardhan - {cfg['filename']}",
        author="Lalam Harsha Sri Vardhan",
    )

    st = build_styles(compact=compact)
    story = []

    # Header (pure top-to-bottom linear order for ATS parsers)
    story.append(Paragraph("LALAM HARSHA SRI VARDHAN", st["name"]))
    story.append(Paragraph(cfg["subtitle"], st["subtitle"]))
    contact_html = (
        'Visakhapatnam, Andhra Pradesh, India | +91 81215 52768 | '
        '<a href="mailto:harshasrivardhan.lalam@gmail.com" color="#1D4E5F">harshasrivardhan.lalam@gmail.com</a><br/>'
        '<a href="https://hiak-harsha.github.io" color="#1D4E5F"><b>hiak-harsha.github.io</b></a> | '
        '<a href="https://github.com/Hiak-Harsha" color="#1D4E5F">github.com/Hiak-Harsha</a> | '
        '<a href="https://www.linkedin.com/in/harsha-sri-vardhan-lalam-9705a52a0" color="#1D4E5F">linkedin.com/in/harsha-sri-vardhan-lalam-9705a52a0</a> | '
        '<a href="https://leetcode.com/u/HIAK_HARSHA/" color="#1D4E5F">leetcode.com/u/HIAK_HARSHA</a>'
    )
    story.append(Paragraph(contact_html, st["contact"]))

    # Summary
    add_section(story, "Summary" if ats_strict else "Professional Summary", st, compact=compact)
    story.append(Paragraph(cfg["summary"], st["body"]))

    # Education
    add_section(story, "Education", st, compact=compact)
    story.append(
        two_col_row(
            "GITAM Deemed to be University, Visakhapatnam - B.Tech CSE" if ats_strict else "GITAM Deemed to be University, Visakhapatnam &mdash; B.Tech CSE",
            "Expected 2028 | CGPA: 8.58/10 (No Backlogs)",
            st,
            usable_w,
            muted_right=True,
        )
    )
    story.append(
        Paragraph(
            "<b>Coursework:</b> Data Structures &amp; Algorithms, Operating Systems, Computer Networks, DBMS, Machine Learning, AI, Probability &amp; Statistics",
            st["tech"],
        )
    )

    # Skills
    add_section(story, "Technical Skills", st, compact=compact)
    for label, items in cfg["skills"]:
        story.append(Paragraph(f"<b>{label}:</b> {items}", st["skill"]))

    # Experience
    add_section(story, "Experience", st, compact=compact)
    bullet_mark = "-&nbsp;&nbsp;" if ats_strict else "&bull;&nbsp;&nbsp;"
    exp_bullets = [
        "Partnered directly with a non-technical business owner to scope, architect, and maintain a live e-commerce platform (24-entity domain model, 12-module admin suite, Gemini AI shopper).",
        "Eliminated checkout overselling via atomic conditional SQL stock decrements (15-min TTL reservations), server-authoritative Decimal pricing, and Razorpay HMAC-SHA256 webhooks.",
    ]
    exp_block = [
        two_col_row(
            "Freelance Full-Stack Developer - Kee Crochet Shop (Live Client)" if ats_strict else "Freelance Full-Stack Developer &mdash; Kee Crochet Shop (Live Production Client)",
            '<a href="https://kee-crochet-shop.vercel.app" color="#15803D">Live Demo</a> | <a href="https://github.com/Hiak-Harsha/kee-crochet-shop" color="#1D4E5F">GitHub</a>',
            st,
            usable_w,
        ),
        Paragraph(
            "Next.js 16, React 19, TypeScript, FastAPI, SQLAlchemy 2.0, Alembic, PostgreSQL/SQLite, Razorpay, Gemini",
            st["tech"],
        ),
    ]
    for b in (exp_bullets[:1] if compact else exp_bullets):
        exp_block.append(Paragraph(f"{bullet_mark}{b}", st["bullet"]))
    story.append(KeepTogether(exp_block))

    # Projects
    add_section(story, "Projects" if ats_strict else "Selected Projects", st, compact=compact)
    max_b = cfg.get("max_bullets")
    for key in cfg["projects"]:
        add_project(story, PROJECTS[key], st, usable_w, max_bullets=max_b, compact=compact, ats_strict=ats_strict)

    # Additional Projects
    if cfg.get("additional"):
        add_section(story, "Additional Projects", st, compact=compact)
        for line in cfg["additional"]:
            story.append(Paragraph(f"{bullet_mark}{line}", st["bullet"]))

    # Open Source, Hackathons & Achievements
    add_section(story, "Open Source and Achievements" if ats_strict else "Open-Source, Hackathons &amp; Achievements", st, compact=compact)
    lc = telemetry["leetcode"]
    achievements = [
        "<b>Upstream Open-Source PRs:</b> Merged <a href='https://github.com/sympy/sympy/pull/31704' color='#1D4E5F'>sympy#31704</a> (<i>RegularPolygon.vertices</i>) and security fix <a href='https://github.com/chsrajavarma8/screenlink/pull/11' color='#1D4E5F'>screenlink#11</a>; active open PRs in <a href='https://github.com/MDAnalysis/mdanalysis/pull/5619' color='#1D4E5F'>MDAnalysis#5619</a>, <a href='https://github.com/sunpy/sunpy/pull/8926' color='#1D4E5F'>sunpy#8926</a>, <a href='https://github.com/scikit-hep/vector/pull/767' color='#1D4E5F'>scikit-hep/vector#766-767</a>, and <a href='https://github.com/sympy/sympy/pull/31314' color='#1D4E5F'>sympy#31302/#31314</a>.",
        "<b>Hackathons:</b> <b>SIH 2026</b> (cleared GITAM internal selection round for NTRO and national problem statements), <b>ANITS Hackathon</b> (rapid-prototyping sprint), and <b>SIH PS 25022</b> (<a href='https://rail-opt-rho.vercel.app' color='#1D4E5F'>RAIL_OPT</a>).",
        f"<b>Algorithmic Problem Solving:</b> Solved <b>{lc['total']} LeetCode problems</b> ({lc['easy']} Easy | {lc['medium']} Medium | {lc['hard']} Hard | {lc['activeDays']} active days) - <a href='https://leetcode.com/u/HIAK_HARSHA/' color='#1D4E5F'>leetcode.com/u/HIAK_HARSHA</a>.",
    ]
    if not compact:
        achievements.append(
            f"<b>Engineering Rigor:</b> {telemetry['contributions_1y']:,} GitHub contributions in the last year across {telemetry['public_repos']} public repos with Pytest, Vitest, Playwright E2E, and GitHub Actions CI."
        )
    for a in achievements:
        story.append(Paragraph(f"{bullet_mark}{a}", st["bullet"]))

    if target_pages == 1:
        doc.build(story)
    else:
        footer_cb = make_footer(target_pages)
        doc.build(story, onLaterPages=footer_cb)
    pages = len(PdfReader(str(out_path)).pages)
    return out_path, pages


def audit_ats(pdf_path: Path, expected_pages: int) -> tuple[int, list[str]]:
    import re
    reader = PdfReader(str(pdf_path))
    pages = len(reader.pages)
    text = "\n".join(p.extract_text() or "" for p in reader.pages)
    issues: list[str] = []
    score = 100

    if pages != expected_pages:
        score -= 15
        issues.append(f"pages={pages} expected={expected_pages}")
    if not text.lstrip().startswith("LALAM HARSHA SRI VARDHAN"):
        score -= 15
        issues.append("name not first token in extracted text")
    for ch in ("↗", "·", "→", "\ufffd"):
        if ch in text:
            score -= 5
            issues.append(f"bad unicode char {repr(ch)}")
    for label, pat in [
        ("email", r"harshasrivardhan\.lalam@gmail\.com"),
        ("phone", r"\+91\s*81215\s*52768"),
        ("github", r"github\.com/Hiak-Harsha"),
        ("linkedin", r"linkedin\.com/in/harsha-sri-vardhan-lalam"),
        ("portfolio", r"hiak-harsha\.github\.io"),
        ("leetcode", r"leetcode\.com/u/HIAK_HARSHA"),
    ]:
        if not re.search(pat, text, re.I):
            score -= 8
            issues.append(f"missing {label}")
    for sec in ("SUMMARY", "EDUCATION", "TECHNICAL SKILLS", "EXPERIENCE", "PROJECTS"):
        if sec not in text.upper():
            score -= 8
            issues.append(f"missing section {sec}")
    if len(re.findall(r"\b\d+[%+]?\b", text)) < 12:
        score -= 5
        issues.append("low metric density")
    return max(0, score), issues


def sync_to_portfolio_site(generated: dict[str, Path]) -> None:
    if not SITE_DIR.exists():
        return
    SITE_RESUMES_DIR.mkdir(parents=True, exist_ok=True)
    mapping = {
        "Harsha_Sri_Vardhan_Lalam_Resume_FullStack_AIML.pdf": "resume-fullstack-aiml.pdf",
        "Harsha_Sri_Vardhan_Lalam_Resume_SDE.pdf": "resume-sde.pdf",
        "Harsha_Sri_Vardhan_Lalam_Resume_AIML.pdf": "resume-aiml.pdf",
        "Harsha_Sri_Vardhan_Lalam_Resume_Quant.pdf": "resume-quant.pdf",
        "Harsha_Sri_Vardhan_Lalam_Resume_OSS_Systems.pdf": "resume-oss-systems.pdf",
        "Harsha_Sri_Vardhan_Lalam_Resume_ATS_1Page.pdf": "resume-ats-1page.pdf",
    }
    for src_name, dst_name in mapping.items():
        if src_name in generated:
            src = generated[src_name]
            dst = SITE_RESUMES_DIR / dst_name
            if src.resolve() != dst.resolve():
                shutil.move(str(src), str(dst))
    default_src = SITE_RESUMES_DIR / "resume-fullstack-aiml.pdf"
    if default_src.exists():
        shutil.copy2(default_src, SITE_DIR / "resume.pdf")
    print(f"Synced {len(mapping)} PDFs into {SITE_RESUMES_DIR}")


if __name__ == "__main__":
    telemetry = load_live_telemetry()
    generated: dict[str, Path] = {}
    for cfg in build_configs(telemetry):
        p, n = generate_pdf(cfg, telemetry)
        generated[p.name] = p
        target = cfg.get("target_pages", 2)
        score, issues = audit_ats(p, target)
        issue_str = f" | issues: {', '.join(issues)}" if issues else ""
        print(f"GENERATED: {p.name} -> {n}p | ATS={score}/100{issue_str}")
    sync_to_portfolio_site(generated)
