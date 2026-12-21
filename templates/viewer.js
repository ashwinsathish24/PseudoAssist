import mermaid from "https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs";

const darkQuery = window.matchMedia("(prefers-color-scheme: dark)");
const rawMermaid = document.getElementById("mermaid-source")?.textContent?.trim() || "";
const viewport = document.getElementById("diagram-viewport");
const stage = document.getElementById("diagram-stage");

const MAX_ZOOM = 4;
const ZOOM_STEP = 0.2;
let fitScale = 1;
let scale = 1;
let naturalWidth = 0;
let naturalHeight = 0;

function computeFitScale() {
  if (!viewport || naturalWidth <= 0 || naturalHeight <= 0) return 1;
  const availW = Math.max(200, viewport.clientWidth - 40);
  const availH = Math.max(160, viewport.clientHeight - 40);
  return Math.min(availW / naturalWidth, availH / naturalHeight);
}

function applyZoom(nextScale) {
  scale = Math.min(MAX_ZOOM, Math.max(fitScale, nextScale));
  const svg = stage?.querySelector("svg");
  if (svg && naturalWidth > 0 && naturalHeight > 0) {
    svg.style.width = `${Math.round(naturalWidth * scale)}px`;
    svg.style.height = `${Math.round(naturalHeight * scale)}px`;
  }
}

function measureSvgAndFit() {
  const svg = stage?.querySelector("svg");
  if (!svg) return;
  const viewBox = svg.viewBox?.baseVal;
  if (viewBox && viewBox.width > 0 && viewBox.height > 0) {
    naturalWidth = viewBox.width;
    naturalHeight = viewBox.height;
    svg.style.width = `${naturalWidth}px`;
    svg.style.height = `${naturalHeight}px`;
  } else {
    const rect = svg.getBoundingClientRect();
    naturalWidth = rect.width || 1;
    naturalHeight = rect.height || 1;
  }
  fitScale = computeFitScale();
  applyZoom(fitScale);
}

function getGreyscaleThemeVars(isDark) {
  if (isDark) {
    return {
      background: "#141414",
      primaryColor: "#2e2e2e",
      primaryTextColor: "#f0f0f0",
      primaryBorderColor: "#5c5c5c",
      secondaryColor: "#242424",
      secondaryTextColor: "#e5e5e5",
      secondaryBorderColor: "#4a4a4a",
      tertiaryColor: "#1f1f1f",
      tertiaryTextColor: "#d4d4d4",
      lineColor: "#a3a3a3",
      textColor: "#f0f0f0",
      actorBkg: "#2e2e2e",
      actorBorder: "#666666",
      actorTextColor: "#f0f0f0",
      actorLineColor: "#737373",
      signalColor: "#d4d4d4",
      signalTextColor: "#f0f0f0",
      labelBoxBkgColor: "#242424",
      labelBoxBorderColor: "#5c5c5c",
      labelTextColor: "#f0f0f0",
      noteBkgColor: "#2b2b2b",
      noteTextColor: "#f0f0f0",
      noteBorderColor: "#5c5c5c",
      fontFamily: 'ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif',
    };
  }
  return {
    background: "#e5e5e5",
    primaryColor: "#f5f5f5",
    primaryTextColor: "#171717",
    primaryBorderColor: "#737373",
    secondaryColor: "#dcdcdc",
    secondaryTextColor: "#171717",
    secondaryBorderColor: "#737373",
    tertiaryColor: "#efefef",
    tertiaryTextColor: "#262626",
    lineColor: "#525252",
    textColor: "#171717",
    actorBkg: "#f5f5f5",
    actorBorder: "#737373",
    actorTextColor: "#171717",
    actorLineColor: "#737373",
    signalColor: "#262626",
    signalTextColor: "#171717",
    labelBoxBkgColor: "#f5f5f5",
    labelBoxBorderColor: "#737373",
    labelTextColor: "#171717",
    noteBkgColor: "#ebebeb",
    noteTextColor: "#171717",
    noteBorderColor: "#737373",
    fontFamily: 'ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif',
  };
}

async function renderDiagram() {
  const el = document.getElementById("mermaid-source");
  if (!el || !rawMermaid) return;
  el.removeAttribute("data-processed");
  el.textContent = rawMermaid;
  if (stage) {
    stage.style.width = "";
    stage.style.height = "";
    stage.style.transform = "scale(1)";
  }
  mermaid.initialize({
    startOnLoad: false,
    theme: "base",
    themeVariables: getGreyscaleThemeVars(darkQuery.matches),
    securityLevel: "loose",
    flowchart: { useMaxWidth: false, htmlLabels: true, curve: "basis" },
    sequence: { useMaxWidth: false },
    gantt: { useMaxWidth: false },
  });
  await mermaid.run({ nodes: [el] });
  measureSvgAndFit();
}

darkQuery.addEventListener("change", () => {
  renderDiagram();
});

window.addEventListener("resize", () => {
  const wasFit = scale <= fitScale + 0.001;
  fitScale = computeFitScale();
  if (wasFit) applyZoom(fitScale);
});

if (viewport) {
  viewport.addEventListener(
    "wheel",
    (e) => {
      if (e.ctrlKey || e.metaKey) {
        e.preventDefault();
        const delta = e.deltaY < 0 ? ZOOM_STEP : -ZOOM_STEP;
        applyZoom(scale + delta);
      }
    },
    { passive: false }
  );

  viewport.addEventListener("dblclick", () => {
    if (scale <= fitScale + 0.001) {
      applyZoom(Math.min(MAX_ZOOM, fitScale * 1.6));
    } else {
      applyZoom(fitScale);
    }
  });

  let isPanning = false;
  let startX = 0;
  let startY = 0;
  let scrollLeft = 0;
  let scrollTop = 0;

  viewport.addEventListener("pointerdown", (e) => {
    if (e.button !== 0 || scale <= fitScale + 0.001) return;
    isPanning = true;
    startX = e.clientX;
    startY = e.clientY;
    scrollLeft = viewport.scrollLeft;
    scrollTop = viewport.scrollTop;
    viewport.classList.add("is-panning");
    viewport.setPointerCapture(e.pointerId);
  });

  viewport.addEventListener("pointermove", (e) => {
    if (!isPanning) return;
    viewport.scrollLeft = scrollLeft - (e.clientX - startX);
    viewport.scrollTop = scrollTop - (e.clientY - startY);
  });

  const endPan = () => {
    isPanning = false;
    viewport.classList.remove("is-panning");
  };
  viewport.addEventListener("pointerup", endPan);
  viewport.addEventListener("pointercancel", endPan);
}

const tabButtons = Array.from(document.querySelectorAll(".tab-btn"));
const tabPanelsWrap = document.getElementById("tab-panels");
let activeTab = null;

function setActiveTab(name) {
  const next = activeTab === name ? null : name;
  activeTab = next;
  if (tabPanelsWrap) tabPanelsWrap.hidden = !next;
  for (const btn of tabButtons) {
    const isSel = btn.dataset.tab === next;
    btn.setAttribute("aria-selected", isSel ? "true" : "false");
    const panel = document.getElementById(`panel-${btn.dataset.tab}`);
    if (panel) panel.hidden = !isSel;
  }
  requestAnimationFrame(() => {
    const wasFit = scale <= fitScale + 0.001;
    fitScale = computeFitScale();
    if (wasFit) applyZoom(fitScale);
  });
}

for (const btn of tabButtons) {
  btn.addEventListener("click", () => setActiveTab(btn.dataset.tab));
}

async function copyText(text) {
  try {
    if (navigator.clipboard && window.isSecureContext) {
      await navigator.clipboard.writeText(text);
      return true;
    }
  } catch {}
  try {
    const ta = document.createElement("textarea");
    ta.value = text;
    ta.setAttribute("readonly", "");
    ta.style.position = "fixed";
    ta.style.opacity = "0";
    ta.style.left = "-9999px";
    document.body.appendChild(ta);
    ta.focus();
    ta.select();
    const ok = document.execCommand("copy");
    ta.remove();
    return ok;
  } catch {
    return false;
  }
}

const copyBtn = document.getElementById("copy-mermaid");
let currentMermaid = rawMermaid;
let paMeta = { title: document.title || "Diagram", hasDiff: false, views: { after: rawMermaid } };
try {
  const metaEl = document.getElementById("pa-meta");
  if (metaEl?.textContent) paMeta = JSON.parse(metaEl.textContent);
} catch {}

if (copyBtn) {
  copyBtn.addEventListener("click", async () => {
    const ok = await copyText(currentMermaid);
    copyBtn.textContent = ok ? "Copied" : "Copy failed";
    setTimeout(() => {
      copyBtn.textContent = "Copy Mermaid";
    }, 1500);
  });
}

const diffButtons = Array.from(document.querySelectorAll(".diff-btn"));
for (const btn of diffButtons) {
  btn.addEventListener("click", async () => {
    const view = btn.dataset.view;
    const nextCode = paMeta.views?.[view] || paMeta.views?.after || rawMermaid;
    currentMermaid = nextCode;
    for (const b of diffButtons) b.classList.toggle("is-active", b === btn);
    const el = document.getElementById("mermaid-source");
    if (!el) return;
    el.removeAttribute("data-processed");
    el.textContent = nextCode;
    await mermaid.run({ nodes: [el] });
    measureSvgAndFit();
  });
}

function getSerializedSvg() {
  const svg = stage?.querySelector("svg");
  if (!svg) return null;
  const clone = svg.cloneNode(true);
  clone.setAttribute("xmlns", "http://www.w3.org/2000/svg");
  if (naturalWidth > 0 && naturalHeight > 0) {
    clone.setAttribute("width", String(Math.ceil(naturalWidth)));
    clone.setAttribute("height", String(Math.ceil(naturalHeight)));
  }
  return new XMLSerializer().serializeToString(clone);
}

function downloadBlob(blob, filename) {
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

const safeSlug = (paMeta.title || "diagram").toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "") || "diagram";

document.getElementById("export-svg")?.addEventListener("click", () => {
  const serialized = getSerializedSvg();
  if (!serialized) return;
  downloadBlob(new Blob([serialized], { type: "image/svg+xml;charset=utf-8" }), `${safeSlug}.svg`);
});

document.getElementById("export-png")?.addEventListener("click", () => {
  const serialized = getSerializedSvg();
  if (!serialized) return;
  const img = new Image();
  img.crossOrigin = "anonymous";
  const dataUrl = `data:image/svg+xml;charset=utf-8,${encodeURIComponent(serialized)}`;
  img.onload = () => {
    const dpr = 2;
    const w = Math.max(1, Math.ceil(naturalWidth || img.width || 800));
    const h = Math.max(1, Math.ceil(naturalHeight || img.height || 600));
    const canvas = document.createElement("canvas");
    canvas.width = w * dpr;
    canvas.height = h * dpr;
    const ctx = canvas.getContext("2d");
    ctx.fillStyle = darkQuery.matches ? "#141414" : "#e5e5e5";
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    ctx.scale(dpr, dpr);
    ctx.drawImage(img, 0, 0, w, h);
    canvas.toBlob((pngBlob) => {
      if (pngBlob) downloadBlob(pngBlob, `${safeSlug}.png`);
    }, "image/png");
  };
  img.src = dataUrl;
});

const annotations = [];
const popover = document.getElementById("annotation-popover");
const annTarget = document.getElementById("annotation-target");
const annInput = document.getElementById("annotation-input");
const copyFeedbackBtn = document.getElementById("copy-feedback");
let pendingTarget = "";

if (stage) {
  stage.addEventListener("click", (e) => {
    const node = e.target.closest("g.node, g.actor, text, .messageText, .edgeLabel");
    if (!node) return;
    const label = (node.textContent || "").replace(/\s+/g, " ").trim();
    if (!label) return;
    pendingTarget = label.slice(0, 60);
    if (annTarget) annTarget.textContent = `Pin note on: "${pendingTarget}"`;
    if (annInput) annInput.value = "";
    if (popover) popover.hidden = false;
    annInput?.focus();
  });
}

document.getElementById("annotation-cancel")?.addEventListener("click", () => {
  if (popover) popover.hidden = true;
});

document.getElementById("annotation-save")?.addEventListener("click", () => {
  const note = (annInput?.value || "").trim();
  if (note && pendingTarget) {
    annotations.push({ target: pendingTarget, note });
    if (copyFeedbackBtn) {
      copyFeedbackBtn.hidden = false;
      copyFeedbackBtn.textContent = `Copy Feedback (${annotations.length})`;
    }
  }
  if (popover) popover.hidden = true;
});

if (copyFeedbackBtn) {
  copyFeedbackBtn.addEventListener("click", async () => {
    const lines = [
      `MODIFY - ${paMeta.title}:`,
      ...annotations.map((a, i) => `${i + 1}. [${a.target}] ${a.note}`),
    ];
    const ok = await copyText(lines.join("\n"));
    copyFeedbackBtn.textContent = ok ? "Copied!" : "Copy failed";
    setTimeout(() => {
      copyFeedbackBtn.textContent = `Copy Feedback (${annotations.length})`;
    }, 1500);
  });
}

renderDiagram();
