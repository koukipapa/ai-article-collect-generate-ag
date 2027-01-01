const dateInput = document.getElementById("date");
const refreshBtn = document.getElementById("refresh");
const collectBtn = document.getElementById("collect");
const scrapeBtn = document.getElementById("scrape");
const trustBtn = document.getElementById("trust-rate");
const useRecommendedDateBtn = document.getElementById("use-recommended-date");
const launcherHintEl = document.getElementById("launcher-hint");
const pipelineEl = document.getElementById("pipeline");
const pipelineJobHintEl = document.getElementById("pipeline-job-hint");
const logEl = document.getElementById("log");
const doneEl = document.getElementById("done-count");
const publishEl = document.getElementById("publish-badge");
const connEl = document.getElementById("conn-status");

function setConnBadge(ok, uiVersion) {
  if (!connEl) return;
  if (ok) {
    const v = uiVersion != null ? ` · UI ${uiVersion}` : "";
    connEl.textContent = `ローカル API OK${v}`;
    connEl.classList.add("ok");
    connEl.classList.remove("bad");
    connEl.title =
      uiVersion != null
        ? `ダッシュボード UI 版 ${uiVersion}（古い画面のときは Cmd+Shift+R）`
        : "API 接続 OK";
  } else {
    connEl.textContent = "API 未接続";
    connEl.classList.remove("ok");
    connEl.classList.add("bad");
    connEl.title = "デスクトップの AI記事収集生成AG.app を開き直してください";
  }
}
const activityBanner = document.getElementById("activity-banner");
const activityText = document.getElementById("activity-text");
const currentStepLabel = document.getElementById("current-step-label");
const orchPrompt = document.getElementById("orch-prompt");
const copyPromptBtn = document.getElementById("copy-prompt");
const reloadPromptBtn = document.getElementById("reload-prompt");
const copyToast = document.getElementById("copy-toast");
const projectPathEl = document.getElementById("project-path");
const pipelineRunBtn = document.getElementById("pipeline-run");
const fullRefreshRunBtn = document.getElementById("full-refresh-run");
const autoStatusEl = document.getElementById("auto-status");
const trustScoreEl = document.getElementById("trust-score");
const qualityChecksEl = document.getElementById("quality-checks");
const qualityAxesEl = document.getElementById("quality-axes");
const qualityGatesEl = document.getElementById("quality-gates");
const qualityFixesEl = document.getElementById("quality-fixes");
const qualityMetaEl = document.getElementById("quality-meta");
const noteGenerateBtn = document.getElementById("note-generate");
const noteValuePackBtn = document.getElementById("note-value-pack");
const noteCopyDifferentiationBtn = document.getElementById("note-copy-differentiation");
const noteValuePackStatus = document.getElementById("note-value-pack-status");
let noteDifferentiationPrompt = "";
const noteCopyPromptBtn = document.getElementById("note-copy-prompt");
const noteGateBadge = document.getElementById("note-gate-badge");
const noteSeriesPreview = document.getElementById("note-series-preview");
const noteAssetList = document.getElementById("note-asset-list");
const noteMetricsRefreshBtn = document.getElementById("note-metrics-refresh");
let noteEditorPrompt = "";
let noteReadabilityPrompt = "";
let noteFactPrompt = "";
let noteImprovementPrompt = "";
let noteSalesPrompt = "";
const noteCopyImprovementBtn = document.getElementById("note-copy-improvement");
const noteCopyReadabilityBtn = document.getElementById("note-copy-readability");
const noteCopyFactBtn = document.getElementById("note-copy-fact");
const noteFlowEl = document.getElementById("note-flow");
const noteRollbackBanner = document.getElementById("note-rollback-banner");
const noteRollbackText = document.getElementById("note-rollback-text");
const noteRollbackFindings = document.getElementById("note-rollback-findings");
const noteCopyRevisionBtn = document.getElementById("note-copy-revision");
const noteCopyRevisionStepBtn = document.getElementById("note-copy-revision-step");
const notePublishReadyBadge = document.getElementById("note-publish-ready-badge");
const noteSalesBadge = document.getElementById("note-sales-badge");
const noteSalesScaffoldBtn = document.getElementById("note-sales-scaffold");
const noteCopySalesBtn = document.getElementById("note-copy-sales");
let noteRevisionPrompt = "";
const noteProgressEl = document.getElementById("note-progress");
const noteServerWarn = document.getElementById("note-server-warn");
const noteUrlLintBtn = document.getElementById("note-url-lint");
const noteFcEvidenceBtn = document.getElementById("note-fc-evidence");
const noteUrlLintStatus = document.getElementById("note-url-lint-status");
const notePassMeaningList = document.getElementById("note-pass-meaning-list");
const orchPrimaryCollapse = document.getElementById("orch-primary-collapse");
const orchCollapseHint = document.getElementById("orch-collapse-hint");
let orchCollapseUserToggled = false;
const noteManuscriptPanel = document.getElementById("note-manuscript-panel");
const noteManuscriptPath = document.getElementById("note-manuscript-path");
const noteManuscriptMeta = document.getElementById("note-manuscript-meta");
const noteManuscriptPreview = document.getElementById("note-manuscript-preview");
const noteOpenToolbarFreeBtn = document.getElementById("note-open-toolbar-free");
const noteOpenToolbarPaidBtn = document.getElementById("note-open-toolbar-paid");
const notePaidBadge = document.getElementById("note-paid-badge");
const noteManuscriptHub = document.getElementById("note-manuscript-hub");
const noteMsSummaryFree = document.getElementById("note-ms-summary-free");
const noteMsSummaryPaid = document.getElementById("note-ms-summary-paid");
const noteOpenPrimaryBtn = document.getElementById("note-open-primary");
const noteOpenRevealBtn = document.getElementById("note-open-reveal");
const noteOpenDefaultBtn = document.getElementById("note-open-default");
const noteCopyManuscriptBtn = document.getElementById("note-copy-manuscript");
const noteCopyXPostBtn = document.getElementById("note-copy-x-post");
const noteTogglePreviewBtn = document.getElementById("note-toggle-preview");
const notePaidManuscriptPanel = document.getElementById("note-paid-manuscript-panel");
const notePaidManuscriptPath = document.getElementById("note-paid-manuscript-path");
const notePaidManuscriptMeta = document.getElementById("note-paid-manuscript-meta");
const noteOpenPaidPrimaryBtn = document.getElementById("note-open-paid-primary");
const noteOpenPaidRevealBtn = document.getElementById("note-open-paid-reveal");
const noteOpenPaidDefaultBtn = document.getElementById("note-open-paid-default");
const noteCopyPaidManuscriptBtn = document.getElementById("note-copy-paid-manuscript");
const noteTogglePaidPreviewBtn = document.getElementById("note-toggle-paid-preview");
const notePaidManuscriptPreview = document.getElementById("note-paid-manuscript-preview");
const noteOpenPaidStepBtn = document.getElementById("note-open-paid-step");
let noteManuscriptLoaded = false;
let notePaidManuscriptLoaded = false;
const NOTE_PROMPT_ENDPOINTS = {
  editor: "prompt",
  readability: "prompt-readability",
  fact: "prompt-fact-check",
  improvement: "prompt-improvement",
  sales: "prompt-sales-quality",
  differentiation: "prompt-differentiation",
};

const COLLECT_LABEL = "① RSS 収集";
const TRUST_LABEL = "② 信頼判定";
const PIPELINE_LABEL = "▶ 記事のみ";
const FULL_REFRESH_LABEL = "⚡ 一気通貫：調査→動向→応用→note";
const appliedCountEl = document.getElementById("applied-count");
const sessionHintEl = document.getElementById("session-hint");
const e2eNextBanner = document.getElementById("e2e-next-banner");
const e2eNextTitle = document.getElementById("e2e-next-title");
const e2eNextList = document.getElementById("e2e-next-list");
let lastTerminalJob = null;

let runningStepId = null;
let lastStatus = null;
let pollTimer = null;
/** @type {{ state?: string, phase?: string, mode?: string } | null} */
let activePipelineJob = null;

function phaseToStepId(phase) {
  if (!phase) return null;
  const m = {
    "scrape_collect.py": 1,
    "collect.py": 1,
    "trust_rate.py": 2,
    "applied_topic_picker.py": 2,
    "third_party_context.py": 12,
    "cursor_orchestrate.py": 3,
    "quality_panel_lint.py": 11,
    "note_publish_assets.py": 13,
    "note_url_lint.py": 16,
    "note_fc_evidence.py": 16,
    "cursor_note_orchestrate.py": 14,
    "cursor_applied_orchestrate.py": "applied",
    "note_fact_phrase_lint.py": 16,
  };
  return m[phase] ?? null;
}

function isEndToEndJob() {
  return (
    activePipelineJob?.state === "running" &&
    (activePipelineJob?.mode === "end-to-end" || activePipelineJob?.mode === "full-refresh")
  );
}

function isRegeneratingArticleSteps() {
  return (
    isEndToEndJob() && activePipelineJob?.phase === "cursor_orchestrate.py"
  );
}

function isRegeneratingNoteSteps() {
  return isEndToEndJob() && activePipelineJob?.phase === "cursor_note_orchestrate.py";
}

function setActivity(visible, text) {
  if (!activityBanner) return;
  activityBanner.classList.toggle("hidden", !visible);
  if (activityText && text) activityText.textContent = text;
}

function updateE2eNextBanner(job, status) {
  if (!e2eNextBanner || !e2eNextList) return;
  const e2e = job?.mode === "end-to-end" || job?.mode === "full-refresh";
  const items = [];

  if (job?.state === "running" && e2e) {
    e2eNextBanner.classList.remove("hidden", "e2e-next-banner--warn");
    if (e2eNextTitle) e2eNextTitle.textContent = "一気通貫 実行中 — 待機してください";
    items.push(
      `いまの処理: <code>${job.phase || "…"}</code>（Agent・SDK。数分〜長時間かかることがあります）`,
      "このタブは開いたまま。上部の<strong>青いバナー</strong>と画面下の<strong>実行ログ</strong>が進捗です。",
      "手動操作は不要です。完了すると下の緑ボックス「<strong>無料原稿を開く</strong>」が使えます。"
    );
  } else if (job?.state === "needs_api_key") {
    e2eNextBanner.classList.remove("hidden");
    e2eNextBanner.classList.add("e2e-next-banner--warn");
    if (e2eNextTitle) e2eNextTitle.textContent = "API キーが必要です";
    items.push(
      "プロジェクトの <code>.env</code> に <code>CURSOR_API_KEY</code> を設定",
      "デスクトップアプリを開き直してから、もう一度 <strong>一気通貫</strong> を押す",
      "キーなしでも ①② 収集まで進む場合があります（ログを確認）"
    );
  } else if (job?.state === "done" && e2e) {
    e2eNextBanner.classList.remove("hidden", "e2e-next-banner--warn");
    if (e2eNextTitle) e2eNextTitle.textContent = "一気通貫が完了しました — 次は note 投稿";
  } else if (job?.state === "failed" && e2e) {
    e2eNextBanner.classList.remove("hidden");
    e2eNextBanner.classList.add("e2e-next-banner--warn");
    if (e2eNextTitle) e2eNextTitle.textContent = "一気通貫が途中で止まりました";
    items.push("下の<strong>実行ログ</strong>の最後のエラーを確認", "必要なら「状態を更新」してから再実行");
  } else if (job?.state === "interrupted") {
    e2eNextBanner.classList.remove("hidden");
    e2eNextBanner.classList.add("e2e-next-banner--warn");
    if (e2eNextTitle) e2eNextTitle.textContent = "一気通貫が中断されました（偽の「実行中」ではありません）";
    items.push(
      job.error || "サーバー再起動などで処理が止まった可能性があります",
      "<strong>一気通貫</strong> をもう一度押して続行してください"
    );
  } else {
    e2eNextBanner.classList.add("hidden");
    e2eNextList.innerHTML = "";
    return;
  }

  if (job?.state === "done" && e2e) {
    if (job.note_ready || status?.note_publish_ready) {
      items.push(
        "下へスクロール → 緑枠の <strong>全文コピー</strong>",
        "note.com のエディタに貼り付けて公開",
        "⑮⑯が PASS でない場合はログの差し戻し指示に従い再実行"
      );
    } else if (status?.note_manuscript?.exists) {
      items.push(
        "無料稿はありますが<strong>投稿ゲート未 PASS</strong>。⑮⑯の結果をログで確認",
        "<strong>無料原稿を開く</strong>で内容確認 → 問題があれば一気通貫を再実行"
      );
    } else {
      items.push(
        "動向・応用まで終わった可能性がありますが note 稿が未達です。ログを確認",
        "もう一度 <strong>一気通貫</strong>、または下部の手動フォールバック（⑭依頼文）"
      );
    }
  }

  e2eNextList.innerHTML = items.map((html) => `<li>${html}</li>`).join("");
}

function setNoteServerWarnVisible(show) {
  if (!noteServerWarn) return;
  noteServerWarn.classList.toggle("hidden", !show);
  if (show) noteServerWarn.removeAttribute("hidden");
  else noteServerWarn.setAttribute("hidden", "");
}

function setBtnRunning(btn, running, idleLabel, busyLabel) {
  if (!btn) return;
  btn.disabled = running;
  btn.classList.toggle("running", running);
  btn.textContent = running ? busyLabel : idleLabel;
}

function setCollectUi(running, message) {
  setBtnRunning(collectBtn, running, COLLECT_LABEL, "RSS 収集中…");
  if (trustBtn) trustBtn.disabled = running;
  if (message) {
    logEl.textContent = message;
    logEl.classList.remove("error");
    logEl.classList.add("active");
    logEl.scrollIntoView({ behavior: "smooth", block: "nearest" });
  }
}

function setTrustUi(running, message) {
  setBtnRunning(trustBtn, running, TRUST_LABEL, "信頼判定中…");
  if (collectBtn) collectBtn.disabled = running;
  if (message) {
    logEl.textContent = message;
    logEl.classList.remove("error");
    logEl.classList.add("active");
  }
}

function firstIncompleteStep(steps) {
  return steps.find((s) => !s.complete) || null;
}

function stepUiState(step, nextId) {
  if (activePipelineJob?.state === "running") {
    const pid = phaseToStepId(activePipelineJob.phase) ?? runningStepId;
    if (step.id === pid || step.id === runningStepId) return "running";
    if (isRegeneratingArticleSteps() && step.id >= 3 && step.id <= 10) return "running";
    if (isRegeneratingNoteSteps() && step.id >= 13 && step.id <= 16) return "running";
  }
  if (step.id === runningStepId) return "running";
  if (step.complete) return "done";
  if (nextId && step.id === nextId) return "next";
  return "pending";
}

function statusTag(state, step) {
  if (state === "running") {
    if (isRegeneratingArticleSteps() && step?.id >= 3 && step.id <= 10) {
      return '<span class="step-status running">Agent 処理中</span>';
    }
    return '<span class="step-status running">実行中</span>';
  }
  if (
    state === "done" &&
    activePipelineJob?.state === "running" &&
    step?.id === 12 &&
    activePipelineJob?.phase === "cursor_orchestrate.py"
  ) {
    return '<span class="step-status done">今回済（収集直後のスクリプト）</span>';
  }
  if (state === "next") return '<span class="step-status next">次はここ</span>';
  if (state === "done" && activePipelineJob?.state === "running" && isEndToEndJob()) {
    if (step?.id === 1 || step?.id === 2) {
      return '<span class="step-status done">今回済</span>';
    }
    return '<span class="step-status running">今回済</span>';
  }
  if (state === "done") return '<span class="step-status done">完了</span>';
  if (state === "pending" && lastTerminalJob?.state === "interrupted") {
    return '<span class="step-status interrupted">中断</span>';
  }
  if (state === "pending" && lastStatus?.ui_session?.awaiting_run) {
    return '<span class="step-status next">未着手</span>';
  }
  return "";
}

function updateCurrentStepCard(data) {
  if (!currentStepLabel) return;
  if (activePipelineJob?.state === "running") {
    const ph = activePipelineJob.phase || "…";
    if (activePipelineJob.phase === "cursor_orchestrate.py") {
      currentStepLabel.textContent = "③〜⑩ 記事（SDK）";
      return;
    }
    if (activePipelineJob.phase === "cursor_applied_orchestrate.py") {
      currentStepLabel.textContent = "応用記事（実務稿）";
      return;
    }
    if (activePipelineJob.phase === "cursor_note_orchestrate.py") {
      currentStepLabel.textContent = "⑭〜⑯ note（SDK）";
      return;
    }
    if (activePipelineJob.phase === "scrape_collect.py") {
      currentStepLabel.textContent = "① 各社HP/GitHub/Zenn/note 収集中";
      return;
    }
    if (activePipelineJob.phase === "note_publish_assets.py") {
      currentStepLabel.textContent = "⑬ note 資産";
      return;
    }
    const sid = phaseToStepId(activePipelineJob.phase);
    if (sid) {
      const s = data.steps.find((x) => x.id === sid);
      currentStepLabel.textContent = s ? `${s.id}. ${s.label}（実行中）` : ph;
      return;
    }
    currentStepLabel.textContent = ph;
    return;
  }
  if (runningStepId) {
    const s = data.steps.find((x) => x.id === runningStepId);
    currentStepLabel.textContent = s ? `${s.id}. ${s.label}` : "実行中";
    return;
  }
  const next = firstIncompleteStep(data.steps);
  if (!next) {
    currentStepLabel.textContent = "全完了";
    return;
  }
  currentStepLabel.textContent = `${next.id}. ${next.label}`;
}

function checkStatusLabel(status) {
  if (status === "pass") return { text: "合格", cls: "pass" };
  if (status === "warn") return { text: "要注意", cls: "warn" };
  if (status === "fail") return { text: "未完了", cls: "fail" };
  if (status === "recommend") return { text: "追加推奨", cls: "warn" };
  return { text: "—", cls: "pending" };
}

function renderQualityReport(qr) {
  if (!qr) return;
  if (qr.suppressed) {
    if (trustScoreEl) {
      trustScoreEl.textContent = "—";
      trustScoreEl.classList.remove("ok", "warn", "bad");
    }
    if (qualityChecksEl) {
      qualityChecksEl.innerHTML = (qr.checks || [])
        .map((c) => {
          const st = checkStatusLabel(c.status);
          return `<div class="qr-chip ${st.cls}"><span class="qr-chip-label">${c.label}</span><span class="qr-chip-status">${st.text}</span></div>`;
        })
        .join("");
    }
    if (qualityAxesEl) qualityAxesEl.innerHTML = `<p class="qr-muted">${qr.score_note || "未集計"}</p>`;
    if (qualityGatesEl) {
      qualityGatesEl.innerHTML = `<h3 class="qr-h3">公開ゲート</h3><p class="qr-muted">リセット中は表示しません</p>`;
    }
    if (qualityFixesEl) {
      const fixes = qr.fixes?.length ? qr.fixes : [];
      qualityFixesEl.innerHTML = fixes.map((f) => `<li>${f}</li>`).join("");
    }
    if (qualityMetaEl) qualityMetaEl.textContent = qr.score_note || "";
    if (publishEl && lastStatus?.ui_session?.awaiting_run) {
      publishEl.textContent = "公開ゲート: 未実行（リセット済み）";
      publishEl.className = "badge blocked";
    }
    return;
  }
  if (trustScoreEl) {
    const t = qr.overall_trust_score;
    trustScoreEl.textContent = t != null ? `${t}` : "N/A";
    trustScoreEl.classList.toggle("ok", t != null && t >= 85);
    trustScoreEl.classList.toggle("warn", t != null && t >= 70 && t < 85);
    trustScoreEl.classList.toggle("bad", t != null && t < 70);
    if (t == null) trustScoreEl.classList.remove("ok", "warn", "bad");
  }
  if (qualityMetaEl && qr.score_note) {
    qualityMetaEl.textContent = qr.score_note;
  }
  if (qualityChecksEl) {
    qualityChecksEl.innerHTML = (qr.checks || [])
      .map((c) => {
        const st = checkStatusLabel(c.status);
        return `<div class="qr-chip ${st.cls}"><span class="qr-chip-label">${c.label}</span><span class="qr-chip-status">${st.text}</span></div>`;
      })
      .join("");
  }
  if (qualityAxesEl && qr.axes) {
    const items = Object.values(qr.axes);
    qualityAxesEl.innerHTML =
      `<h3 class="qr-h3">3軸評価</h3>` +
      items
        .map(
          (a) =>
            `<div class="qr-axis"><span class="qr-axis-name">${a.label}</span><div class="qr-bar"><div class="qr-bar-fill" style="width:${a.score}%"></div></div><span class="qr-axis-score">${a.score}</span><span class="qr-axis-note">${a.note}</span></div>`
        )
        .join("");
  }
  if (qualityGatesEl) {
    const g = qr.gates || {};
    const rows = [
      ["翻訳責任", g.translation_signoff],
      ["編集整合", g.editorial_integrity],
      ["監査", g.auditor],
      ["許可ソース", g.sources_trusted],
    ];
    qualityGatesEl.innerHTML =
      `<h3 class="qr-h3">公開ゲート</h3><ul class="qr-gate-list">` +
      rows
        .map(([label, v]) => {
          const ok = v === true;
          const miss = v === null || v === false;
          return `<li class="${ok ? "pass" : miss ? "fail" : "pending"}">${label}: ${ok ? "PASS" : miss ? "未到達" : "—"}</li>`;
        })
        .join("") +
      `</ul><p class="qr-struct">構造lint ${qr.structural?.score ?? "—"}点 · 第三者: ${qr.third_party?.label ?? "—"}</p>`;
  }
  if (qualityFixesEl) {
    const fixes = qr.fixes?.length ? qr.fixes : ["現時点で自動検出された修正候補はありません。"];
    qualityFixesEl.innerHTML = fixes.map((f) => `<li>${f}</li>`).join("");
  }
  if (qualityMetaEl) {
    qualityMetaEl.textContent = qr.has_readable
      ? `原文確認済みラベル ${qr.body_verified_sections ?? 0} 箇所 · readable: ${qr.readable_path || ""}`
      : "readable 稿がありません。ステップ8以降を完了してください。";
  }
}

function renderNotePlan(plan) {
  if (!plan) return;
  if (noteGateBadge) {
    const ok = plan.gates_ok;
    noteGateBadge.textContent = ok ? "note ゲート: PASS" : `note ゲート: ${(plan.gate_errors || []).join(", ") || "未達"}`;
    noteGateBadge.className = "badge " + (ok ? "ready" : "blocked");
  }
  if (noteAssetList && plan.assets) {
    noteAssetList.innerHTML = Object.values(plan.assets)
      .map((p) => `<li><code>${p}</code></li>`)
      .join("");
  }
  if (noteSeriesPreview) {
    const lines = [
      "シリーズ案（5回）: ①全体像 ②Qubot ③Evals ④ベンチ ⑤実践（有料候補）",
      plan.title ? `親記事: ${plan.title}` : "",
    ];
    noteSeriesPreview.innerHTML = `<p>${lines.filter(Boolean).join("</p><p>")}</p>`;
  }
}

async function fetchNotePrompt(kind) {
  const endpoint = NOTE_PROMPT_ENDPOINTS[kind];
  if (!endpoint || !dateInput.value) return "";
  const res = await fetch(`/api/note/${endpoint}?date=${encodeURIComponent(dateInput.value)}`);
  if (!res.ok) return "";
  const data = await res.json();
  return data.prompt || "";
}

async function copyNotePromptText(text) {
  if (!text) return false;
  try {
    await navigator.clipboard.writeText(text);
    copyToast?.classList.remove("hidden");
    setTimeout(() => copyToast?.classList.add("hidden"), 4000);
    return true;
  } catch {
    logEl.textContent = text;
    logEl.classList.add("active");
    return true;
  }
}

async function loadNotePrompts() {
  noteEditorPrompt = await fetchNotePrompt("editor");
  noteReadabilityPrompt = await fetchNotePrompt("readability");
  noteFactPrompt = await fetchNotePrompt("fact");
  noteSalesPrompt = await fetchNotePrompt("sales");
  noteDifferentiationPrompt = await fetchNotePrompt("differentiation");
  noteImprovementPrompt = await fetchNotePrompt("improvement");
  if (!dateInput.value) return;
  try {
    const res = await fetch(`/api/note/prompt-revision?date=${encodeURIComponent(dateInput.value)}`);
    if (res.ok) {
      const data = await res.json();
      noteRevisionPrompt = data.prompt || "";
    }
  } catch {
    noteRevisionPrompt = "";
  }
}

function noteTrackSupportedByStatus() {
  const v = lastStatus?.ui_version;
  return v != null && v >= 9 && (lastStatus?.note_steps?.length ?? 0) > 0;
}

async function loadNotePlan() {
  if (!dateInput.value) return;
  try {
    const metaRes = await fetch("/api/meta");
    if (!metaRes.ok) {
      if (!noteTrackSupportedByStatus()) setNoteServerWarnVisible(true);
      if (noteGateBadge) noteGateBadge.textContent = "note API 応答なし（再接続）";
      return;
    }
    const meta = await metaRes.json();
    setNoteServerWarnVisible(false);
    if ((meta.ui_version ?? 0) < 9) setNoteServerWarnVisible(true);

    const res = await fetch(`/api/note/plan?date=${encodeURIComponent(dateInput.value)}`);
    if (!res.ok) {
      if (noteGateBadge) noteGateBadge.textContent = "note プラン未取得";
      return;
    }
    const plan = await res.json();
    renderNotePlan(plan);
    await loadNotePrompts();
  } catch {
    if (noteGateBadge) noteGateBadge.textContent = "note API 一時エラー";
    if (!noteTrackSupportedByStatus()) setNoteServerWarnVisible(true);
  }
}

async function loadQualityReport() {
  if (!dateInput.value) return null;
  try {
    const res = await fetch(`/api/quality/report?date=${encodeURIComponent(dateInput.value)}`);
    if (res.status === 404) {
      if (qualityMetaEl)
        qualityMetaEl.textContent = "サーバーが古いです。アプリを開き直してください（/api/quality/report 未対応）。";
      return null;
    }
    const qr = await res.json();
    renderQualityReport(qr);
    if (publishEl && qr.publish_gate != null) {
      const trust = qr.overall_trust_score != null ? ` · 信頼${qr.overall_trust_score}` : "";
      publishEl.textContent = qr.publish_gate ? `公開ゲート: PASS${trust}` : `公開ゲート: 未到達${trust}`;
    }
    return qr;
  } catch {
    return null;
  }
}

function renderNoteRollback(gate) {
  const rb = gate?.rollback;
  const active = rb?.active;
  if (noteRollbackBanner) noteRollbackBanner.classList.toggle("hidden", !active);
  if (active && noteRollbackText) {
    noteRollbackText.textContent =
      rb.hint || "⑭で note 稿を直し、⑮→⑯を順に再実行してください。";
  }
  if (noteRollbackFindings) {
    noteRollbackFindings.innerHTML = active
      ? (rb.reasons || []).map((r) => `<li>${r}</li>`).join("")
      : "";
  }
  if (noteCopyRevisionStepBtn) noteCopyRevisionStepBtn.classList.toggle("hidden", !active);
  document.querySelectorAll(".note-revision-desc").forEach((el) => el.classList.toggle("hidden", !active));
  const card14 = noteFlowEl?.querySelector('[data-note-id="14"]');
  card14?.classList.toggle("note-flow-rollback", !!active);
}

function renderNotePassMeaning(gate) {
  const pm = gate?.pass_meaning;
  if (!notePassMeaningList || !pm) return;
  const items = [
    ["公開ゲート", pm.pipeline_publish],
    ["note 投稿ゲート", pm.note_post],
    ["⑯b URL 生存確認", pm.url_lint_16b],
    ["⑯ 根拠行", pm.fc_evidence],
    ["⑯′ 販売品質", pm.sales_quality],
    ["⑬b 独自価値", pm.value_pack],
  ].filter(([, text]) => text);
  notePassMeaningList.innerHTML = items
    .map(([label, text]) => `<li><strong>${label}</strong> — ${text}</li>`)
    .join("");
}

function renderNoteValuePack(gate) {
  if (!noteValuePackStatus) return;
  const vp = gate?.value_pack;
  if (!vp?.path) {
    noteValuePackStatus.classList.add("hidden");
    return;
  }
  const urls = vp.competitor_urls_filled;
  const urlbit = urls != null ? ` · 競合URL記入 ${urls}件` : "";
  noteValuePackStatus.textContent = `⑬b: ${vp.path}${urlbit}（テンプレ: ${vp.templates_path || "—"}）`;
  noteValuePackStatus.classList.remove("hidden");
}

function renderNoteUrlLint(gate) {
  if (!noteUrlLintStatus) return;
  const ul = gate?.url_lint;
  const fc = gate?.fc_evidence;
  if (!ul && !fc) {
    noteUrlLintStatus.classList.add("hidden");
    return;
  }
  const parts = [];
  if (ul) {
    if (ul.skipped) {
      parts.push("⑯b: fetch スキップ");
    } else if (ul.url_count == null) {
      parts.push("⑯b: 未実行");
    } else if (ul.all_ok) {
      parts.push(`⑯b URL: ${ul.ok_count}/${ul.url_count} OK`);
    } else {
      parts.push(`⑯b URL: ${ul.fail_count} 件 FAIL（要確認）`);
    }
  } else {
    parts.push("⑯b: 未実行（任意）");
  }
  if (fc?.in_checklist) parts.push("根拠行: checklist 内");
  else if (fc?.path) parts.push("根拠行: ひな型のみ");
  noteUrlLintStatus.textContent = parts.join(" · ");
  noteUrlLintStatus.classList.remove("hidden");
  noteUrlLintStatus.classList.toggle("warn", ul && ul.fail_count > 0 && !ul.skipped);
}

function renderManuscriptCard(entry, panel, pathEl, metaEl, { readyClass, readyHint }) {
  if (!panel) return;
  if (!entry?.exists) {
    panel.hidden = true;
    return;
  }
  panel.hidden = false;
  if (pathEl) pathEl.textContent = entry.path;
  if (metaEl) {
    const kb = entry.bytes ? `${(entry.bytes / 1024).toFixed(1)} KB` : "";
    const hint = readyHint ?? "";
    metaEl.textContent = `${kb}${hint}`.replace(/^ · /, "").trim();
  }
  panel.classList.toggle(readyClass || "note-manuscript-ready", !!entry.post_ready);
}

function setMsBadge(el, label, state) {
  if (!el) return;
  el.textContent = label;
  el.className = `badge ${state}`;
}

function renderNotePaidBadge(m) {
  if (!notePaidBadge) return;
  const st = m?.paid_status;
  if (st === "paid_draft_ready") {
    notePaidBadge.textContent = "有料稿: ⑭b 本文あり";
    notePaidBadge.className = "badge ready";
    notePaidBadge.title = m.paid?.path || "note-paid-draft.md";
  } else if (st === "outline_only") {
    notePaidBadge.textContent = "有料稿: 目次のみ";
    notePaidBadge.className = "badge blocked";
  } else {
    notePaidBadge.textContent = "有料稿: なし";
    notePaidBadge.className = "badge blocked";
  }
}

function renderNoteSiteBanner(data) {
  const siteBadge = document.getElementById("note-ms-summary-site");
  const banner = document.getElementById("note-site-banner");
  if (banner) banner.classList.add("hidden");

  const postReady = data?.note_publish_ready;
  const local = data?.note_manuscript?.free?.exists || data?.note_manuscript?.exists;
  if (!siteBadge) return;
  if (postReady && local) {
    setMsBadge(siteBadge, "note: 全文コピーで投稿", "ready");
    siteBadge.title = "Playwright 自動反映は使いません。下の全文コピー → note.com に貼り付け";
  } else if (local) {
    setMsBadge(siteBadge, "note: 稿あり・ゲート確認中", "blocked");
  } else {
    setMsBadge(siteBadge, "note 原稿: 未作成", "blocked");
  }
}

function renderNoteManuscript(m) {
  if (!m) return;
  const free = m.free?.exists != null ? m.free : m;
  const paid = m.paid;
  const any = !!(free?.exists || paid?.exists);
  if (noteManuscriptHub) noteManuscriptHub.hidden = !any;
  if (noteOpenToolbarFreeBtn) noteOpenToolbarFreeBtn.classList.toggle("hidden", !free?.exists);
  if (noteOpenToolbarPaidBtn) noteOpenToolbarPaidBtn.classList.toggle("hidden", !paid?.exists);
  if (noteCopyXPostBtn) noteCopyXPostBtn.classList.toggle("hidden", !free?.exists);

  setMsBadge(
    noteMsSummaryFree,
    free?.exists ? `PC内: ${free.path}` : "PC内 md: 未作成",
    free?.exists ? (m.post_ready ? "ready" : "blocked") : "blocked"
  );
  setMsBadge(
    noteMsSummaryPaid,
    paid?.exists ? `有料: ${paid.path}` : m.paid_label || "有料: 未作成",
    paid?.exists ? "ready" : "blocked"
  );

  renderManuscriptCard(free, noteManuscriptPanel, noteManuscriptPath, noteManuscriptMeta, {
    readyClass: "note-manuscript-ready",
    readyHint: m.post_ready ? " · 15/16 PASS（投稿OK）" : " · 15/16 未完了の可能性",
  });
  renderManuscriptCard(paid, notePaidManuscriptPanel, notePaidManuscriptPath, notePaidManuscriptMeta, {
    readyClass: "note-manuscript-ready",
    readyHint: " · ⑭b 本文あり（有料用・⑯は別途推奨）",
  });
  renderNotePaidBadge(m);
}

function showNoteActionToast(message, isError = false) {
  const toast = document.getElementById("note-action-toast");
  if (!toast) return;
  toast.textContent = message;
  toast.classList.remove("hidden", "err");
  if (isError) toast.classList.add("err");
  toast.scrollIntoView({ behavior: "smooth", block: "nearest" });
}

async function openNoteDraft(mode, kind = "free") {
  if (!dateInput.value) return;
  showNoteActionToast("開いています…");
  try {
    const res = await fetch(
      `/api/note/open-draft?date=${encodeURIComponent(dateInput.value)}&kind=${encodeURIComponent(kind)}&mode=${encodeURIComponent(mode)}`,
      { method: "POST" }
    );
    const data = await res.json();
    if (!data.ok) {
      const msg = data.message || data.error || "開けませんでした";
      showNoteActionToast(msg, true);
      logEl.textContent = msg;
      logEl.classList.add("error");
      return;
    }
    const opened =
      mode === "reveal"
        ? `Finder で ${data.path} を表示しました`
        : mode === "editor"
          ? `TextEdit で開きました（前面に出ない場合は Dock を確認）`
          : mode === "cursor"
            ? `エディタで開きました: ${data.path}`
            : `既定アプリで開きました: ${data.path}`;
    showNoteActionToast(opened);
    logEl.textContent = opened;
    logEl.classList.remove("error");
  } catch (e) {
    showNoteActionToast(String(e.message || e), true);
  }
}

async function copyNoteManuscript(kind = "free") {
  if (!dateInput.value) return;
  const res = await fetch(
    `/api/note/draft?date=${encodeURIComponent(dateInput.value)}&kind=${encodeURIComponent(kind)}`
  );
  if (!res.ok) {
    logEl.textContent = "原稿がありません。⑭を完了してください。";
    logEl.classList.add("error");
    return;
  }
  const data = await res.json();
  await copyNotePromptText(data.content || "");
  const msg = `コピーしました（${data.chars} 文字）— note.com の新規記事に貼り付け`;
  showNoteActionToast(msg);
  logEl.textContent = msg;
  logEl.classList.remove("error");
}

async function parseJsonResponse(res) {
  const text = await res.text();
  try {
    return JSON.parse(text);
  } catch {
    const stale =
      text.trimStart().startsWith("<!") || text.includes("<!DOCTYPE");
    if (stale) {
      throw new Error(
        "APIが古いサーバーを指しています。Dockの AI記事収集生成AG を終了し、デスクトップのアプリをもう一度開いてください（サーバーが更新されます）。"
      );
    }
    throw new Error("サーバー応答が JSON ではありません");
  }
}

async function fetchXPostPayload(dateStr) {
  const q = `date=${encodeURIComponent(dateStr)}`;
  let res = await fetch(`/api/note/x-post?${q}`);
  let data = await parseJsonResponse(res);
  if (res.ok && data.ok) return data;
  res = await fetch(`/api/note/draft?${q}&kind=xpost`);
  data = await parseJsonResponse(res);
  if (!res.ok || !data.ok) {
    throw new Error(data.error || "X 投稿文を作れませんでした");
  }
  return data;
}

async function copyXPostAndOpen() {
  if (!dateInput.value) return;
  showNoteActionToast("X 投稿文を生成しています…");
  try {
    const data = await fetchXPostPayload(dateInput.value);
    await copyNotePromptText(data.content || "");
    const intent = data.intent_url;
    if (intent) {
      window.open(intent, "_blank", "noopener,noreferrer");
    }
    const msg = `X用をコピーしました（${data.chars} 文字）— 投稿画面を開きました。誘導先: ${data.profile_url || "note"}`;
    showNoteActionToast(msg);
    logEl.textContent = msg;
    logEl.classList.remove("error");
  } catch (e) {
    const err = String(e.message || e);
    showNoteActionToast(err, true);
    logEl.textContent = err;
    logEl.classList.add("error");
  }
}

async function toggleNotePreview(kind = "free") {
  const previewEl = kind === "paid" ? notePaidManuscriptPreview : noteManuscriptPreview;
  const toggleBtn = kind === "paid" ? noteTogglePaidPreviewBtn : noteTogglePreviewBtn;
  let loadedFlag = kind === "paid" ? notePaidManuscriptLoaded : noteManuscriptLoaded;
  if (!previewEl || !dateInput.value) return;
  const show = previewEl.classList.contains("hidden");
  if (show && !loadedFlag) {
    const res = await fetch(
      `/api/note/draft?date=${encodeURIComponent(dateInput.value)}&kind=${encodeURIComponent(kind)}`
    );
    if (!res.ok) return;
    const data = await res.json();
    previewEl.textContent = data.content || "";
    if (kind === "paid") notePaidManuscriptLoaded = true;
    else noteManuscriptLoaded = true;
  }
  previewEl.classList.toggle("hidden", !show);
  if (toggleBtn) {
    toggleBtn.textContent = show ? "プレビューを閉じる" : "アプリ内プレビュー";
  }
  showNoteActionToast(show ? "この枠内に全文を表示しました（投稿はコピーで）" : "プレビューを閉じました");
}

function renderOrchCollapse(data) {
  if (!orchPrimaryCollapse) return;
  const steps = data.steps || [];
  const next = runningStepId ? null : firstIncompleteStep(steps);
  const needsOrch = next && next.id >= 3 && next.id <= 10;
  const done = !!data.publish_ready;

  orchPrimaryCollapse.classList.toggle("orch-primary-collapse--done", done);
  if (orchCollapseHint) {
    if (needsOrch) {
      orchCollapseHint.textContent = `いまはステップ ${next.id} — 依頼文を開く`;
    } else if (done) {
      orchCollapseHint.textContent = "公開ゲート PASS — 再実行時だけ展開";
    } else if (next) {
      orchCollapseHint.textContent = `いまはステップ ${next.id}（①②など）`;
    } else {
      orchCollapseHint.textContent = "全ステップ完了";
    }
  }

  if (!orchCollapseUserToggled) {
    orchPrimaryCollapse.open = !!needsOrch;
  }
}

function renderNoteSalesBadge(gate) {
  if (!noteSalesBadge) return;
  const sq = gate?.sales_quality;
  if (!sq?.path && !sq?.verdict) {
    noteSalesBadge.classList.add("hidden");
    return;
  }
  noteSalesBadge.classList.remove("hidden");
  const v = sq.verdict;
  if (v === "PASS") {
    noteSalesBadge.textContent = "販売品質: PASS（参考）";
    noteSalesBadge.className = "badge advisory ready";
  } else if (v === "FAIL") {
    noteSalesBadge.textContent = "販売品質: FAIL（参考）";
    noteSalesBadge.className = "badge advisory warn";
  } else {
    noteSalesBadge.textContent = "販売品質: 未実施";
    noteSalesBadge.className = "badge advisory";
  }
  if (gate?.pass_meaning?.sales_quality) {
    noteSalesBadge.title = gate.pass_meaning.sales_quality;
  }
}

const NOTE_PHASE_LABELS = {
  13: "13 資産",
  14: "14 無料稿",
  141: "14b 有料",
  15: "15 読みやすさ",
  16: "16 ファクト",
  162: "16' 販売",
  18: "18 下書き反映",
  17: "17 公開後",
  publish: "公開(あなた)",
};

function renderNoteStaleBanner(data) {
  const el = document.getElementById("note-stale-banner");
  if (!el) return;
  const awaiting = data?.ui_session?.awaiting_run;
  const hasOld =
    data?.note_gate?.draft_exists ||
    (data?.note_steps || []).some((s) => s.files?.some((f) => f.exists));
  el.classList.toggle("hidden", !(awaiting && hasOld));
}

function renderNotePhaseRail(noteSteps, status) {
  const rail = document.getElementById("note-phase-rail");
  if (!rail) return;
  const byId = Object.fromEntries((noteSteps || []).map((s) => [String(s.id), s]));
  const keys = ["13", "14", "141", "15", "16", "162", "publish", "17"];
  const awaiting = status?.ui_session?.awaiting_run;
  const userPost =
    !awaiting &&
    status?.note_publish_ready &&
    (status?.note_manuscript?.free?.exists || status?.note_manuscript?.exists);
  const stalePrefix = awaiting ? "前回·" : "";
  rail.innerHTML = keys
    .map((key) => {
      const step = byId[key];
      const label = NOTE_PHASE_LABELS[key] || key;
      if (key === "publish") {
        const cls = userPost ? "next human" : "pending";
        const txt = userPost ? "全文コピー→note" : "未到達";
        return `<span class="note-phase-chip ${cls}" title="${txt}">${label}</span>`;
      }
      if (!step) return `<span class="note-phase-chip pending">${label}</span>`;
      const v = step.review_verdict;
      let cls = step.complete ? "done" : "pending";
      if (v === "PASS") cls = "pass";
      if (v === "FAIL" && step.id !== 162) cls = "fail";
      const statusTxt = awaiting
        ? "前回実行のファイル（今回未実行）"
        : v === "PASS"
          ? "PASS"
          : v === "FAIL"
            ? "FAIL"
            : step.complete
              ? "ファイルあり"
              : "未";
      if (awaiting && (v === "PASS" || step.complete)) cls = "done";
      return `<span class="note-phase-chip ${cls}" title="${statusTxt}">${stalePrefix}${label}</span>`;
    })
    .join("");
}

function renderNoteUserGuide(data) {
  const el = document.getElementById("note-user-guide");
  if (!el) return;
  const free = data?.note_manuscript?.free?.exists || data?.note_manuscript?.exists;
  const ready = data?.note_publish_ready;
  el.classList.remove("note-user-guide--wait", "note-user-guide--ready");
  if (!free) {
    el.classList.add("note-user-guide--wait");
    el.innerHTML =
      "<p><strong>まだ無料稿がありません。</strong> 上部の <strong>一気通貫</strong> を実行すると、進捗レール（13〜17）が埋まり、この下に緑枠が出ます。</p>";
    return;
  }
  if (ready) {
    el.classList.add("note-user-guide--ready");
    el.innerHTML = `<h3>原稿できました — note と X へ</h3>
      <ol class="note-user-steps">
        <li>下の緑ボタン <strong>全文コピー（note に貼る）</strong></li>
        <li>note.com で新規投稿（または使う下書き）を開き、本文欄に <strong>Cmd+V</strong></li>
        <li>タイトル・アイキャッチを整え、<strong>下書き保存</strong>または<strong>公開</strong></li>
        <li>任意: <strong>X用コピー → 投稿</strong>で拡散（<a href="https://note.com/echo_tonari2026" target="_blank" rel="noopener">プロフィール</a>へ誘導）</li>
      </ol>`;
  } else {
    el.classList.add("note-user-guide--wait");
    el.innerHTML = `<p><strong>無料稿はありますが、ステップ15/16が未 PASS</strong> です。実行ログを確認し、<strong>一気通貫</strong>を再実行してください。プレビューだけなら緑枠を使えます。</p>`;
  }
}

function renderNoteFlowUiMode(data) {
  const flow = document.getElementById("note-flow");
  const hint = document.getElementById("note-flow-hint");
  const regen = document.getElementById("note-regen-details");
  const flowLog = document.getElementById("note-flow-log");
  const ready = data?.note_publish_ready && (data?.note_manuscript?.free?.exists || data?.note_manuscript?.exists);
  flow?.classList.toggle("note-flow--post-ready", !!ready);
  if (flowLog) flowLog.open = !ready;
  if (hint && ready) {
    hint.innerHTML =
      "<strong>操作不要。</strong> 上のレールと同じ状態のログです。やり直すときだけ「再生成・手動」を開きます。";
  }
  if (regen) regen.open = false;
}

function renderNotePublishBadge(data) {
  if (!notePublishReadyBadge) return;
  const ready = data.note_publish_ready;
  const pm = data.note_gate?.pass_meaning?.note_post;
  notePublishReadyBadge.classList.remove("hidden");
  notePublishReadyBadge.textContent = ready ? "投稿OK (15/16 PASS)" : "投稿前チェック未完了";
  notePublishReadyBadge.className = "badge " + (ready ? "ready" : "blocked");
  if (pm) notePublishReadyBadge.title = pm;
}

function renderNoteFlow(noteSteps, gate, status) {
  if (!noteSteps?.length || !noteFlowEl) return;
  let nextId = firstIncompleteStep(noteSteps)?.id;
  if (gate?.rollback?.active && gate.rollback.to_step) {
    nextId = gate.rollback.to_step;
  }
  const userPostNext = status?.note_publish_ready && (status?.note_manuscript?.free?.exists || status?.note_manuscript?.exists);
  if (userPostNext) nextId = "publish";
  for (const step of noteSteps) {
    const card = noteFlowEl.querySelector(`.note-flow-step[data-note-id="${step.id}"]`);
    const statusEl = document.getElementById(`note-status-${step.id}`);
    const filesEl = document.getElementById(`note-files-${step.id}`);
    const findingsEl = document.getElementById(`note-findings-${step.id}`);
    if (!card) continue;
    const isNext = step.id === nextId;
    const verdict = step.review_verdict;
    const advisory = step.advisory || step.id === 162;
    const failed = verdict === "FAIL" && !advisory;
    const advisoryFail = verdict === "FAIL" && advisory;
    card.classList.toggle("note-flow-done", step.complete && !failed && !advisoryFail);
    card.classList.toggle("note-flow-fail", failed);
    card.classList.toggle("note-flow-advisory-warn", advisoryFail);
    card.classList.toggle("note-flow-next", isNext && !step.complete);
    if (statusEl) {
      const awaiting = status?.ui_session?.awaiting_run;
      let label = step.complete ? "完了" : isNext ? "いまここ" : "あとで";
      if (awaiting && (verdict === "PASS" || step.complete)) label = "前回のPASS";
      else if (verdict === "PASS") label = "PASS";
      if (verdict === "FAIL") label = advisory ? "FAIL（参考）" : "FAIL・差し戻し";
      statusEl.textContent = label;
      statusEl.className =
        "note-flow-status " +
        (verdict === "FAIL" ? "fail" : verdict === "PASS" ? "pass" : step.complete ? "done" : isNext ? "next" : "pending");
    }
    if (findingsEl) {
      const items = step.findings || [];
      findingsEl.innerHTML =
        failed && items.length
          ? `<p class="note-findings-title">指摘（再実行の前に⑭で修正）</p><ul class="note-findings-list">${items
              .map((f) => `<li>${f}</li>`)
              .join("")}</ul>`
          : "";
    }
    if (filesEl) {
      filesEl.innerHTML = step.files
        .map((f) => {
          const extra =
            f.exists && (step.id === 15 || step.id === 16) && verdict === "FAIL"
              ? "（ファイルあり・Verdict FAIL）"
              : f.exists && verdict === "PASS"
                ? "（PASS）"
                : "";
          const counts = f.counts_now ?? f.exists;
          return `<div class="note-file ${counts ? "ok" : f.exists ? "stale" : ""} ${verdict === "FAIL" ? "warn" : ""}">${
            fileExistMark(f)
          } <code>${f.path}</code>${fileStaleHint(f)} ${extra}</div>`;
        })
        .join("");
    }
  }
  const publishCard = noteFlowEl.querySelector('.note-flow-step[data-note-id="publish"]');
  const publishStatus = document.getElementById("note-status-publish");
  if (publishCard) {
    publishCard.classList.toggle("note-flow-next--human", !!userPostNext);
    publishCard.classList.toggle("note-flow-done", !!userPostNext);
    if (publishStatus) {
      publishStatus.textContent = userPostNext ? "いまここ（note で公開）" : "あとで";
      publishStatus.className = "note-flow-status " + (userPostNext ? "next" : "pending");
    }
  }
  renderNoteRollback(gate || {});
}

function escapeHtml(s) {
  return String(s)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function renderCollectedSourcesBlock(collected, stepComplete) {
  if (!stepComplete || !collected?.items?.length) return "";
  const ch = collected.channel_counts || {};
  const chLine = Object.keys(ch).length
    ? `<p class="collected-sources-meta">チャネル: ${Object.entries(ch)
        .map(([k, v]) => `${escapeHtml(k)} ${v}`)
        .join(" · ")}</p>`
    : "";
  const trunc = collected.truncated
    ? `<p class="collected-sources-meta">表示は先頭 ${collected.items.length} 件 / 全 ${collected.count} 件</p>`
    : "";
  const fetched = collected.fetched_at_jst
    ? `<p class="collected-sources-meta">収集時刻: <strong>${escapeHtml(collected.fetched_at_jst)}</strong></p>`
    : collected.fetched_at
      ? `<p class="collected-sources-meta">収集時刻: <code>${escapeHtml(collected.fetched_at)}</code></p>`
      : "";
  const rows = collected.items
    .map((it) => {
      const trust =
        it.trusted === true
          ? '<span class="collected-trust ok">記事用</span>'
          : it.trusted === false
            ? '<span class="collected-trust ctx">文脈のみ</span>'
            : "";
      const meta = [it.id, it.channel].filter(Boolean).join(" · ");
      return `<li><span class="collected-id">${escapeHtml(meta)}</span> ${trust}
        <a href="${escapeHtml(it.url)}" target="_blank" rel="noopener noreferrer">${escapeHtml(it.url)}</a>
        <span class="collected-title">${escapeHtml(it.title)}</span></li>`;
    })
    .join("");
  return `<details class="collected-sources" open>
      <summary>収集した URL（${collected.count} 件・事実確認用）</summary>
      ${chLine}${fetched}${trunc}
      <ul class="collected-sources-list">${rows}</ul>
    </details>`;
}

function fileExistMark(f) {
  if (f.counts_now) return "✓";
  if (f.exists) return "△";
  return "○";
}

function fileStaleHint(f) {
  return f.exists && !f.counts_now ? ' <span class="file-stale-hint">（前回残存・今回未カウント）</span>' : "";
}

function renderPipelineSteps(container, steps, runningId, collectedSources) {
  if (!container || !steps?.length) return;
  const nextId = runningId ? null : firstIncompleteStep(steps)?.id;
  container.innerHTML = steps
    .map((s) => {
      const state = stepUiState(s, nextId);
      const dotClass = state === "done" ? "done" : state === "running" ? "running" : state === "next" ? "next" : "";
      const bodyClass =
        state === "running" ? "running" : state === "next" ? "next" : state === "done" ? "done-step" : "";
      const stepHasSources = s.id === 1 && s.files?.some((f) => f.exists);
      const step12Hint =
        s.id === 12 && state === "done" && activePipelineJob?.phase === "cursor_orchestrate.py"
          ? '<p class="step-phase-hint">⑫だけ緑なのは正常です。<code>third_party_context.py</code> が一気通貫の<strong>序盤</strong>（③の前）で終わっているため。③〜⑩はいま Cursor Agent がまとめて動いています。</p>'
          : "";
      const sourcesBlock =
        s.id === 1 ? renderCollectedSourcesBlock(collectedSources, stepHasSources) : "";
      const trustBlock =
        s.id === 2 &&
        collectedSources?.trusted_path &&
        s.complete &&
        collectedSources.items.some((it) => it.trusted === true)
          ? `<p class="collected-sources-meta">信頼採用: <code>${escapeHtml(collectedSources.trusted_path)}</code>（「記事用」タグ付き URL）</p>`
          : "";
      return `
    <li>
      <div class="dot ${dotClass}">${s.id}</div>
      <div class="step-body ${bodyClass}">
        <h3>${s.label} <code>${s.agent}</code>${statusTag(state, s)}</h3>
        <div class="files">${s.files
          .map((f) => fileExistMark(f) + " " + f.path + fileStaleHint(f))
          .join("<br>")}</div>
        ${step12Hint}
        ${sourcesBlock}
        ${trustBlock}
      </div>
    </li>`;
    })
    .join("");
}

function updateDateContextUi(data) {
  const hint = document.getElementById("date-context-hint");
  if (!hint || !dateInput?.value) return;
  const today = data?.today_jst || data?.jst_now;
  const selected = dateInput.value;
  hint.classList.remove("date-context-hint--warn");
  if (today && selected === today) {
    hint.textContent = `対象日 ${today} ＝ 本日（JST）。一気通貫の収集・保存先もこの日付です。`;
  } else if (today) {
    hint.classList.add("date-context-hint--warn");
    hint.textContent = `対象日は ${selected} です。本日 JST は ${today} — 収集パスは data/raw/${selected}/ になります（12/30 表示は「昨日の日付で回している」状態です）。`;
  } else {
    hint.textContent = `対象日: ${selected}`;
  }
}

function updateRecommendedDateUi(data) {
  const rec = data?.recommended_date;
  const today = data?.today_jst || data?.jst_now;
  const show = rec && today && rec !== today;
  useRecommendedDateBtn?.classList.toggle("hidden", !show);
  if (useRecommendedDateBtn && show) {
    useRecommendedDateBtn.textContent = `完成稿の日付へ (${rec})`;
    useRecommendedDateBtn.dataset.date = rec;
  }
  if (launcherHintEl && data?.launcher_hint) {
    launcherHintEl.textContent = data.launcher_hint;
  }
}

async function resetUiSession(options = {}) {
  if (!dateInput?.value) return;
  const archive = options.archive ? "1" : "0";
  try {
    const res = await fetch(
      `/api/ui/reset?date=${encodeURIComponent(dateInput.value)}&archive=${archive}`,
      { method: "POST" }
    );
    const data = await res.json();
    if (data.status) render(data.status);
    if (sessionHintEl && data.session?.message) sessionHintEl.textContent = data.session.message;
  } catch (e) {
    if (sessionHintEl) sessionHintEl.textContent = String(e.message || e);
  }
}

function render(data) {
  lastStatus = data;
  updateDateContextUi(data);
  updateRecommendedDateUi(data);
  if (sessionHintEl) {
    const msg = data.ui_session?.message;
    let text = data.ui_session?.awaiting_run
      ? msg || "未着手 — 一気通貫で今回の調査・生成を開始してください。"
      : data.ui_session?.run_started_at
        ? "今回の実行分を表示中"
        : "";
    if (data.ui_stale_artifacts && data.ui_session?.awaiting_run) {
      text +=
        " ディスクに前回のファイルが残っています（行頭 △ ＝ 今回の実行には含めません）。退避する場合は「状態を更新」を使ってください。";
    }
    sessionHintEl.textContent = text;
  }
  if (appliedCountEl && data.applied) {
    const a = data.applied;
    const cap = a.max ?? 5;
    const planned = a.planned ?? 0;
    if (data.ui_session?.awaiting_run) {
      appliedCountEl.textContent = "—";
      appliedCountEl.title = `収集・テーマ選定（S2）後に本数が決まります。1日の上限は${cap}本です。`;
      appliedCountEl.classList.remove("ok");
    } else if (planned > 0) {
      const done = a.written >= planned;
      appliedCountEl.textContent = done ? `${a.written}/${planned} 完了` : `${a.written}/${planned}`;
      appliedCountEl.title =
        `今回の企画 ${planned}本（上限${cap}）。` +
        (a.signoff_pass ? " applied-signoff PASS" : " 応用稿・ゲート未完了");
      appliedCountEl.classList.toggle("ok", a.ready);
    } else {
      appliedCountEl.textContent = `${a.written}/${cap}`;
      appliedCountEl.title = `テーマ未確定。上限${cap}本まで（収集量が少ない日はそれ未満になります）`;
      appliedCountEl.classList.toggle("ok", a.ready);
    }
  }
  if (activePipelineJob?.state === "running") {
    doneEl.textContent = `再実行中`;
    doneEl.title = `段階: ${activePipelineJob.phase || "…"}（チェックマークは前回ファイルが残っているため）`;
  } else {
    doneEl.textContent = `${data.completed_count} / ${data.total_steps}`;
    doneEl.title = "";
  }
  const trustSuffix = data.trust_score != null ? ` · 信頼${data.trust_score}` : "";
  publishEl.textContent = data.publish_ready ? `公開ゲート: PASS 可能${trustSuffix}` : `公開ゲート: 未到達${trustSuffix}`;
  publishEl.className = "badge " + (data.publish_ready ? "ready" : "blocked");
  if (data.note_gate?.pass_meaning?.pipeline_publish) {
    publishEl.title = data.note_gate.pass_meaning.pipeline_publish;
  }
  if (trustScoreEl) {
    if (data.trust_score != null) {
      trustScoreEl.textContent = String(data.trust_score);
      trustScoreEl.classList.toggle("ok", data.trust_score >= 85);
    } else if (data.ui_session?.awaiting_run) {
      trustScoreEl.textContent = "—";
      trustScoreEl.classList.remove("ok", "warn", "bad");
    }
  }

  renderPipelineSteps(pipelineEl, data.steps, runningStepId, data.collected_sources);
  renderOrchCollapse(data);
  if (data.note_steps?.length) {
    renderNoteStaleBanner(data);
    renderNotePhaseRail(data.note_steps, data);
    renderNoteUserGuide(data);
    renderNoteFlowUiMode(data);
    renderNoteFlow(data.note_steps, data.note_gate, data);
    if (noteProgressEl) {
      const rb = data.note_gate?.rollback?.active ? " · 差し戻しあり" : "";
      noteProgressEl.textContent = `自動処理ファイル: ${data.note_completed_count ?? 0} / ${data.note_total_steps ?? 7}${rb}`;
    }
    renderNotePublishBadge(data);
    renderNoteSalesBadge(data.note_gate);
    renderNotePassMeaning(data.note_gate);
    renderNoteUrlLint(data.note_gate);
    renderNoteValuePack(data.note_gate);
    renderNoteSiteBanner(data);
    renderNoteManuscript(data.note_manuscript);
    setNoteServerWarnVisible(false);
  } else if (data.ui_version == null || data.ui_version < 9) {
    setNoteServerWarnVisible(true);
  }

  updateE2eNextBanner(lastTerminalJob, data);
  updateCurrentStepCard(data);
}

async function fetchStatus() {
  const date = dateInput.value;
  const res = await fetch(`/api/status?date=${encodeURIComponent(date)}`);
  const text = await res.text();
  let data;
  try {
    data = JSON.parse(text);
  } catch {
    throw new Error("ローカル API に接続できません。デスクトップアプリを開き直してください。");
  }
  if (data.service !== "ai-article-ag-prototype") {
    throw new Error("別ポートの可能性があります。デスクトップアプリから開き直してください。");
  }
  if (!res.ok) throw new Error(`status HTTP ${res.status}`);
  return data;
}

async function loadOrchestratorPrompt() {
  if (!orchPrompt || !dateInput.value) return;
  try {
    const res = await fetch(`/api/orchestrator-prompt?date=${encodeURIComponent(dateInput.value)}`);
    const data = await res.json();
    orchPrompt.value = data.prompt || "";
    if (projectPathEl && data.project_root) {
      projectPathEl.textContent = `Cursor で開くフォルダ: ${data.project_root}`;
    }
  } catch {
    orchPrompt.value = "依頼文を読み込めませんでした。サーバーを再起動（デスクトップアプリを開き直し）してください。";
  }
}

async function load() {
  refreshBtn.disabled = true;
  try {
    const data = await fetchStatus();
    setConnBadge(true, data.ui_version);
    render(data);
    await loadQualityReport();
    await loadNotePlan();
    await loadOrchestratorPrompt();
  } catch (e) {
    setConnBadge(false);
    logEl.textContent = String(e.message || e);
    logEl.classList.add("active", "error");
  } finally {
    refreshBtn.disabled = false;
  }
}

noteValuePackBtn?.addEventListener("click", async () => {
  if (!dateInput.value) return;
  noteValuePackBtn.disabled = true;
  setActivity(true, "⑬b 独自価値パックを生成中…");
  try {
    const res = await fetch(`/api/note/value-pack?date=${encodeURIComponent(dateInput.value)}`, {
      method: "POST",
    });
    const data = await res.json();
    logEl.textContent = data.ok ? `✓ differentiation-report 等3ファイル` : data.error || "失敗";
    logEl.classList.toggle("error", !data.ok);
    if (data.status) render(data.status);
  } catch (e) {
    logEl.textContent = String(e.message || e);
    logEl.classList.add("error");
  } finally {
    noteValuePackBtn.disabled = false;
    setActivity(false);
  }
});

noteCopyDifferentiationBtn?.addEventListener("click", async () => {
  if (!noteDifferentiationPrompt) await loadNotePrompts();
  await copyNotePromptText(noteDifferentiationPrompt);
});

async function runNoteDraftPush(triggerBtn) {
  if (!dateInput.value) return;
  const btns = [triggerBtn, document.getElementById("note-draft-push"), document.getElementById("note-run-draft-push-banner")].filter(Boolean);
  btns.forEach((b) => {
    b.disabled = true;
  });
  setActivity(true, "⑱ note.com に下書きを反映中（ブラウザが開きます）…");
  try {
    const res = await fetch(`/api/note/draft-push?date=${encodeURIComponent(dateInput.value)}`, {
      method: "POST",
    });
    const data = await res.json();
    const url = data.status?.note_gate?.draft_upload?.edit_url;
    logEl.textContent = data.ok
      ? `✓ note.com に下書きを作成しました${url ? ` — ${url}` : ""}`
      : `⑱ 未完了 (code=${data.code}) — ${data.log_tail || "ログを確認"}`;
    logEl.classList.toggle("error", !data.ok);
    logEl.classList.add("active");
    if (data.ok) {
      showNoteActionToast(
        data.opened_browser
          ? "note の下書きをブラウザで開きました"
          : "下書き作成完了。上の緑ボックス「下書きを開く」を押してください"
      );
    }
    if (data.status) render(data.status);
  } catch (e) {
    logEl.textContent = String(e.message || e);
  } finally {
    btns.forEach((b) => {
      b.disabled = false;
    });
    setActivity(false);
  }
}

const noteDraftPushBtn = document.getElementById("note-draft-push");
noteDraftPushBtn?.addEventListener("click", () => runNoteDraftPush(noteDraftPushBtn));
document.getElementById("note-run-draft-push-banner")?.addEventListener("click", (ev) =>
  runNoteDraftPush(ev.currentTarget)
);

document.getElementById("note-open-site-draft")?.addEventListener("click", async () => {
  if (!dateInput.value) return;
  showNoteActionToast("開いています…");
  try {
    const res = await fetch(
      `/api/note/open-site-draft?date=${encodeURIComponent(dateInput.value)}`,
      { method: "POST" }
    );
    const data = await res.json();
    showNoteActionToast(data.ok ? data.message || "ブラウザで開きました" : data.error || "開けませんでした", !data.ok);
    if (!data.ok && data.error) logEl.textContent = data.error;
  } catch (e) {
    showNoteActionToast(String(e.message || e), true);
  }
});

noteGenerateBtn?.addEventListener("click", async () => {
  if (!dateInput.value) return;
  noteGenerateBtn.disabled = true;
  setActivity(true, "note 資産（シリーズ・競合・outline）を生成中…");
  try {
    const res = await fetch(`/api/note/generate?date=${encodeURIComponent(dateInput.value)}`, { method: "POST" });
    const data = await res.json();
    renderNotePlan(data.plan || data);
    logEl.textContent = data.ok
      ? "✓ note 資産を生成しました（drafts/*-note-*.md）"
      : "△ 生成しましたがゲート未 PASS: " + JSON.stringify(data.plan?.gate_errors || []);
    logEl.classList.add("active");
    logEl.classList.toggle("error", !data.ok);
    if (data.ok || data.plan) {
      const st = await fetchStatus();
      render(st);
    }
  } catch (e) {
    logEl.textContent = String(e);
  } finally {
    noteGenerateBtn.disabled = false;
    setActivity(false);
  }
});

noteMetricsRefreshBtn?.addEventListener("click", async () => {
  if (!dateInput.value) return;
  noteMetricsRefreshBtn.disabled = true;
  try {
    const res = await fetch(
      `/api/note/metrics-sheet?date=${encodeURIComponent(dateInput.value)}`
    );
    const data = await res.json();
    logEl.textContent = data.ok
      ? `✓ 効果測定シート更新: ${data.path}（+ note-metrics-input.yaml / note_metrics_calc.py）`
      : "効果測定シートの生成に失敗";
    logEl.classList.add("active");
    await loadNotePlan();
    const st = await fetchStatus();
    render(st);
  } catch (e) {
    logEl.textContent = String(e);
  } finally {
    noteMetricsRefreshBtn.disabled = false;
  }
});

noteCopyImprovementBtn?.addEventListener("click", async () => {
  if (!noteImprovementPrompt) await loadNotePlan();
  await copyNotePromptText(noteImprovementPrompt);
});

noteCopyReadabilityBtn?.addEventListener("click", async () => {
  if (!noteReadabilityPrompt) await loadNotePlan();
  await copyNotePromptText(noteReadabilityPrompt);
});

noteUrlLintBtn?.addEventListener("click", () =>
  runPostApi(
    "/api/note/url-lint",
    16,
    "⑯b URL 生存確認を実行中…",
    "⑯b 完了 — 結果は下の行と drafts のレポートを確認",
    (running, msg) => {
      if (noteUrlLintBtn) {
        noteUrlLintBtn.disabled = running;
        if (msg) noteUrlLintStatus.textContent = msg;
      }
    }
  )
);

noteFcEvidenceBtn?.addEventListener("click", async () => {
  if (!dateInput.value) return;
  noteFcEvidenceBtn.disabled = true;
  setActivity(true, "根拠行ひな型を生成中…");
  try {
    const res = await fetch(`/api/note/fc-evidence?date=${encodeURIComponent(dateInput.value)}`, {
      method: "POST",
    });
    const data = await res.json();
    logEl.textContent = data.ok ? `✓ ${data.path}` : data.error || "失敗";
    logEl.classList.toggle("error", !data.ok);
    if (data.status) render(data.status);
    setActivity(false);
  } catch (e) {
    logEl.textContent = String(e.message || e);
    logEl.classList.add("error");
    setActivity(false);
  } finally {
    noteFcEvidenceBtn.disabled = false;
  }
});

noteSalesScaffoldBtn?.addEventListener("click", async () => {
  if (!dateInput.value) return;
  noteSalesScaffoldBtn.disabled = true;
  setActivity(true, "SQ ひな型を生成中…");
  try {
    const res = await fetch(`/api/note/sales-scaffold?date=${encodeURIComponent(dateInput.value)}`, {
      method: "POST",
    });
    const data = await res.json();
    logEl.textContent = data.ok
      ? `✓ ${data.path}（SQ FAIL ${data.sq_fail_count ?? 0}）`
      : data.error || "失敗";
    logEl.classList.toggle("error", !data.ok);
    if (data.status) render(data.status);
  } catch (e) {
    logEl.textContent = String(e.message || e);
    logEl.classList.add("error");
  } finally {
    noteSalesScaffoldBtn.disabled = false;
    setActivity(false);
  }
});

noteCopySalesBtn?.addEventListener("click", async () => {
  if (!noteSalesPrompt) await loadNotePrompts();
  await copyNotePromptText(noteSalesPrompt);
});

noteCopyFactBtn?.addEventListener("click", async () => {
  if (!noteFactPrompt) await loadNotePlan();
  await copyNotePromptText(noteFactPrompt);
});

noteCopyPromptBtn?.addEventListener("click", async () => {
  if (!noteEditorPrompt) await loadNotePlan();
  await copyNotePromptText(noteEditorPrompt);
});

async function copyRevisionPrompt() {
  if (!noteRevisionPrompt) await loadNotePrompts();
  await copyNotePromptText(noteRevisionPrompt);
}

noteCopyRevisionBtn?.addEventListener("click", copyRevisionPrompt);
noteCopyRevisionStepBtn?.addEventListener("click", copyRevisionPrompt);


async function runPostApi(path, stepId, activityStart, activityDone, setUi) {
  if (!dateInput.value) {
    setUi(false, "日付を選んでから実行してください。");
    return;
  }
  runningStepId = stepId;
  setActivity(true, activityStart);
  setUi(true, "実行中…");
  if (lastStatus) render(lastStatus);

  try {
    const res = await fetch(`${path}?date=${encodeURIComponent(dateInput.value)}`, { method: "POST" });
    const text = await res.text();
    let data;
    try {
      data = JSON.parse(text);
    } catch {
      throw new Error(
        res.status === 404
          ? "このサーバーは古いバージョンです。デスクトップアプリを一度終了し、scripts/stop-prototype.sh の後に開き直してください。"
          : `応答が不正 (HTTP ${res.status})`
      );
    }
    const line = data.output || (data.ok ? "完了" : "失敗");
    logEl.textContent = (data.ok ? "✓ " : "✗ ") + line;
    logEl.classList.toggle("error", !data.ok);
    if (data.status) render(data.status);
    if (data.ok) {
      setActivity(true, activityDone);
      setTimeout(() => setActivity(false), 6000);
    } else {
      setActivity(false);
    }
  } catch (e) {
    logEl.textContent = String(e.message || e);
    logEl.classList.add("error");
    setActivity(false);
  } finally {
    runningStepId = null;
    setUi(false);
    collectBtn?.classList.remove("running");
    trustBtn?.classList.remove("running");
    if (lastStatus) render(lastStatus);
  }
}

scrapeBtn?.addEventListener("click", () =>
  runPostApi(
    "/api/scrape",
    1,
    "全チャネル収集 + 信頼判定 + 応用テーマ…",
    "収集まで完了 — 続けて「▶ 記事生成フル実行」を押すと手順3〜12（要 API キー）",
    (run, msg) => {
      collectBtn?.classList.toggle("running", run);
      scrapeBtn?.classList.toggle("running", run);
      if (msg) logEl.textContent = msg;
    }
  )
);

collectBtn?.addEventListener("click", () =>
  runPostApi(
    "/api/collect",
    1,
    "ステップ 1「RSS収集」実行中…",
    "ステップ 1 完了 — ②信頼判定、または班長依頼文へ",
    setCollectUi
  )
);

useRecommendedDateBtn?.addEventListener("click", async () => {
  const d = useRecommendedDateBtn.dataset.date;
  if (!d) return;
  dateInput.value = d;
  await load();
});

trustBtn?.addEventListener("click", () =>
  runPostApi(
    "/api/trust-rate",
    2,
    "ステップ 2「信頼判定」実行中…",
    "ステップ 2 完了 — 下の依頼文を Cursor 班長に貼り付けてください",
    setTrustUi
  )
);

copyPromptBtn?.addEventListener("click", async () => {
  if (!orchPrompt?.value) return;
  try {
    await navigator.clipboard.writeText(orchPrompt.value);
    copyToast?.classList.remove("hidden");
    setTimeout(() => copyToast?.classList.add("hidden"), 4000);
  } catch {
    orchPrompt.select();
    document.execCommand("copy");
    copyToast?.classList.remove("hidden");
  }
});

reloadPromptBtn?.addEventListener("click", loadOrchestratorPrompt);
refreshBtn.addEventListener("click", async () => {
  await resetUiSession({ archive: true });
  await load();
});
dateInput.addEventListener("change", () => {
  orchCollapseUserToggled = false;
  noteManuscriptLoaded = false;
  notePaidManuscriptLoaded = false;
  noteManuscriptPreview?.classList.add("hidden");
  notePaidManuscriptPreview?.classList.add("hidden");
  if (noteTogglePreviewBtn) noteTogglePreviewBtn.textContent = "アプリ内プレビュー";
  if (noteTogglePaidPreviewBtn) noteTogglePaidPreviewBtn.textContent = "アプリ内プレビュー";
  load();
});

const openNoteDraftFreeEditor = () => openNoteDraft("editor", "free");
const openNoteDraftPaid = () => openNoteDraft("open", "paid");
noteOpenToolbarFreeBtn?.addEventListener("click", () => openNoteDraft("reveal", "free"));
noteOpenToolbarPaidBtn?.addEventListener("click", openNoteDraftPaid);
noteOpenPaidPrimaryBtn?.addEventListener("click", openNoteDraftPaid);
noteOpenPaidStepBtn?.addEventListener("click", openNoteDraftPaid);
noteOpenRevealBtn?.addEventListener("click", () => openNoteDraft("reveal", "free"));
noteOpenDefaultBtn?.addEventListener("click", openNoteDraftFreeEditor);
noteOpenPaidRevealBtn?.addEventListener("click", () => openNoteDraft("reveal", "paid"));
noteOpenPaidDefaultBtn?.addEventListener("click", () => openNoteDraft("open", "paid"));
noteCopyManuscriptBtn?.addEventListener("click", () => copyNoteManuscript("free"));
noteCopyXPostBtn?.addEventListener("click", copyXPostAndOpen);
noteCopyPaidManuscriptBtn?.addEventListener("click", () => copyNoteManuscript("paid"));
noteTogglePreviewBtn?.addEventListener("click", () => toggleNotePreview("free"));
noteTogglePaidPreviewBtn?.addEventListener("click", () => toggleNotePreview("paid"));

orchPrimaryCollapse?.addEventListener("toggle", () => {
  orchCollapseUserToggled = true;
});

async function fetchAutomation() {
  try {
    const res = await fetch("/api/pipeline/automation");
    const data = await res.json();
    if (autoStatusEl) {
      autoStatusEl.textContent = data.cursor_api_configured ? "API 設定済" : "要 .env";
      autoStatusEl.classList.toggle("ok", data.cursor_api_configured);
    }
    return data;
  } catch {
    if (autoStatusEl) autoStatusEl.textContent = "不明";
    return null;
  }
}

function syncPipelineJobFromApi(job) {
  activePipelineJob = job?.state === "running" ? job : null;
  if (
    job?.state === "done" ||
    job?.state === "failed" ||
    job?.state === "interrupted" ||
    job?.state === "needs_api_key"
  ) {
    lastTerminalJob = job;
  }
  updateE2eNextBanner(job, lastStatus);
  if (pipelineJobHintEl) {
    const show = job?.state === "running";
    pipelineJobHintEl.classList.toggle("hidden", !show);
    if (show) {
      const e2e = job.mode === "end-to-end" || job.mode === "full-refresh";
      pipelineJobHintEl.textContent = e2e
        ? `一気通貫実行中（${job.phase || "…"}）。①②は収集・信頼が終わってから「今回済」になります。いまは③以降が主な作業です。`
        : `パイプライン実行中: ${job.phase || "…"}`;
    }
  }
  if (job?.state === "running") {
    runningStepId = phaseToStepId(job.phase);
    const e2e = job.mode === "end-to-end" || job.mode === "full-refresh";
    const mode = e2e ? "一気通貫" : "パイプライン";
    setActivity(true, `${mode} 実行中: ${job.phase || "…"}`);
    const busy = "実行中…";
    if (e2e) {
      setBtnRunning(fullRefreshRunBtn, true, FULL_REFRESH_LABEL, busy);
      setBtnRunning(pipelineRunBtn, true, PIPELINE_LABEL, busy);
    } else {
      setBtnRunning(pipelineRunBtn, true, PIPELINE_LABEL, busy);
    }
    return "running";
  }
  runningStepId = null;
  activePipelineJob = null;
  if (job?.state === "needs_api_key") {
    setActivity(false);
    logEl.textContent =
      (job.error || "CURSOR_API_KEY を .env に設定してください") +
      "\n（①②⑫は完了している場合があります）";
    logEl.classList.add("active", "error");
    setBtnRunning(pipelineRunBtn, false, PIPELINE_LABEL, PIPELINE_LABEL);
    setBtnRunning(fullRefreshRunBtn, false, FULL_REFRESH_LABEL, FULL_REFRESH_LABEL);
    return "terminal";
  }
  if (job?.state === "done" || job?.state === "failed" || job?.state === "interrupted") {
    setActivity(false);
    if (job?.state === "interrupted") {
      logEl.textContent = (job.error || "一気通貫が中断されました。") + "\n\nもう一度「一気通貫」を実行してください。";
      logEl.classList.add("active", "error");
    } else if (job?.state === "done" && job.note_ready) {
      logEl.textContent =
        (job.log ? job.log.slice(-3500) + "\n\n" : "") +
        "✓ 一気通貫完了: 記事監査 PASS ＋ note 15/16 PASS。下の「全文コピー」→ note.com に貼ってください。";
    } else if (job.log) logEl.textContent = job.log.slice(-4000);
    setBtnRunning(pipelineRunBtn, false, PIPELINE_LABEL, PIPELINE_LABEL);
    setBtnRunning(fullRefreshRunBtn, false, FULL_REFRESH_LABEL, FULL_REFRESH_LABEL);
    pipelineRunBtn && (pipelineRunBtn.disabled = false);
    return "terminal";
  }
  return "idle";
}

async function pollPipelineJobOnce() {
  const res = await fetch("/api/pipeline/job");
  const job = await res.json();
  const status = syncPipelineJobFromApi(job);
  await load();
  if (status === "terminal") stopPoll();
  return job;
}

function startPoll() {
  if (pollTimer) return;
  void pollPipelineJobOnce();
  pollTimer = setInterval(() => void pollPipelineJobOnce(), 5000);
}

function stopPoll() {
  if (pollTimer) {
    clearInterval(pollTimer);
    pollTimer = null;
  }
}

async function postPipeline(path, activityMsg, primaryBtn, primaryLabel) {
  if (!dateInput.value) return;
  setBtnRunning(primaryBtn, true, primaryLabel, "開始中…");
  if (primaryBtn === fullRefreshRunBtn) {
    pipelineRunBtn && (pipelineRunBtn.disabled = true);
  }
  setActivity(true, activityMsg);
  try {
    const res = await fetch(`${path}?date=${encodeURIComponent(dateInput.value)}`, { method: "POST" });
    const data = await res.json();
    logEl.textContent = data.message || data.error || JSON.stringify(data);
    logEl.classList.add("active");
    if (data.ok) startPoll();
    else {
      setBtnRunning(primaryBtn, false, primaryLabel, primaryLabel);
      pipelineRunBtn && (pipelineRunBtn.disabled = false);
    }
  } catch (e) {
    logEl.textContent = String(e);
    setBtnRunning(primaryBtn, false, primaryLabel, primaryLabel);
    pipelineRunBtn && (pipelineRunBtn.disabled = false);
  }
}

fullRefreshRunBtn?.addEventListener("click", () =>
  postPipeline(
    "/api/pipeline/end-to-end",
    "一気通貫（収集→記事→note⑬–⑯）を起動中…",
    fullRefreshRunBtn,
    FULL_REFRESH_LABEL
  )
);

pipelineRunBtn?.addEventListener("click", () =>
  postPipeline("/api/pipeline/run", "記事生成（手順3〜12）を起動中…", pipelineRunBtn, PIPELINE_LABEL)
);

(async () => {
  try {
    const res = await fetch("/api/status");
    const data = JSON.parse(await res.text());
    if (data.service === "ai-article-ag-prototype") {
      setConnBadge(true, data.ui_version);
      dateInput.value = data.today_jst || data.date || "";
      await fetchAutomation();
      const jr = await fetch("/api/pipeline/job");
      const job = await jr.json();
      syncPipelineJobFromApi(job);
      await load();
      if (job?.state === "running") startPoll();
    } else throw new Error("wrong");
  } catch {
    setConnBadge(false);
    logEl.textContent = "デスクトップアプリを開き直してください。";
  }
})();

document.getElementById("note-regen-details")?.addEventListener("toggle", (ev) => {
  const flow = document.getElementById("note-flow");
  if (!flow || !lastStatus) return;
  if (ev.target.open) flow.classList.remove("note-flow--post-ready");
  else renderNoteFlowUiMode(lastStatus);
});