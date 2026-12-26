import os
import re
import csv
import json
from datetime import datetime, timedelta
from collections import defaultdict

SRC = r'C:\Users\ooichins\.gemini\antigravity\brain\ab1e05d1-05a6-450e-94f3-30e0d40d2c05\scratch\sources'
OUT_JSON = r'C:\Users\ooichins\.gemini\antigravity\brain\ab1e05d1-05a6-450e-94f3-30e0d40d2c05\scratch\dharma_data.json'

# 1. Load YouTube CSV
csv_path = os.path.join(SRC, 'youtube-playlist-links-PL4KyGGft3BUdtWhJBLBCiX4Yn-z5iYs4A-2026-12-26.csv')
videos = []
with open(csv_path, 'r', encoding='utf-8-sig') as f:
    for row in csv.DictReader(f):
        title = (row.get('title') or '').strip()
        if not title or title in ('Private video', 'Deleted video'):
            continue
        url = (row.get('videoUrl') or '').strip()
        m_vid = re.search(r'[?&]v=([A-Za-z0-9_-]{11})', url)
        vid = m_vid.group(1) if m_vid else (row.get('videoId') or '').lstrip("'").strip()
        if not vid:
            continue
        # Extract date from title: YYYYMMDD, YYMMDD, DD/MM/YYYY, or "D Month YYYY"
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
        # Extract Part number if present
        m_part = re.search(r'[Pp]art\s*(\d+)', title)
        part_num = int(m_part.group(1)) if m_part else 0
        # Extract Zoom number if present
        m_zoom = re.search(r'[Zz]oom\s*(\d+)', title)
        zoom_num = int(m_zoom.group(1)) if m_zoom else None
        # Extract 皈依自心 number if present
        m_gy = re.search(r'皈依自心\s*[（(]?\s*(\d+)', title)
        gy_num = int(m_gy.group(1)) if m_gy else None

        videos.append({
            'videoId': vid,
            'title': title,
            'url': f'https://www.youtube.com/watch?v={vid}',
            'date': date_str,
            'publishedAt': pub,
            'part': part_num,
            'zoom': zoom_num,
            'gy': gy_num,
        })

videos_by_date = defaultdict(list)
videos_by_pub = defaultdict(list)
videos_by_zoom = defaultdict(list)
videos_by_gy = defaultdict(list)
for v in videos:
    if v['date']:
        videos_by_date[v['date']].append(v)
    if v['publishedAt']:
        videos_by_pub[v['publishedAt']].append(v)
    if v['zoom'] is not None:
        videos_by_zoom[v['zoom']].append(v)
    if v['gy'] is not None:
        videos_by_gy[v['gy']].append(v)

print(f"Loaded {len(videos)} valid YouTube videos.")

# Helper: clean text
def clean_text(s):
    s = s.replace('\xa0', ' ').replace('\u3000', ' ')
    s = re.sub(r'[ \t]+', ' ', s)
    return s.strip()

def split_inline_points(body):
    """Split a single-line talk body into numbered teaching points."""
    body = clean_text(body)
    if not body:
        return []
    # Normalize "1." at start or after space/punctuation/section marker like （早） （午） （Part 2）
    # Find numbered markers like " 1. ", " 2. ", " 10. " that follow sentence end or start of text
    # Avoid splitting on dates like "28.4" or decimals
    # Pattern: start of string OR preceded by whitespace/Chinese punct/closing paren, then 1-2 digits + '.' + optional space + non-digit
    pattern = re.compile(r'(?:^|(?<=[\s。！？：；）\)」』]))(?:\(([早午晚])\)\s*|（([早午晚]|Part\s*\d+)）\s*)?(\d{1,2})\.\s*(?=[^\d\s])')
    matches = list(pattern.finditer(body))
    if not matches:
        return [body]

    # Filter matches to form monotonically increasing sequences (allowing reset to 1 for Part 2 / 午)
    valid = []
    expected = 1
    for m in matches:
        num = int(m.group(3))
        has_section = bool(m.group(1) or m.group(2))
        if num == expected or (num == 1 and (has_section or expected > 2)):
            valid.append(m)
            expected = num + 1
        elif num == expected + 1 and expected > 1:
            # Occasionally a number is skipped in notes (e.g. 5 -> 7)
            valid.append(m)
            expected = num + 1

    if not valid:
        return [body]

    points = []
    for idx, m in enumerate(valid):
        start = m.start()
        end = valid[idx + 1].start() if idx + 1 < len(valid) else len(body)
        chunk = body[start:end].strip()
        # Strip leading number like "1. " or "（早） 1. "
        sec_prefix = ''
        if m.group(1):
            sec_prefix = f'（{m.group(1)}）'
        elif m.group(2):
            sec_prefix = f'（{m.group(2)}）'
        chunk_clean = re.sub(r'^(?:[（(](?:[早午晚]|Part\s*\d+)[）)]\s*)?\d{1,2}\.\s*', '', chunk).strip()
        if sec_prefix:
            chunk_clean = f'{sec_prefix} {chunk_clean}'
        # Convert inline " - " sub-bullets into newline bullets for readability
        chunk_clean = re.sub(r'\s+-\s+', '\n• ', chunk_clean)
        chunk_clean = re.sub(r'\s+•\s+', '\n• ', chunk_clean)
        if chunk_clean:
            points.append(chunk_clean)
    return points

def split_multiline_points(lines):
    """Split multi-line talk body (2024, 2025) into numbered teaching points."""
    points = []
    current = []
    for raw_line in lines:
        line = clean_text(raw_line)
        if not line or line == '---':
            continue
        if re.match(r'^\*\*日期[：:]\*\*', line) or re.match(r'^📅\s*\*\*開示日期\*\*', line):
            continue
        if re.match(r'^\*\*聞如是[：:]?\*\*$', line) or line in ('聞如是：', '聞如是:'):
            continue
        m_num = re.match(r'^(\d{1,2})\.\s+(.*)$', line)
        if m_num:
            if current:
                points.append('\n'.join(current).strip())
            current = [m_num.group(2).strip()]
        else:
            # Sub-bullet or continuation
            if line.startswith('- '):
                line = '• ' + line[2:].strip()
            elif line.startswith('* '):
                line = '• ' + line[2:].strip()
            if current:
                current.append(line)
            else:
                current = [line]
    if current:
        points.append('\n'.join(current).strip())
    return points

def extract_header_meta(header_text, file_year):
    """Extract serial, date, occasion/title, topics from a talk header."""
    h = clean_text(header_text)
    h = re.sub(r'<a[^>]*></a>', '', h).strip()
    h = re.sub(r'^#+\s*', '', h).strip()
    # Serial like (24/1) or （22/1） or (21_1)
    serial = ''
    m_ser = re.search(r'[（(]\s*(\d{2}\s*[/／_]\s*\d+[a-zA-Z]?)\s*[）)]', h)
    if m_ser:
        serial = m_ser.group(1).replace(' ', '').replace('_', '/')
    # Date extraction
    date_str = None
    # Prefer YYYYMMDD
    m_d = re.search(r'(20[12]\d)(0[1-9]|1[0-2])(0[1-9]|[12]\d|3[01])', h)
    if m_d:
        y, mo, d = m_d.group(1), m_d.group(2), m_d.group(3)
        # Fix known typo in 2026 file: （26/15） has 20220629 instead of 20260629
        if file_year == 2026 and serial.startswith('26/') and y == '2022':
            y = '2026'
        date_str = f"{y}-{mo}-{d}"
    else:
        # Try YYYY-MM-DD
        m_d2 = re.search(r'(20[12]\d)-(0[1-9]|1[0-2])-(0[1-9]|[12]\d|3[01])', h)
        if m_d2:
            y, mo, d = m_d2.group(1), m_d2.group(2), m_d2.group(3)
            if file_year == 2026 and serial.startswith('26/') and y == '2022':
                y = '2026'
            date_str = f"{y}-{mo}-{d}"
        else:
            # Try DD/MM/YY or D/M/YY like (11/6/20)
            m_d3 = re.search(r'[（(](\d{1,2})/(\d{1,2})/(\d{2,4})[）)]', h)
            if m_d3:
                d_i, m_i, y_i = int(m_d3.group(1)), int(m_d3.group(2)), int(m_d3.group(3))
                if y_i < 100:
                    y_i += 2000
                if 1 <= m_i <= 12 and 1 <= d_i <= 31:
                    date_str = f"{y_i:04d}-{m_i:02d}-{d_i:02d}"

    # Extract Zoom number & 皈依自心 number
    m_zoom = re.search(r'[Zz]oom\s*(\d+)', h)
    zoom_num = int(m_zoom.group(1)) if m_zoom else None
    m_gy = re.search(r'皈依自心\s*(\d+)', h)
    gy_num = int(m_gy.group(1)) if m_gy else None

    # Extract occasion / suffix after date (or Zoom / 皈依自心 / 佛法開示)
    occasion = ''
    if m_d:
        after = h[m_d.end():].strip()
        after = re.sub(r'聞如是[：:].*$', '', after).strip()
        occasion = after
    elif m_gy:
        occasion = f"皈依自心 {gy_num}"

    # Extract topics: everything before date (or before 皈依自心 / 佛法開示 / 聞如是), split by /
    topic_part = h
    topic_part = re.sub(r'^[（(]\s*\d{2}\s*[/／_]\s*\d+[a-zA-Z]?\s*[）)]\s*', '', topic_part)
    topic_part = re.sub(r'^20[12]\d-\d{2}-\d{2}\s*', '', topic_part)
    topic_part = re.sub(r'^[（(]\d{1,2}/\d{1,2}/\d{2,4}[）)]\s*', '', topic_part)
    if m_d:
        # Remove date and anything after
        topic_part = re.sub(r'20[12]\d(?:0[1-9]|1[0-2])(?:0[1-9]|[12]\d|3[01]).*$', '', topic_part)
    topic_part = re.sub(r'皈依自心\s*\d+.*$', '', topic_part)
    topic_part = re.sub(r'(?:上師開示|佛法開示|師叔公.*開示|聞如是[：:]?).*$', '', topic_part)
    raw_topics = [t.strip(' /、，。：:;；*「」') for t in re.split(r'\s*/\s*', topic_part)]
    topics = [t for t in raw_topics if t and len(t) <= 35 and not re.match(r'^20[12]\d', t)]
    # Deduplicate topics while preserving order
    seen_t = set()
    clean_topics = []
    for t in topics:
        if t not in seen_t:
            seen_t.add(t)
            clean_topics.append(t)

    # Build concise display title
    if occasion:
        display_title = re.sub(r'\s+心$', '', occasion).strip()
    elif clean_topics:
        display_title = ' / '.join(clean_topics[:3])
    else:
        display_title = h[:60]

    return {
        'serial': serial,
        'date': date_str,
        'year': int(date_str[:4]) if date_str else file_year,
        'occasion': occasion,
        'title': display_title,
        'topics': clean_topics,
        'zoom': zoom_num,
        'gy': gy_num,
        'rawHeader': h[:200],
    }

def detect_speaker(text, talk_title):
    """Detect primary speaker mentioned in a teaching point or talk."""
    head = text[:120]
    if '唯成師公' in head or '師公開示' in head or '師公說' in head or '師公補充' in head or '師公講' in head or '師公提到' in head:
        return '唯成師公'
    if '師叔公' in head:
        return '師叔公'
    if '古巴' in head and ('開示' in head or '說' in head or '講' in head):
        return '古巴尊者'
    if '照坤' in head or '長老' in head[:40]:
        return '長老 / 諸大德'
    if '傳超法師' in head:
        return '傳超法師'
    if '仁波切' in head[:30] and ('開示' in head or '說' in head):
        return '仁波切'
    if '上師' in head:
        return '開益見善上師'
    # Fallback to talk title
    if '古巴' in talk_title:
        return '古巴尊者'
    if '照坤' in talk_title:
        return '長老 / 諸大德'
    if '唯成師公' in talk_title and '上師' not in talk_title:
        return '唯成師公'
    return '開益見善上師'

def parse_all_files():
    talks = []

    # --- 2020 ---
    with open(os.path.join(SRC, 'buddha_teachings_2020.md'), 'r', encoding='utf-8') as f:
        for line in f:
            if line.startswith('## <a name="chapter-'):
                raw = re.sub(r'^##\s*<a[^>]*></a>\s*', '', line).strip()
                # Split header vs body at 聞如是： or first " 1. "
                m_split = re.search(r'聞如是[：:]\s*', raw)
                if m_split:
                    header, body = raw[:m_split.start()], raw[m_split.end():]
                else:
                    m_1 = re.search(r'\s+1\.\s+', raw)
                    if m_1:
                        header, body = raw[:m_1.start()], raw[m_1.start():]
                    else:
                        header, body = raw, ''
                meta = extract_header_meta(header, 2020)
                pts = split_inline_points(body)
                if pts:
                    meta['points'] = pts
                    meta['sourceFile'] = 'buddha_teachings_2020.md'
                    talks.append(meta)

    # --- 2021 ---
    with open(os.path.join(SRC, '2021_All_Teacher_Lectures_Combined.md'), 'r', encoding='utf-8') as f:
        content = f.read()
    blocks = re.split(r'(?m)^#\s+\d+\.\s+', content)
    for b in blocks[1:]:
        lines = [l.strip() for l in b.strip().splitlines() if l.strip() and l.strip() != '---']
        if not lines:
            continue
        h_line = lines[0]
        rest = ' '.join(lines[1:])
        m_split = re.search(r'聞如是[：:]\s*', rest)
        if m_split:
            header = h_line + ' ' + rest[:m_split.start()]
            body = rest[m_split.end():]
        else:
            m_1 = re.search(r'\s+1\.\s+', rest)
            if m_1:
                header = h_line + ' ' + rest[:m_1.start()]
                body = rest[m_1.start():]
            else:
                header, body = h_line, rest
        # Prefer the richer rest header if it starts with (21/x)
        if m_split and rest[:m_split.start()].strip():
            header = rest[:m_split.start()].strip()
        meta = extract_header_meta(header, 2021)
        if not meta['date']:
            meta_fallback = extract_header_meta(h_line, 2021)
            meta['date'] = meta_fallback['date']
            if not meta['serial']:
                meta['serial'] = meta_fallback['serial']
        pts = split_inline_points(body)
        if pts:
            meta['points'] = pts
            meta['sourceFile'] = '2021_All_Teacher_Lectures_Combined.md'
            talks.append(meta)

    # --- 2022 & 2023 ---
    toc_dates_2022 = {}
    with open(os.path.join(SRC, '2022_all_teachings_merged.md'), 'r', encoding='utf-8') as f:
        for line in f:
            m_toc = re.match(r'^\|\s*\((\d{2}_\d+)\)\s*\|\s*(2022-\d{2}-\d{2})\s*\|', line)
            if m_toc:
                toc_dates_2022[m_toc.group(1).replace('_', '/')] = m_toc.group(2)

    for fn, yr in [('2022_all_teachings_merged.md', 2022), ('2023_Buddhist_Teachings.md', 2023)]:
        with open(os.path.join(SRC, fn), 'r', encoding='utf-8') as f:
            for line in f:
                if not line.startswith('# '):
                    continue
                raw = line[2:].strip()
                if '目錄' in raw[:40] or '<a2a_datapart_json>' in raw:
                    continue
                m_split = re.search(r'聞如是[：:]\s*', raw)
                if m_split:
                    header, body = raw[:m_split.start()], raw[m_split.end():]
                else:
                    m_1 = re.search(r'\s+1\.\s+', raw)
                    if m_1:
                        header, body = raw[:m_1.start()], raw[m_1.start():]
                    else:
                        continue
                meta = extract_header_meta(header, yr)
                if yr == 2022 and not meta['date'] and meta['serial'] in toc_dates_2022:
                    meta['date'] = toc_dates_2022[meta['serial']]
                pts = split_inline_points(body)
                if pts:
                    meta['points'] = pts
                    meta['sourceFile'] = fn
                    talks.append(meta)

    # --- 2024 ---
    with open(os.path.join(SRC, '2024_Dharma_Talks_Chronological.md'), 'r', encoding='utf-8') as f:
        lines = f.readlines()
    cur_header = None
    cur_lines = []
    for line in lines:
        if line.startswith('# ') and '開示錄' not in line[:30]:
            if cur_header:
                meta = extract_header_meta(cur_header, 2024)
                pts = split_multiline_points(cur_lines)
                if pts:
                    meta['points'] = pts
                    meta['sourceFile'] = '2024_Dharma_Talks_Chronological.md'
                    talks.append(meta)
            cur_header = line[2:].strip()
            cur_lines = []
        elif cur_header is not None:
            cur_lines.append(line)
    if cur_header:
        meta = extract_header_meta(cur_header, 2024)
        pts = split_multiline_points(cur_lines)
        if pts:
            meta['points'] = pts
            meta['sourceFile'] = '2024_Dharma_Talks_Chronological.md'
            talks.append(meta)

    # --- 2025 ---
    with open(os.path.join(SRC, '2025_dhamma_talks.md'), 'r', encoding='utf-8') as f:
        lines = f.readlines()
    cur_header = None
    cur_lines = []
    for line in lines:
        if line.startswith('## '):
            if cur_header:
                meta = extract_header_meta(cur_header, 2025)
                pts = split_multiline_points(cur_lines)
                if pts:
                    meta['points'] = pts
                    meta['sourceFile'] = '2025_dhamma_talks.md'
                    talks.append(meta)
            cur_header = line[3:].strip()
            cur_lines = []
        elif cur_header is not None:
            cur_lines.append(line)
    if cur_header:
        meta = extract_header_meta(cur_header, 2025)
        pts = split_multiline_points(cur_lines)
        if pts:
            meta['points'] = pts
            meta['sourceFile'] = '2025_dhamma_talks.md'
            talks.append(meta)

    # --- 2026 ---
    with open(os.path.join(SRC, 'dhamma_talks_2026.md'), 'r', encoding='utf-8') as f:
        lines = f.readlines()
    cur_header = None
    cur_lines = []
    for line in lines:
        if line.startswith('## ') and '目錄' not in line[:20]:
            if cur_header:
                rest = ' '.join(l.strip() for l in cur_lines if l.strip() and l.strip() != '---')
                m_split = re.search(r'聞如是[：:]\s*', rest)
                if m_split:
                    h_full = rest[:m_split.start()].strip() or cur_header
                    body = rest[m_split.end():]
                else:
                    h_full, body = cur_header, rest
                meta = extract_header_meta(h_full, 2026)
                if not meta['date']:
                    meta['date'] = extract_header_meta(cur_header, 2026)['date']
                pts = split_inline_points(body)
                if pts:
                    meta['points'] = pts
                    meta['sourceFile'] = 'dhamma_talks_2026.md'
                    talks.append(meta)
            cur_header = line[3:].strip()
            cur_lines = []
        elif cur_header is not None:
            cur_lines.append(line)
    if cur_header:
        rest = ' '.join(l.strip() for l in cur_lines if l.strip() and l.strip() != '---')
        m_split = re.search(r'聞如是[：:]\s*', rest)
        if m_split:
            h_full = rest[:m_split.start()].strip() or cur_header
            body = rest[m_split.end():]
        else:
            h_full, body = cur_header, rest
        meta = extract_header_meta(h_full, 2026)
        if not meta['date']:
            meta['date'] = extract_header_meta(cur_header, 2026)['date']
        pts = split_inline_points(body)
        if pts:
            meta['points'] = pts
            meta['sourceFile'] = 'dhamma_talks_2026.md'
            talks.append(meta)

    return talks

def match_videos(talk):
    """Find best matching YouTube video(s) for a talk."""
    candidates = []
    # 1. Exact Zoom match
    if talk['zoom'] is not None and talk['zoom'] in videos_by_zoom:
        candidates = videos_by_zoom[talk['zoom']]
    # 2. Exact 皈依自心 match
    if not candidates and talk['gy'] is not None and talk['gy'] in videos_by_gy:
        candidates = videos_by_gy[talk['gy']]
    # 3. Exact date match
    if not candidates and talk['date'] and talk['date'] in videos_by_date:
        cands = videos_by_date[talk['date']]
        # Filter out stretching / non-dharma-talk videos if Dharma talk videos exist on same date
        non_talk = lambda v: any(k in v['title'] for k in ['拉筋', '指導法身觀禪坐', '朝聖']) and '開示' not in v['title']
        filtered = [v for v in cands if not non_talk(v)]
        if filtered:
            cands = filtered
        # If both Zoom and 初一/十五 exist on same date, disambiguate
        if len(cands) > 1:
            is_zoom_talk = talk['zoom'] is not None or 'Zoom' in talk['rawHeader'] or '法身觀' in talk['occasion']
            if is_zoom_talk:
                z_cands = [v for v in cands if 'Zoom' in v['title'] or 'zoom' in v['title'] or '法身觀' in v['title'] or '佛法開示' in v['title']]
                if z_cands:
                    cands = z_cands
            else:
                # Check specific event keywords
                for kw in ['初一', '十五', '立春', '立夏', '立秋', '立冬', '母難日', '財神', '瑤池金母', '瑶池金母', '大黑天', '薈供', '古巴', '長老']:
                    if kw in talk['rawHeader']:
                        kw_cands = [v for v in cands if kw in v['title']]
                        if kw_cands:
                            cands = kw_cands
                            break
        candidates = cands

    # 4. ±1 day date match if still none
    if not candidates and talk['date']:
        try:
            dt = datetime.strptime(talk['date'], '%Y-%m-%d')
            for delta in (-1, 1):
                d_alt = (dt + timedelta(days=delta)).strftime('%Y-%m-%d')
                if d_alt in videos_by_date:
                    cands = [v for v in videos_by_date[d_alt] if '開示' in v['title'] or '禪修' in v['title'] or 'Zoom' in v['title']]
                    if cands:
                        candidates = cands
                        break
        except ValueError:
            pass

    # Sort multi-part videos in ascending Part order
    candidates = sorted(candidates, key=lambda v: (v['part'] if v['part'] > 0 else 999, v['title']))
    # Deduplicate by videoId
    seen = set()
    res = []
    for v in candidates:
        if v['videoId'] not in seen:
            seen.add(v['videoId'])
            res.append({
                'videoId': v['videoId'],
                'title': v['title'],
                'url': v['url'],
                'part': v['part'],
            })
    return res

talks = parse_all_files()

# Sort talks chronologically (by date desc, then serial)
def sort_key(t):
    d = t['date'] or f"{t['year']}-00-00"
    m_s = re.search(r'/(\d+)', t['serial'])
    sn = int(m_s.group(1)) if m_s else 0
    return (d, sn)

talks.sort(key=sort_key, reverse=True)

# Assign IDs, match videos, and flatten points
total_points = 0
matched_talks = 0
unmatched = []
by_year = defaultdict(lambda: {'talks': 0, 'matched': 0, 'points': 0})

output_talks = []
output_quotes = []
q_id = 1

for idx, t in enumerate(talks, 1):
    tid = f"T{idx:03d}"
    vids = match_videos(t)
    if vids:
        matched_talks += 1
    else:
        unmatched.append((t['year'], t['serial'], t['date'], t['title'][:60]))

    by_year[t['year']]['talks'] += 1
    if vids:
        by_year[t['year']]['matched'] += 1
    by_year[t['year']]['points'] += len(t['points'])
    total_points += len(t['points'])

    talk_obj = {
        'id': tid,
        'serial': t['serial'],
        'date': t['date'] or '',
        'year': t['year'],
        'title': t['title'],
        'topics': t['topics'],
        'videos': vids,
        'pointCount': len(t['points']),
    }
    output_talks.append(talk_obj)

    for p_idx, p_text in enumerate(t['points'], 1):
        speaker = detect_speaker(p_text, t['title'])
        output_quotes.append({
            'id': q_id,
            'talkId': tid,
            'pointNum': p_idx,
            'text': p_text,
            'speaker': speaker,
        })
        q_id += 1

data = {
    'generatedAt': datetime.now().strftime('%Y-%m-%d %H:%M'),
    'stats': {
        'totalTalks': len(output_talks),
        'matchedTalks': matched_talks,
        'totalQuotes': len(output_quotes),
        'totalVideos': len(videos),
    },
    'talks': output_talks,
    'quotes': output_quotes,
}

with open(OUT_JSON, 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False)

print(f"\n=== SUMMARY ===")
print(f"Total talks: {len(output_talks)} | Matched to YouTube: {matched_talks} ({matched_talks/len(output_talks)*100:.1f}%)")
print(f"Total teaching points: {total_points}")
print(f"JSON size: {os.path.getsize(OUT_JSON)/1024:.1f} KB")
print("\nBy year:")
for y in sorted(by_year):
    s = by_year[y]
    print(f"  {y}: {s['talks']} talks, {s['matched']} matched ({s['matched']/s['talks']*100:.0f}%), {s['points']} points")
print(f"\nUnmatched talks ({len(unmatched)}):")
for u in unmatched[:25]:
    print(" ", u)
