"""Self-contained static HTML/CSS/JS split-pane click-to-verify Workpaper viewer.

Produces zero-dependency static HTML files (shareable directly via browser, email, or
GitHub Pages / Cloudflare Pages) embedding the verified ``WorkpaperBundle`` JSON:
- **Left Pane:** 4-module credit tearsheet with honest trust badges (``CELL_BOUND``,
  ``FORMULA_CHECKED``, ``CONFLICT_FLAGGED``, ``WITHHELD``), instant hover-header tooltips
  (surfacing bound ``row_header_path`` / ``col_header_path`` in <500ms), expandable AST
  proof drawers with clickable leaf operands, conflict callouts, and a persistent
  ``NotRead`` footer spotlighting excluded Exhibit 4.x/10.x indentures.
- **Right Pane:** Synchronized raw EDGAR 10-K HTML table & narrative source inspector
  highlighting exact ``[raw_byte_start, raw_byte_end]`` byte anchors with ``prev``/``next``
  context and direct links to official SEC EDGAR filings.
"""

from __future__ import annotations

import html
import json
from collections.abc import Sequence
from typing import Any

from tieout.export.bundle import WorkpaperBundle

_VIEWER_CSS = """
:root {
  --bg: #f4f6f9;
  --surface: #ffffff;
  --ink: #111827;
  --muted: #526071;
  --border: #dde3ec;
  --navy: #0e1e34;
  --navy-2: #172d4a;
  --cell-bg: #e7f6ec;
  --cell-ink: #0f5f2e;
  --cell-border: #9bd6b0;
  --metric-bg: #e8f0fe;
  --metric-ink: #174ea6;
  --metric-border: #9ec0fa;
  --span-bg: #f3f0ff;
  --span-ink: #5b21b6;
  --span-border: #c4b5fd;
  --warn-bg: #fef7e0;
  --warn-ink: #92400e;
  --warn-border: #f6c967;
  --gap-bg: #fdf2f2;
  --gap-ink: #991b1b;
  --gap-border: #f3a6a6;
  --hl-bg: #ffe57f;
  --hl-ring: #d97706;
  --mono: "JetBrains Mono", "Cascadia Code", Consolas, "SFMono-Regular", monospace;
  --sans: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
}
* { box-sizing: border-box; }
html, body {
  margin: 0; padding: 0; height: 100%; background: var(--bg); color: var(--ink);
  font-family: var(--sans); font-size: 14px; line-height: 1.55;
}
.topbar {
  background: var(--navy); color: #fff; padding: 12px 20px;
  display: flex; align-items: center; justify-content: space-between; gap: 16px;
  border-bottom: 1px solid #223b5e; position: sticky; top: 0; z-index: 40;
}
.brand-row { display: flex; align-items: center; gap: 12px; min-width: 0; }
.brand-logo {
  font-weight: 800; letter-spacing: 0.08em; font-size: 12px; color: #93c5fd;
  text-transform: uppercase; border: 1px solid #355887; padding: 3px 8px; border-radius: 4px;
  text-decoration: none; flex-shrink: 0;
}
.issuer-title { font-size: 16px; font-weight: 700; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.issuer-sub { font-size: 11.5px; color: #b7c8de; font-family: var(--mono); }
.top-actions { display: flex; align-items: center; gap: 8px; flex-shrink: 0; flex-wrap: wrap; }
.mode-pill {
  font-family: var(--mono); font-size: 11px; padding: 4px 9px; border-radius: 999px;
  background: #1c3556; color: #dbeafe; border: 1px solid #335b8e;
}
.btn {
  display: inline-flex; align-items: center; gap: 6px; padding: 6px 12px; border-radius: 6px;
  font-size: 12px; font-weight: 600; text-decoration: none; cursor: pointer; border: 1px solid transparent;
}
.btn-primary { background: #2563eb; color: #fff; }
.btn-primary:hover { background: #1d4ed8; }
.btn-ghost { background: transparent; color: #dbeafe; border-color: #355887; }
.btn-ghost:hover { background: #1c3556; }

.summary-strip {
  background: var(--surface); border-bottom: 1px solid var(--border);
  padding: 9px 20px; display: flex; align-items: center; justify-content: space-between;
  gap: 12px; flex-wrap: wrap;
}
.kpi-group { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
.filter-pill {
  border: 1px solid var(--border); background: #fff; color: var(--ink);
  border-radius: 999px; padding: 4px 10px; font-size: 12px; font-weight: 600;
  cursor: pointer; display: inline-flex; align-items: center; gap: 6px;
}
.filter-pill:hover { background: #f8fafc; }
.filter-pill.active { border-color: var(--navy); background: var(--navy); color: #fff; }
.dot { width: 8px; height: 8px; border-radius: 50%; display: inline-block; }
.dot-cell { background: #16a34a; }
.dot-metric { background: #2563eb; }
.dot-span { background: #7c3aed; }
.dot-conflict { background: #d97706; }
.dot-notread { background: #d97706; }
.dot-withheld { background: #dc2626; }
.meta-note { font-size: 12px; color: var(--muted); }
.meta-note strong { color: var(--ink); }

.workspace {
  display: grid; grid-template-columns: minmax(420px, 1.08fr) minmax(420px, 0.92fr);
  height: calc(100vh - 108px); min-height: 520px;
}
@media (max-width: 1020px) {
  .workspace { grid-template-columns: 1fr; height: auto; }
  .right-pane { height: 70vh; border-left: none; border-top: 2px solid var(--border); }
}

.left-pane {
  overflow-y: auto; padding: 18px 20px 36px; border-right: 1px solid var(--border);
}
.right-pane {
  display: flex; flex-direction: column; overflow: hidden; background: #fbfcfe;
}

.module-block { margin-bottom: 22px; }
.module-header {
  font-size: 13px; font-weight: 800; text-transform: uppercase; letter-spacing: 0.06em;
  color: var(--navy); margin: 0 0 10px; padding-bottom: 6px; border-bottom: 2px solid var(--navy);
  display: flex; align-items: center; justify-content: space-between;
}
.claim-card {
  background: var(--surface); border: 1px solid var(--border); border-radius: 8px;
  padding: 13px 15px; margin-bottom: 10px; box-shadow: 0 1px 2px rgba(16, 24, 40, 0.04);
}
.claim-card.tier-WITHHELD { background: var(--gap-bg); border-color: var(--gap-border); }
.claim-card.tier-CONFLICT_FLAGGED { border-left: 4px solid #d97706; }
.claim-head {
  display: flex; align-items: center; justify-content: space-between; gap: 8px;
  margin-bottom: 8px; flex-wrap: wrap;
}
.claim-id { font-family: var(--mono); font-size: 11px; color: var(--muted); font-weight: 600; }
.badge {
  font-size: 11px; font-weight: 700; padding: 2px 8px; border-radius: 4px;
  letter-spacing: 0.03em; border: 1px solid transparent; cursor: help;
}
.badge-CELL_BOUND { background: var(--cell-bg); color: var(--cell-ink); border-color: var(--cell-border); }
.badge-FORMULA_CHECKED { background: var(--metric-bg); color: var(--metric-ink); border-color: var(--metric-border); }
.badge-SPAN_QUOTED { background: var(--span-bg); color: var(--span-ink); border-color: var(--span-border); }
.badge-CONFLICT_FLAGGED { background: var(--warn-bg); color: var(--warn-ink); border-color: var(--warn-border); }
.badge-WITHHELD { background: var(--gap-bg); color: var(--gap-ink); border-color: var(--gap-border); }

.claim-prose { font-size: 13.8px; color: #1f2937; line-height: 1.68; }
.chip {
  display: inline-flex; align-items: center; gap: 3px; padding: 0px 6px; margin: 0 1px;
  border-radius: 4px; font-family: var(--mono); font-size: 12.2px; font-weight: 600;
  cursor: pointer; border: 1px solid transparent; vertical-align: baseline;
  transition: transform 0.06s ease, box-shadow 0.1s ease;
}
.chip:hover { box-shadow: 0 0 0 2px rgba(37, 99, 235, 0.28); }
.chip.selected { box-shadow: 0 0 0 2.5px var(--hl-ring); }
.chip-cell { background: var(--cell-bg); color: var(--cell-ink); border-color: var(--cell-border); }
.chip-metric { background: var(--metric-bg); color: var(--metric-ink); border-color: var(--metric-border); }
.chip-span {
  background: var(--span-bg); color: var(--span-ink); border-color: var(--span-border);
  font-family: var(--sans); font-size: 11px; font-weight: 600; padding: 0 5px;
}

.conflict-box {
  margin-top: 10px; background: var(--warn-bg); border: 1px solid var(--warn-border);
  border-radius: 6px; padding: 8px 10px; font-size: 12.2px; color: var(--warn-ink);
}
.conflict-box button {
  margin-left: 6px; font-size: 11px; padding: 2px 6px; border-radius: 4px;
  border: 1px solid var(--warn-border); background: #fff; color: var(--warn-ink); cursor: pointer;
}

.ast-drawer {
  margin-top: 10px; border: 1px solid #d2e3fc; background: #f8fbff; border-radius: 6px;
}
.ast-drawer summary {
  cursor: pointer; padding: 7px 10px; font-size: 12px; font-weight: 700; color: var(--metric-ink);
  user-select: none;
}
.ast-list { padding: 4px 10px 10px; display: flex; flex-direction: column; gap: 8px; }
.ast-item {
  background: #fff; border: 1px solid #dce6f5; border-radius: 5px; padding: 8px 10px;
}
.ast-top { display: flex; justify-content: space-between; align-items: baseline; gap: 8px; flex-wrap: wrap; }
.ast-label { font-weight: 700; font-size: 12.5px; color: var(--ink); }
.ast-basis {
  font-family: var(--mono); font-size: 10.5px; padding: 1px 6px; border-radius: 3px;
  background: #eef2f7; color: #334155;
}
.ast-formula {
  font-family: var(--mono); font-size: 11.5px; background: #f1f5f9; padding: 4px 7px;
  border-radius: 4px; margin: 5px 0; color: #0f172a; overflow-x: auto;
}
.op-table { width: 100%; border-collapse: collapse; font-size: 11.8px; margin-top: 4px; }
.op-table th, .op-table td { text-align: left; padding: 3px 6px; border-bottom: 1px solid #edf2f7; }
.op-table th { color: var(--muted); font-weight: 600; font-size: 11px; }
.op-link {
  color: var(--cell-ink); font-family: var(--mono); font-weight: 600; background: var(--cell-bg);
  border: 1px solid var(--cell-border); border-radius: 3px; padding: 1px 5px; cursor: pointer;
}

.withheld-body { font-size: 12.5px; color: var(--gap-ink); }
.withheld-traces { margin: 6px 0 0; padding-left: 18px; font-family: var(--mono); font-size: 11.5px; }
.draft-toggle { margin-top: 8px; font-size: 12px; color: var(--muted); }
.draft-toggle summary { cursor: pointer; font-weight: 600; }
.draft-preview {
  margin-top: 6px; padding: 8px 10px; background: #fff; border: 1px dashed var(--gap-border);
  border-radius: 5px; color: #4b5563;
}

.not-read-footer {
  margin-top: 24px; background: #fff; border: 1px solid var(--warn-border);
  border-radius: 8px; padding: 14px 16px; transition: box-shadow 0.25s ease;
}
.not-read-footer.flash {
  box-shadow: 0 0 0 3px rgba(217, 119, 6, 0.35);
}
.not-read-footer h3 {
  margin: 0 0 6px; font-size: 13px; color: var(--warn-ink); text-transform: uppercase;
  letter-spacing: 0.05em;
}
.not-read-list {
  margin: 8px 0 0; padding: 0; list-style: none; max-height: 240px; overflow-y: auto;
  border-top: 1px solid #f3e8c8;
}
.not-read-list li {
  padding: 6px 0; border-bottom: 1px solid #f5f5f4; font-size: 12px;
  display: grid; grid-template-columns: 135px 1fr; gap: 10px;
}
.nr-reason {
  font-family: var(--mono); font-size: 10.5px; font-weight: 700; color: var(--warn-ink);
  background: var(--warn-bg); padding: 2px 6px; border-radius: 3px; height: fit-content;
}

/* Right pane inspector */
.inspector-head {
  background: #fff; border-bottom: 1px solid var(--border); padding: 12px 16px;
  flex-shrink: 0;
}
.insp-title-row { display: flex; justify-content: space-between; align-items: center; gap: 8px; }
.insp-kind { font-family: var(--mono); font-size: 11px; font-weight: 700; color: var(--muted); text-transform: uppercase; }
.insp-main { font-size: 14px; font-weight: 700; margin: 3px 0 6px; color: var(--navy); }
.insp-grid {
  display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 6px 12px;
  font-size: 11.5px; background: #f8fafc; border: 1px solid var(--border); border-radius: 6px;
  padding: 8px 10px;
}
.insp-k { color: var(--muted); font-size: 10.5px; text-transform: uppercase; letter-spacing: 0.04em; }
.insp-v { font-family: var(--mono); color: var(--ink); font-weight: 600; word-break: break-word; }

.source-viewport {
  flex: 1; overflow: auto; padding: 16px; background: #ffffff;
}
.empty-state {
  max-width: 440px; margin: 60px auto; text-align: center; color: var(--muted);
}
.empty-state h3 { color: var(--navy); margin-bottom: 8px; }

/* Raw EDGAR table styling inside sandboxed container */
.edgar-table-wrap {
  overflow: auto; border: 1px solid var(--border); border-radius: 6px; padding: 10px;
  background: #fff; font-size: 12px;
}
.edgar-table-wrap table {
  border-collapse: collapse !important; width: auto !important; min-width: 100%;
  font-family: var(--sans) !important; font-size: 11.5px !important;
}
.edgar-table-wrap td, .edgar-table-wrap th {
  border: 1px solid #e5e7eb !important; padding: 4px 7px !important; vertical-align: top;
}
.edgar-table-wrap [data-tieout-ref] {
  background: #fef9c3 !important; outline: 1px dashed #eab308; cursor: pointer;
}
.edgar-table-wrap .tieout-active,
.edgar-table-wrap mark.tieout-anchor.tieout-active {
  background: var(--hl-bg) !important;
  outline: 2.5px solid var(--hl-ring) !important;
  box-shadow: 0 0 0 4px rgba(217, 119, 6, 0.22);
  font-weight: 700 !important;
}
.span-reader { display: flex; flex-direction: column; gap: 10px; max-width: 780px; }
.span-ctx {
  padding: 10px 12px; background: #f8fafc; border: 1px solid var(--border); border-radius: 6px;
  color: #64748b; font-size: 12.8px;
}
.span-target {
  padding: 13px 14px; background: #fffbeb; border: 2px solid var(--hl-ring); border-radius: 6px;
  color: #111827; font-size: 13.5px; line-height: 1.65;
}
.span-raw-details { margin-top: 6px; font-size: 12px; }
.span-raw-box {
  background: #0f172a; color: #e2e8f0; padding: 10px; border-radius: 6px;
  font-family: var(--mono); font-size: 11px; overflow-x: auto; white-space: pre-wrap;
}

/* Hover semantic tooltip */
#tieout-tooltip {
  position: fixed; z-index: 9999; pointer-events: none; display: none;
  max-width: 380px; background: #0f172a; color: #f8fafc; padding: 8px 10px;
  border-radius: 6px; font-size: 11.5px; line-height: 1.45;
  box-shadow: 0 10px 25px rgba(15, 23, 42, 0.35); border: 1px solid #334155;
}
#tieout-tooltip .tt-hdr { font-weight: 700; color: #93c5fd; margin-bottom: 3px; }
#tieout-tooltip .tt-mono { font-family: var(--mono); font-size: 11px; color: #cbd5e1; }
"""

_VIEWER_JS = r"""
(function() {
  const BUNDLE = JSON.parse(document.getElementById("tieout-bundle").textContent);
  const MODULE_ORDER = ["MATURITY_WALL", "LIQUIDITY_RUNWAY", "LEVERAGE_COVERAGE", "COVENANT_TRAPS"];
  const INLINE_RE = /\[@(cell|metric|span):([^\]]+)\]/g;

  let activeFilter = "ALL";
  let selectedChipEl = null;
  let currentExcerptId = null;

  const esc = (s) => String(s ?? "")
    .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;").replace(/'/g, "&#39;");

  const modeLabel = (mode) => (mode === "WITHHOLD_ONLY" ? "Strict Verify" : "Guided Repair");

  const shortSec = (sectionPath) => {
    if (!sectionPath || !sectionPath.length) return "Filing Note";
    const joined = sectionPath.join(" ");
    if (/LiquidityAndCapitalResources|Liquidity and Capital Resources/i.test(joined)) {
      return "Item 7 · Liquidity";
    }
    if (/SubsequentEvents|Subsequent Events/i.test(joined)) {
      return "Subsequent Events";
    }
    if (/Lease/i.test(joined)) {
      return "Leases Footnote";
    }
    if (/LongTermDebtTextBlock|DebtDisclosureTextBlock|Debt Footnote|\bNOTE_DEBT\b/i.test(joined)) {
      return "Debt Footnote";
    }
    const readable = sectionPath.find(p => p && !p.includes(":"));
    if (readable) {
      return readable
        .replace(/^Item\s+\d+[A-Z]?\s*[-–—·]\s*/i, "")
        .replace(/^NOTE_/i, "Note ")
        .replace(/^ITEM7_/i, "Item 7 · ")
        .replace(/_/g, " ")
        .trim();
    }
    const s = sectionPath[sectionPath.length - 1];
    return s
      .replace(/^[a-z0-9_-]+:/i, "")
      .replace(/TextBlock$/i, "")
      .replace(/([a-z])([A-Z])/g, "$1 $2")
      .trim() || "Filing Note";
  };

  function renderProseWithChips(template) {
    let out = "";
    let last = 0;
    let m;
    INLINE_RE.lastIndex = 0;
    while ((m = INLINE_RE.exec(template)) !== null) {
      out += esc(template.slice(last, m.index));
      const kind = m[1], refId = m[2];
      if (kind === "cell") {
        const c = BUNDLE.cells[refId];
        const label = c ? c.display : refId;
        out += `<button type="button" class="chip chip-cell" data-kind="cell" data-ref="${esc(refId)}">${esc(label)}</button>`;
      } else if (kind === "metric") {
        const met = BUNDLE.metrics[refId];
        const label = met ? met.claimed_display : refId;
        out += `<button type="button" class="chip chip-metric" data-kind="metric" data-ref="${esc(refId)}">ƒ ${esc(label)}</button>`;
      } else if (kind === "span") {
        const sp = BUNDLE.spans[refId];
        const label = sp ? "§ " + shortSec(sp.section_path) : "§ Source";
        out += `<button type="button" class="chip chip-span" data-kind="span" data-ref="${esc(refId)}">${esc(label)}</button>`;
      }
      last = m.index + m[0].length;
    }
    out += esc(template.slice(last));
    return out;
  }

  function renderMetricDrawer(metricIds) {
    const valid = metricIds.map(id => BUNDLE.metrics[id]).filter(Boolean);
    if (!valid.length) return "";
    const items = valid.map(m => {
      const rows = (m.operands || []).map(op => {
        const refBtn = op.ref_type === "CELL"
          ? `<button type="button" class="op-link" data-kind="cell" data-ref="${esc(op.ref_id)}">${esc(op.display || op.ref_id)} ↗</button>`
          : `<button type="button" class="op-link" data-kind="metric" data-ref="${esc(op.ref_id)}">ƒ ${esc(op.display || op.ref_id)}</button>`;
        return `<tr>
          <td><code>${esc(op.var_name)}</code></td>
          <td>${esc(op.label || op.ref_id)}${op.period_end ? ` <span style="color:#64748b">(${esc(op.period_end)})</span>` : ""}</td>
          <td>${refBtn}</td>
        </tr>`;
      }).join("");
      return `<div class="ast-item">
        <div class="ast-top">
          <span class="ast-label">${esc(m.label)} → <code>${esc(m.claimed_display)}</code></span>
          <span class="ast-basis">${esc(m.basis)} · ${esc(m.result_unit)}</span>
        </div>
        <div class="ast-formula">${esc(m.formula_expr)} = ${esc(m.computed_decimal ?? "N/A")}</div>
        <table class="op-table">
          <thead><tr><th>Operand</th><th>Bound Filing Row Header</th><th>Source Value</th></tr></thead>
          <tbody>${rows}</tbody>
        </table>
      </div>`;
    }).join("");
    return `<details class="ast-drawer">
      <summary>Inspect Formula Proof Drawer (${valid.length} verified AST metric${valid.length > 1 ? "s" : ""})</summary>
      <div class="ast-list">${items}</div>
    </details>`;
  }

  function renderClaims() {
    const container = document.getElementById("claims-root");
    let htmlOut = "";
    for (const mod of MODULE_ORDER) {
      const modClaims = BUNDLE.claims.filter(c =>
        c.module === mod && (activeFilter === "ALL" || c.badge_code === activeFilter)
      );
      if (!modClaims.length) continue;
      htmlOut += `<section class="module-block">
        <h2 class="module-header">
          <span>${esc(modClaims[0].module_title)}</span>
          <span style="font-size:11px;font-weight:600;color:#64748b">${modClaims.length} claim${modClaims.length > 1 ? "s" : ""}</span>
        </h2>`;
      for (const c of modClaims) {
        const isWithheld = c.badge_code === "WITHHELD";
        let bodyHtml = "";
        if (isWithheld) {
          const seenTraces = new Set();
          const uniqueTraces = (c.repair_traces || []).filter(rt => {
            const key = `${rt.violation_code}||${rt.offending_fragment}||${rt.post_repair_outcome || ""}`;
            if (seenTraces.has(key)) return false;
            seenTraces.add(key);
            return true;
          });
          const traces = uniqueTraces.map(rt =>
            `<li><strong>${esc(rt.violation_code)}</strong>: fragment <code>${esc(rt.offending_fragment)}</code>${rt.post_repair_outcome ? ` (${esc(rt.post_repair_outcome)})` : ""}</li>`
          ).join("");
          bodyHtml = `<div class="withheld-body">
            <strong>Withheld cleanly (${esc(modeLabel(BUNDLE.repair_mode))})</strong> — failed deterministic verification; never spliced with <code>[REDACTED]</code>.
            ${traces ? `<ul class="withheld-traces">${traces}</ul>` : ""}
            <details class="draft-toggle">
              <summary>View unverified draft (for analyst audit only)</summary>
              <div class="draft-preview">${renderProseWithChips(c.prose_template)}</div>
            </details>
          </div>`;
        } else {
          const conflictsHtml = (c.conflicts || []).map(cf => {
            const btn = BUNDLE.cells[cf.conflicting_ref_id]
              ? `<button type="button" data-kind="cell" data-ref="${esc(cf.conflicting_ref_id)}">Inspect conflicting cell ↗</button>`
              : "";
            return `<div class="conflict-box"><strong>⚠ ${esc(cf.conflict_type)}:</strong> ${esc(cf.summary)}${btn}</div>`;
          }).join("");
          bodyHtml = `<div class="claim-prose">${renderProseWithChips(c.prose_template)}</div>
            ${conflictsHtml}
            ${renderMetricDrawer(c.cited_metric_ids || [])}`;
        }

        htmlOut += `<article class="claim-card tier-${esc(c.badge_code)}">
          <div class="claim-head">
            <span class="claim-id">${esc(c.claim_id)}</span>
            <span class="badge badge-${esc(c.badge_code)}" title="${esc(c.badge_description)}">${esc(c.badge_label)}</span>
          </div>
          ${bodyHtml}
        </article>`;
      }
      htmlOut += `</section>`;
    }
    if (!htmlOut) {
      htmlOut = `<div class="claim-card">No claims match the selected trust-tier filter.</div>`;
    }
    container.innerHTML = htmlOut;
  }

  function renderNotRead() {
    const el = document.getElementById("not-read-root");
    const items = BUNDLE.not_read || [];
    const exCount = items.filter(x => x.reason === "EXCLUDED_EXHIBIT").length;
    const rows = items.map(nr =>
      `<li><span class="nr-reason">${esc(nr.reason)}</span><div><strong>${esc(nr.location_hint)}</strong><div style="color:#64748b">${esc(nr.detail)}</div></div></li>`
    ).join("");
    el.innerHTML = `<div class="not-read-footer">
      <h3>Not-Read Accounting (${items.length} entries · ${exCount} excluded Exhibit 4.x/10.x debt documents)</h3>
      <div style="font-size:12px;color:#526071">
        Absence of a covenant or trap flag never implies absence of a trap in unread exhibits. Full indenture/credit-agreement exhibits are logged transparently below.
      </div>
      <ul class="not-read-list">${rows || "<li><span>NONE</span><div>Zero unread items logged.</div></li>"}</ul>
    </div>`;
  }

  function inspectCell(cellId) {
    const cell = BUNDLE.cells[cellId];
    if (!cell) return;
    const head = document.getElementById("inspector-head");
    const vp = document.getElementById("source-viewport");
    const rowPath = (cell.row_header_path || []).join(" › ");
    const colPath = (cell.col_header_path || []).join(" › ");
    head.innerHTML = `
      <div class="insp-title-row">
        <span class="insp-kind">TypedCell · ${esc(cell.extraction_source)} · Table ${esc(cell.table_id)}</span>
        <a class="btn btn-primary" style="padding:3px 9px;font-size:11px" href="${esc(cell.source_url)}" target="_blank" rel="noopener">Open 10-K on SEC EDGAR ↗</a>
      </div>
      <div class="insp-main">${esc(rowPath)} — <span style="color:#0f5f2e">${esc(cell.display)}</span></div>
      <div class="insp-grid">
        <div><div class="insp-k">Column Header</div><div class="insp-v">${esc(colPath || "—")}</div></div>
        <div><div class="insp-k">Period</div><div class="insp-v">${esc(cell.period_type)}${cell.period_end ? " · " + esc(cell.period_end) : ""}</div></div>
        <div><div class="insp-k">Exact Scaled Value</div><div class="insp-v">${esc(cell.scaled_value)} ${esc(cell.unit)} (10^${esc(cell.scale_exp)})</div></div>
        <div><div class="insp-k">Raw Byte Anchor</div><div class="insp-v">[${esc(cell.raw_byte_start)}..${esc(cell.raw_byte_end)}] · raw "${esc(cell.raw_text)}"</div></div>
        ${cell.xbrl_tag ? `<div><div class="insp-k">XBRL Tag</div><div class="insp-v">${esc(cell.xbrl_tag)}</div></div>` : ""}
        ${cell.footnote_refs && cell.footnote_refs.length ? `<div><div class="insp-k">Footnote Refs</div><div class="insp-v">${esc(cell.footnote_refs.join(", "))}</div></div>` : ""}
      </div>`;

    const ex = BUNDLE.excerpts[cell.excerpt_id];
    if (!ex) {
      vp.innerHTML = `<div class="empty-state">Raw excerpt unavailable for ${esc(cellId)}.</div>`;
      return;
    }
    if (currentExcerptId !== ex.excerpt_id) {
      vp.innerHTML = `<div style="font-size:11.5px;color:#64748b;margin-bottom:8px;font-family:var(--mono)">
        Pinned Raw EDGAR HTML Excerpt · bytes [${esc(ex.byte_start)}..${esc(ex.byte_end)}] · SHA-256 ${esc(BUNDLE.filing.sha256.slice(0, 16))}…
      </div><div class="edgar-table-wrap">${ex.html}</div>`;
      currentExcerptId = ex.excerpt_id;
    }
    vp.querySelectorAll(".tieout-active").forEach(el => el.classList.remove("tieout-active"));
    const target = vp.querySelector(`[data-tieout-ref="${CSS.escape(cellId)}"]`);
    if (target) {
      target.classList.add("tieout-active");
      target.scrollIntoView({ behavior: "smooth", block: "center", inline: "center" });
    }
  }

  function inspectMetric(metricId) {
    const m = BUNDLE.metrics[metricId];
    if (!m) return;
    currentExcerptId = null;
    const head = document.getElementById("inspector-head");
    const vp = document.getElementById("source-viewport");
    head.innerHTML = `
      <div class="insp-title-row">
        <span class="insp-kind">DerivedMetricAST · ${esc(m.basis)} · ${esc(m.verification_status)}</span>
        <a class="btn btn-primary" style="padding:3px 9px;font-size:11px" href="${esc(BUNDLE.downloads.xlsx_filename)}" download>Download Live Excel ↗</a>
      </div>
      <div class="insp-main">${esc(m.label)} → <span style="color:#174ea6">${esc(m.claimed_display)}</span></div>
      <div class="insp-grid">
        <div><div class="insp-k">Symbolic Formula</div><div class="insp-v">${esc(m.formula_expr)}</div></div>
        <div><div class="insp-k">Exact Decimal Result</div><div class="insp-v">${esc(m.computed_decimal ?? "N/A")} ${esc(m.result_unit)}</div></div>
      </div>`;

    const opCards = (m.operands || []).map(op => {
      const action = op.ref_type === "CELL"
        ? `<button type="button" class="btn btn-primary" style="padding:4px 10px;font-size:11.5px" data-kind="cell" data-ref="${esc(op.ref_id)}">Jump to Raw 10-K Cell ↗</button>`
        : `<button type="button" class="btn btn-primary" style="padding:4px 10px;font-size:11.5px" data-kind="metric" data-ref="${esc(op.ref_id)}">Inspect Sub-Metric ↗</button>`;
      return `<div class="claim-card" style="margin-bottom:10px">
        <div class="claim-head">
          <span class="claim-id">operand: ${esc(op.var_name)} (${esc(op.ref_type)})</span>
          ${action}
        </div>
        <div style="font-weight:700;margin-bottom:4px">${esc(op.label || op.ref_id)}</div>
        <div style="font-family:var(--mono);font-size:12px;color:#334155">
          Display: <strong>${esc(op.display || "—")}</strong> · Exact: ${esc(op.scaled_value || "—")} ${esc(op.unit || "")}
          ${op.period_end ? ` · Period: ${esc(op.period_end)}` : ""}
          ${op.xbrl_tag ? ` · XBRL: ${esc(op.xbrl_tag)}` : ""}
        </div>
      </div>`;
    }).join("");
    vp.innerHTML = `<div style="max-width:760px">
      <div style="font-size:12px;color:#526071;margin-bottom:10px">
        Click any operand below to inspect its exact raw EDGAR table cell and verify that the filing row header matches this formula.
      </div>
      ${opCards}
    </div>`;
  }

  function inspectSpan(spanId) {
    const sp = BUNDLE.spans[spanId];
    if (!sp) return;
    currentExcerptId = null;
    const head = document.getElementById("inspector-head");
    const vp = document.getElementById("source-viewport");
    head.innerHTML = `
      <div class="insp-title-row">
        <span class="insp-kind">CanonicalSpan · ${esc((sp.section_path || []).join(" › "))}</span>
        <a class="btn btn-primary" style="padding:3px 9px;font-size:11px" href="${esc(sp.source_url)}" target="_blank" rel="noopener">Open 10-K on SEC EDGAR ↗</a>
      </div>
      <div class="insp-main">${esc(sp.span_id)}</div>
      <div class="insp-grid">
        <div><div class="insp-k">Raw Byte Anchor</div><div class="insp-v">[${esc(sp.raw_byte_start)}..${esc(sp.raw_byte_end)}]</div></div>
        <div><div class="insp-k">Context Guard</div><div class="insp-v">Prev + Target + Next spans shown to prevent clipped-quote distortion</div></div>
      </div>`;

    vp.innerHTML = `<div class="span-reader">
      ${sp.prev_text ? `<div class="span-ctx"><div class="insp-k" style="margin-bottom:3px">Preceding Filing Paragraph</div>${esc(sp.prev_text)}</div>` : ""}
      <div class="span-target"><div class="insp-k" style="margin-bottom:4px;color:#92400e">Cited Filing Passage (Exact Byte Anchor [${esc(sp.raw_byte_start)}..${esc(sp.raw_byte_end)}])</div>${esc(sp.canonical_text)}</div>
      ${sp.next_text ? `<div class="span-ctx"><div class="insp-k" style="margin-bottom:3px">Following Filing Paragraph</div>${esc(sp.next_text)}</div>` : ""}
      <details class="span-raw-details">
        <summary style="cursor:pointer;font-weight:600;color:#475569">Inspect Raw EDGAR HTML Bytes</summary>
        <div class="span-raw-box">${esc(sp.raw_html_snippet)}</div>
      </details>
    </div>`;
  }

  function handleInspect(kind, refId, el) {
    if (selectedChipEl) selectedChipEl.classList.remove("selected");
    if (el && el.classList.contains("chip")) {
      selectedChipEl = el;
      selectedChipEl.classList.add("selected");
    }
    if (kind === "cell") inspectCell(refId);
    else if (kind === "metric") inspectMetric(refId);
    else if (kind === "span") inspectSpan(refId);
  }

  // Hover semantic tooltip for <500ms misbinding verification
  const tooltip = document.getElementById("tieout-tooltip");
  function showTooltip(el, ev) {
    const kind = el.dataset.kind, refId = el.dataset.ref;
    let content = "";
    if (kind === "cell" && BUNDLE.cells[refId]) {
      const c = BUNDLE.cells[refId];
      content = `<div class="tt-hdr">${esc((c.row_header_path || []).join(" › "))}</div>
        <div class="tt-mono">${esc((c.col_header_path || []).join(" › "))} · ${esc(c.period_end || c.period_type)}</div>
        <div class="tt-mono">Scaled: ${esc(c.scaled_value)} ${esc(c.unit)} (10^${esc(c.scale_exp)}) · click to jump to raw 10-K</div>`;
    } else if (kind === "metric" && BUNDLE.metrics[refId]) {
      const m = BUNDLE.metrics[refId];
      const ops = (m.operands || []).map(o => `${o.var_name} ← ${o.label || o.ref_id}`).join(" | ");
      content = `<div class="tt-hdr">${esc(m.label)} (${esc(m.basis)})</div>
        <div class="tt-mono">${esc(m.formula_expr)} = ${esc(m.claimed_display)}</div>
        <div class="tt-mono">${esc(ops)}</div>`;
    } else if (kind === "span" && BUNDLE.spans[refId]) {
      const sp = BUNDLE.spans[refId];
      content = `<div class="tt-hdr">${esc((sp.section_path || []).join(" › "))}</div>
        <div class="tt-mono">${esc(sp.span_id)}</div>
        <div>${esc(sp.canonical_text.slice(0, 180))}${sp.canonical_text.length > 180 ? "…" : ""}</div>`;
    }
    if (!content) return;
    tooltip.innerHTML = content;
    tooltip.style.display = "block";
    const x = Math.min(window.innerWidth - 395, ev.clientX + 14);
    const y = Math.min(window.innerHeight - 120, ev.clientY + 14);
    tooltip.style.left = Math.max(8, x) + "px";
    tooltip.style.top = Math.max(8, y) + "px";
  }

  document.addEventListener("click", (ev) => {
    const btn = ev.target.closest("[data-kind][data-ref]");
    if (btn) {
      handleInspect(btn.dataset.kind, btn.dataset.ref, btn);
      return;
    }
    const rawRef = ev.target.closest(".edgar-table-wrap [data-tieout-ref]");
    if (rawRef) {
      inspectCell(rawRef.getAttribute("data-tieout-ref"));
      return;
    }
    const jump = ev.target.closest(".jump-pill[data-jump]");
    if (jump) {
      const target = document.getElementById(jump.dataset.jump);
      if (target) {
        target.scrollIntoView({ behavior: "smooth", block: "start" });
        const box = target.querySelector(".not-read-footer");
        if (box) {
          box.classList.remove("flash");
          void box.offsetWidth;
          box.classList.add("flash");
          setTimeout(() => box.classList.remove("flash"), 1400);
        }
      }
      return;
    }
    const pill = ev.target.closest(".filter-pill[data-filter]");
    if (pill) {
      activeFilter = pill.dataset.filter;
      document.querySelectorAll(".filter-pill[data-filter]").forEach(p => p.classList.toggle("active", p === pill));
      renderClaims();
    }
  });

  document.addEventListener("mousemove", (ev) => {
    const chip = ev.target.closest(".chip[data-kind][data-ref]");
    if (chip) showTooltip(chip, ev);
    else tooltip.style.display = "none";
  });

  renderClaims();
  renderNotRead();
  // Auto-select the first cell chip on load so the right pane opens directly to a live 10-K table.
  const firstChip = document.querySelector(".claim-prose .chip-cell") || document.querySelector(".claim-prose .chip-metric") || document.querySelector(".claim-prose .chip-span");
  if (firstChip) handleInspect(firstChip.dataset.kind, firstChip.dataset.ref, firstChip);
})();
"""


def _format_mode_label(repair_mode: str, *, full: bool = False) -> str:
    """Return clean analyst-facing label for internal verification policy codes."""
    base = "Strict Verify" if repair_mode == "WITHHOLD_ONLY" else "Guided Repair"
    return f"{base} · Zero-Guess" if full else base


def render_workpaper_html(bundle: WorkpaperBundle, *, index_href: str = "index.html") -> str:
    """Render a standalone, offline-ready split-pane click-to-verify HTML page."""
    d = bundle.to_dict()
    issuer = d["issuer"]
    filing = d["filing"]
    summary = d["summary"]
    bc = summary["badge_counts"]
    xlsx_name = d["downloads"]["xlsx_filename"]

    bundle_json = json.dumps(d, ensure_ascii=False).replace("</", "<\\/")
    conflict_pill_html = (
        f'\n      <button type="button" class="filter-pill" data-filter="CONFLICT_FLAGGED">'
        f'<span class="dot dot-conflict"></span>Conflict ({bc["CONFLICT_FLAGGED"]})</button>'
        if bc["CONFLICT_FLAGGED"] > 0
        else ""
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Tieout · {html.escape(issuer['ticker'])} — {html.escape(issuer['name'])} (Form {html.escape(filing['form_type'])})</title>
  <style>{_VIEWER_CSS}</style>
</head>
<body>
  <header class="topbar">
    <div class="brand-row">
      <a class="brand-logo" href="{html.escape(index_href)}">TIEOUT</a>
      <div style="min-width:0">
        <div class="issuer-title">{html.escape(issuer['name'])} ({html.escape(issuer['ticker'])})</div>
        <div class="issuer-sub">Form {html.escape(filing['form_type'])} · Filed {html.escape(filing['filing_date'])} · Acc {html.escape(filing['accession_number'])} · SHA-256 {html.escape(filing['sha256'][:12])}…</div>
      </div>
    </div>
    <div class="top-actions">
      <span class="mode-pill">{html.escape(_format_mode_label(d['repair_mode'], full=True))}</span>
      <a class="btn btn-primary" href="{html.escape(xlsx_name)}" download>↓ Audited Excel (.xlsx)</a>
      <a class="btn btn-ghost" href="{html.escape(filing['source_url'])}" target="_blank" rel="noopener">SEC EDGAR ↗</a>
    </div>
  </header>

  <div class="summary-strip">
    <div class="kpi-group">
      <button type="button" class="filter-pill active" data-filter="ALL">All ({summary['total_claims']})</button>
      <button type="button" class="filter-pill" data-filter="CELL_BOUND"><span class="dot dot-cell"></span>Cell-Bound ({bc['CELL_BOUND']})</button>
      <button type="button" class="filter-pill" data-filter="FORMULA_CHECKED"><span class="dot dot-metric"></span>Formula-Checked ({bc['FORMULA_CHECKED']})</button>
      <button type="button" class="filter-pill" data-filter="SPAN_QUOTED"><span class="dot dot-span"></span>Span-Quoted ({bc['SPAN_QUOTED']})</button>{conflict_pill_html}
      <button type="button" class="filter-pill" data-filter="WITHHELD"><span class="dot dot-withheld"></span>Withheld ({bc['WITHHELD']})</button>
      <button type="button" class="filter-pill jump-pill" data-jump="not-read-root" title="Jump to Not-Read Accounting"><span class="dot dot-notread"></span>Not-Read ({summary['not_read_total']})</button>
    </div>
    <div class="meta-note">
      Admitted: <strong>{summary['admitted_claims']}/{summary['total_claims']} ({summary['admitted_pct']}%)</strong> ·
      Bound Cells: <strong>{summary['cited_cells_count']}</strong> ·
      Live AST Formulas: <strong>{summary['cited_metrics_count']}</strong> ·
      Proposer: <code>{html.escape(d['generator']['model'])}</code>
    </div>
  </div>

  <main class="workspace">
    <div class="left-pane">
      <div id="claims-root"></div>
      <div id="not-read-root"></div>
    </div>
    <aside class="right-pane">
      <div id="inspector-head" class="inspector-head">
        <div class="insp-kind">Raw EDGAR Source Inspector</div>
        <div class="insp-main">Click any inline figure, formula operand, or citation chip on the left</div>
      </div>
      <div id="source-viewport" class="source-viewport">
        <div class="empty-state">
          <h3>Click-to-Verify Provenance</h3>
          <p>Hover any chip to inspect its bound row/column header in &lt;500ms; click to jump directly to the exact raw SEC EDGAR bytes.</p>
        </div>
      </div>
    </aside>
  </main>

  <div id="tieout-tooltip"></div>
  <script id="tieout-bundle" type="application/json">{bundle_json}</script>
  <script>{_VIEWER_JS}</script>
</body>
</html>
"""


def render_index_html(entries: Sequence[dict[str, Any]]) -> str:
    """Render a clean static portfolio index page linking all generated click-to-verify teardowns."""
    cards = []
    for item in entries:
        b = item["bundle"].to_dict()
        iss = b["issuer"]
        fil = b["filing"]
        s = b["summary"]
        bc = s["badge_counts"]
        nr_cnt = s["not_read_total"]
        cards.append(f"""
        <article class="card">
          <div class="card-top">
            <div>
              <span class="ticker">{html.escape(iss['ticker'])}</span>
              <h2>{html.escape(iss['name'])}</h2>
              <div class="sub">Form {html.escape(fil['form_type'])} · Filed {html.escape(fil['filing_date'])} · Acc {html.escape(fil['accession_number'])}</div>
            </div>
            <span class="mode">{html.escape(_format_mode_label(b['repair_mode']))}</span>
          </div>
          <div class="stats">
            <div><div class="k">Admitted</div><div class="v">{s['admitted_claims']}/{s['total_claims']} ({s['admitted_pct']}%)</div></div>
            <div><div class="k">Cell-Bound</div><div class="v" style="color:#0f5f2e">{bc['CELL_BOUND']}</div></div>
            <div><div class="k">Formula-Checked</div><div class="v" style="color:#174ea6">{bc['FORMULA_CHECKED']}</div></div>
            <div><div class="k">Span-Quoted</div><div class="v" style="color:#5b21b6">{bc['SPAN_QUOTED']}</div></div>
            <div><div class="k">Withheld</div><div class="v" style="color:#991b1b">{bc['WITHHELD']}</div></div>
            <div><div class="k">Not-Read</div><div class="v" style="color:#92400e">{nr_cnt}</div></div>
          </div>
          <div class="actions">
            <a class="btn btn-primary" href="{html.escape(item['html_filename'])}">Open Click-to-Verify Workpaper →</a>
            <a class="btn btn-secondary" href="{html.escape(item['xlsx_filename'])}" download>↓ Audited Excel (.xlsx)</a>
          </div>
        </article>""")

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Tieout · Click-to-Verify 10-K Credit Tearsheets</title>
  <style>
    body {{ margin:0; font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; background:#f4f6f9; color:#111827; }}
    header {{ background:#0e1e34; color:#fff; padding:28px 24px; border-bottom:1px solid #223b5e; }}
    .wrap {{ max-width: 980px; margin: 0 auto; }}
    header h1 {{ margin:0 0 8px; font-size:24px; }}
    header p {{ margin:0; color:#cbd5e1; max-width:740px; font-size:14.5px; line-height:1.55; }}
    main {{ padding: 26px 24px 60px; }}
    .grid {{ display:grid; gap:16px; }}
    .card {{ background:#fff; border:1px solid #dde3ec; border-radius:10px; padding:18px 20px; box-shadow:0 1px 3px rgba(15,23,42,0.05); }}
    .card-top {{ display:flex; justify-content:space-between; align-items:flex-start; gap:12px; }}
    .ticker {{ display:inline-block; font-family:Consolas,monospace; font-size:12px; font-weight:700; color:#1d4ed8; background:#e8f0fe; padding:2px 8px; border-radius:4px; margin-bottom:4px; }}
    .card h2 {{ margin:2px 0 4px; font-size:18px; color:#0e1e34; }}
    .sub {{ font-family:Consolas,monospace; font-size:12px; color:#526071; }}
    .mode {{ font-family:Consolas,monospace; font-size:11px; padding:3px 8px; border-radius:999px; background:#f1f5f9; color:#334155; border:1px solid #cbd5e1; }}
    .stats {{ display:grid; grid-template-columns:repeat(auto-fit, minmax(120px, 1fr)); gap:10px; margin:16px 0; padding:12px; background:#f8fafc; border:1px solid #e2e8f0; border-radius:8px; }}
    .k {{ font-size:11px; text-transform:uppercase; letter-spacing:0.04em; color:#64748b; }}
    .v {{ font-family:Consolas,monospace; font-size:15px; font-weight:700; margin-top:2px; }}
    .actions {{ display:flex; gap:10px; flex-wrap:wrap; }}
    .btn {{ display:inline-flex; align-items:center; padding:8px 14px; border-radius:6px; font-size:13px; font-weight:600; text-decoration:none; }}
    .btn-primary {{ background:#2563eb; color:#fff; }}
    .btn-primary:hover {{ background:#1d4ed8; }}
    .btn-secondary {{ background:#fff; color:#0e1e34; border:1px solid #cbd5e1; }}
    .btn-secondary:hover {{ background:#f8fafc; }}
    .note {{ margin-top:20px; font-size:12.5px; color:#526071; line-height:1.55; }}
  </style>
</head>
<body>
  <header>
    <div class="wrap">
      <h1>TIEOUT — Click-to-Verify Credit Tearsheets</h1>
      <p>Every figure snaps directly to its SHA-256-pinned SEC EDGAR 10-K byte anchor. Every derived ratio exports as a live Excel formula over bound source cells. Unverified claims are withheld cleanly—never guessed or spliced with <code>[REDACTED]</code>—and excluded Exhibit 4.x/10.x indentures are logged transparently.</p>
    </div>
  </header>
  <main>
    <div class="wrap">
      <div class="grid">{"".join(cards)}</div>
      <p class="note">Verified directly against raw SEC EDGAR 10-K filings. Hover any chip to inspect its source row/column; click to highlight the exact table cell or passage.</p>
    </div>
  </main>
</body>
</html>
"""
