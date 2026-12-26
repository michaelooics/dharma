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

SPEAKER_EN = {
    '開益見善上師': 'Guru Kaiyi Jianshan (Master)',
    '唯成師公': 'Grandmaster Weicheng (Shigong)',
    '師叔公': 'Grand-Uncle Master (Shishugong)',
    '古巴尊者': 'Venerable Kruba',
    '長老 / 諸大德': 'Senior Monks & Masters',
    '仁波切': 'Rinpoche',
    '傳超法師': 'Venerable Chuanchao',
}

TOPIC_GLOSSARY = {
    '《金剛經》': 'Diamond Sutra',
    '六祖': 'Sixth Patriarch Huineng',
    '密勒日巴': 'Milarepa',
    '習氣': 'Habitual Tendencies',
    '《心經》': 'Heart Sutra',
    '佛陀': 'The Buddha',
    '無我': 'Non-Self (Anatta)',
    '空海祖師': 'Master Kukai',
    '緣起性空': 'Dependent Origination & Emptiness',
    '無常': 'Impermanence',
    '大黑天': 'Mahakala',
    '菩提心': 'Bodhicitta',
    '督修林巴': 'Drukpa / Dujom Lingpa',
    '維摩詰居士': 'Vimalakirti',
    '《維摩詰經》': 'Vimalakirti Sutra',
    '因果': 'Karma (Cause & Effect)',
    '清淨心': 'Pure Mind',
    '聖天法': 'Kangiten (Ganesha) Practice',
    '正念': 'Mindfulness',
    '媽祖': 'Mazu',
    '佈施': 'Generosity (Dana)',
    '布施': 'Generosity (Dana)',
    '《理趣品》': 'Naya Sutra (Liqu Pin)',
    '打坐': 'Sitting Meditation',
    '《普門品》': 'Universal Gate Chapter',
    '業': 'Karma',
    '歇即菩提': 'Resting the Mind is Bodhi',
    '最澄上人': 'Master Saicho',
    '開悟': 'Enlightenment',
    '相應': 'Spiritual Attunement (Yoga)',
    '福報': 'Merit & Blessings',
    '福田': 'Field of Merit',
    '智者大師': 'Master Zhiyi (Tiantai)',
    'Angulimala': 'Angulimala',
    '緣起': 'Dependent Origination',
    '毗那夜迦': 'Vinayaka (Kangiten)',
    '蓮師': 'Padmasambhava (Guru Rinpoche)',
    '蓮花生大士': 'Padmasambhava (Guru Rinpoche)',
    '直心道場': 'Straightforward Mind is the Bodhimanda',
    '法': 'Dharma',
    '愛': 'Love & Attachment',
    '業障': 'Karmic Obstacles',
    '鳩摩羅什': 'Kumarajiva',
    '不二法門': 'Gate of Non-Duality',
    '四加行': 'Four Preliminary Practices (Ngondro)',
    '心': 'Mind (Citta)',
    '善根': 'Wholesome Roots',
    '四無量心': 'Four Immeasurables',
    '虚雲老和尚': 'Master Hsu Yun',
    '虛雲老和尚': 'Master Hsu Yun',
    '淨土': 'Pure Land',
    '《六祖壇經》': 'Platform Sutra',
    '出離心': 'Renunciation',
    '《普賢行願品》': "Samantabhadra's Vows",
    '懺悔': 'Repentance & Confession',
    '龍普 Kasen': 'Luang Pu Kasem',
    '噶千仁波切': 'Garchen Rinpoche',
    '悟後起修': 'Practice After Awakening',
    '鏡子': 'Mirror Metaphor',
    '四聖諦': 'Four Noble Truths',
    '三昧耶戒': 'Samaya Vows',
    '止觀': 'Shamatha & Vipassana',
    '戒律': 'Precepts (Sila)',
    '口業': 'Verbal Karma',
    '《彌陀經》': 'Amitabha Sutra',
    '《阿彌陀經》': 'Amitabha Sutra',
    '一念三千': 'Three Thousand Realms in a Single Thought',
    '龍樹大師': 'Nagarjuna',
    '龍樹菩薩': 'Nagarjuna',
    '地藏菩薩': 'Ksitigarbha Bodhisattva',
    '地藏王菩薩': 'Ksitigarbha Bodhisattva',
    '吉天頌恭': 'Jigten Sumgon',
    '托鉢': 'Alms Round',
    '莊嚴佛土': 'Adorning the Buddha-Land',
    '耳根': 'Ear Faculty (Hearing)',
    '《準提神咒》': 'Cundi Dharani',
    '阿羅漢': 'Arhat',
    '文殊菩薩': 'Manjusri Bodhisattva',
    '唐三藏': 'Master Xuanzang',
    '唐玄奘': 'Master Xuanzang',
    '玄奘大師': 'Master Xuanzang',
    '觀世音菩薩': 'Avalokiteshvara Bodhisattva',
    '觀音菩薩': 'Avalokiteshvara Bodhisattva',
    '法界': 'Dharmadhatu (Dharma Realm)',
    '我': 'Self / Ego',
    '地水火風': 'Four Great Elements',
    '放生': 'Life Release',
    '辟支佛': 'Pratyekabuddha',
    '法王': 'Dharma King (His Holiness)',
    '煙供': 'Smoke Offering (Sang)',
    '自度': 'Self-Liberation',
    '迴向': 'Dedication of Merit',
    '古巴昭内達帝': 'Kruba Chao Noi',
    '用心': 'Wholeheartedness',
    '苦': 'Suffering (Dukkha)',
    '隨喜功德': 'Rejoicing in Merit',
    '生氣': 'Anger',
    '清水祖師': 'Master Qingshui',
    '空性': 'Emptiness (Sunyata)',
    '阿秋喇嘛': 'Achuk Rinpoche',
    '《華嚴經》': 'Avatamsaka Sutra',
    '閉關': 'Retreat',
    '摩利支天': 'Marici',
    '呂洞賓': 'Lu Dongbin',
    '殺賊': 'Slaying the Thieves (Arhat)',
    '月亮': 'Moon Metaphor',
    '海浪': 'Ocean Waves Metaphor',
    '三種人': 'Three Types of People',
    '破瓦法': 'Phowa (Consciousness Transference)',
    '禪定': 'Meditation (Samadhi)',
    '禪修': 'Meditation Practice',
    '八關齋戒': 'Eight Precepts Retreat',
    '放下': 'Letting Go',
    '慈悲': 'Compassion',
    '慈悲喜捨': 'Four Immeasurables (Metta, Karuna, Mudita, Upekkha)',
    '彌勒菩薩': 'Maitreya Bodhisattva',
    '彌勒佛': 'Maitreya Buddha',
    '瑤池金母': 'Queen Mother of the West',
    '瑶池金母': 'Queen Mother of the West',
    '《楞嚴經》': 'Shurangama Sutra',
    '《中論》': 'Mulamadhyamakakarika',
    '《阿含經》': 'Agama Sutras',
    '《百字明咒》': 'Hundred-Syllable Mantra',
    '夢參老和尚': 'Master Mengcan',
    '廣欽老和尚': 'Master Guangqin',
    '寂天菩薩': 'Shantideva',
    '宣化上人': 'Master Hsuan Hua',
    '馬爾巴': 'Marpa Lotsawa',
    '三皈依': 'Three Refuges',
    '五戒': 'Five Precepts',
    '六度萬行': 'Six Paramitas',
    '四念處': 'Four Foundations of Mindfulness',
    '法身觀': 'Dharmakaya Meditation',
    '攀緣': 'Mental Grasping / Distraction',
    '佛性': 'Buddha-Nature',
    '如來藏': 'Tathagatagarbha',
    '唯識': 'Yogacara (Consciousness-Only)',
    '冤親債主': 'Karmic Creditors',
    '風水': 'Feng Shui',
    '念珠': 'Mala Beads',
    '佛牌': 'Buddhist Amulets',
    '韋陀天尊': 'Skanda (Weituo)',
    '毗沙門天王': 'Vaisravana',
    '阿企佛母': 'Achi Chokyi Drolma',
    '度母': 'Tara',
    '黃檗禪師': 'Master Huangbo',
    '《大乘起信論》': 'Awakening of Faith in the Mahayana',
    '生命改造工程': 'Life Transformation Project',
    '還至本處': 'Returning to the Original Place',
    '皈依三寶': 'Refuge in the Three Jewels',
    '殺生': 'Killing / Non-Harming',
    '超度': 'Liberation Ritual for the Deceased',
    '供養': 'Offering',
    '發願': 'Making Vows',
    '發心': 'Aspiration',
    '五蘊': 'Five Aggregates (Skandhas)',
    '戒定慧': 'Precepts, Meditation & Wisdom',
}

LUNAR_MONTHS = {
    '正月': '1st Lunar Month', '一月': '1st Lunar Month', '二月': '2nd Lunar Month',
    '三月': '3rd Lunar Month', '四月': '4th Lunar Month', '五月': '5th Lunar Month',
    '六月': '6th Lunar Month', '七月': '7th Lunar Month', '八月': '8th Lunar Month',
    '九月': '9th Lunar Month', '十月': '10th Lunar Month', '十一月': '11th Lunar Month',
    '十二月': '12th Lunar Month', '臘月': '12th Lunar Month',
}

def translate_title(title):
    """Build a clean Buddhist English title for a talk."""
    t = title.strip()
    parts = []
    # Zoom N
    m_z = re.search(r'[Zz]oom\s*(\d+)', t)
    if m_z:
        parts.append(f'Zoom {m_z.group(1)}')
    # 皈依自心 N
    m_gy = re.search(r'皈依自心\s*(\d+)', t)
    if m_gy:
        parts.append(f"Refuge in One's Own Mind #{m_gy.group(1)}")
    # Lunar date
    m_lun = re.search(r'(閏|閠)?(正月|十二月|十一月|[一二三四五六七八九十]月)(初[一ー二三四五六七八九十]|十[一二三四五六七八九]?|廿[一二三四五六七八九]?|二十[一二三四五六七八九]?|三十)', t)
    if m_lun:
        leap = 'Leap ' if m_lun.group(1) else ''
        mo = LUNAR_MONTHS.get(m_lun.group(2), m_lun.group(2))
        day_raw = m_lun.group(3).replace('ー', '一')
        day_map = {'初一':'1st','初二':'2nd','初五':'5th','初六':'6th','初八':'8th','初九':'9th','初十':'10th','十五':'15th','十八':'18th','十九':'19th','廿二':'22nd'}
        day_en = day_map.get(day_raw, day_raw)
        parts.append(f'{day_en} of {leap}{mo}')
    # Solar terms & special occasions
    occ_map = [
        ('立春', 'Start of Spring (Lichun)'),
        ('立夏', 'Start of Summer (Lixia)'),
        ('立秋', 'Start of Autumn (Liqiu)'),
        ('立冬', 'Start of Winter (Lidong)'),
        ('上師母難日', "Master's Birthday"),
        ('大黑天誕', 'Mahakala Birthday'),
        ('大黑天祈福', 'Mahakala Blessing'),
        ('接財神', 'Wealth Deity Puja'),
        ('修財神法', 'Wealth Deity Practice'),
        ('瑤池金母寶誕', 'Queen Mother of the West Birthday'),
        ('瑶池金母寶誕', 'Queen Mother of the West Birthday'),
        ('觀音誕', 'Avalokiteshvara Birthday'),
        ('上師薈供', 'Guru Tsok Offering'),
        ('龍王除障煙供', 'Naga Obstacle-Clearing Smoke Offering'),
        ('中秋', 'Mid-Autumn'),
        ('古巴昭内達帝', 'Venerable Kruba Chao Noi'),
        ('照坤帕瓦那長老', 'Venerable Chao Khun Phawana'),
        ('法身觀禪修', 'Dharmakaya Meditation'),
        ('法身觀襌修', 'Dharmakaya Meditation'),
        ('指導法身觀', 'Dharmakaya Meditation Guidance'),
        ('上師開示', "Master's Dharma Talk"),
        ('佛法開示', 'Dharma Talk'),
    ]
    for zh, en in occ_map:
        if zh in t and en not in parts:
            parts.append(en)
    # Part N
    m_p = re.search(r'Part\s*(\d+(?:-\d+)?)', t, re.I)
    if m_p:
        parts.append(f'Part {m_p.group(1)}')

    if parts:
        return ' · '.join(parts)
    # Fallback: translate slash-separated topics if title is topic list
    if '/' in t:
        sub = [TOPIC_GLOSSARY.get(x.strip(), x.strip()) for x in t.split('/')[:3]]
        return ' / '.join(sub)
    return TOPIC_GLOSSARY.get(t, 'Dharma Talk')

# Enrich data with English fields
for t in data['talks']:
    t['titleEn'] = translate_title(t['title'])
for q in data['quotes']:
    q['speakerEn'] = SPEAKER_EN.get(q['speaker'], q['speaker'])

# Compute top topics across talks
topic_counter = Counter()
for t in data['talks']:
    for tp in t['topics']:
        if 2 <= len(tp) <= 14:
            topic_counter[tp] += 1
top_topics = [tp for tp, cnt in topic_counter.most_common(28) if cnt >= 4]
data['topTopics'] = top_topics
data['topicEn'] = TOPIC_GLOSSARY
data['speakerEnMap'] = SPEAKER_EN

# Also save enriched JSON back to dharma_data.json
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
    --en-bg: #F6F8FB;
    --en-border: #C5D5E8;
    --en-accent: #2C5E8A;
    --shadow-sm: 0 1px 3px rgba(43, 35, 29, 0.06);
    --shadow-md: 0 6px 20px rgba(43, 35, 29, 0.08);
    --shadow-lg: 0 18px 48px rgba(25, 18, 12, 0.22);
    --radius: 14px;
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
    --en-bg: #1C232B;
    --en-border: #32475C;
    --en-accent: #7EB3E0;
    --shadow-sm: 0 1px 3px rgba(0, 0, 0, 0.3);
    --shadow-md: 0 6px 20px rgba(0, 0, 0, 0.35);
    --shadow-lg: 0 20px 56px rgba(0, 0, 0, 0.6);
  }

  * { box-sizing: border-box; -webkit-tap-highlight-color: transparent; }
  html { scroll-behavior: smooth; }
  body {
    margin: 0;
    background: var(--bg);
    color: var(--text);
    font-family: var(--font-sans);
    line-height: 1.65;
    -webkit-font-smoothing: antialiased;
    overflow-x: clip;
    padding-bottom: env(safe-area-inset-bottom, 0px);
  }
  button, a, input, select { touch-action: manipulation; }

  /* Header */
  .hero {
    background: linear-gradient(180deg, var(--bg-subtle) 0%, var(--bg) 100%);
    border-bottom: 1px solid var(--border);
    padding: 22px 20px 18px;
  }
  .hero-inner { max-width: 1120px; margin: 0 auto; }
  .topbar {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 14px;
    flex-wrap: wrap;
  }
  .brand { display: flex; align-items: center; gap: 14px; }
  .brand-mark {
    width: 46px; height: 46px; border-radius: 12px;
    background: linear-gradient(135deg, var(--accent) 0%, var(--gold) 100%);
    color: #fff; display: grid; place-items: center;
    font-family: var(--font-serif); font-size: 1.45rem; font-weight: 700;
    box-shadow: var(--shadow-sm); flex-shrink: 0;
  }
  .brand h1 {
    margin: 0; font-family: var(--font-serif);
    font-size: clamp(1.3rem, 2.4vw, 1.8rem); font-weight: 700;
    letter-spacing: 0.02em; line-height: 1.25;
  }
  .brand .sub { color: var(--text-muted); font-size: 0.87rem; margin-top: 2px; }
  .top-actions { display: flex; align-items: center; gap: 7px; flex-wrap: wrap; }
  .icon-btn {
    background: var(--surface); color: var(--text);
    border: 1px solid var(--border); border-radius: 999px;
    padding: 6px 12px; font-size: 0.82rem; cursor: pointer;
    display: inline-flex; align-items: center; gap: 5px;
    transition: all 0.15s ease; font-family: inherit; text-decoration: none;
  }
  .icon-btn:hover { border-color: var(--accent); color: var(--accent); background: var(--surface-hover); }
  .icon-btn.primary { background: var(--accent); color: #fff; border-color: var(--accent); }
  .icon-btn.primary:hover { background: var(--accent-hover); color: #fff; }

  .lang-switch {
    display: inline-flex; background: var(--bg-subtle);
    border: 1px solid var(--border); border-radius: 999px; padding: 2px;
  }
  .lang-btn {
    border: none; background: transparent; color: var(--text-muted);
    padding: 4px 10px; border-radius: 999px; font-size: 0.79rem;
    font-weight: 600; cursor: pointer; font-family: inherit; transition: all 0.15s;
  }
  .lang-btn.active { background: var(--surface); color: var(--accent); box-shadow: var(--shadow-sm); }

  .stats-row {
    display: flex; gap: 18px; flex-wrap: wrap;
    margin-top: 14px; font-size: 0.84rem; color: var(--text-muted);
  }
  .stat-item strong { color: var(--text); font-weight: 600; }

  /* Sticky Search & Controls */
  .controls-wrap {
    position: sticky; top: 0; z-index: 30;
    background: color-mix(in srgb, var(--bg) 92%, transparent);
    backdrop-filter: blur(10px);
    border-bottom: 1px solid var(--border);
    padding: 12px 20px;
  }
  .controls { max-width: 1120px; margin: 0 auto; display: flex; flex-direction: column; gap: 10px; }
  .search-row { display: flex; gap: 10px; flex-wrap: wrap; align-items: center; }
  .search-box { flex: 1 1 280px; position: relative; }
  .search-box input {
    width: 100%; padding: 10px 38px 10px 40px; border-radius: 999px;
    border: 1px solid var(--border-strong); background: var(--surface);
    color: var(--text); font-size: 0.94rem; font-family: inherit;
    outline: none; transition: border-color 0.15s, box-shadow 0.15s;
  }
  .search-box input:focus { border-color: var(--accent); box-shadow: 0 0 0 3px var(--accent-soft); }
  .search-icon { position: absolute; left: 14px; top: 50%; transform: translateY(-50%); color: var(--text-soft); pointer-events: none; }
  .clear-btn {
    position: absolute; right: 10px; top: 50%; transform: translateY(-50%);
    background: none; border: none; color: var(--text-soft); cursor: pointer;
    font-size: 1.05rem; padding: 4px 6px; display: none;
  }
  .clear-btn.show { display: block; }
  .clear-btn:hover { color: var(--text); }

  .view-tabs {
    display: inline-flex; background: var(--bg-subtle);
    border: 1px solid var(--border); border-radius: 999px; padding: 3px;
  }
  .view-tab {
    border: none; background: transparent; color: var(--text-muted);
    padding: 7px 14px; border-radius: 999px; font-size: 0.84rem;
    font-weight: 500; cursor: pointer; font-family: inherit; transition: all 0.15s;
  }
  .view-tab.active { background: var(--surface); color: var(--accent); box-shadow: var(--shadow-sm); font-weight: 600; }

  .filter-row { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
  .pill {
    border: 1px solid var(--border); background: var(--surface); color: var(--text-muted);
    border-radius: 999px; padding: 5px 12px; font-size: 0.82rem;
    cursor: pointer; font-family: inherit; transition: all 0.15s; white-space: nowrap;
  }
  .pill:hover { border-color: var(--accent); color: var(--accent); }
  .pill.active { background: var(--accent); color: #fff; border-color: var(--accent); font-weight: 500; }
  .filter-select {
    border: 1px solid var(--border); background: var(--surface); color: var(--text);
    border-radius: 999px; padding: 5px 12px; font-size: 0.82rem;
    font-family: inherit; cursor: pointer; outline: none;
  }
  .filter-select:focus { border-color: var(--accent); }
  .toggle-label {
    display: inline-flex; align-items: center; gap: 6px; font-size: 0.82rem;
    color: var(--text-muted); cursor: pointer; user-select: none;
    padding: 4px 10px; border-radius: 999px; border: 1px solid var(--border); background: var(--surface);
  }
  .toggle-label input { accent-color: var(--accent); cursor: pointer; }

  /* Main Container */
  .main { max-width: 1120px; margin: 0 auto; padding: 20px 20px 64px; }

  /* Popular Topics */
  .topics-bar {
    margin-bottom: 18px; background: var(--surface);
    border: 1px solid var(--border); border-radius: var(--radius); padding: 12px 16px;
  }
  .topics-header {
    display: flex; align-items: center; justify-content: space-between;
    margin-bottom: 8px; font-size: 0.82rem; color: var(--text-muted); font-weight: 600;
  }
  .topics-list { display: flex; flex-wrap: wrap; gap: 6px; }
  .topic-chip {
    background: var(--bg-subtle); color: var(--text-muted);
    border: 1px solid transparent; border-radius: 999px;
    padding: 3px 10px; font-size: 0.8rem; cursor: pointer;
    transition: all 0.15s; font-family: inherit;
  }
  .topic-chip:hover { border-color: var(--accent); color: var(--accent); background: var(--accent-soft); }
  .topic-chip.active { background: var(--accent); color: #fff; }

  .results-bar {
    display: flex; align-items: center; justify-content: space-between;
    flex-wrap: wrap; gap: 10px; margin-bottom: 14px; font-size: 0.86rem; color: var(--text-muted);
  }
  .results-actions { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }
  .reset-link {
    background: none; border: none; color: var(--accent); cursor: pointer;
    font-size: 0.84rem; text-decoration: underline; font-family: inherit; padding: 0;
  }

  /* Quote Cards */
  .cards-grid { display: flex; flex-direction: column; gap: 14px; }
  .quote-card {
    background: var(--surface); border: 1px solid var(--border);
    border-radius: var(--radius); padding: 18px 20px;
    box-shadow: var(--shadow-sm); transition: border-color 0.15s, box-shadow 0.15s;
  }
  .quote-card:hover { border-color: var(--border-strong); box-shadow: var(--shadow-md); }
  .card-meta {
    display: flex; align-items: center; justify-content: space-between;
    gap: 10px; flex-wrap: wrap; margin-bottom: 10px; font-size: 0.82rem; color: var(--text-muted);
  }
  .meta-left { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
  .badge {
    display: inline-flex; align-items: center; padding: 2px 9px;
    border-radius: 999px; font-size: 0.77rem; font-weight: 500;
  }
  .badge-date { background: var(--bg-subtle); color: var(--text); font-variant-numeric: tabular-nums; }
  .badge-speaker { background: var(--gold-soft); color: var(--gold); }
  .badge-serial { color: var(--text-soft); font-size: 0.79rem; }
  .talk-link-btn {
    background: none; border: none; color: var(--accent); font-size: 0.82rem;
    cursor: pointer; font-family: inherit; padding: 2px 6px; border-radius: 6px; transition: background 0.15s;
  }
  .talk-link-btn:hover { background: var(--accent-soft); }

  .quote-body {
    font-family: var(--font-serif); font-size: var(--quote-size);
    line-height: 1.82; color: var(--text); white-space: pre-line; word-break: break-word;
  }
  .quote-body.clamped {
    display: -webkit-box; -webkit-line-clamp: 6; -webkit-box-orient: vertical; overflow: hidden;
  }
  .expand-btn {
    margin-top: 6px; background: none; border: none; color: var(--accent);
    font-size: 0.83rem; font-weight: 500; cursor: pointer; padding: 2px 0; font-family: inherit;
  }
  .expand-btn:hover { text-decoration: underline; }

  /* Inline English Translation Box */
  .en-translation {
    margin-top: 12px;
    padding: 12px 15px;
    background: var(--en-bg);
    border: 1px solid var(--en-border);
    border-left: 3px solid var(--en-accent);
    border-radius: 8px;
    font-family: var(--font-sans);
    font-size: 0.94rem;
    line-height: 1.72;
    color: var(--text);
    white-space: pre-line;
  }
  .en-trans-header {
    display: flex; align-items: center; justify-content: space-between;
    font-size: 0.75rem; font-weight: 600; color: var(--en-accent);
    margin-bottom: 6px; text-transform: uppercase; letter-spacing: 0.04em;
  }

  mark { background: color-mix(in srgb, var(--gold) 32%, transparent); color: inherit; padding: 0 2px; border-radius: 3px; }

  .card-topics { display: flex; flex-wrap: wrap; gap: 5px; margin-top: 12px; }
  .mini-tag {
    font-size: 0.75rem; color: var(--text-muted); background: var(--bg-subtle);
    border: none; border-radius: 6px; padding: 2px 8px; cursor: pointer;
    font-family: inherit; transition: all 0.15s;
  }
  .mini-tag:hover { background: var(--accent-soft); color: var(--accent); }

  .card-footer {
    margin-top: 14px; padding-top: 12px; border-top: 1px dashed var(--border);
    display: flex; align-items: center; justify-content: space-between; gap: 10px; flex-wrap: wrap;
  }
  .yt-group { display: flex; align-items: center; gap: 6px; flex-wrap: wrap; }
  .yt-btn {
    display: inline-flex; align-items: center; gap: 6px;
    background: var(--yt-soft); color: var(--yt);
    border: 1px solid color-mix(in srgb, var(--yt) 25%, transparent);
    border-radius: 999px; padding: 5px 12px; font-size: 0.81rem; font-weight: 600;
    cursor: pointer; text-decoration: none; font-family: inherit; transition: all 0.15s;
  }
  .yt-btn:hover { background: var(--yt); color: #fff; }
  .yt-ext {
    display: inline-flex; align-items: center; gap: 4px; color: var(--text-muted);
    font-size: 0.8rem; text-decoration: none; padding: 4px 8px; border-radius: 6px;
  }
  .yt-ext:hover { color: var(--yt); background: var(--bg-subtle); }
  .no-video { font-size: 0.79rem; color: var(--text-soft); font-style: italic; }

  .card-actions { display: flex; align-items: center; gap: 6px; flex-wrap: wrap; }
  .action-btn {
    background: transparent; border: 1px solid var(--border); color: var(--text-muted);
    border-radius: 999px; padding: 4px 11px; font-size: 0.79rem; cursor: pointer;
    font-family: inherit; transition: all 0.15s; display: inline-flex; align-items: center; gap: 4px;
  }
  .action-btn:hover { border-color: var(--accent); color: var(--accent); }
  .action-btn.translate-btn { border-color: var(--en-border); color: var(--en-accent); background: var(--en-bg); }
  .action-btn.translate-btn:hover { background: var(--en-accent); color: #fff; border-color: var(--en-accent); }
  .action-btn.translate-btn.active { background: var(--en-accent); color: #fff; border-color: var(--en-accent); }

  /* Talk Directory Card */
  .talk-card {
    background: var(--surface); border: 1px solid var(--border);
    border-radius: var(--radius); padding: 16px 20px; box-shadow: var(--shadow-sm); transition: all 0.15s;
  }
  .talk-card:hover { border-color: var(--accent); box-shadow: var(--shadow-md); }
  .talk-card-top { display: flex; align-items: flex-start; justify-content: space-between; gap: 12px; flex-wrap: wrap; }
  .talk-title { font-family: var(--font-serif); font-size: 1.06rem; font-weight: 700; margin: 4px 0 2px; cursor: pointer; color: var(--text); }
  .talk-title:hover { color: var(--accent); }
  .talk-title-en { font-size: 0.85rem; color: var(--text-muted); margin-bottom: 6px; }

  /* Load More */
  .load-more-wrap { text-align: center; margin-top: 24px; }
  .load-more-btn {
    background: var(--surface); color: var(--accent); border: 1px solid var(--accent);
    border-radius: 999px; padding: 10px 28px; font-size: 0.92rem; font-weight: 600;
    cursor: pointer; font-family: inherit; transition: all 0.15s;
  }
  .load-more-btn:hover { background: var(--accent); color: #fff; }

  .empty-state {
    text-align: center; padding: 56px 20px; color: var(--text-muted);
    background: var(--surface); border: 1px dashed var(--border-strong); border-radius: var(--radius);
  }

  /* Modal */
  .modal-backdrop {
    position: fixed; inset: 0; background: rgba(15, 11, 8, 0.72);
    backdrop-filter: blur(4px); z-index: 100; display: none;
    align-items: center; justify-content: center; padding: 16px;
  }
  .modal-backdrop.open { display: flex; }
  .modal {
    background: var(--surface); border: 1px solid var(--border); border-radius: 16px;
    width: 100%; max-width: 880px; max-height: 92vh;
    display: flex; flex-direction: column; box-shadow: var(--shadow-lg); overflow: hidden;
  }
  .modal-header {
    padding: 14px 20px; border-bottom: 1px solid var(--border);
    display: flex; align-items: center; justify-content: space-between; gap: 12px;
  }
  .modal-title { font-family: var(--font-serif); font-size: 1.05rem; font-weight: 700; margin: 0; }
  .modal-close {
    background: var(--bg-subtle); border: 1px solid var(--border); color: var(--text);
    width: 34px; height: 34px; border-radius: 50%; font-size: 1.15rem;
    cursor: pointer; display: grid; place-items: center; flex-shrink: 0;
  }
  .modal-close:hover { background: var(--accent); color: #fff; border-color: var(--accent); }
  .modal-body { padding: 18px 20px; overflow-y: auto; }
  .video-container {
    position: relative; width: 100%; aspect-ratio: 16 / 9;
    background: #000; border-radius: 10px; overflow: hidden;
  }
  .video-container iframe { position: absolute; inset: 0; width: 100%; height: 100%; border: 0; }
  .video-parts { display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 8px; margin-top: 12px; }
  .video-note { font-size: 0.78rem; color: var(--text-soft); margin-top: 8px; }
  .modal-quote-context {
    margin-top: 16px; padding: 14px 16px; background: var(--bg-subtle);
    border-left: 3px solid var(--accent); border-radius: 8px;
    font-family: var(--font-serif); font-size: 0.96rem; line-height: 1.75; white-space: pre-line;
  }

  .talk-point-item { padding: 14px 0; border-bottom: 1px solid var(--border); }
  .talk-point-item:last-child { border-bottom: none; }
  .talk-point-num {
    display: flex; align-items: center; justify-content: space-between; gap: 8px;
    font-size: 0.8rem; font-weight: 600; color: var(--accent); margin-bottom: 6px;
  }

  /* Toast */
  .toast {
    position: fixed; bottom: 24px; left: 50%; transform: translateX(-50%) translateY(20px);
    background: #2B231D; color: #FAF6F0; padding: 10px 18px; border-radius: 999px;
    font-size: 0.86rem; opacity: 0; pointer-events: none; transition: all 0.2s ease;
    z-index: 200; box-shadow: var(--shadow-md);
  }
  .toast.show { opacity: 1; transform: translateX(-50%) translateY(0); }

  .year-pills {
    display: flex; gap: 6px; flex-wrap: wrap;
  }
  .back-top-btn {
    position: fixed;
    right: 16px;
    bottom: calc(20px + env(safe-area-inset-bottom, 0px));
    width: 44px; height: 44px;
    border-radius: 50%;
    background: var(--accent);
    color: #fff;
    border: none;
    box-shadow: var(--shadow-md);
    font-size: 1.15rem;
    cursor: pointer;
    display: grid;
    place-items: center;
    opacity: 0;
    pointer-events: none;
    transform: translateY(12px);
    transition: all 0.2s ease;
    z-index: 60;
  }
  .back-top-btn.show {
    opacity: 1;
    pointer-events: auto;
    transform: translateY(0);
  }
  .back-top-btn:hover { background: var(--accent-hover); }

  .mobile-only-btn { display: none; }
  @media (max-width: 640px) {
    .mobile-only-btn { display: inline; }
    .hero { padding: 14px 12px 12px; }
    .brand { gap: 10px; }
    .brand-mark { width: 38px; height: 38px; font-size: 1.2rem; border-radius: 10px; }
    .brand h1 { font-size: 1.18rem; }
    .brand .sub { font-size: 0.78rem; line-height: 1.4; }
    .topbar { flex-direction: column; gap: 10px; }
    .top-actions { width: 100%; gap: 6px; }
    .top-actions .icon-btn { padding: 6px 10px; font-size: 0.78rem; min-height: 34px; }
    .lang-btn { padding: 5px 9px; font-size: 0.76rem; }
    .stats-row { margin-top: 10px; gap: 8px 14px; font-size: 0.78rem; }

    /* Compact sticky bar on phones */
    .controls-wrap { padding: 8px 12px; }
    .controls { gap: 7px; }
    .search-row { gap: 7px; }
    .search-box { flex: 1 1 100%; }
    /* 16px prevents iOS Safari auto-zoom on input focus */
    .search-box input { font-size: 16px; padding: 9px 36px 9px 36px; }
    .view-tabs { width: 100%; display: grid; grid-template-columns: 1fr 1fr; }
    .view-tab { text-align: center; padding: 7px 8px; font-size: 0.82rem; }

    /* Horizontal swipeable year pills + compact filter row */
    .filter-row { gap: 6px; }
    .year-pills {
      width: 100%;
      flex-wrap: nowrap;
      overflow-x: auto;
      -webkit-overflow-scrolling: touch;
      scrollbar-width: none;
      padding-bottom: 2px;
    }
    .year-pills::-webkit-scrollbar { display: none; }
    .pill { padding: 6px 12px; min-height: 32px; flex-shrink: 0; }
    .filter-select { flex: 1 1 140px; min-height: 34px; font-size: 0.82rem; }
    .toggle-label { min-height: 34px; padding: 4px 10px; }

    /* Single-row swipeable topics on mobile with expand toggle */
    .main { padding: 12px 12px 56px; }
    .topics-bar { padding: 10px 12px; margin-bottom: 12px; }
    .topics-list.mobile-compact {
      flex-wrap: nowrap;
      overflow-x: auto;
      -webkit-overflow-scrolling: touch;
      scrollbar-width: none;
      padding-bottom: 2px;
    }
    .topics-list.mobile-compact::-webkit-scrollbar { display: none; }
    .topics-list.mobile-compact .topic-chip { flex-shrink: 0; padding: 5px 11px; }

    .results-bar { font-size: 0.8rem; gap: 6px; margin-bottom: 10px; }
    .quote-card, .talk-card { padding: 14px 13px; border-radius: 12px; }
    .quote-body { line-height: 1.78; }
    .card-meta { gap: 6px; margin-bottom: 8px; }
    .card-footer {
      margin-top: 12px;
      padding-top: 10px;
      flex-direction: column;
      align-items: stretch;
      gap: 8px;
    }
    .yt-group { width: 100%; }
    .yt-btn { min-height: 36px; padding: 6px 13px; font-size: 0.82rem; }
    .card-actions { width: 100%; justify-content: flex-end; }
    .action-btn { min-height: 34px; padding: 5px 12px; font-size: 0.8rem; }
    .load-more-btn { width: 100%; padding: 12px 20px; }

    /* Bottom-sheet full-width modals on phones */
    .modal-backdrop { padding: 0; align-items: flex-end; }
    .modal {
      max-width: 100%;
      max-height: 94dvh;
      border-radius: 16px 16px 0 0;
      border-left: none;
      border-right: none;
      border-bottom: none;
    }
    .modal-header { padding: 12px 14px; }
    .modal-title { font-size: 0.96rem; }
    .modal-close { width: 38px; height: 38px; }
    .modal-body { padding: 12px 14px calc(18px + env(safe-area-inset-bottom, 0px)); }
    .video-container { border-radius: 8px; }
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
          <div class="sub" id="siteSub">馬來西亞檳城文殊精舍 2020–2026 佛法開示筆記與影片連結 · Manjusri Vihara Penang (2020–2026)</div>
        </div>
      </div>
      <div class="top-actions">
        <div class="lang-switch" role="group" aria-label="Display language">
          <button class="lang-btn active" data-lang="both">中/EN</button>
          <button class="lang-btn" data-lang="zh">中文</button>
          <button class="lang-btn" data-lang="en">EN</button>
        </div>
        <button class="icon-btn primary" id="randomBtn" title="隨機閱讀一則法語 / Random Quote">🎲 隨機 · Random</button>
        <button class="icon-btn" id="fontDownBtn" title="縮小字體 / Smaller Font">A-</button>
        <button class="icon-btn" id="fontUpBtn" title="放大字體 / Larger Font">A+</button>
        <button class="icon-btn" id="themeBtn" title="切換日夜間模式 / Toggle Theme">🌙 Dark</button>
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
        <input type="text" id="searchInput" placeholder="搜尋中文或英文主題 (如 金剛經 / Diamond Sutra / Mahakala)… / Search ZH or EN topics & quotes..." autocomplete="off" />
        <button class="clear-btn" id="clearSearchBtn" aria-label="Clear search">✕</button>
      </div>
      <div class="view-tabs" role="tablist">
        <button class="view-tab active" data-view="quotes" role="tab">📜 法語 · Quotes</button>
        <button class="view-tab" data-view="talks" role="tab">📚 開示 · Talks</button>
      </div>
    </div>
    <div class="filter-row">
      <div id="yearPills" class="year-pills"></div>
      <select class="filter-select" id="speakerSelect" aria-label="Filter by speaker">
        <option value="all">👤 全部講者 · All Speakers</option>
      </select>
      <label class="toggle-label">
        <input type="checkbox" id="onlyVideoCheck" />
        <span>▶ 有影片 · With Video</span>
      </label>
    </div>
  </div>
</div>

<main class="main">
  <section class="topics-bar">
    <div class="topics-header">
      <span id="topicsLabel">🏷️ 熱門主題 · Popular Topics</span>
      <button class="reset-link mobile-only-btn" id="toggleTopicsWrapBtn" style="font-size:0.78rem;">展開全部 · Expand ▾</button>
    </div>
    <div class="topics-list mobile-compact" id="topicsList"></div>
  </section>

  <div class="results-bar">
    <div id="resultsCount"></div>
    <div class="results-actions">
      <button class="action-btn translate-btn" id="translateVisibleBtn" title="Translate currently displayed quotes to English">🌐 翻譯本頁法語 · Translate Visible</button>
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
      <h2 class="modal-title" id="videoModalTitle">開示影片 · Dharma Talk Video</h2>
      <button class="modal-close" id="closeVideoModal" aria-label="Close">✕</button>
    </div>
    <div class="modal-body">
      <div class="video-container">
        <iframe id="ytIframe" src="" title="YouTube video player" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe>
      </div>
      <div class="video-parts">
        <div class="yt-group" id="modalPartsGroup"></div>
        <a class="yt-btn" id="modalExternalYt" href="#" target="_blank" rel="noopener noreferrer">↗ Open on YouTube</a>
      </div>
      <div class="video-note">💡 若無法嵌入播放，請點擊右側「Open on YouTube」。 If embedded playback is restricted, click "Open on YouTube".</div>
      <div id="modalQuoteWrap" style="display:none;">
        <div style="display:flex;justify-content:flex-end;margin-top:12px;">
          <button class="action-btn translate-btn" id="modalTranslateBtn">🌐 Translate to English</button>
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
      <div>
        <h2 class="modal-title" id="talkModalTitle"></h2>
        <div style="font-size:0.8rem;color:var(--text-muted);margin-top:2px;" id="talkModalMeta"></div>
      </div>
      <button class="modal-close" id="closeTalkModal" aria-label="Close">✕</button>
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

  // Translation cache (persisted in sessionStorage too)
  const TRANS_CACHE = new Map();
  try {
    const saved = JSON.parse(sessionStorage.getItem('dharma_en_cache') || '{}');
    for (const [k, v] of Object.entries(saved)) TRANS_CACHE.set(k, v);
  } catch(_) {}
  function saveCache() {
    try {
      const obj = {};
      let count = 0;
      for (const [k, v] of TRANS_CACHE.entries()) {
        if (++count > 250) break;
        obj[k] = v;
      }
      sessionStorage.setItem('dharma_en_cache', JSON.stringify(obj));
    } catch(_) {}
  }

  // Precompute bilingual searchable string (ZH + EN)
  for (const t of DATA.talks) {
    const topicsEn = t.topics.map(tp => TOPIC_EN[tp] || '').join(' ');
    t._search = (t.date + ' ' + t.serial + ' ' + t.title + ' ' + (t.titleEn || '') + ' ' + t.topics.join(' ') + ' ' + topicsEn + ' ' + t.videos.map(v => v.title).join(' ')).toLowerCase();
  }
  for (const q of DATA.quotes) {
    const t = TALK_MAP.get(q.talkId);
    q._search = (q.text + ' ' + q.speaker + ' ' + (q.speakerEn || '') + ' ' + (t ? t._search : '')).toLowerCase();
  }

  const state = {
    lang: 'both', // 'both' | 'zh' | 'en'
    view: 'quotes',
    query: '',
    year: 'all',
    speaker: 'all',
    topic: '',
    onlyVideo: false,
    pageSize: 30,
    shown: 30,
    fontScale: 1.04,
    activeModalQuoteId: null,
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
  const translateVisibleBtn = document.getElementById('translateVisibleBtn');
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

  const talkModal = document.getElementById('talkModal');
  const talkModalTitle = document.getElementById('talkModalTitle');
  const talkModalMeta = document.getElementById('talkModalMeta');
  const talkModalBody = document.getElementById('talkModalBody');

  function showToast(msg) {
    toastEl.textContent = msg;
    toastEl.classList.add('show');
    clearTimeout(showToast._t);
    showToast._t = setTimeout(() => toastEl.classList.remove('show'), 2400);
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

  // Google Translate (gtx) with chunking & Buddhist terminology refinement
  async function translateToEnglish(text, cacheKey) {
    if (cacheKey && TRANS_CACHE.has(cacheKey)) return TRANS_CACHE.get(cacheKey);
    // Split into chunks <= 1200 chars at newline boundaries
    const lines = text.split('\n');
    const chunks = [];
    let cur = '';
    for (const line of lines) {
      if ((cur + '\n' + line).length > 1200 && cur) {
        chunks.push(cur);
        cur = line;
      } else {
        cur = cur ? cur + '\n' + line : line;
      }
    }
    if (cur) chunks.push(cur);

    const results = [];
    for (const ch of chunks) {
      const url = 'https://translate.googleapis.com/translate_a/single?client=gtx&sl=zh-TW&tl=en&dt=t&q=' + encodeURIComponent(ch);
      const resp = await fetch(url);
      if (!resp.ok) throw new Error('HTTP ' + resp.status);
      const json = await resp.json();
      const segs = (json && json[0]) ? json[0].map(s => s[0]).join('') : '';
      results.push(segs);
    }
    let translated = results.join('\n').trim();
    // Gentle Buddhist term cleanup
    translated = translated
      .replace(/\bGuru\b/gi, 'Master')
      .replace(/\bBodhi mind\b/gi, 'Bodhicitta')
      .replace(/\bkarma obstacles?\b/gi, 'karmic obstacles')
      .replace(/\bManjushri\b/gi, 'Manjusri');
    if (cacheKey && translated) {
      TRANS_CACHE.set(cacheKey, translated);
      saveCache();
    }
    return translated;
  }

  function renderEnBox(enText, originalText) {
    const gtUrl = 'https://translate.google.com/?sl=zh-TW&tl=en&text=' + encodeURIComponent(originalText.slice(0, 4500));
    return `
      <div class="en-trans-header">
        <span>🌐 English Translation</span>
        <a href="${gtUrl}" target="_blank" rel="noopener noreferrer" style="color:var(--en-accent);text-decoration:none;font-weight:500;">Google Translate ↗</a>
      </div>
      <div>${escapeHtml(enText)}</div>
    `;
  }

  function renderEnError(originalText) {
    const gtUrl = 'https://translate.google.com/?sl=zh-TW&tl=en&text=' + encodeURIComponent(originalText.slice(0, 4500));
    return `
      <div class="en-trans-header"><span>🌐 Translation unavailable directly (network blocked)</span></div>
      <div><a href="${gtUrl}" target="_blank" rel="noopener noreferrer" style="color:var(--en-accent);font-weight:600;">Click here to open in Google Translate ↗</a></div>
    `;
  }

  // Init stats
  function renderStats() {
    if (state.lang === 'en') {
      statsRow.innerHTML = `
        <span class="stat-item">📜 <strong>${DATA.stats.totalQuotes.toLocaleString()}</strong> Teaching Points</span>
        <span class="stat-item">📚 <strong>${DATA.stats.totalTalks}</strong> Dharma Talks (2020–2026)</span>
        <span class="stat-item">▶ <strong>${DATA.stats.matchedTalks}</strong> Talks Linked to YouTube</span>
      `;
    } else if (state.lang === 'zh') {
      statsRow.innerHTML = `
        <span class="stat-item">📜 <strong>${DATA.stats.totalQuotes.toLocaleString()}</strong> 則法語要點</span>
        <span class="stat-item">📚 <strong>${DATA.stats.totalTalks}</strong> 場佛法開示 (2020–2026)</span>
        <span class="stat-item">▶ <strong>${DATA.stats.matchedTalks}</strong> 場已連結 YouTube 影片</span>
      `;
    } else {
      statsRow.innerHTML = `
        <span class="stat-item">📜 <strong>${DATA.stats.totalQuotes.toLocaleString()}</strong> 則法語要點 · Teaching Points</span>
        <span class="stat-item">📚 <strong>${DATA.stats.totalTalks}</strong> 場開示 · Talks (2020–2026)</span>
        <span class="stat-item">▶ <strong>${DATA.stats.matchedTalks}</strong> 場已連結 YouTube 影片 · Linked Videos</span>
      `;
    }
  }
  renderStats();

  // Init year pills
  const years = ['all', ...Array.from(new Set(DATA.talks.map(t => t.year))).sort((a,b) => b - a)];
  yearPills.innerHTML = years.map(y =>
    `<button class="pill${y === 'all' ? ' active' : ''}" data-year="${y}">${y === 'all' ? '全部 · All' : y}</button>`
  ).join('');

  // Init speaker select
  const speakerCounts = {};
  for (const q of DATA.quotes) speakerCounts[q.speaker] = (speakerCounts[q.speaker] || 0) + 1;
  function populateSpeakers() {
    const prev = state.speaker;
    speakerSelect.innerHTML = `<option value="all">👤 ${state.lang === 'en' ? 'All Speakers' : state.lang === 'zh' ? '全部講者' : '全部講者 · All Speakers'}</option>`;
    Object.entries(speakerCounts).sort((a,b) => b[1] - a[1]).forEach(([sp, cnt]) => {
      const opt = document.createElement('option');
      opt.value = sp;
      opt.textContent = `${fmtSpeaker(sp)} (${cnt})`;
      speakerSelect.appendChild(opt);
    });
    speakerSelect.value = prev;
  }
  populateSpeakers();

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
      return `<span class="no-video">${state.lang === 'en' ? 'No linked video' : '暫無對應影片 · No video'}</span>`;
    }
    const btns = talk.videos.map((v, idx) => {
      const label = talk.videos.length > 1
        ? (v.part ? `▶ Part ${v.part}` : `▶ Video ${idx + 1}`)
        : (state.lang === 'en' ? '▶ Watch Video' : state.lang === 'zh' ? '▶ 觀看影片' : '▶ 觀看影片 · Watch');
      return `<button class="yt-btn" data-play-talk="${talk.id}" data-play-idx="${idx}" data-quote-id="${quoteId || ''}" title="${escapeHtml(v.title)}">${label}</button>`;
    }).join('');
    return `${btns}<a class="yt-ext" href="${talk.videos[0].url}" target="_blank" rel="noopener noreferrer" title="Open on YouTube">↗ YouTube</a>`;
  }

  function renderQuoteCard(q) {
    const t = TALK_MAP.get(q.talkId);
    const isLong = q.text.length > 340 || (q.text.match(/\n/g) || []).length > 5;
    const topicsHtml = t.topics.slice(0, 8).map(tp =>
      `<button class="mini-tag" data-topic="${escapeHtml(tp)}">#${escapeHtml(fmtTopic(tp))}</button>`
    ).join('');
    const cachedEn = TRANS_CACHE.get('q-' + q.id);
    return `
      <article class="quote-card" data-qid="${q.id}">
        <div class="card-meta">
          <div class="meta-left">
            <span class="badge badge-date">📅 ${t.date || t.year}</span>
            <span class="badge badge-speaker">${escapeHtml(fmtSpeaker(q.speaker))}</span>
            <span class="badge-serial">${t.serial ? '(' + escapeHtml(t.serial) + ') ' : ''}${escapeHtml(fmtTalkTitle(t))} · #${q.pointNum}</span>
          </div>
          <button class="talk-link-btn" data-open-talk="${t.id}">📖 ${state.lang === 'en' ? `Full Talk (${t.pointCount})` : `完整開示 (${t.pointCount}) · Full Talk`}</button>
        </div>
        <div class="quote-body${isLong ? ' clamped' : ''}" id="qb-${q.id}">${highlightText(q.text, state.query)}</div>
        ${isLong ? `<button class="expand-btn" data-expand="${q.id}">${state.lang === 'en' ? 'Read more ▾' : '展開全文 · Read more ▾'}</button>` : ''}
        <div class="en-translation" id="en-${q.id}" style="display:${cachedEn ? 'block' : 'none'};">${cachedEn ? renderEnBox(cachedEn, q.text) : ''}</div>
        ${topicsHtml ? `<div class="card-topics">${topicsHtml}</div>` : ''}
        <div class="card-footer">
          <div class="yt-group">${renderVideoButtons(t, q.id)}</div>
          <div class="card-actions">
            <button class="action-btn translate-btn${cachedEn ? ' active' : ''}" data-translate-quote="${q.id}">🌐 ${cachedEn ? 'Hide EN' : (state.lang === 'en' ? 'Translate EN' : '翻譯英文 · EN')}</button>
            <button class="action-btn" data-copy-quote="${q.id}">📋 ${state.lang === 'en' ? 'Copy' : '複製 · Copy'}</button>
          </div>
        </div>
      </article>
    `;
  }

  function renderTalkCard(t) {
    const topicsHtml = t.topics.slice(0, 14).map(tp =>
      `<button class="mini-tag" data-topic="${escapeHtml(tp)}">#${escapeHtml(fmtTopic(tp))}</button>`
    ).join('');
    return `
      <article class="talk-card">
        <div class="talk-card-top">
          <div>
            <div class="meta-left">
              <span class="badge badge-date">📅 ${t.date || t.year}</span>
              ${t.serial ? `<span class="badge-serial">(${escapeHtml(t.serial)})</span>` : ''}
              <span class="badge badge-speaker">${t.pointCount} ${state.lang === 'en' ? 'points' : '則要點 · points'}</span>
            </div>
            <h3 class="talk-title" data-open-talk="${t.id}">${highlightText(state.lang === 'en' ? t.titleEn : t.title, state.query)}</h3>
            ${state.lang === 'both' && t.titleEn && t.titleEn !== t.title ? `<div class="talk-title-en">${highlightText(t.titleEn, state.query)}</div>` : ''}
          </div>
          <button class="icon-btn" data-open-talk="${t.id}">📖 ${state.lang === 'en' ? 'Read Talk' : '閱讀筆記 · Read'}</button>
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
    translateVisibleBtn.style.display = state.view === 'quotes' && filteredItems.length ? 'inline-flex' : 'none';
    clearSearchBtn.classList.toggle('show', Boolean(state.query));

    const total = filteredItems.length;
    const showing = Math.min(state.shown, total);
    const unitZh = state.view === 'quotes' ? '則法語' : '場開示';
    const unitEn = state.view === 'quotes' ? 'teaching points' : 'talks';
    resultsCount.innerHTML = (state.lang === 'en'
      ? `Showing <strong>${showing.toLocaleString()}</strong> of <strong>${total.toLocaleString()}</strong> ${unitEn}`
      : `顯示 <strong>${showing.toLocaleString()}</strong> / <strong>${total.toLocaleString()}</strong> ${unitZh} · Showing <strong>${showing.toLocaleString()}</strong> of <strong>${total.toLocaleString()}</strong> ${unitEn}`)
      + (state.topic ? ` &nbsp;|&nbsp; 🏷️ <strong>${escapeHtml(fmtTopic(state.topic))}</strong>` : '');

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
      loadMoreBtn.textContent = state.lang === 'en'
        ? `Load More (${rem.toLocaleString()} remaining)`
        : `載入更多 · Load More (${rem.toLocaleString()} remaining)`;
    } else {
      loadMoreWrap.style.display = 'none';
    }
  }

  // Handle single quote translation click
  async function handleTranslateQuote(qid, btnEl, boxEl) {
    const q = DATA.quotes.find(x => String(x.id) === String(qid));
    if (!q || !boxEl) return;
    if (boxEl.style.display === 'block' && TRANS_CACHE.has('q-' + q.id)) {
      boxEl.style.display = 'none';
      if (btnEl) {
        btnEl.classList.remove('active');
        btnEl.textContent = state.lang === 'en' ? '🌐 Translate EN' : '🌐 翻譯英文 · EN';
      }
      return;
    }
    boxEl.style.display = 'block';
    if (TRANS_CACHE.has('q-' + q.id)) {
      boxEl.innerHTML = renderEnBox(TRANS_CACHE.get('q-' + q.id), q.text);
      if (btnEl) { btnEl.classList.add('active'); btnEl.textContent = '🌐 Hide EN'; }
      return;
    }
    boxEl.innerHTML = `<div class="en-trans-header"><span>🌐 Translating to English…</span></div>`;
    if (btnEl) { btnEl.disabled = true; btnEl.textContent = '⏳ Translating…'; }
    try {
      const en = await translateToEnglish(q.text, 'q-' + q.id);
      boxEl.innerHTML = renderEnBox(en, q.text);
      if (btnEl) { btnEl.classList.add('active'); btnEl.textContent = '🌐 Hide EN'; }
    } catch (err) {
      boxEl.innerHTML = renderEnError(q.text);
      if (btnEl) { btnEl.textContent = '🌐 Retry EN'; }
    } finally {
      if (btnEl) btnEl.disabled = false;
    }
  }

  // Translate currently visible quotes (up to 15 at a time to be polite to API)
  translateVisibleBtn.addEventListener('click', async () => {
    const visibleCards = Array.from(cardsContainer.querySelectorAll('.quote-card')).slice(0, 15);
    if (!visibleCards.length) return;
    translateVisibleBtn.disabled = true;
    translateVisibleBtn.textContent = '⏳ Translating…';
    let done = 0;
    for (const card of visibleCards) {
      const qid = card.dataset.qid;
      const box = document.getElementById('en-' + qid);
      const btn = card.querySelector('[data-translate-quote]');
      if (box && box.style.display !== 'block') {
        await handleTranslateQuote(qid, btn, box);
        done++;
      }
    }
    translateVisibleBtn.disabled = false;
    translateVisibleBtn.textContent = '🌐 翻譯本頁法語 · Translate Visible';
    showToast(done ? `Translated ${done} quotes to English` : 'Visible quotes are already translated');
  });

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
        `<button class="pill${i === vidIdx ? ' active' : ''}" data-switch-talk="${t.id}" data-switch-idx="${i}" data-quote-id="${quoteId || ''}">${mv.part ? 'Part ' + mv.part : 'Video ' + (i+1)}</button>`
      ).join('');
    } else {
      modalPartsGroup.innerHTML = `<span style="font-size:0.82rem;color:var(--text-muted);">📅 ${t.date || t.year} · ${escapeHtml(fmtTalkTitle(t))}</span>`;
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
          modalTranslateBtn.textContent = '🌐 Hide EN';
        } else {
          modalQuoteEn.style.display = 'none';
          modalTranslateBtn.classList.remove('active');
          modalTranslateBtn.textContent = '🌐 Translate to English';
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
    if (state.activeModalQuoteId) {
      handleTranslateQuote(state.activeModalQuoteId, modalTranslateBtn, modalQuoteEn);
    }
  });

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
    talkModalTitle.textContent = `${t.serial ? '(' + t.serial + ') ' : ''}${fmtTalkTitle(t)}`;
    talkModalMeta.textContent = `📅 ${t.date || t.year} · ${qs.length} teaching points · ${t.videos.length} linked video(s)`;

    const vidsHtml = t.videos.length
      ? `<div style="margin-bottom:14px;padding-bottom:12px;border-bottom:1px solid var(--border);"><div class="yt-group">${renderVideoButtons(t, '')}</div></div>`
      : '';

    const topicsHtml = t.topics.length
      ? `<div class="card-topics" style="margin-top:0;margin-bottom:14px;">${t.topics.map(tp => `<span class="mini-tag" style="cursor:default;">#${escapeHtml(fmtTopic(tp))}</span>`).join('')}</div>`
      : '';

    const ptsHtml = qs.map(q => {
      const cached = TRANS_CACHE.get('q-' + q.id);
      return `
        <div class="talk-point-item">
          <div class="talk-point-num">
            <span>#${q.pointNum} &nbsp; <span class="badge badge-speaker">${escapeHtml(fmtSpeaker(q.speaker))}</span></span>
            <button class="action-btn translate-btn${cached ? ' active' : ''}" data-modal-translate="${q.id}">🌐 ${cached ? 'Hide EN' : 'Translate EN'}</button>
          </div>
          <div class="quote-body">${highlightText(q.text, state.query)}</div>
          <div class="en-translation" id="men-${q.id}" style="display:${cached ? 'block' : 'none'};">${cached ? renderEnBox(cached, q.text) : ''}</div>
        </div>
      `;
    }).join('');

    talkModalBody.innerHTML = vidsHtml + topicsHtml + ptsHtml;
    talkModal.classList.add('open');
    document.body.style.overflow = 'hidden';
  }

  function closeTalkModal() {
    talkModal.classList.remove('open');
    if (!videoModal.classList.contains('open')) document.body.style.overflow = '';
  }

  // Language switcher
  document.querySelectorAll('.lang-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      document.querySelectorAll('.lang-btn').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      state.lang = btn.dataset.lang;
      renderStats();
      populateSpeakers();
      renderTopics();
      render(false);
    });
  });

  // Search & filters
  let searchTimer = null;
  searchInput.addEventListener('input', e => {
    clearTimeout(searchTimer);
    searchTimer = setTimeout(() => { state.query = e.target.value; render(true); }, 140);
  });
  clearSearchBtn.addEventListener('click', () => {
    searchInput.value = ''; state.query = ''; render(true); searchInput.focus();
  });
  document.querySelectorAll('.view-tab').forEach(btn => {
    btn.addEventListener('click', () => {
      document.querySelectorAll('.view-tab').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      state.view = btn.dataset.view;
      // Mobile topics expand/collapse toggle
  const toggleTopicsWrapBtn = document.getElementById('toggleTopicsWrapBtn');
  if (toggleTopicsWrapBtn) {
    toggleTopicsWrapBtn.addEventListener('click', () => {
      const compact = topicsList.classList.toggle('mobile-compact');
      toggleTopicsWrapBtn.textContent = compact ? '展開全部 · Expand ▾' : '收合 · Compact ▴';
    });
  }

  // Back to top floating button
  const backTopBtn = document.getElementById('backTopBtn');
  window.addEventListener('scroll', () => {
    backTopBtn.classList.toggle('show', window.scrollY > 500);
  }, { passive: true });
  backTopBtn.addEventListener('click', () => window.scrollTo({ top: 0, behavior: 'smooth' }));

  render(true);
    });
  });
  yearPills.addEventListener('click', e => {
    const btn = e.target.closest('[data-year]');
    if (!btn) return;
    yearPills.querySelectorAll('.pill').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    state.year = btn.dataset.year;
    // Mobile topics expand/collapse toggle
  const toggleTopicsWrapBtn = document.getElementById('toggleTopicsWrapBtn');
  if (toggleTopicsWrapBtn) {
    toggleTopicsWrapBtn.addEventListener('click', () => {
      const compact = topicsList.classList.toggle('mobile-compact');
      toggleTopicsWrapBtn.textContent = compact ? '展開全部 · Expand ▾' : '收合 · Compact ▴';
    });
  }

  // Back to top floating button
  const backTopBtn = document.getElementById('backTopBtn');
  window.addEventListener('scroll', () => {
    backTopBtn.classList.toggle('show', window.scrollY > 500);
  }, { passive: true });
  backTopBtn.addEventListener('click', () => window.scrollTo({ top: 0, behavior: 'smooth' }));

  render(true);
  });
  speakerSelect.addEventListener('change', e => { state.speaker = e.target.value; render(true); });
  onlyVideoCheck.addEventListener('change', e => { state.onlyVideo = e.target.checked; render(true); });
  topicsList.addEventListener('click', e => {
    const chip = e.target.closest('[data-topic]');
    if (!chip) return;
    state.topic = state.topic === chip.dataset.topic ? '' : chip.dataset.topic;
    renderTopics();
    // Mobile topics expand/collapse toggle
  const toggleTopicsWrapBtn = document.getElementById('toggleTopicsWrapBtn');
  if (toggleTopicsWrapBtn) {
    toggleTopicsWrapBtn.addEventListener('click', () => {
      const compact = topicsList.classList.toggle('mobile-compact');
      toggleTopicsWrapBtn.textContent = compact ? '展開全部 · Expand ▾' : '收合 · Compact ▴';
    });
  }

  // Back to top floating button
  const backTopBtn = document.getElementById('backTopBtn');
  window.addEventListener('scroll', () => {
    backTopBtn.classList.toggle('show', window.scrollY > 500);
  }, { passive: true });
  backTopBtn.addEventListener('click', () => window.scrollTo({ top: 0, behavior: 'smooth' }));

  render(true);
  });

  function resetAllFilters() {
    state.query = ''; state.year = 'all'; state.speaker = 'all'; state.topic = ''; state.onlyVideo = false;
    searchInput.value = ''; speakerSelect.value = 'all'; onlyVideoCheck.checked = false;
    yearPills.querySelectorAll('.pill').forEach(b => b.classList.toggle('active', b.dataset.year === 'all'));
    renderTopics();
    // Mobile topics expand/collapse toggle
  const toggleTopicsWrapBtn = document.getElementById('toggleTopicsWrapBtn');
  if (toggleTopicsWrapBtn) {
    toggleTopicsWrapBtn.addEventListener('click', () => {
      const compact = topicsList.classList.toggle('mobile-compact');
      toggleTopicsWrapBtn.textContent = compact ? '展開全部 · Expand ▾' : '收合 · Compact ▴';
    });
  }

  // Back to top floating button
  const backTopBtn = document.getElementById('backTopBtn');
  window.addEventListener('scroll', () => {
    backTopBtn.classList.toggle('show', window.scrollY > 500);
  }, { passive: true });
  backTopBtn.addEventListener('click', () => window.scrollTo({ top: 0, behavior: 'smooth' }));

  render(true);
  }
  resetFiltersBtn.addEventListener('click', resetAllFilters);
  loadMoreBtn.addEventListener('click', () => { state.shown += state.pageSize; render(false); });

  // Delegated clicks
  document.addEventListener('click', e => {
    if (e.target.id === 'emptyResetBtn') { resetAllFilters(); return; }
    const exp = e.target.closest('[data-expand]');
    if (exp) {
      const body = document.getElementById('qb-' + exp.dataset.expand);
      if (body) {
        const clamped = body.classList.toggle('clamped');
        exp.textContent = clamped ? '展開全文 · Read more ▾' : '收合 · Show less ▴';
      }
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
      // Mobile topics expand/collapse toggle
  const toggleTopicsWrapBtn = document.getElementById('toggleTopicsWrapBtn');
  if (toggleTopicsWrapBtn) {
    toggleTopicsWrapBtn.addEventListener('click', () => {
      const compact = topicsList.classList.toggle('mobile-compact');
      toggleTopicsWrapBtn.textContent = compact ? '展開全部 · Expand ▾' : '收合 · Compact ▴';
    });
  }

  // Back to top floating button
  const backTopBtn = document.getElementById('backTopBtn');
  window.addEventListener('scroll', () => {
    backTopBtn.classList.toggle('show', window.scrollY > 500);
  }, { passive: true });
  backTopBtn.addEventListener('click', () => window.scrollTo({ top: 0, behavior: 'smooth' }));

  render(true);
      window.scrollTo({ top: 0, behavior: 'smooth' });
      return;
    }
    const copyBtn = e.target.closest('[data-copy-quote]');
    if (copyBtn) {
      const q = DATA.quotes.find(x => String(x.id) === String(copyBtn.dataset.copyQuote));
      if (q) {
        const t = TALK_MAP.get(q.talkId);
        const enPart = TRANS_CACHE.has('q-' + q.id) ? `\n\n[EN]\n${TRANS_CACHE.get('q-' + q.id)}` : '';
        const ytLine = t.videos.length ? `\n🎥 YouTube: ${t.videos[0].url}` : '';
        const text = `${q.text}${enPart}\n\n— ${fmtSpeaker(q.speaker)} | ${t.date || t.year} ${fmtTalkTitle(t)}${ytLine}`;
        navigator.clipboard.writeText(text).then(() => showToast('已複製法語與影片連結 · Copied quote & link'));
      }
      return;
    }
  });

  document.getElementById('randomBtn').addEventListener('click', () => {
    const pool = state.view === 'quotes' && filteredItems.length ? filteredItems : DATA.quotes;
    const pick = pool[Math.floor(Math.random() * pool.length)];
    if (!pick) return;
    const t = TALK_MAP.get(pick.talkId);
    if (t && t.videos.length) openVideoModal(t.id, 0, pick.id);
    else openTalkModal(pick.talkId);
  });

  document.getElementById('fontUpBtn').addEventListener('click', () => {
    state.fontScale = Math.min(1.45, +(state.fontScale + 0.08).toFixed(2));
    document.documentElement.style.setProperty('--quote-size', state.fontScale + 'rem');
  });
  document.getElementById('fontDownBtn').addEventListener('click', () => {
    state.fontScale = Math.max(0.86, +(state.fontScale - 0.08).toFixed(2));
    document.documentElement.style.setProperty('--quote-size', state.fontScale + 'rem');
  });

  const themeBtn = document.getElementById('themeBtn');
  function applyTheme(dark) {
    document.documentElement.setAttribute('data-theme', dark ? 'dark' : 'light');
    themeBtn.textContent = dark ? '☀️ Light' : '🌙 Dark';
    try { localStorage.setItem('dharma_theme', dark ? 'dark' : 'light'); } catch(_) {}
  }
  try { if (localStorage.getItem('dharma_theme') === 'dark') applyTheme(true); } catch(_) {}
  themeBtn.addEventListener('click', () => applyTheme(document.documentElement.getAttribute('data-theme') !== 'dark'));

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

  // Mobile topics expand/collapse toggle
  const toggleTopicsWrapBtn = document.getElementById('toggleTopicsWrapBtn');
  if (toggleTopicsWrapBtn) {
    toggleTopicsWrapBtn.addEventListener('click', () => {
      const compact = topicsList.classList.toggle('mobile-compact');
      toggleTopicsWrapBtn.textContent = compact ? '展開全部 · Expand ▾' : '收合 · Compact ▴';
    });
  }

  // Back to top floating button
  const backTopBtn = document.getElementById('backTopBtn');
  window.addEventListener('scroll', () => {
    backTopBtn.classList.toggle('show', window.scrollY > 500);
  }, { passive: true });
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

print(f"Generated hybrid bilingual HTML: {OUT_HTML}")
print(f"File size: {os.path.getsize(OUT_HTML)/1024:.1f} KB ({os.path.getsize(OUT_HTML)/1024/1024:.2f} MB)")
print(f"Translated titles sample:")
for t in data['talks'][:5]:
    print(f"  {t['date']} | {t['title']}  -->  {t['titleEn']}")
