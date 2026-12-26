import os
import re
import json
from collections import Counter

DATA_JSON = r'C:\Users\ooichins\.gemini\antigravity\brain\ab1e05d1-05a6-450e-94f3-30e0d40d2c05\scratch\dharma_data.json'
OUT_DIR = r'C:\Users\ooichins\.gemini\antigravity\brain\ab1e05d1-05a6-450e-94f3-30e0d40d2c05\scratch\dist'
os.makedirs(OUT_DIR, exist_ok=True)
OUT_HTML = os.path.join(OUT_DIR, 'index.html')

with open(DATA_JSON, 'r', encoding='utf-8') as f:
    data = json.load(f)

json_str = json.dumps(data, ensure_ascii=False).replace('</', '<\\/')

HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>文殊精舍法語庫 · Dharma Quote Library (2020–2026)</title>
<style>
  :root {
    --bg: #FAF6F0;
    --bg-subtle: #F1E9DD;
    --surface: #FFFFFF;
    --surface-hover: #FFFDF9;
    --border: #DFD4C4;
    --border-strong: #C6B7A2;
    --text: #1D1712;
    --text-muted: #54473C;
    --text-soft: #6E5F52;
    --accent: #944A1E;
    --accent-hover: #733714;
    --accent-soft: #F7EAE0;
    --gold: #9A6E18;
    --gold-soft: #FBF3DE;
    --yt: #C42020;
    --yt-soft: #FDEAEA;
    --wa: #1B7A43;
    --wa-soft: #E8F6EE;
    --en-bg: #F3F7FC;
    --en-border: #B9CDE3;
    --en-accent: #225482;
    --shadow-sm: 0 2px 6px rgba(29, 23, 18, 0.06);
    --shadow-md: 0 6px 20px rgba(29, 23, 18, 0.09);
    --shadow-lg: 0 18px 48px rgba(20, 14, 9, 0.28);
    --radius: 16px;
    --font-serif: "Noto Serif TC", "Songti TC", "STSong", "PMingLiU", Georgia, serif;
    --font-sans: "Noto Sans TC", "PingFang TC", "Microsoft JhengHei", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    --quote-size: 1.18rem;
    --ui-size: 0.94rem;
  }

  [data-large="true"] {
    --quote-size: 1.44rem;
    --ui-size: 1.04rem;
  }

  [data-theme="dark"] {
    --bg: #151210;
    --bg-subtle: #201B17;
    --surface: #231E1A;
    --surface-hover: #2B2520;
    --border: #3B322B;
    --border-strong: #52463C;
    --text: #F6F1EA;
    --text-muted: #CFC3B6;
    --text-soft: #AFA092;
    --accent: #E2945B;
    --accent-hover: #F0A873;
    --accent-soft: rgba(226, 148, 91, 0.16);
    --gold: #E8C066;
    --gold-soft: rgba(232, 192, 102, 0.16);
    --yt: #FF6B6B;
    --yt-soft: rgba(255, 107, 107, 0.16);
    --wa: #5AD18B;
    --wa-soft: rgba(90, 209, 139, 0.15);
    --en-bg: #1A232D;
    --en-border: #344C64;
    --en-accent: #8BC0EE;
    --shadow-sm: 0 2px 6px rgba(0, 0, 0, 0.35);
    --shadow-md: 0 6px 20px rgba(0, 0, 0, 0.4);
    --shadow-lg: 0 20px 56px rgba(0, 0, 0, 0.65);
  }

  * { box-sizing: border-box; -webkit-tap-highlight-color: transparent; }
  html { scroll-behavior: smooth; }
  body {
    margin: 0;
    background: var(--bg);
    color: var(--text);
    font-family: var(--font-sans);
    font-size: var(--ui-size);
    line-height: 1.7;
    -webkit-font-smoothing: antialiased;
    overflow-x: clip;
    padding-bottom: env(safe-area-inset-bottom, 0px);
  }
  button, a, input, select { touch-action: manipulation; }

  /* Calm Header */
  .hero {
    background: linear-gradient(180deg, var(--bg-subtle) 0%, var(--bg) 100%);
    border-bottom: 1px solid var(--border);
    padding: 18px 20px 14px;
  }
  .hero-inner { max-width: 980px; margin: 0 auto; }
  .topbar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    flex-wrap: wrap;
  }
  .brand { display: flex; align-items: center; gap: 12px; }
  .brand-mark {
    width: 46px; height: 46px; border-radius: 12px;
    background: linear-gradient(135deg, var(--accent) 0%, var(--gold) 100%);
    color: #fff; display: grid; place-items: center;
    font-family: var(--font-serif); font-size: 1.5rem; font-weight: 700;
    box-shadow: var(--shadow-sm); flex-shrink: 0;
  }
  .brand h1 {
    margin: 0; font-family: var(--font-serif);
    font-size: clamp(1.32rem, 2.5vw, 1.8rem); font-weight: 700;
    letter-spacing: 0.02em; line-height: 1.25;
  }
  .brand .sub { color: var(--text-muted); font-size: 0.9rem; margin-top: 2px; }

  .top-actions { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
  .icon-btn {
    background: var(--surface); color: var(--text);
    border: 1.5px solid var(--border-strong); border-radius: 999px;
    padding: 8px 15px; min-height: 42px; font-size: 0.92rem; font-weight: 600;
    cursor: pointer; display: inline-flex; align-items: center; gap: 6px;
    transition: all 0.15s ease; font-family: inherit; text-decoration: none;
  }
  .icon-btn:hover { border-color: var(--accent); color: var(--accent); background: var(--surface-hover); }
  .icon-btn.primary { background: var(--accent); color: #fff; border-color: var(--accent); }
  .icon-btn.primary:hover { background: var(--accent-hover); color: #fff; }
  .icon-btn.active { background: var(--accent-soft); color: var(--accent); border-color: var(--accent); }

  .lang-switch {
    display: inline-flex; background: var(--bg-subtle);
    border: 1.5px solid var(--border-strong); border-radius: 999px; padding: 3px;
  }
  .lang-btn {
    border: none; background: transparent; color: var(--text-muted);
    padding: 6px 12px; min-height: 36px; border-radius: 999px; font-size: 0.88rem;
    font-weight: 600; cursor: pointer; font-family: inherit; transition: all 0.15s;
  }
  .lang-btn.active { background: var(--surface); color: var(--accent); box-shadow: var(--shadow-sm); }

  .stats-row {
    display: flex; gap: 16px; flex-wrap: wrap;
    margin-top: 12px; font-size: 0.9rem; color: var(--text-muted);
  }
  .stat-item strong { color: var(--text); font-weight: 700; }

  /* Calm Sticky Controls */
  .controls-wrap {
    position: sticky; top: 0; z-index: 30;
    background: color-mix(in srgb, var(--bg) 95%, transparent);
    backdrop-filter: blur(10px);
    border-bottom: 1px solid var(--border);
    padding: 10px 20px;
  }
  .controls { max-width: 980px; margin: 0 auto; display: flex; flex-direction: column; gap: 10px; }
  .search-row { display: flex; gap: 8px; flex-wrap: wrap; align-items: center; }
  .search-box { flex: 1 1 260px; position: relative; }
  .search-box input {
    width: 100%; padding: 11px 40px 11px 42px; min-height: 46px;
    border-radius: 999px; border: 1.5px solid var(--border-strong);
    background: var(--surface); color: var(--text);
    font-size: 1rem; font-family: inherit; outline: none;
    transition: border-color 0.15s, box-shadow 0.15s;
  }
  .search-box input:focus { border-color: var(--accent); box-shadow: 0 0 0 3px var(--accent-soft); }
  .search-icon { position: absolute; left: 15px; top: 50%; transform: translateY(-50%); color: var(--text-soft); pointer-events: none; font-size: 1.05rem; }
  .clear-btn {
    position: absolute; right: 10px; top: 50%; transform: translateY(-50%);
    background: var(--bg-subtle); border: none; color: var(--text);
    cursor: pointer; font-size: 1rem; width: 30px; height: 30px; border-radius: 50%;
    display: none; place-items: center;
  }
  .clear-btn.show { display: grid; }

  .view-tabs {
    display: inline-flex; background: var(--bg-subtle);
    border: 1.5px solid var(--border); border-radius: 999px; padding: 3px;
  }
  .view-tab {
    border: none; background: transparent; color: var(--text-muted);
    padding: 8px 15px; min-height: 40px; border-radius: 999px;
    font-size: 0.92rem; font-weight: 600; cursor: pointer; font-family: inherit; transition: all 0.15s;
  }
  .view-tab.active { background: var(--surface); color: var(--accent); box-shadow: var(--shadow-sm); }

  .filter-toggle-btn {
    background: var(--surface); color: var(--text);
    border: 1.5px solid var(--border-strong); border-radius: 999px;
    padding: 8px 15px; min-height: 44px; font-size: 0.92rem; font-weight: 600;
    cursor: pointer; font-family: inherit; display: inline-flex; align-items: center; gap: 6px;
  }
  .filter-toggle-btn.open, .filter-toggle-btn.has-active {
    border-color: var(--accent); color: var(--accent); background: var(--accent-soft);
  }
  .filter-badge {
    background: var(--accent); color: #fff; font-size: 0.78rem;
    padding: 1px 7px; border-radius: 999px; font-weight: 700;
  }

  /* Collapsible Filter Panel */
  .filter-drawer {
    display: none;
    background: var(--surface);
    border: 1.5px solid var(--border);
    border-radius: var(--radius);
    padding: 14px 16px;
    box-shadow: var(--shadow-sm);
    flex-direction: column;
    gap: 12px;
  }
  .filter-drawer.open { display: flex; }
  .drawer-section-label {
    font-size: 0.88rem; font-weight: 700; color: var(--text-muted); margin-bottom: 6px;
  }
  .year-pills { display: flex; gap: 7px; flex-wrap: wrap; }
  .pill {
    border: 1.5px solid var(--border-strong); background: var(--surface); color: var(--text);
    border-radius: 999px; padding: 7px 14px; min-height: 38px; font-size: 0.9rem; font-weight: 600;
    cursor: pointer; font-family: inherit; transition: all 0.15s; white-space: nowrap;
  }
  .pill:hover { border-color: var(--accent); color: var(--accent); }
  .pill.active { background: var(--accent); color: #fff; border-color: var(--accent); }

  .toggle-label {
    display: inline-flex; align-items: center; gap: 8px; font-size: 0.92rem; font-weight: 600;
    color: var(--text); cursor: pointer; user-select: none;
    padding: 7px 14px; min-height: 40px; border-radius: 999px;
    border: 1.5px solid var(--border-strong); background: var(--surface);
  }
  .toggle-label input { width: 18px; height: 18px; accent-color: var(--accent); cursor: pointer; }

  .topics-list { display: flex; flex-wrap: wrap; gap: 7px; }
  .topic-chip {
    background: var(--bg-subtle); color: var(--text);
    border: 1px solid var(--border); border-radius: 999px;
    padding: 6px 13px; min-height: 36px; font-size: 0.88rem; font-weight: 500;
    cursor: pointer; transition: all 0.15s; font-family: inherit;
  }
  .topic-chip:hover { border-color: var(--accent); color: var(--accent); background: var(--accent-soft); }
  .topic-chip.active { background: var(--accent); color: #fff; border-color: var(--accent); }

  /* Main Container */
  .main { max-width: 980px; margin: 0 auto; padding: 16px 20px 72px; }

  .results-bar {
    display: flex; align-items: center; justify-content: space-between;
    flex-wrap: wrap; gap: 10px; margin-bottom: 14px; font-size: 0.92rem; color: var(--text-muted);
  }
  .results-actions { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }
  .reset-link {
    background: none; border: none; color: var(--accent); cursor: pointer;
    font-size: 0.92rem; font-weight: 600; text-decoration: underline; font-family: inherit; padding: 4px 2px;
  }

  /* Quote Cards */
  .cards-grid { display: flex; flex-direction: column; gap: 16px; }
  .quote-card {
    background: var(--surface); border: 1.5px solid var(--border);
    border-radius: var(--radius); padding: 20px 22px;
    box-shadow: var(--shadow-sm); transition: border-color 0.15s, box-shadow 0.15s;
  }
  .quote-card:hover { border-color: var(--border-strong); box-shadow: var(--shadow-md); }
  .card-meta {
    display: flex; align-items: center; justify-content: space-between;
    gap: 10px; flex-wrap: wrap; margin-bottom: 12px; font-size: 0.9rem; color: var(--text-muted);
  }
  .meta-left { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
  .badge {
    display: inline-flex; align-items: center; padding: 4px 11px;
    border-radius: 999px; font-size: 0.88rem; font-weight: 600;
  }
  .badge-date { background: var(--bg-subtle); color: var(--text); font-variant-numeric: tabular-nums; }
  .badge-speaker { background: var(--gold-soft); color: var(--gold); }
  .badge-serial { color: var(--text-muted); font-size: 0.9rem; font-weight: 500; }

  .quote-body {
    font-family: var(--font-serif);
    font-size: var(--quote-size);
    line-height: 1.92;
    color: var(--text);
    white-space: pre-line;
    word-break: break-word;
  }
  .quote-body.clamped {
    display: -webkit-box; -webkit-line-clamp: 6; -webkit-box-orient: vertical; overflow: hidden;
  }
  .expand-btn {
    margin-top: 8px; background: var(--accent-soft); border: 1px solid var(--accent);
    color: var(--accent); font-size: 0.92rem; font-weight: 700;
    cursor: pointer; padding: 6px 14px; border-radius: 999px; min-height: 38px; font-family: inherit;
  }
  .expand-btn:hover { background: var(--accent); color: #fff; }

  /* Inline English Translation Box */
  .en-translation {
    margin-top: 14px; padding: 14px 16px;
    background: var(--en-bg); border: 1.5px solid var(--en-border);
    border-left: 4px solid var(--en-accent); border-radius: 10px;
    font-family: var(--font-sans); font-size: calc(var(--quote-size) * 0.88);
    line-height: 1.78; color: var(--text); white-space: pre-line;
  }
  .en-trans-header {
    display: flex; align-items: center; justify-content: space-between;
    font-size: 0.82rem; font-weight: 700; color: var(--en-accent);
    margin-bottom: 6px; letter-spacing: 0.03em;
  }

  mark { background: color-mix(in srgb, var(--gold) 36%, transparent); color: inherit; padding: 0 3px; border-radius: 3px; }

  .card-topics { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 14px; }
  .mini-tag {
    font-size: 0.86rem; font-weight: 500; color: var(--text-muted);
    background: var(--bg-subtle); border: 1px solid var(--border);
    border-radius: 8px; padding: 4px 11px; cursor: pointer;
    font-family: inherit; transition: all 0.15s;
  }
  .mini-tag:hover { background: var(--accent-soft); color: var(--accent); border-color: var(--accent); }

  /* Elder-friendly large action bar */
  .card-footer {
    margin-top: 16px; padding-top: 14px; border-top: 1.5px dashed var(--border);
    display: flex; flex-direction: column; gap: 10px;
  }
  .yt-group { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
  .yt-btn {
    display: inline-flex; align-items: center; justify-content: center; gap: 7px;
    background: var(--yt); color: #fff;
    border: 1.5px solid var(--yt); border-radius: 12px;
    padding: 10px 18px; min-height: 46px; font-size: 0.96rem; font-weight: 700;
    cursor: pointer; text-decoration: none; font-family: inherit; transition: all 0.15s;
    box-shadow: var(--shadow-sm);
  }
  .yt-btn:hover { filter: brightness(0.92); }
  .yt-btn.part-btn { background: var(--yt-soft); color: var(--yt); }
  .yt-btn.part-btn:hover { background: var(--yt); color: #fff; }
  .yt-ext {
    display: inline-flex; align-items: center; gap: 4px; color: var(--text-muted);
    font-size: 0.9rem; font-weight: 600; text-decoration: none;
    padding: 8px 12px; min-height: 42px; border-radius: 10px; border: 1px solid var(--border);
  }
  .yt-ext:hover { color: var(--yt); border-color: var(--yt); }
  .no-video { font-size: 0.9rem; color: var(--text-soft); font-style: italic; }

  .card-actions { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
  .action-btn {
    background: var(--surface); border: 1.5px solid var(--border-strong); color: var(--text);
    border-radius: 12px; padding: 9px 14px; min-height: 44px; font-size: 0.92rem; font-weight: 600;
    cursor: pointer; font-family: inherit; transition: all 0.15s;
    display: inline-flex; align-items: center; justify-content: center; gap: 6px; text-decoration: none;
  }
  .action-btn:hover { border-color: var(--accent); color: var(--accent); }
  .action-btn.wa-btn { border-color: var(--wa); color: var(--wa); background: var(--wa-soft); }
  .action-btn.wa-btn:hover { background: var(--wa); color: #fff; }
  .action-btn.speak-btn.speaking { background: var(--gold); color: #fff; border-color: var(--gold); }
  .action-btn.translate-btn { border-color: var(--en-border); color: var(--en-accent); background: var(--en-bg); }
  .action-btn.translate-btn:hover, .action-btn.translate-btn.active { background: var(--en-accent); color: #fff; border-color: var(--en-accent); }

  /* Talk Directory Card */
  .talk-card {
    background: var(--surface); border: 1.5px solid var(--border);
    border-radius: var(--radius); padding: 18px 20px; box-shadow: var(--shadow-sm); transition: all 0.15s;
  }
  .talk-card:hover { border-color: var(--accent); box-shadow: var(--shadow-md); }
  .talk-card-top { display: flex; align-items: flex-start; justify-content: space-between; gap: 12px; flex-wrap: wrap; }
  .talk-title { font-family: var(--font-serif); font-size: 1.18rem; font-weight: 700; margin: 6px 0 4px; cursor: pointer; color: var(--text); }
  .talk-title:hover { color: var(--accent); }
  .talk-title-en { font-size: 0.92rem; color: var(--text-muted); margin-bottom: 6px; }

  /* Load More */
  .load-more-wrap { text-align: center; margin-top: 24px; }
  .load-more-btn {
    background: var(--accent); color: #fff; border: none;
    border-radius: 999px; padding: 13px 32px; min-height: 48px;
    font-size: 1rem; font-weight: 700; cursor: pointer; font-family: inherit;
    box-shadow: var(--shadow-sm); transition: all 0.15s;
  }
  .load-more-btn:hover { background: var(--accent-hover); }

  .empty-state {
    text-align: center; padding: 48px 20px; color: var(--text-muted);
    background: var(--surface); border: 1.5px dashed var(--border-strong); border-radius: var(--radius);
    font-size: 1rem;
  }

  /* Modal with clear Back button */
  .modal-backdrop {
    position: fixed; inset: 0; background: rgba(15, 11, 8, 0.76);
    backdrop-filter: blur(4px); z-index: 100; display: none;
    align-items: center; justify-content: center; padding: 16px;
  }
  .modal-backdrop.open { display: flex; }
  .modal {
    background: var(--surface); border: 1.5px solid var(--border); border-radius: 18px;
    width: 100%; max-width: 880px; max-height: 92vh;
    display: flex; flex-direction: column; box-shadow: var(--shadow-lg); overflow: hidden;
  }
  .modal-header {
    padding: 12px 18px; border-bottom: 1.5px solid var(--border);
    display: flex; align-items: center; gap: 12px;
    background: var(--bg-subtle);
  }
  .modal-back-btn {
    background: var(--surface); border: 1.5px solid var(--border-strong); color: var(--text);
    padding: 8px 16px; min-height: 44px; border-radius: 999px;
    font-size: 0.96rem; font-weight: 700; cursor: pointer; font-family: inherit;
    display: inline-flex; align-items: center; gap: 6px; flex-shrink: 0;
  }
  .modal-back-btn:hover { background: var(--accent); color: #fff; border-color: var(--accent); }
  .modal-title { font-family: var(--font-serif); font-size: 1.1rem; font-weight: 700; margin: 0; line-height: 1.35; }
  .modal-body { padding: 18px 20px; overflow-y: auto; }

  .video-container {
    position: relative; width: 100%; aspect-ratio: 16 / 9;
    background: #000; border-radius: 10px; overflow: hidden;
  }
  .video-container iframe { position: absolute; inset: 0; width: 100%; height: 100%; border: 0; }
  .video-parts { display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 8px; margin-top: 14px; }
  .video-note { font-size: 0.86rem; color: var(--text-muted); margin-top: 8px; }
  .modal-quote-context {
    margin-top: 14px; padding: 16px 18px; background: var(--bg-subtle);
    border-left: 4px solid var(--accent); border-radius: 10px;
    font-family: var(--font-serif); font-size: var(--quote-size); line-height: 1.88; white-space: pre-line;
  }

  .talk-point-item { padding: 16px 0; border-bottom: 1.5px solid var(--border); }
  .talk-point-item:last-child { border-bottom: none; }
  .talk-point-num {
    display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 8px;
    font-size: 0.9rem; font-weight: 700; color: var(--accent); margin-bottom: 8px;
  }
  .modal-footer-back {
    margin-top: 20px; padding-top: 14px; border-top: 1.5px solid var(--border); text-align: center;
  }

  .back-top-btn {
    position: fixed; right: 16px; bottom: calc(20px + env(safe-area-inset-bottom, 0px));
    width: 48px; height: 48px; border-radius: 50%;
    background: var(--accent); color: #fff; border: none; box-shadow: var(--shadow-md);
    font-size: 1.25rem; font-weight: 700; cursor: pointer; display: grid; place-items: center;
    opacity: 0; pointer-events: none; transform: translateY(12px); transition: all 0.2s ease; z-index: 60;
  }
  .back-top-btn.show { opacity: 1; pointer-events: auto; transform: translateY(0); }

  .toast {
    position: fixed; bottom: 26px; left: 50%; transform: translateX(-50%) translateY(20px);
    background: #1D1712; color: #FAF6F0; padding: 12px 22px; border-radius: 999px;
    font-size: 0.94rem; font-weight: 600; opacity: 0; pointer-events: none;
    transition: all 0.2s ease; z-index: 200; box-shadow: var(--shadow-md);
  }
  .toast.show { opacity: 1; transform: translateX(-50%) translateY(0); }

  @media (max-width: 640px) {
    .hero { padding: 14px 12px 12px; }
    .brand-mark { width: 40px; height: 40px; font-size: 1.28rem; }
    .brand h1 { font-size: 1.26rem; }
    .brand .sub { font-size: 0.84rem; }
    .topbar { flex-direction: column; align-items: stretch; gap: 10px; }
    .top-actions { gap: 6px; }
    .top-actions .icon-btn { padding: 7px 12px; min-height: 40px; font-size: 0.88rem; }
    .lang-btn { padding: 5px 10px; font-size: 0.84rem; }
    .stats-row { margin-top: 10px; gap: 6px 12px; font-size: 0.85rem; }

    .controls-wrap { padding: 8px 12px; }
    .controls { gap: 8px; }
    .search-box { flex: 1 1 100%; }
    .search-box input { font-size: 16px; min-height: 44px; padding: 10px 38px 10px 38px; }
    .view-tabs { flex: 1; display: grid; grid-template-columns: 1fr 1fr; }
    .view-tab { text-align: center; padding: 8px 6px; font-size: 0.88rem; }
    .filter-toggle-btn { padding: 8px 12px; font-size: 0.88rem; }

    .year-pills {
      flex-wrap: nowrap; overflow-x: auto; -webkit-overflow-scrolling: touch;
      scrollbar-width: none; padding-bottom: 2px;
    }
    .year-pills::-webkit-scrollbar { display: none; }

    .main { padding: 12px 12px 64px; }
    .quote-card, .talk-card { padding: 16px 14px; border-radius: 14px; }
    .yt-btn { flex: 1 1 auto; }
    .card-actions { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }
    .card-actions .action-btn { width: 100%; padding: 9px 10px; font-size: 0.88rem; }
    .load-more-btn { width: 100%; }

    .modal-backdrop { padding: 0; align-items: flex-end; }
    .modal {
      max-width: 100%; max-height: 95dvh;
      border-radius: 18px 18px 0 0; border-left: none; border-right: none; border-bottom: none;
    }
    .modal-header { padding: 10px 12px; }
    .modal-title { font-size: 1rem; }
    .modal-body { padding: 14px 14px calc(22px + env(safe-area-inset-bottom, 0px)); }
  }
</style>
</head>
<body>

<header class="hero">
  <div class="hero-inner">
    <div class="topbar">
      <div class="brand">
        <div class="brand-mark" aria-hidden="true">法</div>
        <div>
          <h1 id="siteTitle">文殊精舍法語庫 · Dharma Quote Library</h1>
          <div class="sub" id="siteSub">馬來西亞檳城文殊精舍 2020–2026 佛法開示筆記與影片</div>
        </div>
      </div>
      <div class="top-actions">
        <div class="lang-switch" role="group" aria-label="Language mode">
          <button class="lang-btn active" data-lang="both">🌐 中英</button>
          <button class="lang-btn" data-lang="zh">中文</button>
          <button class="lang-btn" data-lang="en">English</button>
        </div>
        <button class="icon-btn primary" id="randomBtn" title="隨緣閱讀一則法語">🪷 随缘</button>
        <button class="icon-btn" id="largeTextBtn" title="切換大字模式 / Toggle Large Text">🔍 大字 · Large</button>
        <button class="icon-btn" id="themeBtn" title="切換日夜間模式 / Toggle Theme">🌙 夜禪</button>
      </div>
    </div>
    <div class="stats-row" id="statsRow"></div>
  </div>
</header>

<div class="controls-wrap">
  <div class="controls">
    <div class="search-row">
      <div class="search-box">
        <span class="search-icon">🔍</span>
        <input type="text" id="searchInput" placeholder="搜尋法語或主題 (如 金剛經 / 大黑天 / Diamond Sutra)…" autocomplete="off" />
        <button class="clear-btn" id="clearSearchBtn" aria-label="Clear search">✕</button>
      </div>
      <div class="view-tabs" role="tablist">
        <button class="view-tab active" data-view="quotes" role="tab">📜 法語 · Quotes</button>
        <button class="view-tab" data-view="talks" role="tab">📚 開示 · Talks</button>
      </div>
      <button class="filter-toggle-btn" id="filterToggleBtn" aria-expanded="false">
        <span>🎛️ 篩選 · Filter</span>
        <span class="filter-badge" id="filterBadge" style="display:none;">0</span>
        <span id="filterArrow">▾</span>
      </button>
    </div>

    <!-- Collapsible Filter Drawer (closed by default so first quote shows right away!) -->
    <div class="filter-drawer" id="filterDrawer">
      <div>
        <div class="drawer-section-label" id="yearLabel">📅 年份 · Year</div>
        <div id="yearPills" class="year-pills"></div>
      </div>
      <div>
        <label class="toggle-label">
          <input type="checkbox" id="onlyVideoCheck" />
          <span id="onlyVideoLabel">▶ 僅顯示有 YouTube 影片 · With Video Only</span>
        </label>
      </div>
      <div>
        <div class="drawer-section-label" id="topicsLabel">🏷️ 熱門主題 · Popular Topics</div>
        <div class="topics-list" id="topicsList"></div>
      </div>
    </div>
  </div>
</div>

<main class="main">
  <div class="results-bar">
    <div id="resultsCount"></div>
    <div class="results-actions">
      <button class="reset-link" id="resetFiltersBtn" style="display:none;">重設篩選 · Reset</button>
    </div>
  </div>

  <div class="cards-grid" id="cardsContainer"></div>

  <div class="load-more-wrap" id="loadMoreWrap" style="display:none;">
    <button class="load-more-btn" id="loadMoreBtn">載入更多法語 · Load More</button>
  </div>
</main>

<!-- YouTube Video Modal -->
<div class="modal-backdrop" id="videoModal" role="dialog" aria-modal="true">
  <div class="modal">
    <div class="modal-header">
      <button class="modal-back-btn" id="closeVideoModal">← 返回 · Back</button>
      <h2 class="modal-title" id="videoModalTitle">開示影片 · Dharma Talk Video</h2>
    </div>
    <div class="modal-body">
      <div class="video-container">
        <iframe id="ytIframe" src="" title="YouTube video player" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe>
      </div>
      <div class="video-parts">
        <div class="yt-group" id="modalPartsGroup"></div>
        <a class="yt-btn" id="modalExternalYt" href="#" target="_blank" rel="noopener noreferrer">↗ 在 YouTube 觀看 · Open YouTube</a>
      </div>
      <div class="video-note">💡 若無法直接播放，請點上方「在 YouTube 觀看」。</div>
      <div id="modalQuoteWrap" style="display:none;">
        <div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:14px;">
          <button class="action-btn speak-btn" id="modalSpeakBtn">🔊 朗讀 · Listen</button>
          <button class="action-btn translate-btn" id="modalTranslateBtn">🌐 翻譯英文 · EN</button>
        </div>
        <div class="modal-quote-context" id="modalQuoteContext"></div>
        <div class="en-translation" id="modalQuoteEn" style="display:none;"></div>
      </div>
    </div>
  </div>
</div>

<!-- Full Talk Notes Modal -->
<div class="modal-backdrop" id="talkModal" role="dialog" aria-modal="true">
  <div class="modal">
    <div class="modal-header">
      <button class="modal-back-btn" id="closeTalkModal">← 返回 · Back</button>
      <div>
        <h2 class="modal-title" id="talkModalTitle"></h2>
        <div style="font-size:0.86rem;color:var(--text-muted);margin-top:2px;" id="talkModalMeta"></div>
      </div>
    </div>
    <div class="modal-body" id="talkModalBody"></div>
  </div>
</div>

<button class="back-top-btn" id="backTopBtn" aria-label="Back to top" title="回到頂部 · Back to top">↑</button>
<div class="toast" id="toast"></div>

<script id="dharma-data" type="application/json">__DHARMA_JSON__</script>
<script>
(function() {
  const DATA = JSON.parse(document.getElementById('dharma-data').textContent);
  const TOPIC_EN = DATA.topicEn || {};
  const SPEAKER_EN = DATA.speakerEnMap || {};
  const TALK_MAP = new Map(DATA.talks.map(t => [t.id, t]));
  const QUOTES_BY_TALK = new Map();
  for (const q of DATA.quotes) {
    if (!QUOTES_BY_TALK.has(q.talkId)) QUOTES_BY_TALK.set(q.talkId, []);
    QUOTES_BY_TALK.get(q.talkId).push(q);
  }

  // Translation cache
  const TRANS_CACHE = new Map();
  try {
    const saved = JSON.parse(sessionStorage.getItem('dharma_en_cache') || '{}');
    for (const [k, v] of Object.entries(saved)) TRANS_CACHE.set(k, v);
  } catch(_) {}
  function saveCache() {
    try {
      const obj = {};
      let c = 0;
      for (const [k, v] of TRANS_CACHE.entries()) { if (++c > 250) break; obj[k] = v; }
      sessionStorage.setItem('dharma_en_cache', JSON.stringify(obj));
    } catch(_) {}
  }

  // Precompute bilingual search text
  for (const t of DATA.talks) {
    const topicsEn = t.topics.map(tp => TOPIC_EN[tp] || '').join(' ');
    t._search = (t.date + ' ' + t.serial + ' ' + t.title + ' ' + (t.titleEn || '') + ' ' + t.topics.join(' ') + ' ' + topicsEn + ' ' + t.videos.map(v => v.title).join(' ')).toLowerCase();
  }
  for (const q of DATA.quotes) {
    const t = TALK_MAP.get(q.talkId);
    q._search = (q.text + ' ' + q.speaker + ' ' + (q.speakerEn || '') + ' ' + (t ? t._search : '')).toLowerCase();
  }

  const state = {
    lang: 'both',
    view: 'quotes',
    query: '',
    year: 'all',
    topic: '',
    onlyVideo: false,
    pageSize: 25,
    shown: 25,
    activeModalQuoteId: null,
    speakingId: null,
  };

  // DOM refs
  const statsRow = document.getElementById('statsRow');
  const searchInput = document.getElementById('searchInput');
  const clearSearchBtn = document.getElementById('clearSearchBtn');
  const filterToggleBtn = document.getElementById('filterToggleBtn');
  const filterDrawer = document.getElementById('filterDrawer');
  const filterBadge = document.getElementById('filterBadge');
  const filterArrow = document.getElementById('filterArrow');
  const yearPills = document.getElementById('yearPills');
  const onlyVideoCheck = document.getElementById('onlyVideoCheck');
  const onlyVideoLabel = document.getElementById('onlyVideoLabel');
  const topicsList = document.getElementById('topicsList');
  const resultsCount = document.getElementById('resultsCount');
  const resetFiltersBtn = document.getElementById('resetFiltersBtn');
  const cardsContainer = document.getElementById('cardsContainer');
  const loadMoreWrap = document.getElementById('loadMoreWrap');
  const loadMoreBtn = document.getElementById('loadMoreBtn');
  const toastEl = document.getElementById('toast');

  const videoModal = document.getElementById('videoModal');
  const videoModalTitle = document.getElementById('videoModalTitle');
  const ytIframe = document.getElementById('ytIframe');
  const modalPartsGroup = document.getElementById('modalPartsGroup');
  const modalExternalYt = document.getElementById('modalExternalYt');
  const modalQuoteWrap = document.getElementById('modalQuoteWrap');
  const modalQuoteContext = document.getElementById('modalQuoteContext');
  const modalQuoteEn = document.getElementById('modalQuoteEn');
  const modalTranslateBtn = document.getElementById('modalTranslateBtn');
  const modalSpeakBtn = document.getElementById('modalSpeakBtn');

  const talkModal = document.getElementById('talkModal');
  const talkModalTitle = document.getElementById('talkModalTitle');
  const talkModalMeta = document.getElementById('talkModalMeta');
  const talkModalBody = document.getElementById('talkModalBody');

  function showToast(msg) {
    toastEl.textContent = msg;
    toastEl.classList.add('show');
    clearTimeout(showToast._t);
    showToast._t = setTimeout(() => toastEl.classList.remove('show'), 2500);
  }

  function escapeHtml(str) {
    return String(str).replace(/[&<>"']/g, s => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[s]));
  }

  function highlightText(text, query) {
    const safe = escapeHtml(text);
    const terms = query.trim().split(/\s+/).filter(Boolean);
    if (!terms.length) return safe;
    const escaped = terms.map(t => t.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'));
    const re = new RegExp('(' + escaped.join('|') + ')', 'gi');
    return safe.replace(re, '<mark>$1</mark>');
  }

  function fmtTopic(tp) {
    const en = TOPIC_EN[tp];
    if (state.lang === 'en') return en || tp;
    if (state.lang === 'zh') return tp;
    return en ? `${tp} · ${en}` : tp;
  }

  function fmtSpeaker(zh) {
    const en = SPEAKER_EN[zh] || zh;
    if (state.lang === 'en') return en;
    if (state.lang === 'zh') return zh;
    return `${zh} · ${en.split(' (')[0]}`;
  }

  function fmtTalkTitle(t) {
    if (state.lang === 'en') return t.titleEn || t.title;
    if (state.lang === 'zh') return t.title;
    return t.titleEn && t.titleEn !== t.title ? `${t.title} · ${t.titleEn}` : t.title;
  }

  // ===== Read Aloud (Web Speech API) =====
  function stopSpeaking() {
    if ('speechSynthesis' in window) {
      window.speechSynthesis.cancel();
    }
    state.speakingId = null;
    document.querySelectorAll('.speak-btn.speaking').forEach(b => {
      b.classList.remove('speaking');
      b.textContent = state.lang === 'en' ? '🔊 Listen' : '🔊 朗讀 · Listen';
    });
  }

  function toggleSpeak(idKey, text, btnEl) {
    if (!('speechSynthesis' in window)) {
      showToast('此瀏覽器不支援語音朗讀 · Speech not supported');
      return;
    }
    if (state.speakingId === idKey) {
      stopSpeaking();
      return;
    }
    stopSpeaking();
    const utter = new SpeechSynthesisUtterance(text.replace(/•/g, ''));
    utter.lang = 'zh-TW';
    utter.rate = 0.92; // Gentle, comfortable pace for elders
    const voices = window.speechSynthesis.getVoices();
    const zhVoice = voices.find(v => /zh[-_](TW|HK|CN)/i.test(v.lang)) || voices.find(v => /^zh/i.test(v.lang));
    if (zhVoice) utter.voice = zhVoice;

    state.speakingId = idKey;
    if (btnEl) {
      btnEl.classList.add('speaking');
      btnEl.textContent = state.lang === 'en' ? '⏹ Stop' : '⏹ 停止朗讀 · Stop';
    }
    utter.onend = () => { if (state.speakingId === idKey) stopSpeaking(); };
    utter.onerror = () => { if (state.speakingId === idKey) stopSpeaking(); };
    window.speechSynthesis.speak(utter);
  }
  window.addEventListener('beforeunload', stopSpeaking);

  // ===== Google Translate (gtx) =====
  async function translateToEnglish(text, cacheKey) {
    if (cacheKey && TRANS_CACHE.has(cacheKey)) return TRANS_CACHE.get(cacheKey);
    const lines = text.split('\n');
    const chunks = [];
    let cur = '';
    for (const line of lines) {
      if ((cur + '\n' + line).length > 1200 && cur) { chunks.push(cur); cur = line; }
      else { cur = cur ? cur + '\n' + line : line; }
    }
    if (cur) chunks.push(cur);

    const results = [];
    for (const ch of chunks) {
      const url = 'https://translate.googleapis.com/translate_a/single?client=gtx&sl=zh-TW&tl=en&dt=t&q=' + encodeURIComponent(ch);
      const resp = await fetch(url);
      if (!resp.ok) throw new Error('HTTP ' + resp.status);
      const json = await resp.json();
      results.push((json && json[0]) ? json[0].map(s => s[0]).join('') : '');
    }
    let translated = results.join('\n').trim()
      .replace(/\bGuru\b/gi, 'Master')
      .replace(/\bBodhi mind\b/gi, 'Bodhicitta')
      .replace(/\bkarma obstacles?\b/gi, 'karmic obstacles')
      .replace(/\bManjushri\b/gi, 'Manjusri');
    if (cacheKey && translated) { TRANS_CACHE.set(cacheKey, translated); saveCache(); }
    return translated;
  }

  function renderEnBox(enText, originalText) {
    const gtUrl = 'https://translate.google.com/?sl=zh-TW&tl=en&text=' + encodeURIComponent(originalText.slice(0, 4500));
    return `
      <div class="en-trans-header">
        <span>🌐 English Translation</span>
        <a href="${gtUrl}" target="_blank" rel="noopener noreferrer" style="color:var(--en-accent);text-decoration:none;">Google Translate ↗</a>
      </div>
      <div>${escapeHtml(enText)}</div>
    `;
  }

  function renderEnError(originalText) {
    const gtUrl = 'https://translate.google.com/?sl=zh-TW&tl=en&text=' + encodeURIComponent(originalText.slice(0, 4500));
    return `
      <div class="en-trans-header"><span>🌐 Direct translation blocked by network</span></div>
      <div><a href="${gtUrl}" target="_blank" rel="noopener noreferrer" style="color:var(--en-accent);font-weight:700;">Open in Google Translate ↗</a></div>
    `;
  }

  // Unique linked YouTube videos count
  const uniqueLinkedVideos = new Set();
  for (const t of DATA.talks) for (const v of (t.videos || [])) uniqueLinkedVideos.add(v.videoId);
  const linkedVideoCount = uniqueLinkedVideos.size;

  function renderStats() {
    const siteTitle = document.getElementById('siteTitle');
    const siteSub = document.getElementById('siteSub');
    const topicsLabel = document.getElementById('topicsLabel');
    if (state.lang === 'en') {
      siteTitle.textContent = 'Dharma Quote Library · Manjusri Vihara';
      siteSub.textContent = 'Manjusri Vihara Penang (2020–2026) Teachings & YouTube Videos';
      searchInput.placeholder = 'Search quotes or topics (e.g. Diamond Sutra, Mahakala)...';
      onlyVideoLabel.textContent = '▶ Show Only With YouTube Video';
      topicsLabel.textContent = '🏷️ Popular Topics';
      statsRow.innerHTML = `
        <span class="stat-item">📜 <strong>${DATA.stats.totalQuotes.toLocaleString()}</strong> Quotes</span>
        <span class="stat-item">📚 <strong>${DATA.stats.totalTalks}</strong> Talks</span>
        <span class="stat-item">▶ <strong>${linkedVideoCount}</strong> YouTube Videos</span>
      `;
    } else if (state.lang === 'zh') {
      siteTitle.textContent = '文殊精舍法語庫';
      siteSub.textContent = '馬來西亞檳城文殊精舍 2020–2026 佛法開示與 YouTube 影片';
      searchInput.placeholder = '搜尋法語、經文或主題（如 金剛經、大黑天、密勒日巴）…';
      onlyVideoLabel.textContent = '▶ 僅顯示有 YouTube 影片';
      topicsLabel.textContent = '🏷️ 熱門主題';
      statsRow.innerHTML = `
        <span class="stat-item">📜 <strong>${DATA.stats.totalQuotes.toLocaleString()}</strong> 則法語</span>
        <span class="stat-item">📚 <strong>${DATA.stats.totalTalks}</strong> 場開示</span>
        <span class="stat-item">▶ <strong>${linkedVideoCount}</strong> 部 YouTube 影片</span>
      `;
    } else {
      siteTitle.textContent = '文殊精舍法語庫 · Dharma Quote Library';
      siteSub.textContent = '馬來西亞檳城文殊精舍 2020–2026 佛法開示筆記與影片';
      searchInput.placeholder = '搜尋法語或主題 (如 金剛經 / 大黑天 / Diamond Sutra)…';
      onlyVideoLabel.textContent = '▶ 僅顯示有 YouTube 影片 · With Video Only';
      topicsLabel.textContent = '🏷️ 熱門主題 · Popular Topics';
      statsRow.innerHTML = `
        <span class="stat-item">📜 <strong>${DATA.stats.totalQuotes.toLocaleString()}</strong> 則法語 · Quotes</span>
        <span class="stat-item">📚 <strong>${DATA.stats.totalTalks}</strong> 場開示 · Talks</span>
        <span class="stat-item">▶ <strong>${linkedVideoCount}</strong> 部影片 · Videos</span>
      `;
    }
  }
  renderStats();

  // Year pills
  const years = ['all', ...Array.from(new Set(DATA.talks.map(t => t.year))).sort((a,b) => b - a)];
  yearPills.innerHTML = years.map(y =>
    `<button class="pill${y === 'all' ? ' active' : ''}" data-year="${y}">${y === 'all' ? '全部 · All' : y}</button>`
  ).join('');

  function renderTopics() {
    topicsList.innerHTML = DATA.topTopics.map(tp =>
      `<button class="topic-chip${state.topic === tp ? ' active' : ''}" data-topic="${escapeHtml(tp)}">${escapeHtml(fmtTopic(tp))}</button>`
    ).join('');
  }
  renderTopics();

  let filteredItems = [];
  function computeFiltered() {
    const terms = state.query.trim().toLowerCase().split(/\s+/).filter(Boolean);
    if (state.view === 'quotes') {
      filteredItems = DATA.quotes.filter(q => {
        const t = TALK_MAP.get(q.talkId);
        if (state.year !== 'all' && String(t.year) !== String(state.year)) return false;
        if (state.onlyVideo && (!t.videos || t.videos.length === 0)) return false;
        if (state.topic && !t.topics.includes(state.topic) && !q.text.includes(state.topic)) return false;
        for (const term of terms) if (!q._search.includes(term)) return false;
        return true;
      });
    } else {
      filteredItems = DATA.talks.filter(t => {
        if (state.year !== 'all' && String(t.year) !== String(state.year)) return false;
        if (state.onlyVideo && (!t.videos || t.videos.length === 0)) return false;
        if (state.topic && !t.topics.includes(state.topic)) return false;
        if (terms.length) {
          const qs = QUOTES_BY_TALK.get(t.id) || [];
          const hay = t._search + ' ' + qs.map(q => q.text.toLowerCase()).join(' ');
          for (const term of terms) if (!hay.includes(term)) return false;
        }
        return true;
      });
    }
  }

  function buildWhatsAppUrl(q, t) {
    const enPart = TRANS_CACHE.has('q-' + q.id) ? `\n\n${TRANS_CACHE.get('q-' + q.id)}` : '';
    const ytLine = t.videos.length ? `\n\n🎥 觀看開示影片：\n${t.videos[0].url}` : '';
    const snippet = q.text.length > 750 ? q.text.slice(0, 750) + '…' : q.text;
    const msg = `🪷 文殊精舍法語\n\n${snippet}${enPart}\n\n— ${q.speaker} (${t.date || t.year})${ytLine}`;
    return 'https://wa.me/?text=' + encodeURIComponent(msg);
  }

  function renderVideoButtons(talk, quoteId) {
    if (!talk.videos || !talk.videos.length) {
      return `<span class="no-video">${state.lang === 'en' ? 'No linked video' : '暫無對應影片'}</span>`;
    }
    const btns = talk.videos.map((v, idx) => {
      const isMulti = talk.videos.length > 1;
      const label = isMulti
        ? (v.part ? `▶ 觀看 Part ${v.part}` : `▶ 觀看影片 ${idx + 1}`)
        : (state.lang === 'en' ? '▶ Watch Dharma Video' : state.lang === 'zh' ? '▶ 觀看上師開示影片' : '▶ 觀看開示影片 · Watch Video');
      return `<button class="yt-btn${isMulti && idx > 0 ? ' part-btn' : ''}" data-play-talk="${talk.id}" data-play-idx="${idx}" data-quote-id="${quoteId || ''}" title="${escapeHtml(v.title)}">${label}</button>`;
    }).join('');
    return `${btns}<a class="yt-ext" href="${talk.videos[0].url}" target="_blank" rel="noopener noreferrer">↗ YouTube</a>`;
  }

  function renderQuoteCard(q) {
    const t = TALK_MAP.get(q.talkId);
    const isLong = q.text.length > 320 || (q.text.match(/\n/g) || []).length > 5;
    // Keep at most 3 clean tags for elder readability
    const topicsHtml = t.topics.slice(0, 3).map(tp =>
      `<button class="mini-tag" data-topic="${escapeHtml(tp)}">${escapeHtml(fmtTopic(tp))}</button>`
    ).join('');
    const cachedEn = TRANS_CACHE.get('q-' + q.id);
    const isSpeaking = state.speakingId === ('q-' + q.id);
    const waUrl = buildWhatsAppUrl(q, t);

    return `
      <article class="quote-card" data-qid="${q.id}">
        <div class="card-meta">
          <div class="meta-left">
            <span class="badge badge-date">📅 ${t.date || t.year}</span>
            <span class="badge badge-speaker">${escapeHtml(fmtSpeaker(q.speaker))}</span>
            <span class="badge-serial">${escapeHtml(fmtTalkTitle(t))}</span>
          </div>
        </div>
        <div class="quote-body${isLong ? ' clamped' : ''}" id="qb-${q.id}">${highlightText(q.text, state.query)}</div>
        ${isLong ? `<button class="expand-btn" data-expand="${q.id}">${state.lang === 'en' ? 'Read full quote ▾' : '展開全文 · Read more ▾'}</button>` : ''}
        <div class="en-translation" id="en-${q.id}" style="display:${cachedEn ? 'block' : 'none'};">${cachedEn ? renderEnBox(cachedEn, q.text) : ''}</div>
        ${topicsHtml ? `<div class="card-topics">${topicsHtml}</div>` : ''}
        <div class="card-footer">
          <div class="yt-group">${renderVideoButtons(t, q.id)}</div>
          <div class="card-actions">
            <button class="action-btn speak-btn${isSpeaking ? ' speaking' : ''}" data-speak-quote="${q.id}">${isSpeaking ? '⏹ 停止朗讀 · Stop' : (state.lang === 'en' ? '🔊 Listen' : '🔊 朗讀 · Listen')}</button>
            <a class="action-btn wa-btn" href="${waUrl}" target="_blank" rel="noopener noreferrer">💬 ${state.lang === 'en' ? 'Share WhatsApp' : '分享 WhatsApp'}</a>
            <button class="action-btn translate-btn${cachedEn ? ' active' : ''}" data-translate-quote="${q.id}">🌐 ${cachedEn ? '隱藏英文' : (state.lang === 'en' ? 'Translate EN' : '翻譯英文 · EN')}</button>
            <button class="action-btn" data-open-talk="${t.id}">📖 ${state.lang === 'en' ? `Full Talk (${t.pointCount})` : `完整開示 (${t.pointCount})`}</button>
          </div>
        </div>
      </article>
    `;
  }

  function renderTalkCard(t) {
    const topicsHtml = t.topics.slice(0, 5).map(tp =>
      `<button class="mini-tag" data-topic="${escapeHtml(tp)}">${escapeHtml(fmtTopic(tp))}</button>`
    ).join('');
    return `
      <article class="talk-card">
        <div class="talk-card-top">
          <div>
            <div class="meta-left">
              <span class="badge badge-date">📅 ${t.date || t.year}</span>
              <span class="badge badge-speaker">${t.pointCount} ${state.lang === 'en' ? 'quotes' : '則法語'}</span>
            </div>
            <h3 class="talk-title" data-open-talk="${t.id}">${highlightText(state.lang === 'en' ? t.titleEn : t.title, state.query)}</h3>
            ${state.lang === 'both' && t.titleEn && t.titleEn !== t.title ? `<div class="talk-title-en">${highlightText(t.titleEn, state.query)}</div>` : ''}
          </div>
          <button class="action-btn" data-open-talk="${t.id}">📖 ${state.lang === 'en' ? 'Read Talk' : '閱讀整場開示'}</button>
        </div>
        ${topicsHtml ? `<div class="card-topics">${topicsHtml}</div>` : ''}
        <div class="card-footer">
          <div class="yt-group">${renderVideoButtons(t, '')}</div>
        </div>
      </article>
    `;
  }

  function updateFilterBadge() {
    let activeCount = 0;
    if (state.year !== 'all') activeCount++;
    if (state.topic) activeCount++;
    if (state.onlyVideo) activeCount++;
    filterBadge.textContent = activeCount;
    filterBadge.style.display = activeCount > 0 ? 'inline' : 'none';
    filterToggleBtn.classList.toggle('has-active', activeCount > 0);
  }

  function render(resetShown = true) {
    if (resetShown) state.shown = state.pageSize;
    computeFiltered();
    updateFilterBadge();

    const hasFilters = state.query || state.year !== 'all' || state.topic || state.onlyVideo;
    resetFiltersBtn.style.display = hasFilters ? 'inline' : 'none';
    clearSearchBtn.classList.toggle('show', Boolean(state.query));

    const total = filteredItems.length;
    const showing = Math.min(state.shown, total);
    const unitZh = state.view === 'quotes' ? '則法語' : '場開示';
    const unitEn = state.view === 'quotes' ? 'quotes' : 'talks';
    resultsCount.innerHTML = (state.lang === 'en'
      ? `Showing <strong>${showing.toLocaleString()}</strong> of <strong>${total.toLocaleString()}</strong> ${unitEn}`
      : `顯示 <strong>${showing.toLocaleString()}</strong> / <strong>${total.toLocaleString()}</strong> ${unitZh}`)
      + (state.year !== 'all' ? ` &nbsp;|&nbsp; 📅 <strong>${state.year}</strong>` : '')
      + (state.topic ? ` &nbsp;|&nbsp; 🏷️ <strong>${escapeHtml(fmtTopic(state.topic))}</strong>` : '');

    if (!total) {
      cardsContainer.innerHTML = `<div class="empty-state">找不到符合條件的法語 · No matching results.<br/><br/><button class="icon-btn primary" id="emptyResetBtn">重設篩選 · Reset Filters</button></div>`;
      loadMoreWrap.style.display = 'none';
      return;
    }

    const slice = filteredItems.slice(0, state.shown);
    cardsContainer.innerHTML = state.view === 'quotes'
      ? slice.map(renderQuoteCard).join('')
      : slice.map(renderTalkCard).join('');

    if (state.shown < total) {
      loadMoreWrap.style.display = 'block';
      const rem = total - state.shown;
      loadMoreBtn.textContent = state.lang === 'en'
        ? `Load More (${rem.toLocaleString()} remaining)`
        : `載入更多 · Load More（還有 ${rem.toLocaleString()} 則）`;
    } else {
      loadMoreWrap.style.display = 'none';
    }
  }

  async function handleTranslateQuote(qid, btnEl, boxEl) {
    const q = DATA.quotes.find(x => String(x.id) === String(qid));
    if (!q || !boxEl) return;
    if (boxEl.style.display === 'block' && TRANS_CACHE.has('q-' + q.id)) {
      boxEl.style.display = 'none';
      if (btnEl) { btnEl.classList.remove('active'); btnEl.textContent = state.lang === 'en' ? '🌐 Translate EN' : '🌐 翻譯英文 · EN'; }
      return;
    }
    boxEl.style.display = 'block';
    if (TRANS_CACHE.has('q-' + q.id)) {
      boxEl.innerHTML = renderEnBox(TRANS_CACHE.get('q-' + q.id), q.text);
      if (btnEl) { btnEl.classList.add('active'); btnEl.textContent = '🌐 隱藏英文'; }
      return;
    }
    boxEl.innerHTML = `<div class="en-trans-header"><span>🌐 正在翻譯成英文 · Translating…</span></div>`;
    if (btnEl) { btnEl.disabled = true; btnEl.textContent = '⏳ 翻譯中…'; }
    try {
      const en = await translateToEnglish(q.text, 'q-' + q.id);
      boxEl.innerHTML = renderEnBox(en, q.text);
      if (btnEl) { btnEl.classList.add('active'); btnEl.textContent = '🌐 隱藏英文'; }
    } catch (err) {
      boxEl.innerHTML = renderEnError(q.text);
      if (btnEl) { btnEl.textContent = '🌐 重試 · Retry'; }
    } finally {
      if (btnEl) btnEl.disabled = false;
    }
  }

  // Video Modal
  function openVideoModal(talkId, vidIdx, quoteId) {
    stopSpeaking();
    const t = TALK_MAP.get(talkId);
    if (!t || !t.videos.length) return;
    const v = t.videos[vidIdx] || t.videos[0];
    videoModalTitle.textContent = v.title;
    ytIframe.src = `https://www.youtube.com/embed/${v.videoId}?rel=0&autoplay=1`;
    modalExternalYt.href = v.url;

    if (t.videos.length > 1) {
      modalPartsGroup.innerHTML = t.videos.map((mv, i) =>
        `<button class="pill${i === vidIdx ? ' active' : ''}" data-switch-talk="${t.id}" data-switch-idx="${i}" data-quote-id="${quoteId || ''}">${mv.part ? 'Part ' + mv.part : '影片 ' + (i+1)}</button>`
      ).join('');
    } else {
      modalPartsGroup.innerHTML = `<span style="font-size:0.9rem;color:var(--text-muted);">📅 ${t.date || t.year} · ${escapeHtml(fmtTalkTitle(t))}</span>`;
    }

    state.activeModalQuoteId = quoteId || null;
    if (quoteId) {
      const q = DATA.quotes.find(x => String(x.id) === String(quoteId));
      if (q) {
        modalQuoteContext.textContent = q.text;
        modalQuoteWrap.style.display = 'block';
        const cached = TRANS_CACHE.get('q-' + q.id);
        if (cached) {
          modalQuoteEn.innerHTML = renderEnBox(cached, q.text);
          modalQuoteEn.style.display = 'block';
          modalTranslateBtn.classList.add('active');
          modalTranslateBtn.textContent = '🌐 隱藏英文';
        } else {
          modalQuoteEn.style.display = 'none';
          modalTranslateBtn.classList.remove('active');
          modalTranslateBtn.textContent = '🌐 翻譯英文 · EN';
        }
      } else {
        modalQuoteWrap.style.display = 'none';
      }
    } else {
      modalQuoteWrap.style.display = 'none';
    }
    videoModal.classList.add('open');
    document.body.style.overflow = 'hidden';
  }

  modalTranslateBtn.addEventListener('click', () => {
    if (state.activeModalQuoteId) handleTranslateQuote(state.activeModalQuoteId, modalTranslateBtn, modalQuoteEn);
  });
  modalSpeakBtn.addEventListener('click', () => {
    if (!state.activeModalQuoteId) return;
    const q = DATA.quotes.find(x => String(x.id) === String(state.activeModalQuoteId));
    if (q) toggleSpeak('modal-' + q.id, q.text, modalSpeakBtn);
  });

  function closeVideoModal() {
    stopSpeaking();
    videoModal.classList.remove('open');
    ytIframe.src = '';
    if (!talkModal.classList.contains('open')) document.body.style.overflow = '';
  }

  // Full Talk Modal
  function openTalkModal(talkId) {
    stopSpeaking();
    const t = TALK_MAP.get(talkId);
    if (!t) return;
    const qs = QUOTES_BY_TALK.get(talkId) || [];
    talkModalTitle.textContent = fmtTalkTitle(t);
    talkModalMeta.textContent = `📅 ${t.date || t.year} · ${qs.length} 則法語 · ${t.videos.length} 部影片`;

    const vidsHtml = t.videos.length
      ? `<div style="margin-bottom:14px;padding-bottom:12px;border-bottom:1.5px solid var(--border);"><div class="yt-group">${renderVideoButtons(t, '')}</div></div>`
      : '';

    const ptsHtml = qs.map(q => {
      const cached = TRANS_CACHE.get('q-' + q.id);
      return `
        <div class="talk-point-item">
          <div class="talk-point-num">
            <span>第 ${q.pointNum} 則 &nbsp; <span class="badge badge-speaker">${escapeHtml(fmtSpeaker(q.speaker))}</span></span>
            <div style="display:flex;gap:6px;flex-wrap:wrap;">
              <button class="action-btn speak-btn" style="min-height:38px;padding:6px 12px;" data-modal-speak="${q.id}">🔊 朗讀</button>
              <button class="action-btn translate-btn${cached ? ' active' : ''}" style="min-height:38px;padding:6px 12px;" data-modal-translate="${q.id}">🌐 ${cached ? '隱藏英文' : '翻譯英文'}</button>
            </div>
          </div>
          <div class="quote-body">${highlightText(q.text, state.query)}</div>
          <div class="en-translation" id="men-${q.id}" style="display:${cached ? 'block' : 'none'};">${cached ? renderEnBox(cached, q.text) : ''}</div>
        </div>
      `;
    }).join('');

    const bottomBack = `<div class="modal-footer-back"><button class="modal-back-btn" data-close-talk-bottom="1">← 返回法語列表 · Back to Quotes</button></div>`;
    talkModalBody.innerHTML = vidsHtml + ptsHtml + bottomBack;
    talkModal.classList.add('open');
    document.body.style.overflow = 'hidden';
  }

  function closeTalkModal() {
    stopSpeaking();
    talkModal.classList.remove('open');
    if (!videoModal.classList.contains('open')) document.body.style.overflow = '';
  }

  // Filter Drawer Toggle
  filterToggleBtn.addEventListener('click', () => {
    const isOpen = filterDrawer.classList.toggle('open');
    filterToggleBtn.classList.toggle('open', isOpen);
    filterToggleBtn.setAttribute('aria-expanded', String(isOpen));
    filterArrow.textContent = isOpen ? '▴' : '▾';
  });

  // Large Text Toggle (persisted)
  const largeTextBtn = document.getElementById('largeTextBtn');
  function applyLargeText(on) {
    document.documentElement.setAttribute('data-large', on ? 'true' : 'false');
    largeTextBtn.classList.toggle('active', on);
    largeTextBtn.textContent = on ? '🔍 標準字 · Normal' : '🔍 大字 · Large';
    try { localStorage.setItem('dharma_large_text', on ? '1' : '0'); } catch(_) {}
  }
  try { if (localStorage.getItem('dharma_large_text') === '1') applyLargeText(true); } catch(_) {}
  largeTextBtn.addEventListener('click', () => applyLargeText(document.documentElement.getAttribute('data-large') !== 'true'));

  // Theme Toggle
  const themeBtn = document.getElementById('themeBtn');
  function applyTheme(dark) {
    document.documentElement.setAttribute('data-theme', dark ? 'dark' : 'light');
    themeBtn.textContent = dark ? '☀️ 日間' : '🌙 夜禪';
    try { localStorage.setItem('dharma_theme', dark ? 'dark' : 'light'); } catch(_) {}
  }
  try { if (localStorage.getItem('dharma_theme') === 'dark') applyTheme(true); } catch(_) {}
  themeBtn.addEventListener('click', () => applyTheme(document.documentElement.getAttribute('data-theme') !== 'dark'));

  // Language Switcher
  document.querySelectorAll('.lang-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      document.querySelectorAll('.lang-btn').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      state.lang = btn.dataset.lang;
      renderStats();
      renderTopics();
      render(false);
    });
  });

  // Search & Filters
  let searchTimer = null;
  searchInput.addEventListener('input', e => {
    clearTimeout(searchTimer);
    searchTimer = setTimeout(() => { state.query = e.target.value; render(true); }, 150);
  });
  clearSearchBtn.addEventListener('click', () => {
    searchInput.value = ''; state.query = ''; render(true); searchInput.focus();
  });
  document.querySelectorAll('.view-tab').forEach(btn => {
    btn.addEventListener('click', () => {
      document.querySelectorAll('.view-tab').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      state.view = btn.dataset.view;
      render(true);
    });
  });
  yearPills.addEventListener('click', e => {
    const btn = e.target.closest('[data-year]');
    if (!btn) return;
    yearPills.querySelectorAll('.pill').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    state.year = btn.dataset.year;
    render(true);
  });
  onlyVideoCheck.addEventListener('change', e => { state.onlyVideo = e.target.checked; render(true); });
  topicsList.addEventListener('click', e => {
    const chip = e.target.closest('[data-topic]');
    if (!chip) return;
    state.topic = state.topic === chip.dataset.topic ? '' : chip.dataset.topic;
    renderTopics();
    render(true);
  });

  function resetAllFilters() {
    state.query = ''; state.year = 'all'; state.topic = ''; state.onlyVideo = false;
    searchInput.value = ''; onlyVideoCheck.checked = false;
    yearPills.querySelectorAll('.pill').forEach(b => b.classList.toggle('active', b.dataset.year === 'all'));
    renderTopics();
    render(true);
  }
  resetFiltersBtn.addEventListener('click', resetAllFilters);
  loadMoreBtn.addEventListener('click', () => { state.shown += state.pageSize; render(false); });

  // Delegated clicks
  document.addEventListener('click', e => {
    if (e.target.id === 'emptyResetBtn') { resetAllFilters(); return; }
    if (e.target.closest('[data-close-talk-bottom]')) { closeTalkModal(); return; }
    const exp = e.target.closest('[data-expand]');
    if (exp) {
      const body = document.getElementById('qb-' + exp.dataset.expand);
      if (body) {
        const clamped = body.classList.toggle('clamped');
        exp.textContent = clamped ? '展開全文 · Read more ▾' : '收合 · Show less ▴';
      }
      return;
    }
    const spk = e.target.closest('[data-speak-quote]');
    if (spk) {
      const q = DATA.quotes.find(x => String(x.id) === String(spk.dataset.speakQuote));
      if (q) toggleSpeak('q-' + q.id, q.text, spk);
      return;
    }
    const mspk = e.target.closest('[data-modal-speak]');
    if (mspk) {
      const q = DATA.quotes.find(x => String(x.id) === String(mspk.dataset.modalSpeak));
      if (q) toggleSpeak('mq-' + q.id, q.text, mspk);
      return;
    }
    const tr = e.target.closest('[data-translate-quote]');
    if (tr) {
      const qid = tr.dataset.translateQuote;
      handleTranslateQuote(qid, tr, document.getElementById('en-' + qid));
      return;
    }
    const mtr = e.target.closest('[data-modal-translate]');
    if (mtr) {
      const qid = mtr.dataset.modalTranslate;
      handleTranslateQuote(qid, mtr, document.getElementById('men-' + qid));
      return;
    }
    const play = e.target.closest('[data-play-talk]');
    if (play) { openVideoModal(play.dataset.playTalk, Number(play.dataset.playIdx), play.dataset.quoteId); return; }
    const sw = e.target.closest('[data-switch-talk]');
    if (sw) { openVideoModal(sw.dataset.switchTalk, Number(sw.dataset.switchIdx), sw.dataset.quoteId); return; }
    const openT = e.target.closest('[data-open-talk]');
    if (openT) { openTalkModal(openT.dataset.openTalk); return; }
    const tag = e.target.closest('.mini-tag[data-topic]');
    if (tag) {
      state.topic = state.topic === tag.dataset.topic ? '' : tag.dataset.topic;
      renderTopics();
      render(true);
      window.scrollTo({ top: 0, behavior: 'smooth' });
      return;
    }
  });

  // 随缘 button
  document.getElementById('randomBtn').addEventListener('click', () => {
    const pool = state.view === 'quotes' && filteredItems.length ? filteredItems : DATA.quotes;
    const pick = pool[Math.floor(Math.random() * pool.length)];
    if (!pick) return;
    const t = TALK_MAP.get(pick.talkId);
    if (t && t.videos.length) openVideoModal(t.id, 0, pick.id);
    else openTalkModal(pick.talkId);
  });

  document.getElementById('closeVideoModal').addEventListener('click', closeVideoModal);
  document.getElementById('closeTalkModal').addEventListener('click', closeTalkModal);
  videoModal.addEventListener('click', e => { if (e.target === videoModal) closeVideoModal(); });
  talkModal.addEventListener('click', e => { if (e.target === talkModal) closeTalkModal(); });
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape') {
      if (videoModal.classList.contains('open')) closeVideoModal();
      else if (talkModal.classList.contains('open')) closeTalkModal();
    }
  });

  const backTopBtn = document.getElementById('backTopBtn');
  window.addEventListener('scroll', () => backTopBtn.classList.toggle('show', window.scrollY > 500), { passive: true });
  backTopBtn.addEventListener('click', () => window.scrollTo({ top: 0, behavior: 'smooth' }));

  render(true);
})();
</script>
</body>
</html>
"""

html_out = HTML_TEMPLATE.replace('__DHARMA_JSON__', json_str)
with open(OUT_HTML, 'w', encoding='utf-8') as f:
    f.write(html_out)

print(f"Generated elder-friendly HTML: {OUT_HTML}")
print(f"File size: {os.path.getsize(OUT_HTML)/1024:.1f} KB ({os.path.getsize(OUT_HTML)/1024/1024:.2f} MB)")
