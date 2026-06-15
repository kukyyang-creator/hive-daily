#!/usr/bin/env python3
"""蜂巢日报 · 经典报纸风格生成引擎"""
import re, os, sys, json, argparse, random, subprocess
from datetime import datetime
from typing import List, Dict

NEWSPAPER_NAME = "蜂巢日报"
NEWSPAPER_SLOGAN = "⚽ 世界杯特辑 · 全球视野 · 每日新知"
OUTPUT_DIR = os.path.expanduser("~/Desktop/每日报纸")

SECTION_ICONS = {
    "国际": "\U0001f30d", "中国": "\U0001f1e8\U0001f1f3", "亚太": "\U0001f30f",
    "科技": "\U0001f916", "AI": "\U0001f9e0", "财经": "\U0001f4b0",
    "商业": "\U0001f4ca", "社会": "\U0001f3d9\ufe0f", "科学": "\U0001f52c",
    "环境": "\U0001f33f", "体育": "\u26bd", "娱乐": "\U0001f3ac",
}


def get_weather() -> str:
    """获取厦门实时天气"""
    try:
        result = subprocess.run(
            ["curl", "-s", "wttr.in/Xiamen?format=%C|%t|%h|%w&lang=zh"],
            capture_output=True, text=True, timeout=5
        )
        parts = result.stdout.strip().split('|')
        if len(parts) >= 2:
            desc = parts[0].strip()
            raw = parts[1].strip().replace('+', '')
            if '°F' in raw:
                f = float(raw.replace('°F', ''))
                c = round((f - 32) * 5 / 9)
                temp = f'{c}°C'
            else:
                temp = raw
            return f"\U0001f324\ufe0f \u53a6\u95e8 {temp}"
    except:
        pass
    return "\U0001f324\ufe0f \u53a6\u95e8 24\u00b0C"


SECTION_COLORS = {
    "今日聚焦": "red", "国际": "red", "中国": "red", "亚太": "red",
    "AI": "blue", "科技": "blue", "互联网": "blue",
    "财经": "red", "市场": "red", "商业": "red", "创投": "red",
    "安全": "red", "隐私": "red", "监管": "red",
    "开源": "red", "开发者": "red",
    "科学": "red", "环境": "red", "健康": "red",
    "文化": "red", "社会": "red", "娱乐": "red",
}

def parse_daily_briefing(md_content: str) -> Dict:
    lines = md_content.strip().split('\n')
    result = {"title": "", "date": "", "focus_tags": [], "sections": [], "headline": None}
    current_section = None
    current_items = []
    
    i = 0
    while i < len(lines):
        line = lines[i]
        # 标题行
        m = re.match(r'^#\s+[\U0001f4f0\U0001f306]*(.*)', line)
        if m:
            result["title"] = m.group(1).strip()
            date_m = re.search(r'(\d{4})-(\d{2})-(\d{2})', line)
            if date_m:
                result["date"] = f"{date_m.group(1)}年{date_m.group(2)}月{date_m.group(3)}日"
                result["date_raw"] = f"{date_m.group(1)}-{date_m.group(2)}-{date_m.group(3)}"
            else:
                date_cn = re.search(r'(\d{4})年(\d{1,2})月(\d{1,2})日', line)
                if date_cn:
                    y, m, d = date_cn.group(1), date_cn.group(2).zfill(2), date_cn.group(3).zfill(2)
                    result["date"] = f"{y}年{m}月{d}日"
                    result["date_raw"] = f"{y}-{m}-{d}"
            i += 1
            continue
        # 🔥 聚焦标签
        if line.startswith('\U0001f525'):
            tags_m = re.findall(r'\|([^\uFFFC|]+)', line)
            if tags_m:
                result["focus_tags"] = [t.strip() for t in tags_m]
            else:
                focus_m = re.search(r'[\uFF1A:](.*)', line)
                if focus_m:
                    result["focus_tags"] = [t.strip() for t in focus_m.group(1).split('\uff5c')]
            i += 1
            continue
        # ## 章节标题
        section_m = re.match(r'^##\s+(\S+)\s+(.+?)(?:\s+\((\d+)\u6761\))?\s*$', line)
        if section_m:
            # 从 ## 行提取日期（第一个 ## 通常是日期行）
            if not result["date"]:
                date_line = line
                date_m = re.search(r'(\d{4})-(\d{2})-(\d{2})', date_line)
                if date_m:
                    result["date"] = f"{date_m.group(1)}年{date_m.group(2)}月{date_m.group(3)}日"
                    result["date_raw"] = f"{date_m.group(1)}-{date_m.group(2)}-{date_m.group(3)}"
                else:
                    date_cn = re.search(r'(\d{4})年(\d{1,2})月(\d{1,2})日', date_line)
                    if date_cn:
                        y, m, d = date_cn.group(1), date_cn.group(2).zfill(2), date_cn.group(3).zfill(2)
                        result["date"] = f"{y}年{m}月{d}日"
                        result["date_raw"] = f"{y}-{m}-{d}"
            if current_section and current_items:
                result["sections"].append({"icon": current_section.get("icon", ""), "name": current_section["name"], "items": current_items})
            icon = section_m.group(1)
            name = section_m.group(2).strip()
            name = re.sub(r'^[一二三四五六七八九十]+[、，,]\s*', '', name)
            name_clean = re.sub(r'[^\w\s/\u00b7\-]', '', name).strip()
            name_clean = re.sub(r'\d+条$', '', name_clean).strip()
            icon_clean = re.sub(r'^[一二三四五六七八九十]+[、，,]\s*', '', icon)
            current_section = {"icon": icon_clean or icon, "name": name_clean or name}
            current_items = []
            i += 1
            continue
        # 表格格式 | # | 标题 | 分析 |
        table_m = re.match(r'^\|\s*(\d+)\s*\|\s*(.*?)\s*\|\s*(.*?)\s*\|\s*$', line)
        if table_m:
            num = table_m.group(1)
            title_cell = table_m.group(2).strip()
            analysis_cell = table_m.group(3).strip()
            if num.isdigit() and not title_cell.startswith('---'):
                title_clean = re.sub(r'\*\*(.*?)\*\*', r'\1', title_cell)
                analysis_clean = re.sub(r'\*\*(.*?)\*\*', r'\1', analysis_cell)
                current_items.append({"title": title_clean.strip(), "summary": analysis_clean.strip(), "source": extract_source(analysis_clean)})
            i += 1
            continue
        # === 通用编号加粗解析：1. **Title** / 1. **Title** — desc / 1. **Title** (HN) ===
        num_any = re.match(r'^\s*\d+\.\s*\*\*(.+?)\*\*\s*(.*)', line)
        if num_any:
            title_text = num_any.group(1).strip()
            rest = num_any.group(2).strip()
            summary = ""
            if rest:
                # 内联描述: `— desc`
                dash_m = re.match(r'[\u2014\u2013-]\s*(.*)', rest)
                if dash_m:
                    summary = dash_m.group(1).strip()
            # 无内联描述 → 后行提取💬和🔗
            if not summary:
                if i + 1 < len(lines):
                    nl = lines[i + 1]
                    brief_m = re.match(r'\s*💬\s*(.*)', nl)
                    if brief_m:
                        summary = brief_m.group(1).strip()
                    if i + 2 < len(lines):
                        nl2 = lines[i + 2]
                        why_m = re.match(r'\s*🔗\s*WHY?\s*[:：]?\s*(.*)', nl2)
                        if why_m:
                            summary = summary + ('。' + why_m.group(1).strip() if summary else why_m.group(1).strip())
            current_items.append({"title": title_text, "summary": summary, "source": extract_source(summary)})
            i += 1
            continue
        # 列表加粗: - **Title** — desc
        bullet_bold = re.match(r'^[\U0001f4cc\u2022\-]\s*\*\*(.+?)\*\*\s*(?:[\u2014\u2013-]|$)\s*(.*)$', line)
        if bullet_bold:
            current_items.append({"title": bullet_bold.group(1).strip(), "summary": bullet_bold.group(2).strip()})
            i += 1
            continue
        # 晚间版格式：**① flag Title — subtitle** （带圆圈数字的加粗行）
        evening_bold = re.match(r'^\*\*([^*].*?)\*\*\s*$', line)
        if evening_bold:
            content = evening_bold.group(1).strip()
            # 去掉开头圆圈数字 ①-⑳
            content = re.sub(r'^[①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮⑯⑰⑱⑲⑳]\s*', '', content)
            # 按 — 分割标题和副标题
            parts = re.split(r'\s*[—–-]\s*', content, maxsplit=1)
            title = parts[0].strip() if parts else content
            subtitle = parts[1].strip() if len(parts) > 1 else ''
            current_items.append({"title": title, "summary": subtitle, "source": ''})
            i += 1
            continue
        # 晚间版格式：### N.N Title
        sub_heading = re.match(r'^###\s+(\d+\.\d+)\s+(.+)$', line)
        if sub_heading:
            title_text = sub_heading.group(2).strip()
            current_items.append({"title": title_text, "summary": "", "source": ""})
            i += 1
            continue
        # 正文段落 / > WHY THIS MATTERS 追加到上一个 item
        if current_items and not line.startswith('#'):
            plain = line.strip()
            if not plain:
                i += 1
                continue
            # 晚间版：> WHY THIS MATTERS: xxx
            why_m = re.match(r'^>\s*WHY\s', plain, re.IGNORECASE)
            if why_m:
                why_text = re.sub(r'^>\s*WHY\s*(THIS\s*MATTERS)?\s*[:：]?\s*', '', plain)
                prev = current_items[-1]["summary"]
                current_items[-1]["summary"] = (prev + '。' + why_text).strip() if prev else why_text
                i += 1
                continue
            if not plain.startswith('-') and not plain.startswith('|') and not plain.startswith('【'):
                current_items[-1]["summary"] = (current_items[-1]["summary"] + ' ' + plain).strip()
                i += 1
                continue
        i += 1
    
    if current_section and current_items:
        result["sections"].append({"icon": current_section.get("icon", ""), "name": current_section["name"], "items": current_items})
    if result["sections"] and result["sections"][0]["items"]:
        result["headline"] = result["sections"][0]["items"][0]
    return result


def extract_source(text: str) -> str:
    sources = ["Reuters", "AP", "BBC", "CNN", "Bloomberg", "FT", "\u8def\u900f", "\u5f6d\u535a",
               "\u536b\u62a5", "The Guardian", "NYT", "WSJ", "CNBC", "Al Jazeera",
               "France 24", "SCMP", "\u65e5\u7ecf", "Nikkei", "TechCrunch", "The Verge"]
    for s in sources:
        if s.lower() in text.lower():
            return s
    return ""


def escape_html(text: str) -> str:
    return (text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;"))


def get_color(name: str) -> str:
    for k, v in SECTION_COLORS.items():
        if k in name:
            return v
    return "red"


def generate_newspaper(data: Dict, edition: str = "morning") -> str:
    edition_label = "\u6668\u62a5" if edition == "morning" else "\u665a\u62a5"
    today = data.get("date", datetime.now().strftime("%Y\u5e74%m\u6708%d\u65e5"))
    date_raw = data.get("date_raw", datetime.now().strftime("%Y-%m-%d"))
    total_items = sum(len(s["items"]) for s in data["sections"])
    serial = date_raw.replace("-", "")
    build_ts = str(int(datetime.now().timestamp()))
    
    # \u4e16\u754c\u676f 2026 \u5012\u8ba1\u65f6 (7\u670811\u65e5\u5f00\u5e55)
    try:
        wc_start = datetime(2026, 6, 12)
        wc_days = (wc_start - datetime.now()).days
        wc_text = f"\u26bd \u4e16\u754c\u676f\u5012\u8ba1\u65f6 {wc_days}\u5929" if wc_days > 0 else "\u26bd \u4e16\u754c\u676f\u5df2\u5f00\u5e55!"
    except:
        wc_text = ""
    
    headline = ""
    headline_summary = ""
    if data["sections"] and data["sections"][0]["items"]:
        first = data["sections"][0]["items"][0]
        headline = escape_html(first["title"])
        headline_summary = escape_html(first["summary"])
    
    weather = get_weather()
    
    # Build section cards
    section_cards = []
    for sec in data["sections"]:
        icon = sec.get("icon", "")
        name = sec["name"]
        items = sec["items"]
        if not items:
            continue
        cards = []
        for idx, item in enumerate(items):
            featured = " featured" if idx == 0 else ""
            src = item.get("source", "")
            src_tag = f'\n              <span class="article-source">{escape_html(src)}</span>' if src else ""
            cards.append(f'''            <div class="article-card{featured}">
              <div class="article-title"><a href="#">{escape_html(item['title'])}</a></div>
              <div class="article-summary">{escape_html(item['summary'])}</div>{src_tag}
            </div>''')
        color = get_color(name)
        section_cards.append(f'''        <div class="section-header {color} sec-break">{icon} {escape_html(name)} \u00b7 {len(items)}\u7bc7</div>
{chr(10).join(cards)}''')
    
    section_html = chr(10).join(section_cards)
    
    player_html = f'''<div style="background:linear-gradient(135deg,#1a1a2e,#16213e);border-radius:16px;padding:20px;margin:20px auto;max-width:800px;text-align:center;box-shadow:0 4px 20px rgba(0,0,0,0.2)">
<div style="display:flex;align-items:center;justify-content:center;gap:15px;flex-wrap:wrap">
  <div style="font-size:2em">&#x1f399;&#xfe0f;</div>
  <div style="text-align:left">
    <div style="color:#c9a96e;font-size:1.1em;font-weight:bold">晓晓 AI 全文播报</div>
    <div style="color:rgba(255,255,255,0.6);font-size:0.85em">全篇{total_items}条新闻逐条朗读 \u00b7 神经网络语音</div>
  </div>
  <audio controls id="full-audio" style="width:100%;max-width:400px;height:44px;border-radius:22px">
    <source src="{edition}_full.mp3?v={serial}-{build_ts}" type="audio/mpeg">
  </audio>
</div>
<div style="color:rgba(255,255,255,0.35);font-size:0.75em;margin-top:6px">&#x23f1; 全篇播报 \u00b7 晓晓声线 \u00b7 建议耳机收听</div>
</div>
<script>
document.addEventListener('click', function autoPlay() {{
  var audio = document.getElementById('full-audio');
  if (audio) {{ audio.play().catch(function(){{}}); }}
  document.removeEventListener('click', autoPlay);
}}, {{ once: true }});
</script>'''
    
    css_text = '''<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>''' + NEWSPAPER_NAME + ''' \u00b7 ''' + edition_label + ''' \u00b7 ''' + today + '''</title>
  <style>
/* === 蜂巢日报 · 报纸样式内联 === */
body {
  font-family: "PingFang SC", "Noto Serif CJK SC", Georgia, serif;
  background: #d4caba; color: #1a1a1a; line-height: 1.5;
  padding: 12px; min-height: 100vh; font-size: 17px;
}
.newspaper-wrapper {
  max-width: 1100px; margin: 0 auto; background: #f4efe6;
  box-shadow: 0 6px 24px rgba(0,0,0,0.12); overflow: hidden;
}
@media (prefers-color-scheme: dark) {
  body { background: #2a2520; color: #e8e0d0; }
  .newspaper-wrapper { background: #2a2520; }
}
.newspaper-content { padding: 20px 24px; }
.top-nav {
  display: flex; justify-content: space-between; align-items: center;
  padding: 10px 16px; background: #1a1a2e; color: white;
  font-family: "PingFang SC", sans-serif; font-size: 14px; flex-wrap: wrap; gap: 6px;
}
.top-nav a { color: #c9a96e; text-decoration: none; }
.masthead { text-align: center; padding: 24px 0 10px; border-bottom: 2px solid #1a1a2e; margin-bottom: 14px; }
.masthead-title {
  font-size: 2.8em; font-weight: 900; letter-spacing: 0.2em; color: #1a1a2e;
  text-shadow: 1px 1px 0 rgba(0,0,0,0.05);
}
.masthead-subtitle {
  font-size: 0.85em; color: #888; letter-spacing: 0.3em;
  font-family: "PingFang SC", sans-serif; margin-top: 4px;
}
.masthead-extra {
  display: flex; justify-content: center; gap: 20px;
  font-size: 0.75em; color: #888; margin-bottom: 8px;
  font-family: "PingFang SC", sans-serif;
}
.masthead-divider {
  display: flex; align-items: center; gap: 10px;
  justify-content: center; margin: 6px 0 16px;
  font-size: 0.75em; color: #888; font-family: "PingFang SC", sans-serif;
}
.dot { width: 4px; height: 4px; border-radius: 50%; background: #888; }
.section-header {
  font-size: 1.0em; font-weight: 700; color: #1a1a2e;
  border-bottom: 1px solid #c8b89a; padding-bottom: 4px;
  margin: 18px 0 10px; font-family: "PingFang SC", sans-serif;
}
.section-header.red { color: #c0392b; }
.news-columns { column-count: 2; column-gap: 1.2rem; column-rule: 1px solid #c8b89a; }
@media (max-width: 768px) { .news-columns { column-count: 1; } }
.article-card {
  break-inside: avoid; margin-bottom: 10px; padding: 8px;
  border-bottom: 1px solid rgba(200,184,154,0.3);
}
.article-title { font-size: 15px; font-weight: 700; line-height: 1.35; }
.article-title a { color: #1a1a1a; text-decoration: none; }
.article-summary { font-size: 13px; color: #444; margin-top: 3px; line-height: 1.35; }
.article-card.featured { background: rgba(200,184,154,0.15); padding: 10px; border-left: 3px solid #c0392b; }
.headline-section { margin-bottom: 14px; }
.headline-main h1 { font-size: 1.6em; line-height: 1.25; }
.headline-main h1 a { color: #1a1a1a; text-decoration: none; }
.headline-deck { font-size: 0.9em; color: #444; margin-top: 4px; }
.headline-meta { font-size: 0.7em; color: #888; margin-top: 4px; }
.sec-break { margin-top: 20px; padding-top: 12px; border-top: 2px solid #1a1a2e; }
footer {
  margin-top: 24px; padding-top: 12px; border-top: 2px solid #1a1a2e;
  text-align: center; font-size: 0.7em; color: #888;
  font-family: "PingFang SC", sans-serif;
}
@media print {
  .no-print { display: none !important; }
  body { background: white; padding: 0; }
  .newspaper-wrapper { box-shadow: none; }
}
</style>
</head>
<body>
{player_html}

<div class="top-nav no-print">
  <a href="../index.html">\U0001f4f0 {NEWSPAPER_NAME} \u00b7 \u5f52\u6863</a>
  <a href="/newspaper/" style="color:#c9a96e;text-decoration:none;font-weight:bold;">\U0001f504 \u66f4\u65b0</a>
  <span>{today} \u00b7 {edition_label}</span>
  <a href="#" onclick="window.print()">\U0001f5a8\ufe0f \u6253\u5370/\u4fdd\u5b58PDF</a>
</div>

<div class="newspaper-wrapper">
  <div class="newspaper-content">

    <header class="masthead">
      <div class="masthead-extra">
        <span>{today} \u00b7 {edition_label}</span>
        <span class="weather-widget">{weather}</span>
        <span>\u7b2c{serial}\u671f</span>
        <span style="color:#c9a96e;font-weight:600">{wc_text}</span>
      </div>
      <div class="masthead-title">\u26bd {NEWSPAPER_NAME} \u26bd</div>
      <div class="masthead-subtitle">\u4e16\u754c\u676f\u7279\u520a \u00b7 {NEWSPAPER_SLOGAN}</div>
    </header>

    <div class="masthead-divider">
      <span>\u6bcf\u65e5\u65b0\u95fb</span>
      <span class="dot"></span>
      <span>{edition_label}</span>
      <span class="dot"></span>
      <span>{today}</span>
    </div>

    <div class="headline-section">
      <div class="headline-main full-width">
        <div>
          <h1><a href="#">{headline}</a></h1>
          <p class="headline-deck">{headline_summary}</p>
          <p class="headline-meta">{edition_label} \u00b7 \u5934\u6761 \u00b7 {today}</p>
        </div>
      </div>
    </div>

    <div class="news-columns">
{section_html}
    </div>

    <footer class="newspaper-footer">
      <div class="footer-links">
        <a href="../index.html">\U0001f4f0 \u5f80\u671f\u5f52\u6863</a>
        <a href="#" onclick="window.print()">\U0001f5a8\ufe0f \u4e0b\u8f7dPDF</a>
        <a href="#">\U0001f4e7 \u8ba2\u9605</a>
      </div>
      <p>{NEWSPAPER_NAME} \u00b7 \u6bcf\u65e5\u81ea\u52a8\u51fa\u7248 \u00a9 2026</p>
      <p style="margin-top:4px;font-size:0.6rem;">\u6570\u636e\u6765\u6e90\uff1a22\u5bb6\u5168\u7403\u4e3b\u6d41\u5a92\u4f53 \u00b7 \u7531 AI \u7f16\u8bd1\u6574\u7406</p>
    </footer>

  </div>
</div>

</body>
</html>'''
    return (css_text
        .replace('{player_html}', player_html)
        .replace('{NEWSPAPER_NAME}', NEWSPAPER_NAME)
        .replace('{NEWSPAPER_SLOGAN}', NEWSPAPER_SLOGAN)
        .replace('{today}', today)
        .replace('{edition_label}', edition_label)
        .replace('{serial}', serial)
        .replace('{headline}', headline)
        .replace('{headline_summary}', headline_summary)
        .replace('{section_html}', section_html)
        .replace('{weather}', weather)
        .replace('{wc_text}', wc_text)
    )


def generate_index_page(editions: List[Dict]) -> str:
    """生成归档首页"""
    cards = []
    for entry in editions:
        date_str = entry.get("date", "")
        date_raw = entry.get("date_raw", "")
        morning = entry.get("morning", "")
        evening = entry.get("evening", "")
        items = []
        if morning:
            items.append(f'<a href="{morning}">\U0001f305 \u6668\u62a5</a>')
        if evening:
            items.append(f'<a href="{evening}">\U0001f306 \u665a\u62a5</a>')
        if not items:
            continue
        links = " ".join(items)
        cards.append(f'''    <div class="card">
      <div class="card-icon">{date_str[:4]}</div>
      <div class="card-body">
        <h3>{date_str}</h3>
        <div class="actions">{links}</div>
      </div>
    </div>''')
    
    html = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{NEWSPAPER_NAME} - \u5f52\u6863</title>
  <style>
body {{ background-color: #f4efe6; font-family: "PingFang SC", "Noto Serif CJK SC", Georgia, serif; color: #1a1a1a; }}
.container {{ max-width: 600px; margin: 0 auto; padding: 40px 16px; }}
h1 {{ text-align: center; font-size: 2em; color: var(--accent-red); margin-bottom: 5px; }}
.sub {{ text-align: center; color: var(--ink-light); margin-bottom: 30px; }}
.card {{ background: white; border-radius: 8px; padding: 16px 20px; margin: 10px 0;
        display: flex; gap: 15px; align-items: center; box-shadow: 0 1px 4px rgba(0,0,0,0.08); }}
.card-icon {{ font-size: 1.5em; color: var(--accent-gold); }}
.card-body {{ flex: 1; }}
.card-body h3 {{ margin: 0 0 5px; font-size: 1em; }}
.actions {{ display: flex; gap: 8px; }}
.actions a {{ padding: 4px 12px; border-radius: 4px; text-decoration: none; font-size: 0.85em;
             background: var(--accent-red); color: white; }}
.actions a:hover {{ opacity: 0.8; }}
.footer {{ text-align: center; padding: 30px; color: var(--ink-light); font-size: 0.8em; }}
</style>
</head>
<body>
<div class="container">
  <h1>\U0001f4f0 {NEWSPAPER_NAME}</h1>
  <div class="sub">{NEWSPAPER_SLOGAN} \u00b7 \u6bcf\u65e5\u81ea\u52a8\u51fa\u7248</div>
  {chr(10).join(cards)}
  <div class="footer">\u00a9 2026 {NEWSPAPER_NAME}</div>
</div>
</body>
</html>'''
    return html


def convert_md_to_newspaper(md_path: str, edition: str = "morning", output_dir: str = None) -> str:
    """主流程：MD → HTML"""
    with open(md_path, encoding="utf-8") as f:
        md_content = f.read()
    
    data = parse_daily_briefing(md_content)
    html = generate_newspaper(data, edition)
    
    date_raw = data.get("date_raw", datetime.now().strftime("%Y-%m-%d"))
    output_dir = output_dir or OUTPUT_DIR
    out_subdir = os.path.join(output_dir, date_raw)
    os.makedirs(out_subdir, exist_ok=True)
    
    output_file = os.path.join(out_subdir, f"{edition}.html")
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(html)
    
    print(f"\u2705 {NEWSPAPER_NAME}: {output_file} ({len(data['sections'])} \u7c7b, {sum(len(s['items']) for s in data['sections'])} \u6761)")
    return output_file


def update_index():
    """更新归档首页"""
    editions = []
    for item in sorted(os.listdir(OUTPUT_DIR), reverse=True):
        item_path = os.path.join(OUTPUT_DIR, item)
        if not os.path.isdir(item_path) or item.startswith('.') or item in ('assets', 'generator'):
            continue
        entry = {"date": "", "date_raw": item, "morning": "", "evening": ""}
        mf = os.path.join(item_path, "morning.html")
        ef = os.path.join(item_path, "evening.html")
        if os.path.exists(mf):
            entry["morning"] = f"{item}/morning.html"
            with open(mf, encoding='utf-8') as f:
                c = f.read()
            dm = re.search(r'(\d{4}\u5e74\d{2}\u6708\d{2}\u65e5)', c)
            if dm:
                entry["date"] = dm.group(1)
        if os.path.exists(ef):
            entry["evening"] = f"{item}/evening.html"
            if not entry["date"]:
                with open(ef, encoding='utf-8') as f:
                    de = re.search(r'(\d{4}\u5e74\d{2}\u6708\d{2}\u65e5)', f.read())
                if de:
                    entry["date"] = de.group(1)
        if entry["morning"] or entry["evening"]:
            editions.append(entry)
    
    idx_path = os.path.join(OUTPUT_DIR, "index.html")
    with open(idx_path, 'w', encoding='utf-8') as f:
        f.write(generate_index_page(editions))
    print(f"\u2705 \u5f52\u6863\u5df2\u66f4\u65b0: {idx_path} ({len(editions)} \u671f)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="\u8702\u5de2\u65e5\u62a5 \u7ecf\u5178\u62a5\u7eb8\u98ce\u683c\u751f\u6210\u5668")
    parser.add_argument("--input", "-i", help="\u8f93\u5165 Markdown \u6587\u4ef6\u8def\u5f84")
    parser.add_argument("--edition", "-e", choices=["morning", "evening"], default="morning")
    parser.add_argument("--update-index", action="store_true", help="\u4ec5\u66f4\u65b0\u5f52\u6863")
    parser.add_argument("--output", "-o", help="\u8f93\u51fa\u76ee\u5f55")
    args = parser.parse_args()
    if args.update_index:
        update_index()
    elif args.input:
        convert_md_to_newspaper(args.input, args.edition, args.output)
        update_index()
    else:
        print("\u8bf7\u6307\u5b9a --input \u6216 --update-index")
