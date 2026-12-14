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
  const raw = (saved !== null ? saved : window.API_BASE_URL || "").trim();
  return raw.replace(/\/+$/, "");
}

function apiUrl(path) {
  return `${getApiBaseUrl()}${path}`;
}

function syncApiDocsLink() {
  const docsLink = el("apiDocsLink");
  if (docsLink) docsLink.href = apiUrl("/docs");
}

function showUploadStatus(message, type = "info") {
  const banner = el("uploadStatus");
  banner.textContent = message;
  banner.className = `status-banner ${type}`;
  banner.classList.remove("hidden");
}

function applyBadgeTone(elementId, score) {
  const badge = el(elementId);
  badge.classList.remove("warn", "danger");
  if (score < 50) badge.classList.add("danger");
  else if (score < 70) badge.classList.add("warn");
}

function setGauge(circleId, value) {
  const circle = el(circleId);
  const circumference = 2 * Math.PI * 52; // 326.72
  const clamped = Math.max(0, Math.min(100, value));
  circle.style.strokeDashoffset = circumference - (clamped / 100) * circumference;

  if (clamped >= 75) circle.style.stroke = "#10b981";
  else if (clamped >= 55) circle.style.stroke = "#f59e0b";
  else circle.style.stroke = "#ef4444";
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
  state.resumes = await fetchJson("/api/resumes");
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
    listEl.innerHTML = `<p class="muted-empty">No resumes uploaded yet.</p>`;
    return;
  }

  listEl.innerHTML = state.resumes
    .map((r) => {
      const isActive = r.resume_id === state.activeResumeId;
      const title = r.candidate_name || r.filename || "Resume";
      return `
        <div class="resume-item ${isActive ? "active" : ""}" data-id="${escapeHtml(r.resume_id)}">
          <div class="resume-item-info">
            <div class="resume-item-title">${escapeHtml(title)}</div>
            <div class="resume-item-sub">${escapeHtml(r.filename || "PDF")} • ${r.word_count} words</div>
          </div>
          <div class="resume-item-actions">
            <span class="score-mini">${r.ats_score}</span>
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
      await fetchJson(`/api/resumes/${id}`, { method: "DELETE" });
      if (state.activeResumeId === id) {
        state.activeResumeId = null;
      }
      await loadResumes();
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
}

function renderAnalysis(data) {
  const { parsed, analysis, pages } = data;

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
  if (parsed.contact.email) contactItems.push(`📧 ${parsed.contact.email}`);
  if (parsed.contact.phone) contactItems.push(`📞 ${parsed.contact.phone}`);
  if (parsed.contact.linkedin) contactItems.push(`🔗 ${parsed.contact.linkedin}`);
  if (parsed.contact.github) contactItems.push(`💻 ${parsed.contact.github}`);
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
            <h4>${escapeHtml(cat)}</h4>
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
}

function renderMatchHistory(items) {
  const container = el("matchHistoryList");
  if (!items.length) {
    container.innerHTML = `<p class="muted-empty">No job matches run for this resume yet.</p>`;
    return;
  }
  container.innerHTML = items
    .map(
      (item) => `
      <div class="history-row">
        <div>
          <strong>${escapeHtml(item.job_title)}</strong>
          <div class="resume-item-sub">${escapeHtml(item.fit_verdict)} • ${new Date(item.created_at).toLocaleString()}</div>
        </div>
        <span class="score-mini">${item.match_score}%</span>
      </div>
    `
    )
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
    await loadResumes(res.resume_id);
  } catch (err) {
    showUploadStatus(err.message, "error");
  }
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
      alert("Please enter a job description of at least 20 characters.");
      return;
    }

    const btn = el("runMatchBtn");
    btn.disabled = true;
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
      const history = await fetchJson(`/api/resumes/${state.activeResumeId}/matches`);
      renderMatchHistory(history);
    } catch (err) {
      alert(err.message);
    } finally {
      btn.disabled = false;
      btn.textContent = "Analyze Job Match";
    }
  });

  el("copyTextBtn").addEventListener("click", async () => {
    if (!state.activeRawText) return;
    await navigator.clipboard.writeText(state.activeRawText);
    el("copyTextBtn").textContent = "Copied!";
    setTimeout(() => (el("copyTextBtn").textContent = "Copy Text"), 1500);
  });

  el("apiConfigBtn")?.addEventListener("click", async () => {
    const current = getApiBaseUrl();
    const next = window.prompt(
      "Enter Backend API URL (leave empty for same-origin, e.g. https://your-app.onrender.com):",
      current
    );
    if (next === null) return;
    const cleaned = next.trim().replace(/\/+$/, "");
    if (cleaned) localStorage.setItem("API_BASE_URL", cleaned);
    else localStorage.removeItem("API_BASE_URL");
    syncApiDocsLink();
    await Promise.all([loadSampleJds(), loadResumes()]);
  });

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

(async function init() {
  syncApiDocsLink();
  setupEvents();
  await Promise.all([loadSampleJds(), loadResumes()]);
})();
