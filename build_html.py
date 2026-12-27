import os
import re
import csv
import json
import ctypes
from collections import Counter

SRC = r'C:\Users\ooichins\.gemini\antigravity\brain\ab1e05d1-05a6-450e-94f3-30e0d40d2c05\scratch\sources'
CSV_PATH = os.path.join(SRC, 'youtube-playlist-links-PL4KyGGft3BUdtWhJBLBCiX4Yn-z5iYs4A-2026-12-26.csv')
DATA_JSON = r'C:\Users\ooichins\.gemini\antigravity\brain\ab1e05d1-05a6-450e-94f3-30e0d40d2c05\scratch\dharma_data.json'
OUT_DIR = r'C:\Users\ooichins\.gemini\antigravity\brain\ab1e05d1-05a6-450e-94f3-30e0d40d2c05\scratch\dist'
os.makedirs(OUT_DIR, exist_ok=True)
OUT_HTML = os.path.join(OUT_DIR, 'index.html')

with open(DATA_JSON, 'r', encoding='utf-8') as f:
    data = json.load(f)

# Map videoId -> list of linked talkIds
vid_to_talks = {}
for t in data['talks']:
    for v in (t.get('videos') or []):
        vid_to_talks.setdefault(v['videoId'], []).append(t['id'])

# Load ALL 873 valid videos from CSV with normalized date, year, and used status
all_videos = []
seen_vids = set()
with open(CSV_PATH, 'r', encoding='utf-8-sig') as f:
    for row in csv.DictReader(f):
        title = (row.get('title') or '').strip()
        if not title or title in ('Private video', 'Deleted video'):
            continue
        url = (row.get('videoUrl') or '').strip()
        m_vid = re.search(r'[?&]v=([A-Za-z0-9_-]{11})', url)
        vid = m_vid.group(1) if m_vid else (row.get('videoId') or '').lstrip("'").strip()
        if not vid or vid in seen_vids:
            continue
        seen_vids.add(vid)

        # Extract date from title or fallback to publishedAt
        date_str = None
        m_d = re.search(r'(20[12]\d)(0[1-9]|1[0-2])(0[1-9]|[12]\d|3[01])', title)
        if m_d:
            date_str = f"{m_d.group(1)}-{m_d.group(2)}-{m_d.group(3)}"
        else:
            m_d6 = re.search(r'(?<!\d)(2[0-6])(0[1-9]|1[0-2])(0[1-9]|[12]\d|3[01])(?!\d)', title)
            if m_d6:
                date_str = f"20{m_d6.group(1)}-{m_d6.group(2)}-{m_d6.group(3)}"
            else:
                m_d2 = re.search(r'(\d{1,2})/(\d{1,2})/(20[12]\d)', title)
                if m_d2:
                    date_str = f"{m_d2.group(3)}-{int(m_d2.group(2)):02d}-{int(m_d2.group(1)):02d}"
                else:
                    m_en = re.search(r'(\d{1,2})\s+(Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|Sep(?:tember)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)\s+(20[12]\d)', title, re.I)
                    if m_en:
                        mon_map = {'jan':1,'feb':2,'mar':3,'apr':4,'may':5,'jun':6,'jul':7,'aug':8,'sep':9,'oct':10,'nov':11,'dec':12}
                        mo = mon_map[m_en.group(2)[:3].lower()]
                        date_str = f"{m_en.group(3)}-{mo:02d}-{int(m_en.group(1)):02d}"

        pub = (row.get('publishedAt') or '')[:10]
        final_date = date_str or pub or ''
        yr = int(final_date[:4]) if len(final_date) >= 4 and final_date[:4].isdigit() else 0
        linked_ids = vid_to_talks.get(vid, [])
        all_videos.append({
            'videoId': vid,
            'title': title,
            'url': f'https://www.youtube.com/watch?v={vid}',
            'date': final_date,
            'year': yr,
            'used': len(linked_ids) > 0,
            'talkId': linked_ids[0] if linked_ids else '',
        })

# Sort all_videos newest date first
all_videos.sort(key=lambda v: (v['date'] or '0000-00-00', v['title']), reverse=True)
data['allVideos'] = all_videos
data['stats']['totalVideos'] = len(all_videos)
data['stats']['usedVideos'] = sum(1 for v in all_videos if v['used'])
data['stats']['unusedVideos'] = sum(1 for v in all_videos if not v['used'])

with open(DATA_JSON, 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False)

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
    --ok: #1D6F42;
    --ok-soft: #E6F4EC;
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
    --ok: #5FD392;
    --ok-soft: rgba(95, 211, 146, 0.15);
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
    display: flex; align-items: center; justify-content: space-between;
    gap: 12px; flex-wrap: wrap;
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

  .top-actions {
    display: flex; align-items: center; gap: 7px;
    flex-wrap: nowrap; overflow-x: auto; scrollbar-width: none;
    -webkit-overflow-scrolling: touch;
  }
  .top-actions::-webkit-scrollbar { display: none; }
  .top-actions > * { flex-shrink: 0; }
  .font-stepper {
    display: inline-flex; align-items: center;
    background: var(--bg-subtle); border: 1.5px solid var(--border-strong);
    border-radius: 999px; padding: 2px;
  }
  .font-step-btn {
    border: none; background: transparent; color: var(--text);
    width: 34px; height: 34px; border-radius: 50%;
    font-weight: 700; cursor: pointer;
    display: grid; place-items: center; font-family: var(--font-serif);
    transition: background 0.15s, color 0.15s;
  }
  .font-step-btn.small-a { font-size: 0.82rem; font-weight: 600; }
  .font-step-btn.big-a { font-size: 1.28rem; font-weight: 800; }
  .font-step-btn:hover { background: var(--surface); color: var(--accent); }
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

  /* Sticky Controls */
  .controls-wrap {
    position: sticky; top: 0; z-index: 30;
    background: color-mix(in srgb, var(--bg) 95%, transparent);
    backdrop-filter: blur(10px);
    border-bottom: 1px solid var(--border);
    padding: 10px 20px;
  }
  .controls { max-width: 980px; margin: 0 auto; display: flex; flex-direction: column; gap: 10px; }
  .search-row { display: flex; gap: 8px; flex-wrap: nowrap; align-items: center; width: 100%; }
  .search-box { flex: 1 1 0; min-width: 0; position: relative; }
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

  /* Prominent, Distinctly Color-Coded Main Navigation Tabs */
  .view-tabs {
    width: 100%;
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 10px;
    background: transparent;
    border: none;
    padding: 0;
  }
  .view-tab {
    border: 2px solid var(--border-strong);
    background: var(--surface);
    color: var(--text);
    padding: 11px 14px;
    min-height: 54px;
    border-radius: 14px;
    font-size: 1rem;
    font-weight: 700;
    cursor: pointer;
    font-family: inherit;
    transition: all 0.18s ease;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
    flex-wrap: wrap;
    box-shadow: var(--shadow-sm);
    letter-spacing: 0.01em;
  }
  .view-tab:hover { transform: translateY(-1px); }
  .view-tab .tab-count {
    font-size: 0.8rem;
    font-weight: 700;
    padding: 2px 8px;
    border-radius: 999px;
    font-variant-numeric: tabular-nums;
  }

  /* Tab 1: Quotes — Warm Saffron Gold */
  .view-tab[data-view="quotes"] {
    border-color: #D4842A;
    background: #FFF6E8;
    color: #8A430D;
  }
  .view-tab[data-view="quotes"] .tab-count { background: #F4DEC0; color: #7A3908; }
  [data-theme="dark"] .view-tab[data-view="quotes"] {
    border-color: #D98A36;
    background: rgba(217, 138, 54, 0.16);
    color: #FFCA80;
  }
  [data-theme="dark"] .view-tab[data-view="quotes"] .tab-count { background: rgba(255, 202, 128, 0.2); color: #FFE0B2; }
  .view-tab[data-view="quotes"].active {
    background: linear-gradient(135deg, #C45D16 0%, #E39524 100%);
    color: #FFFFFF;
    border-color: #FFD27D;
    box-shadow: 0 5px 18px rgba(212, 132, 42, 0.45);
  }
  .view-tab[data-view="quotes"].active .tab-count { background: rgba(255, 255, 255, 0.26); color: #FFFFFF; }

  /* Tab 2: Talks — Jade Emerald Teal */
  .view-tab[data-view="talks"] {
    border-color: #218B74;
    background: #EAF8F4;
    color: #105C4C;
  }
  .view-tab[data-view="talks"] .tab-count { background: #C7EBE1; color: #0D4D3F; }
  [data-theme="dark"] .view-tab[data-view="talks"] {
    border-color: #34B598;
    background: rgba(52, 181, 152, 0.16);
    color: #7CEAD0;
  }
  [data-theme="dark"] .view-tab[data-view="talks"] .tab-count { background: rgba(124, 234, 208, 0.2); color: #B8F5E6; }
  .view-tab[data-view="talks"].active {
    background: linear-gradient(135deg, #136F5C 0%, #26A68B 100%);
    color: #FFFFFF;
    border-color: #7EE8D0;
    box-shadow: 0 5px 18px rgba(33, 139, 116, 0.45);
  }
  .view-tab[data-view="talks"].active .tab-count { background: rgba(255, 255, 255, 0.26); color: #FFFFFF; }

  /* Tab 3: Videos — Vibrant Crimson Red */
  .view-tab[data-view="videos"] {
    border-color: #D13434;
    background: #FDEEEE;
    color: #991B1B;
  }
  .view-tab[data-view="videos"] .tab-count { background: #F8D0D0; color: #8A1616; }
  [data-theme="dark"] .view-tab[data-view="videos"] {
    border-color: #F05454;
    background: rgba(240, 84, 84, 0.16);
    color: #FFA3A3;
  }
  [data-theme="dark"] .view-tab[data-view="videos"] .tab-count { background: rgba(255, 163, 163, 0.2); color: #FFD1D1; }
  .view-tab[data-view="videos"].active {
    background: linear-gradient(135deg, #B81D1D 0%, #E04338 100%);
    color: #FFFFFF;
    border-color: #FF9E9E;
    box-shadow: 0 5px 18px rgba(209, 52, 52, 0.45);
  }
  .view-tab[data-view="videos"].active .tab-count { background: rgba(255, 255, 255, 0.26); color: #FFFFFF; }

  .filter-toggle-btn {
    background: var(--surface); color: var(--text);
    border: 1.5px solid var(--border-strong); border-radius: 999px;
    padding: 8px 14px; min-height: 44px; font-size: 0.9rem; font-weight: 600;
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
    display: none; background: var(--surface);
    border: 1.5px solid var(--border); border-radius: var(--radius);
    padding: 14px 16px; box-shadow: var(--shadow-sm);
    flex-direction: column; gap: 12px;
  }
  .filter-drawer.open { display: flex; }
  .drawer-section-label { font-size: 0.88rem; font-weight: 700; color: var(--text-muted); margin-bottom: 6px; }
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

  /* Video Library Sub-Toolbar */
  .video-toolbar {
    display: none;
    background: var(--surface);
    border: 1.5px solid var(--border);
    border-radius: var(--radius);
    padding: 12px 16px;
    margin-bottom: 14px;
    flex-direction: column;
    gap: 10px;
  }
  .video-toolbar.show { display: flex; }
  .vtool-row { display: flex; align-items: center; justify-content: space-between; gap: 8px; flex-wrap: wrap; }
  .vtool-group { display: flex; align-items: center; gap: 6px; flex-wrap: wrap; }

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

  /* Year Accordion (used in Talks Episodes & Videos By Year) */
  .year-accordion {
    background: var(--surface);
    border: 1.5px solid var(--border);
    border-radius: var(--radius);
    overflow: hidden;
    box-shadow: var(--shadow-sm);
  }
  .year-acc-header {
    width: 100%;
    background: var(--bg-subtle);
    border: none;
    padding: 15px 18px;
    min-height: 56px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    cursor: pointer;
    font-family: inherit;
    color: var(--text);
    text-align: left;
    transition: background 0.15s;
  }
  .year-acc-header:hover { background: var(--accent-soft); }
  .year-acc-title {
    font-family: var(--font-serif);
    font-size: 1.2rem;
    font-weight: 700;
    display: flex;
    align-items: center;
    gap: 10px;
    flex-wrap: wrap;
  }
  .year-acc-counts { font-family: var(--font-sans); font-size: 0.88rem; font-weight: 600; color: var(--text-muted); }
  .year-acc-arrow { font-size: 1.15rem; color: var(--accent); font-weight: 700; flex-shrink: 0; }
  .year-acc-body { display: none; border-top: 1.5px solid var(--border); }
  .year-accordion.open .year-acc-body { display: block; }

  /* Episode list row inside Year Accordion */
  .episode-row {
    padding: 14px 18px;
    border-bottom: 1px solid var(--border);
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    flex-wrap: wrap;
    cursor: pointer;
    transition: background 0.12s;
  }
  .episode-row:last-child { border-bottom: none; }
  .episode-row:hover { background: var(--surface-hover); }
  .episode-main { flex: 1 1 260px; }
  .episode-date-line { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; margin-bottom: 4px; }
  .episode-title { font-family: var(--font-serif); font-size: 1.06rem; font-weight: 700; color: var(--text); }
  .episode-sub { font-size: 0.86rem; color: var(--text-muted); margin-top: 2px; }
  .episode-actions { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }

  /* Video Library Item Row */
  .video-row {
    padding: 14px 18px;
    border-bottom: 1px solid var(--border);
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    flex-wrap: wrap;
    background: var(--surface);
  }
  .video-row:last-child { border-bottom: none; }
  .video-row-card {
    background: var(--surface);
    border: 1.5px solid var(--border);
    border-radius: 14px;
    padding: 14px 18px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    flex-wrap: wrap;
    box-shadow: var(--shadow-sm);
  }
  .badge-used { background: var(--ok-soft); color: var(--ok); border: 1px solid color-mix(in srgb, var(--ok) 30%, transparent); }
  .badge-unused { background: var(--bg-subtle); color: var(--text-muted); border: 1px solid var(--border); }

  /* Date-Grouped Quotes Card */
  .date-group-card {
    background: var(--surface);
    border: 1.5px solid var(--border);
    border-radius: var(--radius);
    overflow: hidden;
    box-shadow: var(--shadow-sm);
  }
  .date-group-header {
    background: var(--bg-subtle);
    padding: 14px 18px;
    border-bottom: 1.5px solid var(--border);
    display: flex;
    flex-direction: column;
    gap: 10px;
  }
  .date-group-top {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    flex-wrap: wrap;
  }
  .date-group-title {
    font-family: var(--font-serif);
    font-size: 1.15rem;
    font-weight: 700;
    color: var(--text);
  }
  .date-group-item {
    padding: 16px 20px;
    border-bottom: 1px dashed var(--border);
  }
  .date-group-item:last-child { border-bottom: none; }
  .date-group-item-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    flex-wrap: wrap;
    margin-bottom: 8px;
  }
  .date-group-item-actions {
    display: flex;
    align-items: center;
    gap: 6px;
    flex-wrap: wrap;
    margin-top: 10px;
  }

  /* Quote Cards */
  .cards-grid { display: flex; flex-direction: column; gap: 14px; }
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
    border-radius: 999px; font-size: 0.86rem; font-weight: 600;
  }
  .badge-date { background: var(--bg-subtle); color: var(--text); font-variant-numeric: tabular-nums; }
  .badge-speaker { background: var(--gold-soft); color: var(--gold); }
  .badge-serial { color: var(--text-muted); font-size: 0.9rem; font-weight: 500; }

  .quote-body {
    font-family: var(--font-serif); font-size: var(--quote-size);
    line-height: 1.92; color: var(--text); white-space: pre-line; word-break: break-word;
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

  .en-translation {
    margin-top: 14px; padding: 14px 16px;
    background: var(--en-bg); border: 1.5px solid var(--en-border);
    border-left: 4px solid var(--en-accent); border-radius: 10px;
    font-family: var(--font-sans); font-size: calc(var(--quote-size) * 0.88);
    line-height: 1.78; color: var(--text); white-space: pre-line;
  }
  .en-trans-header {
    display: flex; align-items: center; justify-content: space-between;
    font-size: 0.82rem; font-weight: 700; color: var(--en-accent); margin-bottom: 6px;
  }

  mark { background: color-mix(in srgb, var(--gold) 36%, transparent); color: inherit; padding: 0 3px; border-radius: 3px; }

  .card-topics { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 14px; }
  .mini-tag {
    font-size: 0.86rem; font-weight: 500; color: var(--text-muted);
    background: var(--bg-subtle); border: 1px solid var(--border);
    border-radius: 8px; padding: 4px 11px; cursor: pointer; font-family: inherit; transition: all 0.15s;
  }
  .mini-tag:hover { background: var(--accent-soft); color: var(--accent); border-color: var(--accent); }

  .card-footer {
    margin-top: 16px; padding-top: 14px; border-top: 1.5px dashed var(--border);
    display: flex; flex-direction: column; gap: 10px;
  }
  .yt-group { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
  .yt-btn {
    display: inline-flex; align-items: center; justify-content: center; gap: 7px;
    background: var(--yt); color: #fff; border: 1.5px solid var(--yt); border-radius: 12px;
    padding: 10px 18px; min-height: 46px; font-size: 0.96rem; font-weight: 700;
    cursor: pointer; text-decoration: none; font-family: inherit; transition: all 0.15s;
    box-shadow: var(--shadow-sm);
  }
  .yt-btn:hover { filter: brightness(0.92); }
  .yt-btn.part-btn { background: var(--yt-soft); color: var(--yt); }
  .yt-btn.part-btn:hover { background: var(--yt); color: #fff; }
  .yt-btn.compact { min-height: 40px; padding: 7px 14px; font-size: 0.88rem; }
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
  .action-btn.compact { min-height: 40px; padding: 7px 13px; font-size: 0.88rem; }
  .action-btn.speak-btn.speaking { background: var(--gold); color: #fff; border-color: var(--gold); }
  .action-btn.translate-btn { border-color: var(--en-border); color: var(--en-accent); background: var(--en-bg); }
  .action-btn.translate-btn:hover, .action-btn.translate-btn.active { background: var(--en-accent); color: #fff; border-color: var(--en-accent); }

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
    background: var(--surface); border: 1.5px dashed var(--border-strong); border-radius: var(--radius); font-size: 1rem;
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
    display: flex; align-items: center; gap: 12px; background: var(--bg-subtle);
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

  .video-container { position: relative; width: 100%; aspect-ratio: 16 / 9; background: #000; border-radius: 10px; overflow: hidden; }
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
  .modal-footer-back { margin-top: 20px; padding-top: 14px; border-top: 1.5px solid var(--border); text-align: center; }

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
    .top-actions { width: 100%; gap: 5px; }
    .top-actions .icon-btn { padding: 6px 10px; min-height: 36px; font-size: 0.84rem; }
    .lang-btn { padding: 4px 8px; min-height: 32px; font-size: 0.8rem; }
    .font-step-btn { width: 30px; height: 30px; }
    .font-step-btn.small-a { font-size: 0.78rem; }
    .font-step-btn.big-a { font-size: 1.18rem; }
    .stats-row { margin-top: 10px; gap: 6px 12px; font-size: 0.85rem; }

    .controls-wrap { padding: 8px 12px; }
    .controls { gap: 8px; }
    .search-row { flex-wrap: nowrap; gap: 6px; }
    .search-box { flex: 1 1 0; min-width: 0; }
    .search-box input { font-size: 16px; min-height: 44px; padding: 9px 34px 9px 34px; }
    .view-tabs { gap: 7px; }
    .view-tab {
      flex-direction: column;
      gap: 3px;
      padding: 9px 6px;
      min-height: 58px;
      font-size: 0.88rem;
      line-height: 1.25;
      border-radius: 12px;
    }
    .view-tab .tab-count { font-size: 0.74rem; padding: 1px 7px; }
    .filter-toggle-btn { flex: 0 0 auto; white-space: nowrap; padding: 8px 11px; min-height: 44px; font-size: 0.84rem; }

    .year-pills { flex-wrap: nowrap; overflow-x: auto; -webkit-overflow-scrolling: touch; scrollbar-width: none; padding-bottom: 2px; }
    .year-pills::-webkit-scrollbar { display: none; }

    .main { padding: 12px 12px 64px; }
    .quote-card { padding: 16px 14px; border-radius: 14px; }
    .episode-row, .video-row, .video-row-card { padding: 13px 13px; }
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
        <div class="lang-switch" role="group" aria-label="Traditional or Simplified Chinese">
          <button class="lang-btn active" data-script="zh-Hant">繁體</button>
          <button class="lang-btn" data-script="zh-Hans">简体</button>
        </div>
        <button class="icon-btn primary" id="randomBtn" title="隨緣閱讀一則語錄">🪷 随缘</button>
        <div class="font-stepper" role="group" aria-label="Adjust font size">
          <button class="font-step-btn small-a" id="fontMinusBtn" title="縮小全部字體 / Smaller Font">A</button>
          <button class="font-step-btn big-a" id="fontPlusBtn" title="放大全部字體 / Larger Font">A</button>
        </div>
        <button class="icon-btn" id="themeBtn" title="切換日夜間模式 / Toggle Theme">🌙 夜禪</button>
      </div>
    </div>
  </div>
</header>

<div class="controls-wrap">
  <div class="controls">
    <div class="view-tabs" role="tablist">
      <button class="view-tab active" data-view="talks" role="tab">
        <span>📚 年份開示 · Talks</span>
        <span class="tab-count" id="tabCountTalks"></span>
      </button>
      <button class="view-tab" data-view="videos" role="tab">
        <span>🎥 影片庫 · Videos</span>
        <span class="tab-count" id="tabCountVideos"></span>
      </button>
      <button class="view-tab" data-view="quotes" role="tab">
        <span>📜 語錄 · Quotes</span>
        <span class="tab-count" id="tabCountQuotes"></span>
      </button>
    </div>
    <div class="search-row">
      <div class="search-box">
        <span class="search-icon">🔍</span>
        <input type="text" id="searchInput" placeholder="搜尋法語、開示或影片 (如 金剛經 / 大黑天 / Zoom)…" autocomplete="off" />
        <button class="clear-btn" id="clearSearchBtn" aria-label="Clear search">✕</button>
      </div>
      <button class="filter-toggle-btn" id="filterToggleBtn" aria-expanded="false">
        <span>🏷️ 主題篩選 · Topics</span>
        <span class="filter-badge" id="filterBadge" style="display:none;">0</span>
        <span id="filterArrow">▾</span>
      </button>
    </div>

    <!-- Always-visible Year Filter Row (easy 1-tap access) -->
    <div id="yearPills" class="year-pills" aria-label="Filter by year"></div>

    <!-- Collapsible Topic / Video Filter Drawer -->
    <div class="filter-drawer" id="filterDrawer">
      <div id="onlyVideoRow">
        <label class="toggle-label">
          <input type="checkbox" id="onlyVideoCheck" />
          <span id="onlyVideoLabel">▶ 僅顯示有 YouTube 影片 · With Video Only</span>
        </label>
      </div>
      <div id="topicsRow">
        <div class="drawer-section-label" id="topicsLabel">🏷️ 熱門主題 · Popular Topics</div>
        <div class="topics-list" id="topicsList"></div>
      </div>
    </div>
  </div>
</div>

<main class="main">
  <!-- Video Library Sub-Toolbar (only visible in Videos tab) -->
  <section class="video-toolbar" id="videoToolbar">
    <div class="vtool-row">
      <div class="vtool-group" id="videoStatusPills">
        <button class="pill active" data-vstatus="all">全部影片 · All</button>
        <button class="pill" data-vstatus="used">✅ 已收錄法語 · Used</button>
        <button class="pill" data-vstatus="unused">⬜ 未收錄 · Not Used</button>
      </div>
      <div class="vtool-group" id="videoArrangePills">
        <button class="pill active" data-varrange="year">📅 按年份分組 · By Year</button>
        <button class="pill" data-varrange="date-desc">🗓️ 日期新→舊 · Newest</button>
        <button class="pill" data-varrange="date-asc">🗓️ 日期舊→新 · Oldest</button>
      </div>
    </div>
  </section>

  <div class="results-bar">
    <div id="resultsCount"></div>
    <div class="results-actions">
      <button class="reset-link" id="expandAllYearsBtn" style="display:none;">全部展開 · Expand All</button>
      <button class="reset-link" id="resetFiltersBtn" style="display:none;">重設篩選 · Reset</button>
    </div>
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
  const T2S_STR = "__T2S_MAP__";
  const T2S = new Map();
  for (let i = 0; i < T2S_STR.length; i += 2) {
    T2S.set(T2S_STR[i], T2S_STR[i + 1]);
  }
  function toSimp(str) {
    let out = '';
    for (let i = 0; i < str.length; i++) {
      const ch = str[i];
      out += T2S.get(ch) || ch;
    }
    return out;
  }

  const TOPIC_EN = DATA.topicEn || {};
  const SPEAKER_EN = DATA.speakerEnMap || {};
  const ALL_VIDEOS = DATA.allVideos || [];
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

  // Precompute search text (both Traditional & Simplified so either script matches!)
  for (const t of DATA.talks) {
    const topicsEn = t.topics.map(tp => TOPIC_EN[tp] || '').join(' ');
    const base = (t.date + ' ' + t.serial + ' ' + t.title + ' ' + (t.titleEn || '') + ' ' + t.topics.join(' ') + ' ' + topicsEn + ' ' + t.videos.map(v => v.title).join(' ')).toLowerCase();
    t._search = toSimp(base);
  }
  for (const q of DATA.quotes) {
    const t = TALK_MAP.get(q.talkId);
    const base = (q.text + ' ' + q.speaker + ' ' + (q.speakerEn || '')).toLowerCase();
    q._search = toSimp(base) + ' ' + (t ? t._search : '');
  }
  for (const v of ALL_VIDEOS) {
    v._search = toSimp((v.date + ' ' + v.year + ' ' + v.title).toLowerCase());
  }

  const state = {
    lang: 'both',
    script: 'zh-Hant', // 'zh-Hant' | 'zh-Hans'
    view: 'talks', // default start with talks ('talks' | 'videos' | 'quotes')
    query: '',
    year: 'all',
    topic: '',
    onlyVideo: false,
    videoStatus: 'all', // 'all' | 'used' | 'unused'
    videoArrange: 'year', // 'year' | 'date-desc' | 'date-asc'
    openTalkYears: new Set([2026]),
    openVideoYears: new Set([2026]),
    pageSize: 10,
    shown: 10,
    activeModalQuoteId: null,
    speakingId: null,
  };

  // DOM refs
  const searchInput = document.getElementById('searchInput');
  const clearSearchBtn = document.getElementById('clearSearchBtn');
  const filterToggleBtn = document.getElementById('filterToggleBtn');
  const filterDrawer = document.getElementById('filterDrawer');
  const filterBadge = document.getElementById('filterBadge');
  const filterArrow = document.getElementById('filterArrow');
  const yearPills = document.getElementById('yearPills');
  const onlyVideoRow = document.getElementById('onlyVideoRow');
  const onlyVideoCheck = document.getElementById('onlyVideoCheck');
  const onlyVideoLabel = document.getElementById('onlyVideoLabel');
  const topicsRow = document.getElementById('topicsRow');
  const topicsList = document.getElementById('topicsList');
  const videoToolbar = document.getElementById('videoToolbar');
  const videoStatusPills = document.getElementById('videoStatusPills');
  const videoArrangePills = document.getElementById('videoArrangePills');
  const resultsCount = document.getElementById('resultsCount');
  const expandAllYearsBtn = document.getElementById('expandAllYearsBtn');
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

  function tr(str) {
    return state.script === 'zh-Hans' ? toSimp(String(str)) : String(str);
  }

  function escapeHtml(str) {
    return tr(str).replace(/[&<>"']/g, s => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[s]));
  }

  function highlightText(text, query) {
    const safe = escapeHtml(text);
    const qNorm = tr(query).trim();
    const terms = qNorm.split(/\s+/).filter(Boolean);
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

  // ===== Read Aloud =====
  function stopSpeaking() {
    if ('speechSynthesis' in window) window.speechSynthesis.cancel();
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
    if (state.speakingId === idKey) { stopSpeaking(); return; }
    stopSpeaking();
    const utter = new SpeechSynthesisUtterance(text.replace(/•/g, ''));
    utter.lang = 'zh-TW';
    utter.rate = 0.92;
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

  // Populate prominent tab counts
  document.getElementById('tabCountQuotes').textContent = DATA.stats.totalQuotes.toLocaleString();
  document.getElementById('tabCountTalks').textContent = DATA.stats.totalTalks.toLocaleString();
  document.getElementById('tabCountVideos').textContent = ALL_VIDEOS.length.toLocaleString();

  // Update Video Status Pill Counts
  const usedCount = DATA.stats.usedVideos || ALL_VIDEOS.filter(v => v.used).length;
  const unusedCount = DATA.stats.unusedVideos || ALL_VIDEOS.filter(v => !v.used).length;
  videoStatusPills.innerHTML = `
    <button class="pill active" data-vstatus="all">全部 · All (${ALL_VIDEOS.length})</button>
    <button class="pill" data-vstatus="used">✅ 已收錄法語 · Used (${usedCount})</button>
    <button class="pill" data-vstatus="unused">⬜ 未收錄 · Not Used (${unusedCount})</button>
  `;

  function renderStats() {
    const siteTitle = document.getElementById('siteTitle');
    const siteSub = document.getElementById('siteSub');
    const topicsLabel = document.getElementById('topicsLabel');
    if (state.lang === 'en') {
      siteTitle.textContent = 'Dharma Quote Library · Manjusri Vihara';
      siteSub.textContent = 'Manjusri Vihara Penang (2020–2026) · Teachings & Full Video Archive';
      searchInput.placeholder = 'Search quotes, episodes, or videos (e.g. Diamond Sutra, Mahakala)...';
      onlyVideoLabel.textContent = '▶ Show Only With YouTube Video';
      topicsLabel.textContent = '🏷️ Popular Topics';
    } else if (state.lang === 'zh') {
      siteTitle.textContent = '文殊精舍法語庫';
      siteSub.textContent = '馬來西亞檳城文殊精舍 2020–2026 佛法開示與完整影片庫';
      searchInput.placeholder = '搜尋法語、開示或影片（如 金剛經、大黑天、密勒日巴）…';
      onlyVideoLabel.textContent = '▶ 僅顯示有 YouTube 影片';
      topicsLabel.textContent = '🏷️ 熱門主題';
    } else {
      siteTitle.textContent = '文殊精舍法語庫 · Dharma Quote Library';
      siteSub.textContent = '馬來西亞檳城文殊精舍 2020–2026 佛法開示筆記與完整影片庫';
      searchInput.placeholder = '搜尋法語、開示或影片 (如 金剛經 / 大黑天 / Diamond Sutra)…';
      onlyVideoLabel.textContent = '▶ 僅顯示有 YouTube 影片 · With Video Only';
      topicsLabel.textContent = '🏷️ 熱門主題 · Popular Topics';
    }
  }
  renderStats();

  // Year pills (2020–2026 only)
  const years = ['all', ...Array.from(new Set(DATA.talks.map(t => t.year).filter(y => y >= 2020))).sort((a,b) => b - a)];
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
    const terms = toSimp(state.query.trim().toLowerCase()).split(/\s+/).filter(Boolean);
    if (state.view === 'quotes') {
      filteredItems = DATA.quotes.filter(q => {
        const t = TALK_MAP.get(q.talkId);
        if (state.year !== 'all' && String(t.year) !== String(state.year)) return false;
        if (state.onlyVideo && (!t.videos || t.videos.length === 0)) return false;
        if (state.topic && !t.topics.includes(state.topic) && !q.text.includes(state.topic)) return false;
        for (const term of terms) if (!q._search.includes(term)) return false;
        return true;
      });
    } else if (state.view === 'talks') {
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
    } else {
      filteredItems = ALL_VIDEOS.filter(v => {
        if (state.year !== 'all' && String(v.year) !== String(state.year)) return false;
        if (state.videoStatus === 'used' && !v.used) return false;
        if (state.videoStatus === 'unused' && v.used) return false;
        for (const term of terms) if (!v._search.includes(term)) return false;
        return true;
      });
      if (state.videoArrange === 'date-asc') {
        filteredItems = [...filteredItems].sort((a, b) => (a.date || '9999').localeCompare(b.date || '9999'));
      } else {
        filteredItems = [...filteredItems].sort((a, b) => (b.date || '0000').localeCompare(a.date || '0000'));
      }
    }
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

  function renderDateGroupedQuotes(quotes) {
    // Group quotes by talkId (preserving chronological order of talks)
    const groups = new Map();
    for (const q of quotes) {
      if (!groups.has(q.talkId)) groups.set(q.talkId, []);
      groups.get(q.talkId).push(q);
    }
    // Sort groups by talk date desc
    const sortedGroups = Array.from(groups.entries()).sort((a, b) => {
      const ta = TALK_MAP.get(a[0]);
      const tb = TALK_MAP.get(b[0]);
      const da = (ta && (ta.date || `${ta.year}-00-00`)) || '';
      const db = (tb && (tb.date || `${tb.year}-00-00`)) || '';
      return db.localeCompare(da);
    });
    return sortedGroups;
  }

  function renderDateGroupCard(talkId, groupQuotes) {
    const t = TALK_MAP.get(talkId);
    const topicsHtml = t.topics.slice(0, 4).map(tp =>
      `<button class="mini-tag" data-topic="${escapeHtml(tp)}">${escapeHtml(fmtTopic(tp))}</button>`
    ).join('');

    const itemsHtml = groupQuotes.map(q => {
      const isLong = q.text.length > 360 || (q.text.match(/\n/g) || []).length > 6;
      const cachedEn = TRANS_CACHE.get('q-' + q.id);
      const isSpeaking = state.speakingId === ('q-' + q.id);
      return `
        <div class="date-group-item" data-qid="${q.id}">
          <div class="date-group-item-head">
            <div class="meta-left">
              <span class="badge badge-speaker">#${q.pointNum} · ${escapeHtml(fmtSpeaker(q.speaker))}</span>
            </div>
          </div>
          <div class="quote-body${isLong ? ' clamped' : ''}" id="qb-${q.id}">${highlightText(q.text, state.query)}</div>
          ${isLong ? `<button class="expand-btn" data-expand="${q.id}">${state.lang === 'en' ? 'Read full quote ▾' : '展開全文 · Read more ▾'}</button>` : ''}
          <div class="en-translation" id="en-${q.id}" style="display:${cachedEn ? 'block' : 'none'};">${cachedEn ? renderEnBox(cachedEn, q.text) : ''}</div>
          <div class="date-group-item-actions">
            <button class="action-btn compact speak-btn${isSpeaking ? ' speaking' : ''}" data-speak-quote="${q.id}">${isSpeaking ? '⏹ 停止朗讀 · Stop' : (state.lang === 'en' ? '🔊 Listen' : '🔊 朗讀 · Listen')}</button>
            <button class="action-btn compact translate-btn${cachedEn ? ' active' : ''}" data-translate-quote="${q.id}">🌐 ${cachedEn ? '隱藏英文' : (state.lang === 'en' ? 'Translate EN' : '翻譯英文 · EN')}</button>
          </div>
        </div>
      `;
    }).join('');

    return `
      <section class="date-group-card">
        <div class="date-group-header">
          <div class="date-group-top">
            <div class="meta-left">
              <span class="badge badge-date">📅 ${t.date || t.year}</span>
              ${t.serial ? `<span class="badge-serial">(${escapeHtml(t.serial)})</span>` : ''}
              <span class="badge badge-speaker">${groupQuotes.length} 則法語</span>
            </div>
            <button class="action-btn compact" data-open-talk="${t.id}">📖 完整開示 (${t.pointCount})</button>
          </div>
          <div class="date-group-title">${highlightText(fmtTalkTitle(t), state.query)}</div>
          ${topicsHtml ? `<div class="card-topics" style="margin-top:0;">${topicsHtml}</div>` : ''}
          <div class="yt-group">${renderVideoButtons(t, groupQuotes[0].id)}</div>
        </div>
        <div>${itemsHtml}</div>
      </section>
    `;
  }

  // Year-Accordion Episode List for Talks tab
  function renderTalksByYear(talks) {
    const groups = new Map();
    for (const t of talks) {
      if (!groups.has(t.year)) groups.set(t.year, []);
      groups.get(t.year).push(t);
    }
    const sortedYears = Array.from(groups.keys()).sort((a, b) => b - a);
    const autoOpenAll = Boolean(state.query || state.year !== 'all' || state.topic);

    return sortedYears.map(yr => {
      const list = groups.get(yr);
      const isOpen = autoOpenAll || state.openTalkYears.has(yr);
      const rows = list.map(t => {
        const topicsPreview = t.topics.slice(0, 4).map(tp => fmtTopic(tp)).join(' · ');
        const hasVid = t.videos && t.videos.length > 0;
        return `
          <div class="episode-row" data-open-talk="${t.id}">
            <div class="episode-main">
              <div class="episode-date-line">
                <span class="badge badge-date">📅 ${t.date || t.year}</span>
                ${t.serial ? `<span class="badge-serial">(${escapeHtml(t.serial)})</span>` : ''}
                <span class="badge badge-speaker">${t.pointCount} 則法語</span>
                ${hasVid ? `<span class="badge badge-used">▶ ${t.videos.length} 影片</span>` : ''}
              </div>
              <div class="episode-title">${highlightText(fmtTalkTitle(t), state.query)}</div>
              ${topicsPreview ? `<div class="episode-sub">${escapeHtml(topicsPreview)}</div>` : ''}
            </div>
            <div class="episode-actions">
              <button class="action-btn compact" data-open-talk="${t.id}">📖 閱讀 · Read →</button>
            </div>
          </div>
        `;
      }).join('');

      return `
        <section class="year-accordion${isOpen ? ' open' : ''}" data-acc-year="${yr}" data-acc-kind="talks">
          <button class="year-acc-header" data-toggle-acc="talks:${yr}">
            <div class="year-acc-title">
              <span>📅 ${yr} 年</span>
              <span class="year-acc-counts">(${list.length} 場開示 · ${list.reduce((s, x) => s + x.pointCount, 0)} 則法語)</span>
            </div>
            <span class="year-acc-arrow">${isOpen ? '收合 ▴' : '展開 ▾'}</span>
          </button>
          <div class="year-acc-body">${rows}</div>
        </section>
      `;
    }).join('');
  }

  function renderVideoItemInner(v) {
    const statusBadge = v.used
      ? `<span class="badge badge-used">✅ ${state.lang === 'en' ? 'Used in Quotes' : '已收錄法語 · Used'}</span>`
      : `<span class="badge badge-unused">⬜ ${state.lang === 'en' ? 'Not Used' : '未收錄 · Unused'}</span>`;
    return `
      <div class="episode-main">
        <div class="episode-date-line">
          <span class="badge badge-date">📅 ${v.date || '—'}</span>
          ${statusBadge}
        </div>
        <div class="episode-title">${highlightText(v.title, state.query)}</div>
      </div>
      <div class="episode-actions">
        <button class="yt-btn compact" data-play-direct-vid="${escapeHtml(v.videoId)}" data-play-direct-title="${escapeHtml(v.title)}" data-play-direct-url="${escapeHtml(v.url)}">▶ 播放 · Watch</button>
        ${v.used && v.talkId ? `<button class="action-btn compact" data-open-talk="${v.talkId}">📖 閱讀法語 · Notes</button>` : ''}
      </div>
    `;
  }

  function renderVideosByYear(vids) {
    const groups = new Map();
    for (const v of vids) {
      const y = v.year || 0;
      if (!groups.has(y)) groups.set(y, []);
      groups.get(y).push(v);
    }
    const sortedYears = Array.from(groups.keys()).sort((a, b) => b - a);
    const autoOpenAll = Boolean(state.query || state.year !== 'all');

    return sortedYears.map(yr => {
      const list = groups.get(yr);
      const uCnt = list.filter(x => x.used).length;
      const unCnt = list.length - uCnt;
      const isOpen = autoOpenAll || state.openVideoYears.has(yr);
      const yrLabel = yr ? `${yr} 年` : '其他 / Other';
      const rows = list.map(v => `<div class="video-row">${renderVideoItemInner(v)}</div>`).join('');

      return `
        <section class="year-accordion${isOpen ? ' open' : ''}" data-acc-year="${yr}" data-acc-kind="videos">
          <button class="year-acc-header" data-toggle-acc="videos:${yr}">
            <div class="year-acc-title">
              <span>🎥 ${yrLabel}</span>
              <span class="year-acc-counts">(${list.length} 部影片 · ✅ ${uCnt} 已收錄 · ⬜ ${unCnt} 未收錄)</span>
            </div>
            <span class="year-acc-arrow">${isOpen ? '收合 ▴' : '展開 ▾'}</span>
          </button>
          <div class="year-acc-body">${rows}</div>
        </section>
      `;
    }).join('');
  }

  function updateFilterBadge() {
    let activeCount = 0;
    if (state.view !== 'videos') {
      if (state.topic) activeCount++;
      if (state.onlyVideo) activeCount++;
    }
    filterBadge.textContent = activeCount;
    filterBadge.style.display = activeCount > 0 ? 'inline' : 'none';
    filterToggleBtn.classList.toggle('has-active', activeCount > 0);
  }

  function render(resetShown = true) {
    if (resetShown) state.shown = state.pageSize;
    computeFiltered();
    updateFilterBadge();

    const isVideos = state.view === 'videos';
    const isTalks = state.view === 'talks';
    const isAccordionView = isTalks || (isVideos && state.videoArrange === 'year');

    videoToolbar.classList.toggle('show', isVideos);
    filterToggleBtn.style.display = isVideos ? 'none' : 'inline-flex';
    if (isVideos) {
      filterDrawer.classList.remove('open');
      filterToggleBtn.classList.remove('open');
    }
    onlyVideoRow.style.display = isVideos ? 'none' : 'block';
    topicsRow.style.display = isVideos ? 'none' : 'block';
    expandAllYearsBtn.style.display = isAccordionView && filteredItems.length ? 'inline' : 'none';

    const hasFilters = state.query || state.year !== 'all' || (!isVideos && (state.topic || state.onlyVideo)) || (isVideos && state.videoStatus !== 'all');
    resetFiltersBtn.style.display = hasFilters ? 'inline' : 'none';
    clearSearchBtn.classList.toggle('show', Boolean(state.query));

    const total = filteredItems.length;
    if (isTalks) {
      resultsCount.innerHTML = tr(`📚 <strong>${total}</strong> 場開示 · <strong>${DATA.stats.totalQuotes.toLocaleString()}</strong> 則語錄 · 點擊年份展開集數 (tap a year to expand)`);
    } else if (isVideos) {
      const u = filteredItems.filter(v => v.used).length;
      resultsCount.innerHTML = tr(`🎥 <strong>${total}</strong> 部影片 · ✅ <strong>${u}</strong> 已收錄語錄 · ⬜ <strong>${total - u}</strong> 未收錄`);
    } else {
      resultsCount.innerHTML = tr(`📜 <strong>${total.toLocaleString()}</strong> 則語錄`)
        + (state.year !== 'all' ? ` &nbsp;|&nbsp; 📅 <strong>${state.year}</strong>` : '')
        + (state.topic ? ` &nbsp;|&nbsp; 🏷️ <strong>${escapeHtml(fmtTopic(state.topic))}</strong>` : '');
    }

    if (!total) {
      cardsContainer.innerHTML = `<div class="empty-state">找不到符合條件的內容 · No matching results.<br/><br/><button class="icon-btn primary" id="emptyResetBtn">重設篩選 · Reset Filters</button></div>`;
      loadMoreWrap.style.display = 'none';
      return;
    }

    if (isTalks) {
      cardsContainer.innerHTML = tr(renderTalksByYear(filteredItems));
      loadMoreWrap.style.display = 'none';
    } else if (isVideos) {
      if (state.videoArrange === 'year') {
        cardsContainer.innerHTML = tr(renderVideosByYear(filteredItems));
        loadMoreWrap.style.display = 'none';
      } else {
        const slice = filteredItems.slice(0, state.shown);
        cardsContainer.innerHTML = tr(slice.map(v => `<div class="video-row-card">${renderVideoItemInner(v)}</div>`).join(''));
        loadMoreWrap.style.display = state.shown < total ? 'block' : 'none';
        if (state.shown < total) loadMoreBtn.textContent = tr(`載入更多影片 · Load More（還有 ${total - state.shown} 部）`);
      }
    } else {
      const dateGroups = renderDateGroupedQuotes(filteredItems);
      const totalGroups = dateGroups.length;
      const showingGroups = Math.min(state.shown, totalGroups);
      resultsCount.innerHTML = tr(`按日期顯示 <strong>${showingGroups}</strong> / <strong>${totalGroups}</strong> 場（共 <strong>${total.toLocaleString()}</strong> 則語錄）`)
        + (state.year !== 'all' ? ` &nbsp;|&nbsp; 📅 <strong>${state.year}</strong>` : '')
        + (state.topic ? ` &nbsp;|&nbsp; 🏷️ <strong>${escapeHtml(fmtTopic(state.topic))}</strong>` : '');
      const slice = dateGroups.slice(0, state.shown);
      cardsContainer.innerHTML = tr(slice.map(([tid, qs]) => renderDateGroupCard(tid, qs)).join(''));
      loadMoreWrap.style.display = state.shown < totalGroups ? 'block' : 'none';
      if (state.shown < totalGroups) loadMoreBtn.textContent = tr(`載入更多日期 · Load More（還有 ${totalGroups - state.shown} 場）`);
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

  // Direct Video Player (for Video Library tab)
  function openDirectVideoModal(videoId, title, url) {
    stopSpeaking();
    videoModalTitle.textContent = title;
    ytIframe.src = `https://www.youtube.com/embed/${videoId}?rel=0&autoplay=1`;
    modalExternalYt.href = url;
    modalPartsGroup.innerHTML = '';
    modalQuoteWrap.style.display = 'none';
    state.activeModalQuoteId = null;
    videoModal.classList.add('open');
    document.body.style.overflow = 'hidden';
  }

  // Talk Video Modal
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
              <button class="action-btn speak-btn compact" data-modal-speak="${q.id}">🔊 朗讀</button>
              <button class="action-btn translate-btn compact${cached ? ' active' : ''}" data-modal-translate="${q.id}">🌐 ${cached ? '隱藏英文' : '翻譯英文'}</button>
            </div>
          </div>
          <div class="quote-body">${highlightText(q.text, state.query)}</div>
          <div class="en-translation" id="men-${q.id}" style="display:${cached ? 'block' : 'none'};">${cached ? renderEnBox(cached, q.text) : ''}</div>
        </div>
      `;
    }).join('');

    const bottomBack = `<div class="modal-footer-back"><button class="modal-back-btn" data-close-talk-bottom="1">← 返回 · Back</button></div>`;
    talkModalBody.innerHTML = tr(vidsHtml + ptsHtml + bottomBack);
    talkModalTitle.textContent = tr(fmtTalkTitle(t));
    talkModalMeta.textContent = tr(`📅 ${t.date || t.year} · ${qs.length} 則語錄 · ${t.videos.length} 部影片`);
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

  // Global Root Font Size Stepper (- / + scales ALL fonts across Talks, Videos & Quotes)
  let rootFontPx = 16;
  function applyRootFont(px, announce) {
    rootFontPx = Math.max(13, Math.min(24, px));
    document.documentElement.style.fontSize = rootFontPx + 'px';
    try { localStorage.setItem('dharma_root_px', String(rootFontPx)); } catch(_) {}
    if (announce) showToast(tr(`字體大小：${rootFontPx}px`));
  }
  try {
    const savedPx = parseInt(localStorage.getItem('dharma_root_px'), 10);
    if (savedPx >= 13 && savedPx <= 24) applyRootFont(savedPx, false);
  } catch(_) {}
  document.getElementById('fontMinusBtn').addEventListener('click', () => applyRootFont(rootFontPx - 1, true));
  document.getElementById('fontPlusBtn').addEventListener('click', () => applyRootFont(rootFontPx + 1, true));

  // Theme Toggle
  const themeBtn = document.getElementById('themeBtn');
  function applyTheme(dark) {
    document.documentElement.setAttribute('data-theme', dark ? 'dark' : 'light');
    themeBtn.textContent = dark ? '☀️ 日間' : '🌙 夜禪';
    try { localStorage.setItem('dharma_theme', dark ? 'dark' : 'light'); } catch(_) {}
  }
  try { if (localStorage.getItem('dharma_theme') === 'dark') applyTheme(true); } catch(_) {}
  themeBtn.addEventListener('click', () => applyTheme(document.documentElement.getAttribute('data-theme') !== 'dark'));

  function applyScriptToStaticUi() {
    document.documentElement.lang = state.script;
    document.getElementById('siteTitle').textContent = tr('文殊精舍語錄庫 · Dharma Quote Library');
    document.getElementById('siteSub').textContent = tr('馬來西亞檳城文殊精舍 2020–2026 佛法開示筆記與完整影片庫');
    searchInput.placeholder = tr('搜尋語錄、開示或影片 (如 金剛經 / 大黑天 / Diamond Sutra)…');
    document.querySelector('[data-view="talks"] span:first-child').textContent = tr('📚 年份開示 · Talks');
    document.querySelector('[data-view="videos"] span:first-child').textContent = tr('🎥 影片庫 · Videos');
    document.querySelector('[data-view="quotes"] span:first-child').textContent = tr('📜 語錄 · Quotes');
    document.querySelector('#filterToggleBtn span:first-child').textContent = tr('🏷️ 主題篩選 · Topics');
    document.getElementById('onlyVideoLabel').textContent = tr('▶ 僅顯示有 YouTube 影片 · With Video Only');
    document.getElementById('topicsLabel').textContent = tr('🏷️ 熱門主題 · Popular Topics');
    document.getElementById('closeVideoModal').textContent = tr('← 返回 · Back');
    document.getElementById('closeTalkModal').textContent = tr('← 返回 · Back');
    document.getElementById('modalExternalYt').textContent = tr('↗ 在 YouTube 觀看 · Open YouTube');
    videoStatusPills.innerHTML = tr(`
      <button class="pill${state.videoStatus === 'all' ? ' active' : ''}" data-vstatus="all">全部 · All (${ALL_VIDEOS.length})</button>
      <button class="pill${state.videoStatus === 'used' ? ' active' : ''}" data-vstatus="used">✅ 已收錄語錄 · Used (${usedCount})</button>
      <button class="pill${state.videoStatus === 'unused' ? ' active' : ''}" data-vstatus="unused">⬜ 未收錄 · Not Used (${unusedCount})</button>
    `);
    videoArrangePills.innerHTML = tr(`
      <button class="pill${state.videoArrange === 'year' ? ' active' : ''}" data-varrange="year">📅 按年份分組 · By Year</button>
      <button class="pill${state.videoArrange === 'date-desc' ? ' active' : ''}" data-varrange="date-desc">🗓️ 日期新→舊 · Newest</button>
      <button class="pill${state.videoArrange === 'date-asc' ? ' active' : ''}" data-varrange="date-asc">🗓️ 日期舊→新 · Oldest</button>
    `);
    const darkOn = document.documentElement.getAttribute('data-theme') === 'dark';
    themeBtn.textContent = tr(darkOn ? '☀️ 日間' : '🌙 夜禪');
    renderTopics();
  }

  // Script Switcher (繁體 / 简体)
  function applyScript(sc) {
    state.script = sc;
    document.querySelectorAll('[data-script]').forEach(b => b.classList.toggle('active', b.dataset.script === sc));
    try { localStorage.setItem('dharma_script', sc); } catch(_) {}
    applyScriptToStaticUi();
    render(false);
  }
  document.querySelectorAll('[data-script]').forEach(btn => {
    btn.addEventListener('click', () => applyScript(btn.dataset.script));
  });
  try {
    const savedScript = localStorage.getItem('dharma_script');
    if (savedScript === 'zh-Hans' || savedScript === 'zh-Hant') state.script = savedScript;
  } catch(_) {}
  document.querySelectorAll('[data-script]').forEach(b => b.classList.toggle('active', b.dataset.script === state.script));
  applyScriptToStaticUi();

  // Search & View Tabs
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

  // Video toolbar pills
  videoStatusPills.addEventListener('click', e => {
    const btn = e.target.closest('[data-vstatus]');
    if (!btn) return;
    videoStatusPills.querySelectorAll('.pill').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    state.videoStatus = btn.dataset.vstatus;
    render(true);
  });
  videoArrangePills.addEventListener('click', e => {
    const btn = e.target.closest('[data-varrange]');
    if (!btn) return;
    videoArrangePills.querySelectorAll('.pill').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    state.videoArrange = btn.dataset.varrange;
    render(true);
  });

  // Expand / Collapse all years button
  expandAllYearsBtn.addEventListener('click', () => {
    const set = state.view === 'talks' ? state.openTalkYears : state.openVideoYears;
    const allYrs = years.filter(y => y !== 'all').map(Number);
    if (set.size >= allYrs.length) {
      set.clear();
      expandAllYearsBtn.textContent = '全部展開 · Expand All';
    } else {
      allYrs.forEach(y => set.add(y));
      set.add(0);
      expandAllYearsBtn.textContent = '全部收合 · Collapse All';
    }
    render(false);
  });

  function resetAllFilters() {
    state.query = ''; state.year = 'all'; state.topic = ''; state.onlyVideo = false; state.videoStatus = 'all';
    searchInput.value = ''; onlyVideoCheck.checked = false;
    yearPills.querySelectorAll('.pill').forEach(b => b.classList.toggle('active', b.dataset.year === 'all'));
    videoStatusPills.querySelectorAll('.pill').forEach(b => b.classList.toggle('active', b.dataset.vstatus === 'all'));
    renderTopics();
    render(true);
  }
  resetFiltersBtn.addEventListener('click', resetAllFilters);
  loadMoreBtn.addEventListener('click', () => { state.shown += state.pageSize; render(false); });

  // Delegated clicks
  document.addEventListener('click', e => {
    if (e.target.id === 'emptyResetBtn') { resetAllFilters(); return; }
    if (e.target.closest('[data-close-talk-bottom]')) { closeTalkModal(); return; }

    // Year Accordion toggle
    const accBtn = e.target.closest('[data-toggle-acc]');
    if (accBtn) {
      const [kind, yrStr] = accBtn.dataset.toggleAcc.split(':');
      const yr = Number(yrStr);
      const set = kind === 'talks' ? state.openTalkYears : state.openVideoYears;
      const section = accBtn.closest('.year-accordion');
      if (section) {
        const nowOpen = section.classList.toggle('open');
        if (nowOpen) set.add(yr); else set.delete(yr);
        const arrow = accBtn.querySelector('.year-acc-arrow');
        if (arrow) arrow.textContent = nowOpen ? '收合 ▴' : '展開 ▾';
      }
      return;
    }

    const directVid = e.target.closest('[data-play-direct-vid]');
    if (directVid) {
      openDirectVideoModal(directVid.dataset.playDirectVid, directVid.dataset.playDirectTitle, directVid.dataset.playDirectUrl);
      return;
    }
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
    const pick = DATA.quotes[Math.floor(Math.random() * DATA.quotes.length)];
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

# Build exact Traditional -> Simplified map for every CJK char in JSON + HTML UI via Windows LCMapStringEx
kernel32 = ctypes.windll.kernel32
LCMAP_SIMPLIFIED_CHINESE = 0x02000000
def win_to_simp(s):
    buf = ctypes.create_unicode_buffer(len(s) + 1)
    kernel32.LCMapStringEx('zh-CN', LCMAP_SIMPLIFIED_CHINESE, s, len(s), buf, len(s) + 1, None, None, 0)
    return buf.value

all_cjk = sorted(set(ch for ch in (json_str + HTML_TEMPLATE) if '\u4e00' <= ch <= '\u9fff'))
t2s_pairs = []
for ch in all_cjk:
    sc = win_to_simp(ch)
    if sc and len(sc) == 1 and sc != ch:
        t2s_pairs.append(ch + sc)
t2s_str = ''.join(t2s_pairs)

html_out = HTML_TEMPLATE.replace('__DHARMA_JSON__', json_str).replace('__T2S_MAP__', t2s_str)
with open(OUT_HTML, 'w', encoding='utf-8') as f:
    f.write(html_out)

print(f"Generated HTML with 繁體/简体 ({len(t2s_pairs)} char pairs) & 語錄 · Quotes: {OUT_HTML}")
print(f"All Videos: {len(all_videos)} | Used: {data['stats']['usedVideos']} | Unused: {data['stats']['unusedVideos']}")
print(f"File size: {os.path.getsize(OUT_HTML)/1024:.1f} KB ({os.path.getsize(OUT_HTML)/1024/1024:.2f} MB)")
