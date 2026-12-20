<p align="center">
  <img src="assets/hero-banner.svg" alt="Lalam Harsha Sri Vardhan — Auto-Synced Engineering Portfolio" width="100%" />
</p>

<p align="center">
  <a href="https://hiak-harsha.github.io/"><img src="https://img.shields.io/badge/Live%20Portfolio-hiak--harsha.github.io-2F4F4F?style=flat-square" alt="Live Portfolio" /></a>
  <a href="https://github.com/Hiak-Harsha/Hiak-Harsha.github.io/actions/workflows/sync-and-deploy.yml"><img src="https://github.com/Hiak-Harsha/Hiak-Harsha.github.io/actions/workflows/sync-and-deploy.yml/badge.svg" alt="Sync & Deploy Pipeline" /></a>
  <a href="https://hiak-harsha.github.io/resume.pdf"><img src="https://img.shields.io/badge/Resume-PDF%20(6%20Variants)-15803D?style=flat-square" alt="Download Resume PDF" /></a>
  <a href="https://leetcode.com/u/HIAK_HARSHA/"><img src="https://img.shields.io/badge/LeetCode-HIAK__HARSHA-B45309?style=flat-square&logo=leetcode&logoColor=white" alt="LeetCode" /></a>
  <a href="https://opensource.org/licenses/MIT"><img src="https://img.shields.io/badge/License-MIT-1C1B19?style=flat-square" alt="License: MIT" /></a>
</p>

Personal engineering portfolio for **Lalam Harsha Sri Vardhan** (`Hiak-Harsha`), hosted on **GitHub Pages** with **zero backend servers**. Every **6 hours**, GitHub Actions pulls fresh data from GitHub & LeetCode, rebuilds **all 6 ATS-audited PDF resumes**, commits changes automatically, and redeploys the site.

---

<p align="center">
  <img src="assets/sync-pipeline.svg" alt="6-Hour Automated Sync & Deploy Pipeline" width="100%" />
</p>

---

## Key Features

- **About Me & Editorial Hero:** `Newsreader` serif + `Plus Jakarta Sans` typography, drifting ambient gradient orbs, live telemetry snapshot card, and section jump pills.
- **Interactive Flagship Spotlight:** Numbered showcase for **`Quant-Alpha-Engine`** and **`dynamic-dual-model`** with clickable SVG architecture schematics, animated line draw (`stroke-dashoffset`), and direct source/PyPI links.
- **Live Upstream Open-Source PRs:** Automatically tracks merged and open pull requests across `sympy/sympy`, `MDAnalysis/mdanalysis`, `sunpy/sunpy`, `scikit-hep/vector`, and `chsrajavarma8/screenlink`.
- **Auto-Collected Live Deployments:** Any public repo with a GitHub `homepage` URL appears automatically in the **Live Links & Deployments** grid (`PyPI`, `Vercel`, etc.).
- **Live LeetCode Donut Widget:** Animated Easy / Medium / Hard SVG donut ring, progress bars, streak, active days, and ranking for [`HIAK_HARSHA`](https://leetcode.com/u/HIAK_HARSHA/).
- **Hackathons & Academics:** Highlights **SIH 2026**, **ANITS Hackathon**, **SIH PS 25022 (`RAIL_OPT`)**, and **B.Tech CSE — GITAM Deemed to be University (2028 · CGPA 8.58/10)**.
- **Searchable Workspace Directory:** Instant search, language filter pills, `Grid` / `List` toggle, and a collapsed **In Progress & Experiments** drawer separating unfinished builds from flagship work.
- **Zero-Framework Speed:** Pure HTML, CSS, and ES Module JS — builds in milliseconds, no `node_modules`, and respects `prefers-reduced-motion`.

---

## Downloadable ATS Resumes (Auto-Rebuilt Every 6 Hours)

All 6 PDFs are regenerated directly from `data/portfolio.json` via [`scripts/generate_resumes.py`](scripts/generate_resumes.py) and checked by the built-in `audit_ats()` parseability scorer (pure linear text order, clean ASCII, exact page count, all contact regexes verified).

| Role Variant | Pages | Live Download |
| --- | --- | --- |
| **Full-Stack & AI/ML Engineer** *(default)* | 2 | [`/resume.pdf`](https://hiak-harsha.github.io/resume.pdf) |
| **Software Development Engineer (SDE)** | 2 | [`/resumes/resume-sde.pdf`](https://hiak-harsha.github.io/resumes/resume-sde.pdf) |
| **AI / Machine Learning Engineer** | 2 | [`/resumes/resume-aiml.pdf`](https://hiak-harsha.github.io/resumes/resume-aiml.pdf) |
| **Quantitative Developer / Researcher** | 2 | [`/resumes/resume-quant.pdf`](https://hiak-harsha.github.io/resumes/resume-quant.pdf) |
| **Open-Source & DevTools (GSoC)** | 2 | [`/resumes/resume-oss-systems.pdf`](https://hiak-harsha.github.io/resumes/resume-oss-systems.pdf) |
| **1-Page ATS Clean Resume** | 1 | [`/resumes/resume-ats-1page.pdf`](https://hiak-harsha.github.io/resumes/resume-ats-1page.pdf) |

---

## Repository Structure

```text
Hiak-Harsha.github.io/
├── .github/workflows/
│   └── sync-and-deploy.yml   # 6h cron: fetch → rebuild 6 PDFs → commit → Pages deploy
├── assets/
│   ├── hero-banner.svg       # Editorial README hero banner
│   └── sync-pipeline.svg     # 5-stage GitHub Actions architecture diagram
├── data/
│   └── portfolio.json        # Auto-synced live GitHub, OSS PRs & LeetCode snapshot
├── resumes/                  # Auto-rebuilt tailored PDF resumes (all 6 variants)
├── scripts/
│   ├── sync_portfolio.py     # Fetches GitHub REST/Search + LeetCode GraphQL
│   └── generate_resumes.py   # Cross-platform ReportLab PDF engine + audit_ats()
├── index.html                # Editorial portfolio markup & resume picker modal
├── styles.css                # Quiet Editorial theme + CSS/SVG animations
├── app.js                    # Dynamic renderer, scroll reveals & interactive schematics
├── resume.pdf                # Default resume mirror (Full-Stack & AI/ML)
├── .nojekyll                 # Disable Jekyll processing on GitHub Pages
└── LICENSE                   # MIT License
```

---

## Local Development

```bash
# 1. Clone the repository
git clone https://github.com/Hiak-Harsha/Hiak-Harsha.github.io.git
cd Hiak-Harsha.github.io

# 2. Refresh live GitHub + LeetCode data
python scripts/sync_portfolio.py

# 3. Rebuild and ATS-audit all 6 PDF resumes
pip install reportlab pypdf
python scripts/generate_resumes.py

# 4. Preview locally
python -m http.server 8080
```

Open `http://localhost:8080` in your browser.

---

## Related Links

- **Live Site:** https://hiak-harsha.github.io/
- **GitHub:** https://github.com/Hiak-Harsha
- **LinkedIn:** https://www.linkedin.com/in/harsha-sri-vardhan-lalam-9705a52a0
- **LeetCode:** https://leetcode.com/u/HIAK_HARSHA/
- **Career Graph Source:** https://github.com/Hiak-Harsha/Career-Graph

## License

MIT — see [LICENSE](LICENSE) for details.
