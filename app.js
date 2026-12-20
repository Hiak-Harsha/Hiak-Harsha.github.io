const SCHEMATICS = {
  "Quant-Alpha-Engine": {
    label: "Interactive Schematic · Backtest Pipeline",
    svg: `<svg viewBox="0 0 320 128" aria-hidden="true">
      <defs>
        <linearGradient id="qFill" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#2F4F4F" stop-opacity="0.22"/>
          <stop offset="100%" stop-color="#2F4F4F" stop-opacity="0.02"/>
        </linearGradient>
      </defs>
      <path d="M12 102 H308 M12 70 H308 M12 38 H308" stroke="#E4E0D8" stroke-width="1" stroke-dasharray="4 4"/>
      <path d="M16 94 L62 82 L106 86 L152 60 L196 54 L242 32 L302 20 L302 110 L16 110 Z" fill="url(#qFill)"/>
      <path class="quant-line" d="M16 94 L62 82 L106 86 L152 60 L196 54 L242 32 L302 20" fill="none" stroke="#2F4F4F" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>
      <circle cx="62" cy="82" r="4.5" fill="#fff" stroke="#2F4F4F" stroke-width="2.2"/>
      <circle cx="152" cy="60" r="4.5" fill="#fff" stroke="#2F4F4F" stroke-width="2.2"/>
      <circle cx="302" cy="20" r="5" fill="#15803D"/>
      <text x="16" y="123" font-size="10" fill="#78736A">Causal Features</text>
      <text x="130" y="123" font-size="10" fill="#78736A">Walk-Forward</text>
      <text x="256" y="123" font-size="10" fill="#15803D" font-weight="700">Portfolio</text>
    </svg>`,
    nodes: [
      { id: "features", label: "Causal Features", title: "Leakage-Free Signal Engineering", detail: "Constructs multi-horizon indicators using strictly past observations to eliminate look-ahead bias." },
      { id: "walk", label: "Walk-Forward", title: "Purged Walk-Forward Validation", detail: "Rolling out-of-sample backtesting with embargoed train/test splits and stress checks." },
      { id: "portfolio", label: "Portfolio", title: "Risk & Execution Engine", detail: "Aggregates signal weights, drawdown controls, and performance attribution." },
    ],
  },
  "dynamic-dual-model": {
    label: "Interactive Schematic · Dual-Mode Runtime",
    svg: `<svg viewBox="0 0 320 128" aria-hidden="true">
      <rect x="12" y="42" width="76" height="44" rx="10" fill="#fff" stroke="#2F4F4F" stroke-width="1.6"/>
      <text x="50" y="61" text-anchor="middle" font-size="10" font-weight="700" fill="#1C1B19">Task</text>
      <text x="50" y="75" text-anchor="middle" font-size="9" fill="#5C5953">Router</text>
      <path d="M88 55 L136 32" stroke="#2F4F4F" stroke-width="1.8"/>
      <path d="M88 73 L136 96" stroke="#15803D" stroke-width="1.8"/>
      <rect x="136" y="12" width="96" height="42" rx="10" fill="#1C1B19"/>
      <text x="184" y="30" text-anchor="middle" font-size="10" font-weight="700" fill="#fff">Brain Path</text>
      <text x="184" y="44" text-anchor="middle" font-size="9" fill="#D4D4D8">Deep Reasoning</text>
      <rect x="136" y="74" width="96" height="42" rx="10" fill="#fff" stroke="#15803D" stroke-width="1.6"/>
      <text x="184" y="92" text-anchor="middle" font-size="10" font-weight="700" fill="#15803D">Muscle Path</text>
      <text x="184" y="106" text-anchor="middle" font-size="9" fill="#5C5953">Procedural Memory</text>
      <path d="M232 33 L264 56 M232 95 L264 72" stroke="#78736A" stroke-width="1.6"/>
      <rect x="264" y="42" width="44" height="44" rx="10" fill="#2F4F4F"/>
      <text x="286" y="68" text-anchor="middle" font-size="10" font-weight="700" fill="#fff">Out</text>
    </svg>`,
    nodes: [
      { id: "router", label: "Task Router", title: "Adaptive Complexity Classifier", detail: "Routes requests between fast deterministic/cheap paths and deep reasoning models." },
      { id: "brain", label: "Brain Path", title: "Reasoning & Planning Engine", detail: "Handles ambiguous, multi-step tasks and distills successful traces into reusable skills." },
      { id: "muscle", label: "Muscle Path", title: "Procedural Memory Execution", detail: "Replays proven procedures with lower latency and cost across swappable providers." },
    ],
  },
};

const esc = (s = "") =>
  String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

function animateCount(el, target) {
  const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (reduced || !target) {
    el.textContent = Number(target || 0).toLocaleString();
    return;
  }
  const start = performance.now();
  const dur = 850;
  function tick(now) {
    const t = Math.min(1, (now - start) / dur);
    const eased = 1 - Math.pow(1 - t, 3);
    el.textContent = Math.round(eased * target).toLocaleString();
    if (t < 1) requestAnimationFrame(tick);
  }
  requestAnimationFrame(tick);
}

function setupScrollAndReveal() {
  const bar = document.getElementById("scrollBar");
  const updateBar = () => {
    const max = document.documentElement.scrollHeight - window.innerHeight;
    bar.style.width = max > 0 ? `${Math.min(100, (window.scrollY / max) * 100)}%` : "0%";
  };
  window.addEventListener("scroll", updateBar, { passive: true });
  updateBar();

  const triggerSectionAnimations = (el) => {
    el.querySelectorAll(".bar-fill[data-target-width]").forEach((bar) => {
      requestAnimationFrame(() => {
        bar.style.width = bar.dataset.targetWidth;
      });
    });
    el.querySelectorAll(".donut-seg[data-target-dash]").forEach((seg) => {
      requestAnimationFrame(() => {
        seg.setAttribute("stroke-dasharray", seg.dataset.targetDash);
      });
    });
  };

  const observer = new IntersectionObserver(
    (entries) => {
      entries.forEach((e) => {
        if (e.isIntersecting) {
          e.target.classList.add("in-view");
          triggerSectionAnimations(e.target);
          observer.unobserve(e.target);
        }
      });
    },
    { threshold: 0.05 }
  );
  document.querySelectorAll(".reveal").forEach((el) => observer.observe(el));

  // Ensure hero & already-visible sections animate immediately
  requestAnimationFrame(() => {
    document.querySelectorAll(".reveal").forEach((el) => {
      const rect = el.getBoundingClientRect();
      if (rect.top < window.innerHeight * 0.98) {
        el.classList.add("in-view");
        triggerSectionAnimations(el);
      }
    });
  });

  window.__triggerPortfolioAnimations = () => {
    document.querySelectorAll(".reveal").forEach((el) => {
      if (el.classList.contains("in-view")) triggerSectionAnimations(el);
    });
  };
}

function renderFlagships(data) {
  const wrap = document.getElementById("flagshipList");
  const names = new Set(data.flagships || []);
  const items = data.repos.filter((r) => names.has(r.name));
  wrap.innerHTML = items
    .map((r, i) => {
      const sch = SCHEMATICS[r.name];
      const tags = [r.language, ...(r.topics || []).slice(0, 4)].filter(Boolean);
      const schHtml = sch
        ? `<div class="schematic" data-repo="${esc(r.name)}">
            <span class="schematic-lbl">${esc(sch.label)}</span>
            ${sch.svg}
            <div class="node-tabs">
              ${sch.nodes.map((n, idx) => `<button type="button" class="node-btn ${idx === 0 ? "active" : ""}" data-node="${esc(n.id)}">${esc(n.label)}</button>`).join("")}
            </div>
            <div class="node-detail">
              <strong>${esc(sch.nodes[0].title)}</strong>${esc(sch.nodes[0].detail)}
            </div>
          </div>`
        : "";
      return `<article class="flagship-card">
        <div class="flagship-body">
          <div class="flagship-meta">
            <span class="flagship-num">${String(i + 1).padStart(2, "0")}</span>
            <span class="badge-dark">Flagship</span>
          </div>
          <h3 class="flagship-title">${esc(r.name)}</h3>
          <p class="flagship-desc">${esc(r.description || "Production engineering repository.")}</p>
          <div class="tags">${tags.map((t) => `<span class="tag">${esc(t)}</span>`).join("")}</div>
          <div class="card-links">
            ${r.homepage ? `<a class="link-live" href="${esc(r.homepage)}" target="_blank" rel="noopener noreferrer">Live ↗</a>` : ""}
            <a class="link-repo" href="${esc(r.url)}" target="_blank" rel="noopener noreferrer">Repository ↗</a>
          </div>
        </div>
        ${schHtml}
      </article>`;
    })
    .join("");

  wrap.querySelectorAll(".schematic").forEach((box) => {
    const repo = box.getAttribute("data-repo");
    const sch = SCHEMATICS[repo];
    const detail = box.querySelector(".node-detail");
    box.querySelectorAll(".node-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        const node = sch.nodes.find((n) => n.id === btn.dataset.node);
        if (!node) return;
        box.querySelectorAll(".node-btn").forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        detail.innerHTML = `<strong>${esc(node.title)}</strong>${esc(node.detail)}`;
      });
    });
  });
}

function renderOSS(prs) {
  const wrap = document.getElementById("ossGrid");
  wrap.innerHTML = prs
    .map(
      (pr, idx) => `<a class="oss-card stagger-item" style="animation-delay:${Math.min(idx * 55, 380)}ms" href="${esc(pr.url)}" target="_blank" rel="noopener noreferrer">
        <div class="oss-top">
          <span class="oss-repo">${esc(pr.repo)} #${pr.number}</span>
          <span class="${pr.status === "merged" ? "status-merged" : "status-open"}">${esc(pr.status)}</span>
        </div>
        <p class="oss-title">${esc(pr.title)}</p>
        <span class="oss-foot">View pull request ↗</span>
      </a>`
    )
    .join("");
}

function renderLive(repos) {
  const live = repos.filter((r) => r.homepage);
  document.getElementById("liveGrid").innerHTML = live
    .map(
      (r) => `<a class="live-card" href="${esc(r.homepage)}" target="_blank" rel="noopener noreferrer">
        <div class="live-top">
          <span class="live-name">${esc(r.name)}</span>
          <span class="pill-live"><span class="live-dot"></span> Live</span>
        </div>
        <span class="live-url">${esc(r.homepage.replace(/^https?:\/\//, ""))}</span>
        <span class="live-foot">Open deployment ↗</span>
      </a>`
    )
    .join("");
}

function renderLeetCode(lc) {
  const total = Math.max(1, lc.total || 0);
  const r = 50;
  const c = 2 * Math.PI * r;
  const segs = [
    { key: "Easy", val: lc.easy || 0, color: "#15803D" },
    { key: "Medium", val: lc.medium || 0, color: "#B45309" },
    { key: "Hard", val: lc.hard || 0, color: "#C8372D" },
  ];
  let offset = 0;
  const circles = segs
    .map((s) => {
      const len = (s.val / total) * c;
      const html = `<circle class="donut-seg" cx="66" cy="66" r="${r}" fill="none" stroke="${s.color}" stroke-width="12" stroke-dasharray="0 ${c}" data-target-dash="${len} ${c}" stroke-dashoffset="${-offset}" />`;
      offset += len;
      return html;
    })
    .join("");

  document.getElementById("leetcodeCardWrap").innerHTML = `
    <div class="lc-card">
      <div class="donut-wrap">
        <svg width="132" height="132" viewBox="0 0 132 132" style="transform: rotate(-90deg)">
          <circle cx="66" cy="66" r="${r}" fill="none" stroke="#EDEAE3" stroke-width="12"/>
          ${circles}
        </svg>
        <div class="donut-center">
          <span class="donut-total">${lc.total}</span>
          <span class="donut-lbl">Solved</span>
        </div>
      </div>
      <div class="lc-body">
        <div class="lc-top">
          <h3 class="lc-title">LeetCode — @${esc(lc.username)}</h3>
          <a class="link-live" href="${esc(lc.url)}" target="_blank" rel="noopener noreferrer">View Profile ↗</a>
        </div>
        <div class="lc-bars">
          ${segs
            .map((s) => {
              const pct = Math.round((s.val / total) * 100);
              return `<div class="lc-stat">
                <div class="lc-stat-head"><span style="color:${s.color}">${s.key}</span><span>${s.val}</span></div>
                <div class="bar-track"><div class="bar-fill" style="width:0%;background:${s.color}" data-target-width="${pct}%"></div></div>
              </div>`;
            })
            .join("")}
        </div>
        <div class="lc-meta">
          <span><strong>${lc.streak}d</strong> streak</span>
          <span><strong>${lc.activeDays}</strong> active days</span>
          ${lc.ranking ? `<span>Rank <strong>#${Number(lc.ranking).toLocaleString()}</strong></span>` : ""}
          <span class="pill-live"><span class="live-dot"></span> ${lc.live ? "Live Synced" : "Snapshot"}</span>
        </div>
      </div>
    </div>`;
}

function renderAchievements(data) {
  const edu = data.education;
  const cards = (data.hackathons || []).map(
    (h) => `<article class="info-card">
      <h3 class="info-title">${esc(h.title)}</h3>
      <p class="info-sub">${esc(h.description)}</p>
      <div class="card-links" style="border-top:none;padding-top:4px">
        <span class="info-meta">${esc(h.role)} · ${esc(h.meta)}</span>
        ${h.url ? `<a class="link-live" href="${esc(h.url)}" target="_blank" rel="noopener noreferrer">Live ↗</a>` : ""}
      </div>
    </article>`
  );
  if (edu) {
    cards.push(`<article class="info-card">
      <h3 class="info-title">${esc(edu.degree)}</h3>
      <p class="info-sub">${esc(edu.institution)}</p>
      <span class="info-meta">${esc(edu.period)} · ${esc(edu.grade)}</span>
    </article>`);
  }
  document.getElementById("achievementsGrid").innerHTML = cards.join("");
}

function renderDirectory(data) {
  const flagshipSet = new Set(data.flagships || []);
  const archiveSet = new Set(data.archive || []);
  const active = data.repos.filter((r) => !flagshipSet.has(r.name) && !archiveSet.has(r.name));
  const archived = data.repos.filter((r) => archiveSet.has(r.name));

  let selectedLang = "ALL";
  let query = "";
  let showAll = false;
  let view = "grid";

  const langCounts = new Map();
  active.forEach((r) => {
    if (r.language) langCounts.set(r.language, (langCounts.get(r.language) || 0) + 1);
  });
  const langs = [...langCounts.entries()].sort((a, b) => b[1] - a[1]);

  const filterWrap = document.getElementById("langFilters");
  const grid = document.getElementById("repoGrid");
  const moreWrap = document.getElementById("showMoreWrap");

  function renderFilters() {
    filterWrap.innerHTML = [
      `<button type="button" class="filter-pill ${selectedLang === "ALL" ? "active" : ""}" data-lang="ALL">All (${active.length})</button>`,
      ...langs.map(
        ([l, c]) =>
          `<button type="button" class="filter-pill ${selectedLang === l ? "active" : ""}" data-lang="${esc(l)}">${esc(l)} (${c})</button>`
      ),
    ].join("");
    filterWrap.querySelectorAll(".filter-pill").forEach((btn) => {
      btn.addEventListener("click", () => {
        selectedLang = btn.dataset.lang;
        renderFilters();
        draw();
      });
    });
  }

  function cardHtml(r, badge = "") {
    const tags = [r.language, ...(r.topics || []).slice(0, 3)].filter(Boolean);
    return `<article class="repo-card">
      <div class="live-top">
        <h3 class="repo-title">${esc(r.name)}</h3>
        ${badge ? `<span class="status-open">${esc(badge)}</span>` : ""}
      </div>
      <p class="repo-desc">${esc(r.description || "GitHub repository.")}</p>
      <div class="tags">${tags.map((t) => `<span class="tag">${esc(t)}</span>`).join("")}</div>
      <div class="card-links">
        ${r.homepage ? `<a class="link-live" href="${esc(r.homepage)}" target="_blank" rel="noopener noreferrer">Live ↗</a>` : ""}
        <a class="link-repo" href="${esc(r.url)}" target="_blank" rel="noopener noreferrer">Repository ↗</a>
      </div>
    </article>`;
  }

  function draw() {
    const q = query.trim().toLowerCase();
    const list = active.filter((r) => {
      if (selectedLang !== "ALL" && r.language !== selectedLang) return false;
      if (!q) return true;
      return `${r.name} ${r.description} ${r.language} ${(r.topics || []).join(" ")}`.toLowerCase().includes(q);
    });
    const hasFilter = selectedLang !== "ALL" || q.length > 0;
    const visible = showAll || hasFilter ? list : list.slice(0, 6);
    grid.classList.toggle("list-view", view === "list");
    grid.innerHTML = visible.length
      ? visible.map((r) => cardHtml(r)).join("")
      : `<div class="info-card" style="grid-column:1/-1;text-align:center">No repositories match your search.</div>`;

    if (!hasFilter && list.length > 6) {
      moreWrap.innerHTML = `<button type="button" class="btn btn-ghost" id="moreBtn">${showAll ? "Show Top 6 Repos" : `Show All ${list.length} Repos`}</button>`;
      document.getElementById("moreBtn").addEventListener("click", () => {
        showAll = !showAll;
        draw();
      });
    } else {
      moreWrap.innerHTML = "";
    }
  }

  document.getElementById("searchInput").addEventListener("input", (e) => {
    query = e.target.value;
    draw();
  });
  document.querySelectorAll(".toggle-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      view = btn.dataset.view;
      document.querySelectorAll(".toggle-btn").forEach((b) => b.classList.toggle("active", b === btn));
      draw();
    });
  });

  if (archived.length) {
    const archWrap = document.getElementById("archiveWrap");
    const archGrid = document.getElementById("archiveGrid");
    const archLbl = document.getElementById("archiveLabel");
    const archChev = document.getElementById("archiveChevron");
    archWrap.hidden = false;
    archLbl.textContent = `In Progress & Experiments (${archived.length}) — not yet marked flagship`;
    archGrid.innerHTML = archived.map((r) => cardHtml(r, "In Progress")).join("");
    document.getElementById("archiveToggle").addEventListener("click", () => {
      const opening = archGrid.hidden;
      archGrid.hidden = !opening;
      archChev.textContent = opening ? "▲" : "▼";
    });
  }

  renderFilters();
  draw();
}

function renderLanguages(langs) {
  const max = Math.max(1, ...(langs || []).map((l) => l.repos));
  document.getElementById("langGrid").innerHTML = (langs || [])
    .slice(0, 8)
    .map((l) => {
      const pct = Math.max(10, Math.round((l.repos / max) * 100));
      return `<div class="lang-card">
        <div class="lang-top"><span>${esc(l.name)}</span><span class="lang-count">${l.repos} repo${l.repos !== 1 ? "s" : ""}</span></div>
        <div class="bar-track"><div class="bar-fill" style="width:0%;background:var(--accent)" data-target-width="${pct}%"></div></div>
      </div>`;
    })
    .join("");
}

function setupModalAndCopy() {
  const modal = document.getElementById("resumeModal");
  document.getElementById("openResumeModal").addEventListener("click", () => (modal.hidden = false));
  document.getElementById("closeResumeModal").addEventListener("click", () => (modal.hidden = true));
  modal.addEventListener("click", (e) => {
    if (e.target === modal) modal.hidden = true;
  });
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") modal.hidden = true;
  });

  const copyBtn = document.getElementById("copyPortfolioLink");
  copyBtn.addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText(window.location.href);
      copyBtn.textContent = "Link Copied ✓";
      setTimeout(() => (copyBtn.textContent = "Copy Site Link"), 2400);
    } catch {
      copyBtn.textContent = "https://hiak-harsha.github.io";
    }
  });
}

async function init() {
  setupScrollAndReveal();
  setupModalAndCopy();
  const res = await fetch("data/portfolio.json", { cache: "no-store" });
  const data = await res.json();

  const p = data.profile;
  document.getElementById("heroName").textContent = p.name;
  document.getElementById("heroHeadline").textContent = p.headline;
  document.getElementById("heroBio").textContent = p.bio;
  document.getElementById("heroMeta").innerHTML = `
    <span>📍 ${esc(p.location)}</span>
    <a href="mailto:${esc(p.email)}">✉ ${esc(p.email)}</a>
    <a href="${esc(p.github)}" target="_blank" rel="noopener noreferrer">GitHub ↗</a>
    <a href="${esc(p.linkedin)}" target="_blank" rel="noopener noreferrer">LinkedIn ↗</a>
    <a href="${esc(data.leetcode.url)}" target="_blank" rel="noopener noreferrer">LeetCode ↗</a>
  `;

  const stamp = data.updated_at ? new Date(data.updated_at).toLocaleDateString(undefined, { month: "short", day: "numeric", year: "numeric" }) : "";
  document.getElementById("syncStamp").textContent = stamp ? `Updated ${stamp}` : "Live";

  animateCount(document.getElementById("statContribs"), p.contributions_1y);
  animateCount(document.getElementById("statPrs"), (data.external_prs || []).length);
  animateCount(document.getElementById("statLeetcode"), data.leetcode.total);
  animateCount(document.getElementById("statRepos"), (data.repos || []).length);

  renderFlagships(data);
  renderOSS(data.external_prs || []);
  renderLive(data.repos || []);
  renderLeetCode(data.leetcode);
  renderAchievements(data);
  renderDirectory(data);
  renderLanguages(data.languages || []);
  if (typeof window.__triggerPortfolioAnimations === "function") {
    requestAnimationFrame(() => setTimeout(window.__triggerPortfolioAnimations, 80));
  }
}

init().catch((err) => {
  console.error("Failed to load portfolio data:", err);
  document.getElementById("syncStamp").textContent = "Offline";
});
