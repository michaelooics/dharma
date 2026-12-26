import os
import json
from collections import Counter

DATA_JSON = r'C:\Users\ooichins\.gemini\antigravity\brain\ab1e05d1-05a6-450e-94f3-30e0d40d2c05\scratch\dharma_data.json'
OUT_DIR = r'C:\Users\ooichins\.gemini\antigravity\brain\ab1e05d1-05a6-450e-94f3-30e0d40d2c05\scratch\dist'
os.makedirs(OUT_DIR, exist_ok=True)
OUT_HTML = os.path.join(OUT_DIR, 'index.html')

with open(DATA_JSON, 'r', encoding='utf-8') as f:
    data = json.load(f)

# Compute top topics across talks
topic_counter = Counter()
for t in data['talks']:
    for tp in t['topics']:
        if len(tp) >= 2 and len(tp) <= 14:
            topic_counter[tp] += 1
top_topics = [tp for tp, cnt in topic_counter.most_common(28) if cnt >= 4]
data['topTopics'] = top_topics

# Escape </script> inside JSON just in case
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
    --bg-subtle: #F2EBE0;
    --surface: #FFFFFF;
    --surface-hover: #FFFDF9;
    --border: #E6DDD0;
    --border-strong: #D4C7B4;
    --text: #2B231D;
    --text-muted: #6F6154;
    --text-soft: #968779;
    --accent: #9C5427;
    --accent-hover: #7D401B;
    --accent-soft: #F7EAE0;
    --gold: #B8892D;
    --gold-soft: #FBF4E2;
    --yt: #C42B2B;
    --yt-soft: #FDECEC;
    --shadow-sm: 0 1px 3px rgba(43, 35, 29, 0.06);
    --shadow-md: 0 6px 20px rgba(43, 35, 29, 0.08);
    --shadow-lg: 0 18px 48px rgba(25, 18, 12, 0.22);
    --radius: 14px;
    --radius-sm: 8px;
    --font-serif: "Noto Serif TC", "Songti TC", "STSong", "PMingLiU", Georgia, serif;
    --font-sans: "Noto Sans TC", "PingFang TC", "Microsoft JhengHei", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    --quote-size: 1.04rem;
  }

  [data-theme="dark"] {
    --bg: #171412;
    --bg-subtle: #211D19;
    --surface: #241F1B;
    --surface-hover: #2C2621;
    --border: #383029;
    --border-strong: #4B4036;
    --text: #EFE8DE;
    --text-muted: #B6A99A;
    --text-soft: #85786A;
    --accent: #D98B54;
    --accent-hover: #E7A06D;
    --accent-soft: rgba(217, 139, 84, 0.14);
    --gold: #DFB55B;
    --gold-soft: rgba(223, 181, 91, 0.14);
    --yt: #EF5350;
    --yt-soft: rgba(239, 83, 80, 0.15);
    --shadow-sm: 0 1px 3px rgba(0, 0, 0, 0.3);
    --shadow-md: 0 6px 20px rgba(0, 0, 0, 0.35);
    --shadow-lg: 0 20px 56px rgba(0, 0, 0, 0.6);
  }

  * { box-sizing: border-box; }
  html { scroll-behavior: smooth; }
  body {
    margin: 0;
    background: var(--bg);
    color: var(--text);
    font-family: var(--font-sans);
    line-height: 1.65;
    -webkit-font-smoothing: antialiased;
  }

  /* Header */
  .hero {
    background: linear-gradient(180deg, var(--bg-subtle) 0%, var(--bg) 100%);
    border-bottom: 1px solid var(--border);
    padding: 24px 20px 20px;
  }
  .hero-inner {
    max-width: 1120px;
    margin: 0 auto;
  }
  .topbar {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 16px;
    flex-wrap: wrap;
  }
  .brand {
    display: flex;
    align-items: center;
    gap: 14px;
  }
  .brand-mark {
    width: 46px;
    height: 46px;
    border-radius: 12px;
    background: linear-gradient(135deg, var(--accent) 0%, var(--gold) 100%);
    color: #fff;
    display: grid;
    place-items: center;
    font-family: var(--font-serif);
    font-size: 1.45rem;
    font-weight: 700;
    box-shadow: var(--shadow-sm);
    flex-shrink: 0;
  }
  .brand h1 {
    margin: 0;
    font-family: var(--font-serif);
    font-size: clamp(1.35rem, 2.5vw, 1.85rem);
    font-weight: 700;
    letter-spacing: 0.03em;
    line-height: 1.25;
  }
  .brand .sub {
    color: var(--text-muted);
    font-size: 0.88rem;
    margin-top: 2px;
  }
  .top-actions {
    display: flex;
    align-items: center;
    gap: 8px;
    flex-wrap: wrap;
  }
  .icon-btn {
    background: var(--surface);
    color: var(--text);
    border: 1px solid var(--border);
    border-radius: 999px;
    padding: 7px 13px;
    font-size: 0.84rem;
    cursor: pointer;
    display: inline-flex;
    align-items: center;
    gap: 6px;
    transition: all 0.15s ease;
    font-family: inherit;
  }
  .icon-btn:hover {
    border-color: var(--accent);
    color: var(--accent);
    background: var(--surface-hover);
  }
  .icon-btn.primary {
    background: var(--accent);
    color: #fff;
    border-color: var(--accent);
  }
  .icon-btn.primary:hover {
    background: var(--accent-hover);
    color: #fff;
  }

  /* Stats strip */
  .stats-row {
    display: flex;
    gap: 18px;
    flex-wrap: wrap;
    margin-top: 16px;
    font-size: 0.84rem;
    color: var(--text-muted);
  }
  .stat-item strong {
    color: var(--text);
    font-weight: 600;
  }

  /* Sticky Search & Controls */
  .controls-wrap {
    position: sticky;
    top: 0;
    z-index: 30;
    background: color-mix(in srgb, var(--bg) 92%, transparent);
    backdrop-filter: blur(10px);
    border-bottom: 1px solid var(--border);
    padding: 12px 20px;
  }
  .controls {
    max-width: 1120px;
    margin: 0 auto;
    display: flex;
    flex-direction: column;
    gap: 10px;
  }
  .search-row {
    display: flex;
    gap: 10px;
    flex-wrap: wrap;
    align-items: center;
  }
  .search-box {
    flex: 1 1 280px;
    position: relative;
  }
  .search-box input {
    width: 100%;
    padding: 11px 38px 11px 40px;
    border-radius: 999px;
    border: 1px solid var(--border-strong);
    background: var(--surface);
    color: var(--text);
    font-size: 0.95rem;
    font-family: inherit;
    outline: none;
    transition: border-color 0.15s, box-shadow 0.15s;
  }
  .search-box input:focus {
    border-color: var(--accent);
    box-shadow: 0 0 0 3px var(--accent-soft);
  }
  .search-icon {
    position: absolute;
    left: 14px;
    top: 50%;
    transform: translateY(-50%);
    color: var(--text-soft);
    pointer-events: none;
  }
  .clear-btn {
    position: absolute;
    right: 10px;
    top: 50%;
    transform: translateY(-50%);
    background: none;
    border: none;
    color: var(--text-soft);
    cursor: pointer;
    font-size: 1.05rem;
    padding: 4px 6px;
    display: none;
  }
  .clear-btn.show { display: block; }
  .clear-btn:hover { color: var(--text); }

  .view-tabs {
    display: inline-flex;
    background: var(--bg-subtle);
    border: 1px solid var(--border);
    border-radius: 999px;
    padding: 3px;
  }
  .view-tab {
    border: none;
    background: transparent;
    color: var(--text-muted);
    padding: 7px 14px;
    border-radius: 999px;
    font-size: 0.84rem;
    font-weight: 500;
    cursor: pointer;
    font-family: inherit;
    transition: all 0.15s;
  }
  .view-tab.active {
    background: var(--surface);
    color: var(--accent);
    box-shadow: var(--shadow-sm);
    font-weight: 600;
  }

  .filter-row {
    display: flex;
    align-items: center;
    gap: 8px;
    flex-wrap: wrap;
  }
  .pill {
    border: 1px solid var(--border);
    background: var(--surface);
    color: var(--text-muted);
    border-radius: 999px;
    padding: 5px 12px;
    font-size: 0.82rem;
    cursor: pointer;
    font-family: inherit;
    transition: all 0.15s;
    white-space: nowrap;
  }
  .pill:hover {
    border-color: var(--accent);
    color: var(--accent);
  }
  .pill.active {
    background: var(--accent);
    color: #fff;
    border-color: var(--accent);
    font-weight: 500;
  }
  .filter-select {
    border: 1px solid var(--border);
    background: var(--surface);
    color: var(--text);
    border-radius: 999px;
    padding: 5px 12px;
    font-size: 0.82rem;
    font-family: inherit;
    cursor: pointer;
    outline: none;
  }
  .filter-select:focus { border-color: var(--accent); }
  .toggle-label {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    font-size: 0.82rem;
    color: var(--text-muted);
    cursor: pointer;
    user-select: none;
    padding: 4px 10px;
    border-radius: 999px;
    border: 1px solid var(--border);
    background: var(--surface);
  }
  .toggle-label input { accent-color: var(--accent); cursor: pointer; }

  /* Main Container */
  .main {
    max-width: 1120px;
    margin: 0 auto;
    padding: 20px 20px 64px;
  }

  /* Popular Topics */
  .topics-bar {
    margin-bottom: 18px;
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 12px 16px;
  }
  .topics-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 8px;
    font-size: 0.82rem;
    color: var(--text-muted);
    font-weight: 600;
  }
  .topics-list {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
  }
  .topic-chip {
    background: var(--bg-subtle);
    color: var(--text-muted);
    border: 1px solid transparent;
    border-radius: 999px;
    padding: 3px 10px;
    font-size: 0.8rem;
    cursor: pointer;
    transition: all 0.15s;
    font-family: inherit;
  }
  .topic-chip:hover {
    border-color: var(--accent);
    color: var(--accent);
    background: var(--accent-soft);
  }
  .topic-chip.active {
    background: var(--accent);
    color: #fff;
  }

  /* Active filter banner & results bar */
  .results-bar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 10px;
    margin-bottom: 14px;
    font-size: 0.86rem;
    color: var(--text-muted);
  }
  .reset-link {
    background: none;
    border: none;
    color: var(--accent);
    cursor: pointer;
    font-size: 0.84rem;
    text-decoration: underline;
    font-family: inherit;
    padding: 0;
  }

  /* Quote Cards */
  .cards-grid {
    display: flex;
    flex-direction: column;
    gap: 14px;
  }
  .quote-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 18px 20px;
    box-shadow: var(--shadow-sm);
    transition: border-color 0.15s, box-shadow 0.15s;
  }
  .quote-card:hover {
    border-color: var(--border-strong);
    box-shadow: var(--shadow-md);
  }
  .card-meta {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    flex-wrap: wrap;
    margin-bottom: 10px;
    font-size: 0.82rem;
    color: var(--text-muted);
  }
  .meta-left {
    display: flex;
    align-items: center;
    gap: 8px;
    flex-wrap: wrap;
  }
  .badge {
    display: inline-flex;
    align-items: center;
    padding: 2px 9px;
    border-radius: 999px;
    font-size: 0.77rem;
    font-weight: 500;
  }
  .badge-date {
    background: var(--bg-subtle);
    color: var(--text);
    font-variant-numeric: tabular-nums;
  }
  .badge-speaker {
    background: var(--gold-soft);
    color: var(--gold);
  }
  .badge-serial {
    color: var(--text-soft);
    font-size: 0.78rem;
  }
  .talk-link-btn {
    background: none;
    border: none;
    color: var(--accent);
    font-size: 0.82rem;
    cursor: pointer;
    font-family: inherit;
    padding: 2px 6px;
    border-radius: 6px;
    transition: background 0.15s;
  }
  .talk-link-btn:hover {
    background: var(--accent-soft);
  }

  .quote-body {
    font-family: var(--font-serif);
    font-size: var(--quote-size);
    line-height: 1.82;
    color: var(--text);
    white-space: pre-line;
    word-break: break-word;
  }
  .quote-body.clamped {
    display: -webkit-box;
    -webkit-line-clamp: 6;
    -webkit-box-orient: vertical;
    overflow: hidden;
  }
  .expand-btn {
    margin-top: 6px;
    background: none;
    border: none;
    color: var(--accent);
    font-size: 0.83rem;
    font-weight: 500;
    cursor: pointer;
    padding: 2px 0;
    font-family: inherit;
  }
  .expand-btn:hover { text-decoration: underline; }

  mark {
    background: color-mix(in srgb, var(--gold) 32%, transparent);
    color: inherit;
    padding: 0 2px;
    border-radius: 3px;
  }

  .card-topics {
    display: flex;
    flex-wrap: wrap;
    gap: 5px;
    margin-top: 12px;
  }
  .mini-tag {
    font-size: 0.75rem;
    color: var(--text-muted);
    background: var(--bg-subtle);
    border: none;
    border-radius: 6px;
    padding: 2px 8px;
    cursor: pointer;
    font-family: inherit;
    transition: all 0.15s;
  }
  .mini-tag:hover {
    background: var(--accent-soft);
    color: var(--accent);
  }

  .card-footer {
    margin-top: 14px;
    padding-top: 12px;
    border-top: 1px dashed var(--border);
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    flex-wrap: wrap;
  }
  .yt-group {
    display: flex;
    align-items: center;
    gap: 6px;
    flex-wrap: wrap;
  }
  .yt-btn {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: var(--yt-soft);
    color: var(--yt);
    border: 1px solid color-mix(in srgb, var(--yt) 25%, transparent);
    border-radius: 999px;
    padding: 5px 12px;
    font-size: 0.81rem;
    font-weight: 600;
    cursor: pointer;
    text-decoration: none;
    font-family: inherit;
    transition: all 0.15s;
  }
  .yt-btn:hover {
    background: var(--yt);
    color: #fff;
  }
  .yt-ext {
    display: inline-flex;
    align-items: center;
    gap: 4px;
    color: var(--text-muted);
    font-size: 0.8rem;
    text-decoration: none;
    padding: 4px 8px;
    border-radius: 6px;
  }
  .yt-ext:hover {
    color: var(--yt);
    background: var(--bg-subtle);
  }
  .no-video {
    font-size: 0.79rem;
    color: var(--text-soft);
    font-style: italic;
  }
  .card-actions {
    display: flex;
    align-items: center;
    gap: 6px;
  }
  .action-btn {
    background: transparent;
    border: 1px solid var(--border);
    color: var(--text-muted);
    border-radius: 999px;
    padding: 4px 11px;
    font-size: 0.79rem;
    cursor: pointer;
    font-family: inherit;
    transition: all 0.15s;
  }
  .action-btn:hover {
    border-color: var(--accent);
    color: var(--accent);
  }

  /* Talk Directory Card */
  .talk-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 16px 20px;
    box-shadow: var(--shadow-sm);
    transition: all 0.15s;
  }
  .talk-card:hover {
    border-color: var(--accent);
    box-shadow: var(--shadow-md);
  }
  .talk-card-top {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 12px;
    flex-wrap: wrap;
  }
  .talk-title {
    font-family: var(--font-serif);
    font-size: 1.08rem;
    font-weight: 700;
    margin: 4px 0 6px;
    cursor: pointer;
    color: var(--text);
  }
  .talk-title:hover { color: var(--accent); }

  /* Load More */
  .load-more-wrap {
    text-align: center;
    margin-top: 24px;
  }
  .load-more-btn {
    background: var(--surface);
    color: var(--accent);
    border: 1px solid var(--accent);
    border-radius: 999px;
    padding: 10px 28px;
    font-size: 0.92rem;
    font-weight: 600;
    cursor: pointer;
    font-family: inherit;
    transition: all 0.15s;
  }
  .load-more-btn:hover {
    background: var(--accent);
    color: #fff;
  }

  .empty-state {
    text-align: center;
    padding: 56px 20px;
    color: var(--text-muted);
    background: var(--surface);
    border: 1px dashed var(--border-strong);
    border-radius: var(--radius);
  }

  /* Modal (YouTube Player & Full Talk) */
  .modal-backdrop {
    position: fixed;
    inset: 0;
    background: rgba(15, 11, 8, 0.72);
    backdrop-filter: blur(4px);
    z-index: 100;
    display: none;
    align-items: center;
    justify-content: center;
    padding: 16px;
  }
  .modal-backdrop.open { display: flex; }
  .modal {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 16px;
    width: 100%;
    max-width: 880px;
    max-height: 92vh;
    display: flex;
    flex-direction: column;
    box-shadow: var(--shadow-lg);
    overflow: hidden;
  }
  .modal-header {
    padding: 14px 20px;
    border-bottom: 1px solid var(--border);
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
  }
  .modal-title {
    font-family: var(--font-serif);
    font-size: 1.05rem;
    font-weight: 700;
    margin: 0;
  }
  .modal-close {
    background: var(--bg-subtle);
    border: 1px solid var(--border);
    color: var(--text);
    width: 34px;
    height: 34px;
    border-radius: 50%;
    font-size: 1.15rem;
    cursor: pointer;
    display: grid;
    place-items: center;
    flex-shrink: 0;
  }
  .modal-close:hover {
    background: var(--accent);
    color: #fff;
    border-color: var(--accent);
  }
  .modal-body {
    padding: 18px 20px;
    overflow-y: auto;
  }
  .video-container {
    position: relative;
    width: 100%;
    aspect-ratio: 16 / 9;
    background: #000;
    border-radius: 10px;
    overflow: hidden;
  }
  .video-container iframe {
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    border: 0;
  }
  .video-parts {
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 8px;
    margin-top: 12px;
  }
  .video-note {
    font-size: 0.78rem;
    color: var(--text-soft);
    margin-top: 8px;
  }
  .modal-quote-context {
    margin-top: 16px;
    padding: 14px 16px;
    background: var(--bg-subtle);
    border-left: 3px solid var(--accent);
    border-radius: 8px;
    font-family: var(--font-serif);
    font-size: 0.96rem;
    line-height: 1.75;
    white-space: pre-line;
  }

  .talk-point-item {
    padding: 14px 0;
    border-bottom: 1px solid var(--border);
  }
  .talk-point-item:last-child { border-bottom: none; }
  .talk-point-num {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    font-size: 0.8rem;
    font-weight: 600;
    color: var(--accent);
    margin-bottom: 6px;
  }

  /* Toast */
  .toast {
    position: fixed;
    bottom: 24px;
    left: 50%;
    transform: translateX(-50%) translateY(20px);
    background: #2B231D;
    color: #FAF6F0;
    padding: 10px 18px;
    border-radius: 999px;
    font-size: 0.86rem;
    opacity: 0;
    pointer-events: none;
    transition: all 0.2s ease;
    z-index: 200;
    box-shadow: var(--shadow-md);
  }
  .toast.show {
    opacity: 1;
    transform: translateX(-50%) translateY(0);
  }

  @media (max-width: 640px) {
    .hero { padding: 16px 14px; }
    .controls-wrap { padding: 10px 14px; }
    .main { padding: 14px 14px 48px; }
    .quote-card { padding: 14px 15px; }
    .topbar { flex-direction: column; }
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
          <h1>文殊精舍法語庫 · Dharma Quote Library</h1>
          <div class="sub">馬來西亞檳城文殊精舍 2020–2026 佛法開示筆記與影片連結 · Complete Teachings &amp; YouTube Archive</div>
        </div>
      </div>
      <div class="top-actions">
        <button class="icon-btn primary" id="randomBtn" title="隨機閱讀一則法語 / Random Quote">🎲 隨機法語 · Random</button>
        <button class="icon-btn" id="fontDownBtn" title="縮小字體 / Smaller Font">A-</button>
        <button class="icon-btn" id="fontUpBtn" title="放大字體 / Larger Font">A+</button>
        <button class="icon-btn" id="themeBtn" title="切換日夜間模式 / Toggle Theme">🌙 夜禪 · Dark</button>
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
        <input type="text" id="searchInput" placeholder="搜尋法語、經文、主題、日期或關鍵字… / Search quotes, topics, dates, keywords..." autocomplete="off" />
        <button class="clear-btn" id="clearSearchBtn" aria-label="Clear search">✕</button>
      </div>
      <div class="view-tabs" role="tablist">
        <button class="view-tab active" data-view="quotes" role="tab">📜 法語瀏覽 · Quotes</button>
        <button class="view-tab" data-view="talks" role="tab">📚 開示目錄 · Talks</button>
      </div>
    </div>
    <div class="filter-row">
      <div id="yearPills" style="display:flex;gap:6px;flex-wrap:wrap;"></div>
      <select class="filter-select" id="speakerSelect" aria-label="Filter by speaker">
        <option value="all">👤 全部講者 · All Speakers</option>
      </select>
      <label class="toggle-label">
        <input type="checkbox" id="onlyVideoCheck" />
        <span>▶ 僅顯示有影片 · With Video</span>
      </label>
    </div>
  </div>
</div>

<main class="main">
  <section class="topics-bar">
    <div class="topics-header">
      <span>🏷️ 熱門主題 · Popular Topics</span>
      <button class="reset-link" id="toggleTopicsBtn" style="display:none;"></button>
    </div>
    <div class="topics-list" id="topicsList"></div>
  </section>

  <div class="results-bar">
    <div id="resultsCount"></div>
    <button class="reset-link" id="resetFiltersBtn" style="display:none;">重設篩選 · Reset Filters</button>
  </div>

  <div class="cards-grid" id="cardsContainer"></div>

  <div class="load-more-wrap" id="loadMoreWrap" style="display:none;">
    <button class="load-more-btn" id="loadMoreBtn">載入更多 · Load More</button>
  </div>
</main>

<!-- YouTube Video Modal -->
<div class="modal-backdrop" id="videoModal" role="dialog" aria-modal="true">
  <div class="modal">
    <div class="modal-header">
      <h2 class="modal-title" id="videoModalTitle">開示影片 · Dharma Talk Video</h2>
      <button class="modal-close" id="closeVideoModal" aria-label="Close">✕</button>
    </div>
    <div class="modal-body">
      <div class="video-container">
        <iframe id="ytIframe" src="" title="YouTube video player" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe>
      </div>
      <div class="video-parts">
        <div class="yt-group" id="modalPartsGroup"></div>
        <a class="yt-btn" id="modalExternalYt" href="#" target="_blank" rel="noopener noreferrer">↗ 在 YouTube 開啟 · Open on YouTube</a>
      </div>
      <div class="video-note">💡 若瀏覽器限制本機檔案嵌入播放，請點擊右側「在 YouTube 開啟」。 If embedded playback is restricted locally, click "Open on YouTube".</div>
      <div class="modal-quote-context" id="modalQuoteContext" style="display:none;"></div>
    </div>
  </div>
</div>

<!-- Full Talk Notes Modal -->
<div class="modal-backdrop" id="talkModal" role="dialog" aria-modal="true">
  <div class="modal">
    <div class="modal-header">
      <div>
        <h2 class="modal-title" id="talkModalTitle"></h2>
        <div style="font-size:0.8rem;color:var(--text-muted);margin-top:2px;" id="talkModalMeta"></div>
      </div>
      <button class="modal-close" id="closeTalkModal" aria-label="Close">✕</button>
    </div>
    <div class="modal-body" id="talkModalBody"></div>
  </div>
</div>

<div class="toast" id="toast"></div>

<script id="dharma-data" type="application/json">__DHARMA_JSON__</script>
<script>
(function() {
  const DATA = JSON.parse(document.getElementById('dharma-data').textContent);
  const TALK_MAP = new Map(DATA.talks.map(t => [t.id, t]));
  const QUOTES_BY_TALK = new Map();
  for (const q of DATA.quotes) {
    if (!QUOTES_BY_TALK.has(q.talkId)) QUOTES_BY_TALK.set(q.talkId, []);
    QUOTES_BY_TALK.get(q.talkId).push(q);
  }

  // Precompute lowercase searchable string for fast filtering
  for (const t of DATA.talks) {
    t._search = (t.date + ' ' + t.serial + ' ' + t.title + ' ' + t.topics.join(' ') + ' ' + t.videos.map(v => v.title).join(' ')).toLowerCase();
  }
  for (const q of DATA.quotes) {
    const t = TALK_MAP.get(q.talkId);
    q._search = (q.text + ' ' + q.speaker + ' ' + (t ? t._search : '')).toLowerCase();
  }

  // State
  const state = {
    view: 'quotes', // 'quotes' | 'talks'
    query: '',
    year: 'all',
    speaker: 'all',
    topic: '',
    onlyVideo: false,
    pageSize: 30,
    shown: 30,
    fontScale: 1.04,
  };

  // DOM refs
  const statsRow = document.getElementById('statsRow');
  const searchInput = document.getElementById('searchInput');
  const clearSearchBtn = document.getElementById('clearSearchBtn');
  const yearPills = document.getElementById('yearPills');
  const speakerSelect = document.getElementById('speakerSelect');
  const onlyVideoCheck = document.getElementById('onlyVideoCheck');
  const topicsList = document.getElementById('topicsList');
  const resultsCount = document.getElementById('resultsCount');
  const resetFiltersBtn = document.getElementById('resetFiltersBtn');
  const cardsContainer = document.getElementById('cardsContainer');
  const loadMoreWrap = document.getElementById('loadMoreWrap');
  const loadMoreBtn = document.getElementById('loadMoreBtn');
  const toastEl = document.getElementById('toast');

  // Video Modal refs
  const videoModal = document.getElementById('videoModal');
  const videoModalTitle = document.getElementById('videoModalTitle');
  const ytIframe = document.getElementById('ytIframe');
  const modalPartsGroup = document.getElementById('modalPartsGroup');
  const modalExternalYt = document.getElementById('modalExternalYt');
  const modalQuoteContext = document.getElementById('modalQuoteContext');

  // Talk Modal refs
  const talkModal = document.getElementById('talkModal');
  const talkModalTitle = document.getElementById('talkModalTitle');
  const talkModalMeta = document.getElementById('talkModalMeta');
  const talkModalBody = document.getElementById('talkModalBody');

  function showToast(msg) {
    toastEl.textContent = msg;
    toastEl.classList.add('show');
    clearTimeout(showToast._t);
    showToast._t = setTimeout(() => toastEl.classList.remove('show'), 2200);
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

  // Init stats
  statsRow.innerHTML = `
    <span class="stat-item">📜 <strong>${DATA.stats.totalQuotes.toLocaleString()}</strong> 則法語要點 · Teaching Points</span>
    <span class="stat-item">📚 <strong>${DATA.stats.totalTalks}</strong> 場開示 · Talks (2020–2026)</span>
    <span class="stat-item">▶ <strong>${DATA.stats.matchedTalks}</strong> 場已連結 YouTube 影片 · Talks Linked to Video</span>
  `;

  // Init year pills
  const years = ['all', ...Array.from(new Set(DATA.talks.map(t => t.year))).sort((a,b) => b - a)];
  yearPills.innerHTML = years.map(y =>
    `<button class="pill${y === 'all' ? ' active' : ''}" data-year="${y}">${y === 'all' ? '全部年份 · All' : y}</button>`
  ).join('');

  // Init speaker select
  const speakerCounts = {};
  for (const q of DATA.quotes) speakerCounts[q.speaker] = (speakerCounts[q.speaker] || 0) + 1;
  Object.entries(speakerCounts).sort((a,b) => b[1] - a[1]).forEach(([sp, cnt]) => {
    const opt = document.createElement('option');
    opt.value = sp;
    opt.textContent = `${sp} (${cnt})`;
    speakerSelect.appendChild(opt);
  });

  // Init popular topics
  function renderTopics() {
    topicsList.innerHTML = DATA.topTopics.map(tp =>
      `<button class="topic-chip${state.topic === tp ? ' active' : ''}" data-topic="${escapeHtml(tp)}">${escapeHtml(tp)}</button>`
    ).join('');
  }
  renderTopics();

  // Filtering logic
  let filteredItems = [];
  function computeFiltered() {
    const terms = state.query.trim().toLowerCase().split(/\s+/).filter(Boolean);
    if (state.view === 'quotes') {
      filteredItems = DATA.quotes.filter(q => {
        const t = TALK_MAP.get(q.talkId);
        if (state.year !== 'all' && String(t.year) !== String(state.year)) return false;
        if (state.speaker !== 'all' && q.speaker !== state.speaker) return false;
        if (state.onlyVideo && (!t.videos || t.videos.length === 0)) return false;
        if (state.topic && !t.topics.includes(state.topic) && !q.text.includes(state.topic)) return false;
        for (const term of terms) {
          if (!q._search.includes(term)) return false;
        }
        return true;
      });
    } else {
      filteredItems = DATA.talks.filter(t => {
        if (state.year !== 'all' && String(t.year) !== String(state.year)) return false;
        if (state.onlyVideo && (!t.videos || t.videos.length === 0)) return false;
        if (state.topic && !t.topics.includes(state.topic)) return false;
        if (state.speaker !== 'all') {
          const qs = QUOTES_BY_TALK.get(t.id) || [];
          if (!qs.some(q => q.speaker === state.speaker)) return false;
        }
        if (terms.length) {
          const qs = QUOTES_BY_TALK.get(t.id) || [];
          const hay = t._search + ' ' + qs.map(q => q.text.toLowerCase()).join(' ');
          for (const term of terms) {
            if (!hay.includes(term)) return false;
          }
        }
        return true;
      });
    }
  }

  function renderVideoButtons(talk, quoteId) {
    if (!talk.videos || !talk.videos.length) {
      return `<span class="no-video">暫無對應影片 · No linked video</span>`;
    }
    const btns = talk.videos.map((v, idx) => {
      const label = talk.videos.length > 1
        ? (v.part ? `▶ Part ${v.part}` : `▶ 影片 ${idx + 1}`)
        : `▶ 觀看影片 · Watch`;
      return `<button class="yt-btn" data-play-talk="${talk.id}" data-play-idx="${idx}" data-quote-id="${quoteId || ''}" title="${escapeHtml(v.title)}">${label}</button>`;
    }).join('');
    const firstUrl = talk.videos[0].url;
    return `${btns}<a class="yt-ext" href="${firstUrl}" target="_blank" rel="noopener noreferrer" title="Open on YouTube">↗ YouTube</a>`;
  }

  function renderQuoteCard(q) {
    const t = TALK_MAP.get(q.talkId);
    const isLong = q.text.length > 340 || (q.text.match(/\n/g) || []).length > 5;
    const topicsHtml = t.topics.slice(0, 8).map(tp =>
      `<button class="mini-tag" data-topic="${escapeHtml(tp)}">#${escapeHtml(tp)}</button>`
    ).join('');
    return `
      <article class="quote-card" data-qid="${q.id}">
        <div class="card-meta">
          <div class="meta-left">
            <span class="badge badge-date">📅 ${t.date || t.year}</span>
            <span class="badge badge-speaker">${escapeHtml(q.speaker)}</span>
            <span class="badge-serial">${t.serial ? '(' + escapeHtml(t.serial) + ') ' : ''}${escapeHtml(t.title)} · #${q.pointNum}</span>
          </div>
          <button class="talk-link-btn" data-open-talk="${t.id}">📖 完整開示 (${t.pointCount}) · Full Talk</button>
        </div>
        <div class="quote-body${isLong ? ' clamped' : ''}" id="qb-${q.id}">${highlightText(q.text, state.query)}</div>
        ${isLong ? `<button class="expand-btn" data-expand="${q.id}">展開全文 · Read more ▾</button>` : ''}
        ${topicsHtml ? `<div class="card-topics">${topicsHtml}</div>` : ''}
        <div class="card-footer">
          <div class="yt-group">${renderVideoButtons(t, q.id)}</div>
          <div class="card-actions">
            <button class="action-btn" data-copy-quote="${q.id}">📋 複製法語 · Copy</button>
          </div>
        </div>
      </article>
    `;
  }

  function renderTalkCard(t) {
    const topicsHtml = t.topics.slice(0, 14).map(tp =>
      `<button class="mini-tag" data-topic="${escapeHtml(tp)}">#${escapeHtml(tp)}</button>`
    ).join('');
    return `
      <article class="talk-card">
        <div class="talk-card-top">
          <div>
            <div class="meta-left">
              <span class="badge badge-date">📅 ${t.date || t.year}</span>
              ${t.serial ? `<span class="badge-serial">(${escapeHtml(t.serial)})</span>` : ''}
              <span class="badge badge-speaker">${t.pointCount} 則要點 · points</span>
            </div>
            <h3 class="talk-title" data-open-talk="${t.id}">${highlightText(t.title, state.query)}</h3>
          </div>
          <button class="icon-btn" data-open-talk="${t.id}">📖 閱讀筆記 · Read Talk</button>
        </div>
        ${topicsHtml ? `<div class="card-topics">${topicsHtml}</div>` : ''}
        <div class="card-footer">
          <div class="yt-group">${renderVideoButtons(t, '')}</div>
        </div>
      </article>
    `;
  }

  function render(resetShown = true) {
    if (resetShown) state.shown = state.pageSize;
    computeFiltered();

    const hasFilters = state.query || state.year !== 'all' || state.speaker !== 'all' || state.topic || state.onlyVideo;
    resetFiltersBtn.style.display = hasFilters ? 'inline' : 'none';
    clearSearchBtn.classList.toggle('show', Boolean(state.query));

    const total = filteredItems.length;
    const unitZh = state.view === 'quotes' ? '則法語' : '場開示';
    const unitEn = state.view === 'quotes' ? 'teaching points' : 'talks';
    const showing = Math.min(state.shown, total);
    resultsCount.innerHTML = `顯示 <strong>${showing.toLocaleString()}</strong> / <strong>${total.toLocaleString()}</strong> ${unitZh} · Showing <strong>${showing.toLocaleString()}</strong> of <strong>${total.toLocaleString()}</strong> ${unitEn}`
      + (state.topic ? ` &nbsp;|&nbsp; 主題 Topic: <strong>${escapeHtml(state.topic)}</strong>` : '');

    if (!total) {
      cardsContainer.innerHTML = `<div class="empty-state">找不到符合條件的內容 · No matching results.<br/><br/><button class="icon-btn" id="emptyResetBtn">重設篩選 · Reset Filters</button></div>`;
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
      loadMoreBtn.textContent = `載入更多 · Load More (${rem.toLocaleString()} remaining)`;
    } else {
      loadMoreWrap.style.display = 'none';
    }
  }

  // Open YouTube Modal
  function openVideoModal(talkId, vidIdx, quoteId) {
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
      modalPartsGroup.innerHTML = `<span style="font-size:0.82rem;color:var(--text-muted);">📅 ${t.date || t.year} · ${escapeHtml(t.title)}</span>`;
    }

    if (quoteId) {
      const q = DATA.quotes.find(x => String(x.id) === String(quoteId));
      if (q) {
        modalQuoteContext.textContent = q.text;
        modalQuoteContext.style.display = 'block';
      } else {
        modalQuoteContext.style.display = 'none';
      }
    } else {
      modalQuoteContext.style.display = 'none';
    }
    videoModal.classList.add('open');
    document.body.style.overflow = 'hidden';
  }

  function closeVideoModal() {
    videoModal.classList.remove('open');
    ytIframe.src = '';
    if (!talkModal.classList.contains('open')) document.body.style.overflow = '';
  }

  // Open Full Talk Modal
  function openTalkModal(talkId) {
    const t = TALK_MAP.get(talkId);
    if (!t) return;
    const qs = QUOTES_BY_TALK.get(talkId) || [];
    talkModalTitle.textContent = `${t.serial ? '(' + t.serial + ') ' : ''}${t.title}`;
    talkModalMeta.textContent = `📅 ${t.date || t.year} · ${qs.length} 則法語要點 · ${t.videos.length} 部對應影片`;

    const vidsHtml = t.videos.length
      ? `<div style="margin-bottom:14px;padding-bottom:12px;border-bottom:1px solid var(--border);"><div class="yt-group">${renderVideoButtons(t, '')}</div></div>`
      : '';

    const topicsHtml = t.topics.length
      ? `<div class="card-topics" style="margin-top:0;margin-bottom:14px;">${t.topics.map(tp => `<span class="mini-tag" style="cursor:default;">#${escapeHtml(tp)}</span>`).join('')}</div>`
      : '';

    const ptsHtml = qs.map(q => `
      <div class="talk-point-item">
        <div class="talk-point-num">
          <span>#${q.pointNum}</span>
          <span class="badge badge-speaker">${escapeHtml(q.speaker)}</span>
        </div>
        <div class="quote-body">${highlightText(q.text, state.query)}</div>
      </div>
    `).join('');

    talkModalBody.innerHTML = vidsHtml + topicsHtml + ptsHtml;
    talkModal.classList.add('open');
    document.body.style.overflow = 'hidden';
  }

  function closeTalkModal() {
    talkModal.classList.remove('open');
    if (!videoModal.classList.contains('open')) document.body.style.overflow = '';
  }

  // Event Listeners
  let searchTimer = null;
  searchInput.addEventListener('input', e => {
    clearTimeout(searchTimer);
    searchTimer = setTimeout(() => {
      state.query = e.target.value;
      render(true);
    }, 140);
  });

  clearSearchBtn.addEventListener('click', () => {
    searchInput.value = '';
    state.query = '';
    render(true);
    searchInput.focus();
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

  speakerSelect.addEventListener('change', e => {
    state.speaker = e.target.value;
    render(true);
  });

  onlyVideoCheck.addEventListener('change', e => {
    state.onlyVideo = e.target.checked;
    render(true);
  });

  topicsList.addEventListener('click', e => {
    const chip = e.target.closest('[data-topic]');
    if (!chip) return;
    const tp = chip.dataset.topic;
    state.topic = state.topic === tp ? '' : tp;
    renderTopics();
    render(true);
  });

  function resetAllFilters() {
    state.query = '';
    state.year = 'all';
    state.speaker = 'all';
    state.topic = '';
    state.onlyVideo = false;
    searchInput.value = '';
    speakerSelect.value = 'all';
    onlyVideoCheck.checked = false;
    yearPills.querySelectorAll('.pill').forEach(b => b.classList.toggle('active', b.dataset.year === 'all'));
    renderTopics();
    render(true);
  }
  resetFiltersBtn.addEventListener('click', resetAllFilters);

  loadMoreBtn.addEventListener('click', () => {
    state.shown += state.pageSize;
    render(false);
  });

  // Delegated card clicks
  document.addEventListener('click', e => {
    if (e.target.id === 'emptyResetBtn') {
      resetAllFilters();
      return;
    }
    const exp = e.target.closest('[data-expand]');
    if (exp) {
      const qid = exp.dataset.expand;
      const body = document.getElementById('qb-' + qid);
      if (body) {
        const clamped = body.classList.toggle('clamped');
        exp.textContent = clamped ? '展開全文 · Read more ▾' : '收合 · Show less ▴';
      }
      return;
    }
    const play = e.target.closest('[data-play-talk]');
    if (play) {
      openVideoModal(play.dataset.playTalk, Number(play.dataset.playIdx), play.dataset.quoteId);
      return;
    }
    const sw = e.target.closest('[data-switch-talk]');
    if (sw) {
      openVideoModal(sw.dataset.switchTalk, Number(sw.dataset.switchIdx), sw.dataset.quoteId);
      return;
    }
    const openT = e.target.closest('[data-open-talk]');
    if (openT) {
      openTalkModal(openT.dataset.openTalk);
      return;
    }
    const tag = e.target.closest('.mini-tag[data-topic]');
    if (tag) {
      state.topic = state.topic === tag.dataset.topic ? '' : tag.dataset.topic;
      renderTopics();
      render(true);
      window.scrollTo({ top: 0, behavior: 'smooth' });
      return;
    }
    const copyBtn = e.target.closest('[data-copy-quote]');
    if (copyBtn) {
      const q = DATA.quotes.find(x => String(x.id) === String(copyBtn.dataset.copyQuote));
      if (q) {
        const t = TALK_MAP.get(q.talkId);
        const ytLine = t.videos.length ? `\n🎥 YouTube: ${t.videos[0].url}` : '';
        const text = `${q.text}\n\n— ${q.speaker} | ${t.date || t.year} ${t.title}${ytLine}`;
        navigator.clipboard.writeText(text).then(() => {
          showToast('已複製法語與影片連結 · Copied quote & link');
        }).catch(() => {
          showToast('複製失敗 · Copy failed');
        });
      }
      return;
    }
  });

  // Random Quote
  document.getElementById('randomBtn').addEventListener('click', () => {
    const pool = state.view === 'quotes' && filteredItems.length ? filteredItems : DATA.quotes;
    const pick = pool[Math.floor(Math.random() * pool.length)];
    if (!pick) return;
    // Switch to quotes view and show the picked quote at top via talk modal or highlight
    const t = TALK_MAP.get(pick.talkId);
    if (t && t.videos.length) {
      openVideoModal(t.id, 0, pick.id);
    } else {
      openTalkModal(pick.talkId);
    }
  });

  // Font size controls
  document.getElementById('fontUpBtn').addEventListener('click', () => {
    state.fontScale = Math.min(1.45, +(state.fontScale + 0.08).toFixed(2));
    document.documentElement.style.setProperty('--quote-size', state.fontScale + 'rem');
  });
  document.getElementById('fontDownBtn').addEventListener('click', () => {
    state.fontScale = Math.max(0.86, +(state.fontScale - 0.08).toFixed(2));
    document.documentElement.style.setProperty('--quote-size', state.fontScale + 'rem');
  });

  // Theme toggle
  const themeBtn = document.getElementById('themeBtn');
  function applyTheme(dark) {
    document.documentElement.setAttribute('data-theme', dark ? 'dark' : 'light');
    themeBtn.textContent = dark ? '☀️ 宣紙 · Light' : '🌙 夜禪 · Dark';
    try { localStorage.setItem('dharma_theme', dark ? 'dark' : 'light'); } catch(_) {}
  }
  try {
    if (localStorage.getItem('dharma_theme') === 'dark') applyTheme(true);
  } catch(_) {}
  themeBtn.addEventListener('click', () => {
    applyTheme(document.documentElement.getAttribute('data-theme') !== 'dark');
  });

  // Modal close handlers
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

  // Initial render
  render(true);
})();
</script>
</body>
</html>
"""

html_out = HTML_TEMPLATE.replace('__DHARMA_JSON__', json_str)
with open(OUT_HTML, 'w', encoding='utf-8') as f:
    f.write(html_out)

print(f"Generated self-contained HTML: {OUT_HTML}")
print(f"File size: {os.path.getsize(OUT_HTML)/1024:.1f} KB ({os.path.getsize(OUT_HTML)/1024/1024:.2f} MB)")
