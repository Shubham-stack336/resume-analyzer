const state = {
  resumes: [],
  activeResumeId: null,
  activeAnalysis: null,
  activeRawText: "",
  activeMatch: null,
  sampleJds: [],
};

const el = (id) => document.getElementById(id);

function getApiBaseUrl() {
  const saved = localStorage.getItem("API_BASE_URL");
  if (saved !== null) return saved.trim().replace(/\/+$/, "");
  if (location.hostname === "127.0.0.1" || location.hostname === "localhost") {
    return "";
  }
  return (window.API_BASE_URL || "").trim().replace(/\/+$/, "");
}

function apiUrl(path) {
  return `${getApiBaseUrl()}${path}`;
}

function syncApiDocsLink() {
  const docsLink = el("apiDocsLink");
  if (docsLink) docsLink.href = apiUrl("/docs");
}

function showToast(message, type = "info") {
  const container = el("toastContainer");
  if (!container) return;
  const toast = document.createElement("div");
  toast.className = `toast ${type}`;
  toast.textContent = message;
  container.appendChild(toast);
  setTimeout(() => toast.remove(), 3400);
}

function showUploadStatus(message, type = "info") {
  const banner = el("uploadStatus");
  banner.textContent = message;
  banner.className = `status-banner ${type}`;
  banner.classList.remove("hidden");
}

function scoreToneClass(score) {
  if (score >= 70) return "";
  if (score >= 50) return "warn";
  return "danger";
}

function applyBadgeTone(elementId, score) {
  const badge = el(elementId);
  badge.classList.remove("warn", "danger");
  const tone = scoreToneClass(score);
  if (tone) badge.classList.add(tone);
}

function setGauge(circleId, value) {
  const circle = el(circleId);
  const circumference = 2 * Math.PI * 52; // 326.72
  const clamped = Math.max(0, Math.min(100, value));
  circle.style.strokeDashoffset = circumference - (clamped / 100) * circumference;

  if (clamped >= 75) circle.style.stroke = "var(--success)";
  else if (clamped >= 55) circle.style.stroke = "var(--warning)";
  else circle.style.stroke = "var(--danger)";
}

function escapeHtml(str) {
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

async function fetchJson(url, options = {}) {
  const res = await fetch(apiUrl(url), options);
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    throw new Error(data.detail || `Request failed (${res.status})`);
  }
  return data;
}

function initTheme() {
  const saved = localStorage.getItem("THEME") || "light";
  applyTheme(saved);
  el("themeToggleBtn")?.addEventListener("click", () => {
    const current = document.documentElement.getAttribute("data-theme") || "light";
    const next = current === "light" ? "dark" : "light";
    applyTheme(next);
    localStorage.setItem("THEME", next);
  });
}

function applyTheme(theme) {
  document.documentElement.setAttribute("data-theme", theme);
  const sun = el("themeIconSun");
  const moon = el("themeIconMoon");
  if (theme === "dark") {
    sun?.classList.remove("hidden");
    moon?.classList.add("hidden");
  } else {
    sun?.classList.add("hidden");
    moon?.classList.remove("hidden");
  }
}

async function checkBackendHealth() {
  const pill = el("serverStatusPill");
  const text = el("serverStatusText");
  if (!pill || !text) return;

  pill.classList.remove("online", "offline");
  text.textContent = "Connecting...";
  try {
    await fetchJson("/health");
    pill.classList.add("online");
    text.textContent = "API Online";
  } catch {
    pill.classList.add("offline");
    text.textContent = "API Offline";
  }
}

async function loadSampleJds() {
  try {
    state.sampleJds = await fetchJson("/api/sample-jds");
    const container = el("sampleJdButtons");
    container.innerHTML = state.sampleJds
      .map(
        (jd) =>
          `<button type="button" class="sample-pill" data-jd-id="${escapeHtml(jd.id)}">${escapeHtml(jd.title)}</button>`
      )
      .join("");

    container.querySelectorAll(".sample-pill").forEach((btn) => {
      btn.addEventListener("click", () => {
        container.querySelectorAll(".sample-pill").forEach((b) => b.classList.remove("selected"));
        btn.classList.add("selected");
        const jd = state.sampleJds.find((item) => item.id === btn.dataset.jdId);
        if (!jd) return;
        el("jobTitleInput").value = jd.title;
        el("jdInput").value = jd.description;
      });
    });
  } catch (err) {
    console.error("Failed to load sample JDs", err);
  }
}

async function loadResumes(selectId = null) {
  try {
    state.resumes = await fetchJson("/api/resumes");
  } catch (err) {
    el("resumeList").innerHTML = `<p class="muted-empty">Unable to reach backend API. Check "API URL" or wait for Render wake-up.</p>`;
    return;
  }

  el("resumeCountBadge").textContent = String(state.resumes.length);
  renderResumeList();

  if (selectId) {
    await selectResume(selectId);
  } else if (!state.activeResumeId && state.resumes.length > 0) {
    await selectResume(state.resumes[0].resume_id);
  } else if (state.resumes.length === 0) {
    state.activeResumeId = null;
    el("emptyWorkspace").classList.remove("hidden");
    el("activeWorkspace").classList.add("hidden");
    el("exportReportBtn").disabled = true;
  }
}

function renderResumeList() {
  const listEl = el("resumeList");
  if (!state.resumes.length) {
    listEl.innerHTML = `<p class="muted-empty">No resumes uploaded yet. Drop a PDF above to start.</p>`;
    return;
  }

  listEl.innerHTML = state.resumes
    .map((r) => {
      const isActive = r.resume_id === state.activeResumeId;
      const title = r.candidate_name || r.filename || "Resume";
      const tone = scoreToneClass(r.ats_score);
      return `
        <div class="resume-item ${isActive ? "active" : ""}" data-id="${escapeHtml(r.resume_id)}">
          <div class="resume-item-info">
            <div class="resume-item-title">${escapeHtml(title)}</div>
            <div class="resume-item-sub">${escapeHtml(r.filename || "PDF")} • ${r.word_count} words</div>
          </div>
          <div class="resume-item-actions">
            <span class="score-mini ${tone}">${r.ats_score}</span>
            <button class="icon-btn delete-resume-btn" title="Delete resume" data-del-id="${escapeHtml(r.resume_id)}">✕</button>
          </div>
        </div>
      `;
    })
    .join("");

  listEl.querySelectorAll(".resume-item").forEach((item) => {
    item.addEventListener("click", (e) => {
      if (e.target.closest(".delete-resume-btn")) return;
      selectResume(item.dataset.id);
    });
  });

  listEl.querySelectorAll(".delete-resume-btn").forEach((btn) => {
    btn.addEventListener("click", async (e) => {
      e.stopPropagation();
      const id = btn.dataset.delId;
      try {
        await fetchJson(`/api/resumes/${id}`, { method: "DELETE" });
        if (state.activeResumeId === id) {
          state.activeResumeId = null;
        }
        showToast("Resume deleted.", "info");
        await loadResumes();
      } catch (err) {
        showToast(err.message, "error");
      }
    });
  });
}

async function selectResume(resumeId) {
  state.activeResumeId = resumeId;
  renderResumeList();

  const [analysisData, textData, historyData] = await Promise.all([
    fetchJson(`/resume/${resumeId}/analyze`),
    fetchJson(`/resume/${resumeId}/text`),
    fetchJson(`/api/resumes/${resumeId}/matches`),
  ]);

  state.activeAnalysis = analysisData;
  state.activeRawText = textData.text;
  state.activeMatch = null;

  el("emptyWorkspace").classList.add("hidden");
  el("activeWorkspace").classList.remove("hidden");
  el("exportReportBtn").disabled = false;
  el("matchResults").classList.add("hidden");

  renderAnalysis(analysisData);
  el("rawTextPre").textContent = textData.text;
  renderMatchHistory(historyData);
  trigger3DReveal(".kpi-card, #tab-overview > *");
}

function renderAnalysis(data) {
  const { parsed, analysis, pages } = data;

  // KPI strip
  el("kpiAts").textContent = `${analysis.ats_score} / 100 (${analysis.grade})`;
  el("kpiSkills").textContent = `${parsed.all_skills.length} detected`;
  el("kpiExp").textContent = `${parsed.estimated_experience_years} yrs`;
  el("kpiMetrics").textContent = `${parsed.metrics_found.length} found`;

  setGauge("atsGaugeFill", analysis.ats_score);
  el("atsScoreVal").textContent = String(analysis.ats_score);
  el("atsGradeBadge").textContent = `Grade ${analysis.grade}`;
  applyBadgeTone("atsGradeBadge", analysis.ats_score);
  el("atsReadinessLabel").textContent = analysis.readiness_label;

  el("candidateName").textContent = parsed.candidate_name || data.filename || "Candidate";
  el("candidateStats").textContent =
    `${pages} page${pages > 1 ? "s" : ""} • ${parsed.word_count} words • ` +
    `${parsed.experience_level} (${parsed.estimated_experience_years} yrs)`;

  const contactItems = [];
  if (parsed.contact.email) contactItems.push(`Email: ${parsed.contact.email}`);
  if (parsed.contact.phone) contactItems.push(`Phone: ${parsed.contact.phone}`);
  if (parsed.contact.linkedin) contactItems.push(parsed.contact.linkedin);
  if (parsed.contact.github) contactItems.push(parsed.contact.github);
  el("contactPills").innerHTML = contactItems.length
    ? contactItems.map((c) => `<span class="chip">${escapeHtml(c)}</span>`).join("")
    : `<span class="chip chip-danger">No contact info detected</span>`;

  const breakdownRows = [
    ["Contact & Links", analysis.breakdown.contact_completeness, 15],
    ["Section Structure", analysis.breakdown.section_structure, 20],
    ["Skills Coverage", analysis.breakdown.skills_coverage, 20],
    ["Quantified Impact", analysis.breakdown.quantified_impact, 15],
    ["Action Verbs", analysis.breakdown.action_verbs_quality, 15],
    ["Length & Formatting", analysis.breakdown.length_and_formatting, 15],
  ];

  el("breakdownBars").innerHTML = breakdownRows
    .map(([label, pts, maxPts]) => {
      const pct = Math.round((pts / maxPts) * 100);
      return `
        <div class="breakdown-row">
          <div class="breakdown-label">
            <span>${label}</span>
            <span><strong>${pts}</strong> / ${maxPts}</span>
          </div>
          <div class="bar-track"><div class="bar-fill" style="width:${pct}%"></div></div>
        </div>
      `;
    })
    .join("");

  el("strengthsList").innerHTML = analysis.strengths.length
    ? analysis.strengths.map((s) => `<li>${escapeHtml(s)}</li>`).join("")
    : `<li>Add structured sections and measurable bullets to unlock strengths.</li>`;

  el("improvementsList").innerHTML = analysis.improvements.length
    ? analysis.improvements
        .map(
          (tip) => `
          <div class="tip-card ${escapeHtml(tip.priority)}">
            <span class="tip-tag">${escapeHtml(tip.priority)} • ${escapeHtml(tip.category)}</span>
            ${escapeHtml(tip.message)}
          </div>
        `
        )
        .join("")
    : `<div class="tip-card low">Great work! No critical ATS issues found.</div>`;

  const foundChips = parsed.sections_found.map(
    (s) => `<span class="chip chip-success">✓ ${escapeHtml(s)}</span>`
  );
  const missingChips = parsed.missing_sections.map(
    (s) => `<span class="chip chip-danger">Missing: ${escapeHtml(s)}</span>`
  );
  el("sectionsPills").innerHTML = [...foundChips, ...missingChips].join("");

  el("suggestedRoles").innerHTML = analysis.suggested_roles.length
    ? analysis.suggested_roles
        .map(
          (role) => `
          <div class="role-item">
            <div>
              <strong>${escapeHtml(role.role)}</strong>
              <div class="resume-item-sub">${escapeHtml(role.matched_skills.slice(0, 6).join(", "))}</div>
            </div>
            <span class="badge">${role.confidence}% fit</span>
          </div>
        `
        )
        .join("")
    : `<p class="muted-empty">Upload a resume with technical skills to get role recommendations.</p>`;

  const eduHtml = parsed.education.length
    ? `<div><strong>Education:</strong> ${parsed.education.map(escapeHtml).join(" | ")}</div>`
    : `<div><strong>Education:</strong> Not explicitly detected</div>`;
  const metricHtml = parsed.metrics_found.length
    ? `<div><strong>Quantified Metrics:</strong> ${parsed.metrics_found.map(escapeHtml).join(", ")}</div>`
    : `<div><strong>Quantified Metrics:</strong> None detected yet</div>`;
  el("eduMetricsBox").innerHTML = eduHtml + metricHtml;

  el("totalSkillsBadge").textContent = `${parsed.all_skills.length} skills`;
  const entries = Object.entries(parsed.skills_by_category);
  el("skillsByCategory").innerHTML = entries.length
    ? entries
        .map(
          ([cat, skills]) => `
          <div class="skill-cat-box">
            <h4>${escapeHtml(cat)} (${skills.length})</h4>
            <div class="chip-group">
              ${skills.map((s) => `<span class="chip chip-info">${escapeHtml(s)}</span>`).join("")}
            </div>
          </div>
        `
        )
        .join("")
    : `<p class="muted-empty">No known skills from taxonomy detected.</p>`;
}

function renderMatchResult(match) {
  state.activeMatch = match;
  el("matchResults").classList.remove("hidden");

  setGauge("matchGaugeFill", match.match_score);
  el("matchScoreVal").textContent = `${match.match_score}%`;
  el("matchVerdictBadge").textContent = match.fit_verdict;
  applyBadgeTone("matchVerdictBadge", match.match_score);
  el("matchJobTitle").textContent = match.job_title;

  el("matchSubScores").innerHTML = `
    <span class="subscore-pill">Skills: <strong>${match.skill_match_score}%</strong></span>
    <span class="subscore-pill">TF-IDF Similarity: <strong>${match.text_similarity_score}%</strong></span>
    <span class="subscore-pill">Keyword Coverage: <strong>${match.keyword_coverage_score}%</strong></span>
  `;

  el("matchedSkillsChips").innerHTML = match.matched_skills.length
    ? match.matched_skills.map((s) => `<span class="chip chip-success">${escapeHtml(s)}</span>`).join("")
    : `<p class="muted-empty">No overlapping skills detected.</p>`;

  el("missingSkillsChips").innerHTML = match.missing_skills.length
    ? match.missing_skills.map((s) => `<span class="chip chip-danger">${escapeHtml(s)}</span>`).join("")
    : `<p class="muted-empty">Zero skill gaps detected!</p>`;

  el("bonusSkillsChips").innerHTML = match.bonus_skills.length
    ? match.bonus_skills.map((s) => `<span class="chip chip-info">${escapeHtml(s)}</span>`).join("")
    : `<p class="muted-empty">No additional bonus skills.</p>`;

  el("matchRecommendations").innerHTML = match.recommendations
    .map((r) => `<li>${escapeHtml(r)}</li>`)
    .join("");
  el("matchBulletTips").innerHTML = match.tailored_bullet_tips
    .map((t) => `<li>${escapeHtml(t)}</li>`)
    .join("");
  trigger3DReveal("#matchResults > *");
}

function renderMatchHistory(items) {
  const container = el("matchHistoryList");
  if (!items.length) {
    container.innerHTML = `<p class="muted-empty">No job matches run for this resume yet.</p>`;
    return;
  }
  container.innerHTML = items
    .map((item) => {
      const tone = scoreToneClass(item.match_score);
      return `
        <div class="history-row">
          <div>
            <strong>${escapeHtml(item.job_title)}</strong>
            <div class="resume-item-sub">${escapeHtml(item.fit_verdict)} • ${new Date(item.created_at).toLocaleString()}</div>
          </div>
          <span class="score-mini ${tone}">${item.match_score}%</span>
        </div>
      `;
    })
    .join("");
}

async function uploadPdfFile(file) {
  if (!file) return;
  showUploadStatus(`Uploading & analyzing "${file.name}"...`, "info");

  const formData = new FormData();
  formData.append("file", file);

  try {
    const res = await fetchJson("/upload-resume", {
      method: "POST",
      body: formData,
    });
    showUploadStatus(
      `Analyzed "${res.filename || file.name}" — ATS Score: ${res.ats_score}/100 (${res.grade})`,
      "success"
    );
    showToast("Resume analyzed successfully!", "success");
    await loadResumes(res.resume_id);
  } catch (err) {
    showUploadStatus(err.message, "error");
    showToast(err.message, "error");
  }
}

function setupApiModal() {
  const modal = el("apiModal");
  const input = el("apiUrlInput");
  if (!modal || !input) return;

  const openModal = () => {
    input.value = getApiBaseUrl();
    modal.classList.remove("hidden");
    input.focus();
  };
  const closeModal = () => modal.classList.add("hidden");

  el("apiConfigBtn")?.addEventListener("click", openModal);
  el("closeApiModalBtn")?.addEventListener("click", closeModal);
  modal.addEventListener("click", (e) => {
    if (e.target === modal) closeModal();
  });

  el("resetApiUrlBtn")?.addEventListener("click", async () => {
    localStorage.removeItem("API_BASE_URL");
    syncApiDocsLink();
    closeModal();
    showToast("Reset to default API URL.", "info");
    await Promise.all([checkBackendHealth(), loadSampleJds(), loadResumes()]);
  });

  el("saveApiUrlBtn")?.addEventListener("click", async () => {
    const cleaned = input.value.trim().replace(/\/+$/, "");
    if (cleaned) localStorage.setItem("API_BASE_URL", cleaned);
    else localStorage.removeItem("API_BASE_URL");
    syncApiDocsLink();
    closeModal();
    showToast("API URL updated.", "success");
    await Promise.all([checkBackendHealth(), loadSampleJds(), loadResumes()]);
  });
}

function setupEvents() {
  const dropZone = el("dropZone");
  const fileInput = el("fileInput");

  dropZone.addEventListener("click", () => fileInput.click());
  dropZone.addEventListener("keydown", (e) => {
    if (e.key === "Enter" || e.key === " ") {
      e.preventDefault();
      fileInput.click();
    }
  });

  fileInput.addEventListener("change", () => {
    if (fileInput.files.length) {
      uploadPdfFile(fileInput.files[0]);
      fileInput.value = "";
    }
  });

  dropZone.addEventListener("dragover", (e) => {
    e.preventDefault();
    dropZone.classList.add("drag-over");
  });
  dropZone.addEventListener("dragleave", () => dropZone.classList.remove("drag-over"));
  dropZone.addEventListener("drop", (e) => {
    e.preventDefault();
    dropZone.classList.remove("drag-over");
    if (e.dataTransfer.files.length) {
      uploadPdfFile(e.dataTransfer.files[0]);
    }
  });

  document.querySelectorAll(".tab-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".tab-btn").forEach((b) => b.classList.remove("active"));
      document.querySelectorAll(".tab-panel").forEach((p) => p.classList.remove("active"));
      btn.classList.add("active");
      el(`tab-${btn.dataset.tab}`).classList.add("active");
    });
  });

  el("matchForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    if (!state.activeResumeId) return;
    const jobDescription = el("jdInput").value.trim();
    const jobTitle = el("jobTitleInput").value.trim() || "Target Role";
    if (jobDescription.length < 20) {
      showToast("Enter a job description of at least 20 characters.", "error");
      return;
    }

    const btn = el("runMatchBtn");
    btn.disabled = true;
    const origHtml = btn.innerHTML;
    btn.textContent = "Matching...";
    try {
      const match = await fetchJson("/match-job", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          resume_id: state.activeResumeId,
          job_title: jobTitle,
          job_description: jobDescription,
        }),
      });
      renderMatchResult(match);
      showToast(`Job match complete (${match.match_score}% fit)`, "success");
      const history = await fetchJson(`/api/resumes/${state.activeResumeId}/matches`);
      renderMatchHistory(history);
    } catch (err) {
      showToast(err.message, "error");
    } finally {
      btn.disabled = false;
      btn.innerHTML = origHtml;
    }
  });

  el("copyTextBtn").addEventListener("click", async () => {
    if (!state.activeRawText) return;
    await navigator.clipboard.writeText(state.activeRawText);
    el("copyTextBtn").textContent = "Copied!";
    showToast("Extracted text copied to clipboard.", "success");
    setTimeout(() => (el("copyTextBtn").textContent = "Copy Text"), 1500);
  });

  setupApiModal();

  el("exportReportBtn").addEventListener("click", () => {
    if (!state.activeAnalysis) return;
    const payload = {
      analysis: state.activeAnalysis,
      latest_job_match: state.activeMatch,
    };
    const blob = new Blob([JSON.stringify(payload, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `resume-report-${state.activeResumeId.slice(0, 8)}.json`;
    a.click();
    URL.revokeObjectURL(url);
  });
}

function trigger3DReveal(selector) {
  document.querySelectorAll(selector).forEach((node) => {
    node.classList.remove("animate-3d-in");
    void node.offsetWidth;
    node.classList.add("animate-3d-in");
  });
}

function init3DEffects() {
  const prefersReduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const canHover = window.matchMedia("(hover: hover) and (pointer: fine)").matches;
  if (prefersReduced || !canHover) return;

  const tiltSelectors = ".kpi-card, .feature-tile, .skill-cat-box, .score-card, .upload-card, .empty-state";
  let activeEl = null;
  let rafId = null;

  const resetEl = (node) => {
    if (!node) return;
    node.classList.remove("is-tilting");
    node.style.removeProperty("--rx");
    node.style.removeProperty("--ry");
    node.style.removeProperty("--tz");
  };

  document.addEventListener("mousemove", (e) => {
    const target = e.target.closest(tiltSelectors);
    if (activeEl && activeEl !== target) {
      resetEl(activeEl);
    }
    if (!target) {
      activeEl = null;
      return;
    }
    activeEl = target;

    if (rafId) cancelAnimationFrame(rafId);
    rafId = requestAnimationFrame(() => {
      if (!activeEl) return;
      const rect = activeEl.getBoundingClientRect();
      if (!rect.width || !rect.height) return;
      const px = (e.clientX - rect.left) / rect.width;
      const py = (e.clientY - rect.top) / rect.height;
      const maxTilt = activeEl.classList.contains("empty-state")
        ? 3.5
        : activeEl.classList.contains("score-card") || activeEl.classList.contains("upload-card")
          ? 5.0
          : 9.0;
      const rx = ((0.5 - py) * 2 * maxTilt).toFixed(2);
      const ry = ((px - 0.5) * 2 * maxTilt).toFixed(2);

      activeEl.classList.add("is-tilting");
      activeEl.style.setProperty("--rx", `${rx}deg`);
      activeEl.style.setProperty("--ry", `${ry}deg`);
      activeEl.style.setProperty("--tz", "10px");
      activeEl.style.setProperty("--mx", `${(px * 100).toFixed(1)}%`);
      activeEl.style.setProperty("--my", `${(py * 100).toFixed(1)}%`);
    });
  });

  document.addEventListener("mouseleave", () => {
    if (activeEl) {
      resetEl(activeEl);
      activeEl = null;
    }
  });
}

(async function init() {
  initTheme();
  syncApiDocsLink();
  setupEvents();
  init3DEffects();
  await Promise.all([checkBackendHealth(), loadSampleJds(), loadResumes()]);
})();
