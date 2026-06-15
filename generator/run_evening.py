#!/usr/bin/env python3
"""Lite newspaper HTML generator — evening edition"""
import re, os, sys
from datetime import datetime

INPUT  = os.path.expanduser("~/Desktop/每日简报/晚间简报-2026-05-31.md")
OUTPUT = os.path.expanduser("~/Desktop/每日报纸/2026-05-31/evening.html")
os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)

with open(INPUT, encoding='utf-8') as f:
    md = f.read()

lines = md.split('\n')

sections = []
current_section = None
current_items = []
total_items = 0
i = 0

while i < len(lines):
    line = lines[i]
    # Section header: ## 一、🌍 国际政治 / 地缘（13条）
    m = re.match(r'^##\s+\S+\s+(.+?)(?:\s+\((\d+)条\))?\s*$', line)
    if m:
        if current_section and current_items:
            sections.append((current_section_icon, current_section, current_items))
        # Extract the icon (emoji) and name
        rest = m.group(1).strip()
        # Check if there's an emoji at the start
        emoji_m = re.match(r'([\U0001F300-\U0001FFFF\U00002000-\U000020FF\u2600-\u27BF\uFE00-\uFE0F]+)\s*(.*)', rest)
        if emoji_m:
            current_section_icon = emoji_m.group(1)
            current_section = emoji_m.group(2).strip()
        else:
            current_section_icon = '📌'
            current_section = rest
        current_items = []
        i += 1
        continue
    # Items: ### 1.1 Title
    m = re.match(r'^###\s+(\d+\.\d+)\s+(.+)', line)
    if m and current_section is not None:
        title = m.group(2).strip()
        summary_parts = []
        i += 1
        while i < len(lines):
            sl = lines[i].strip()
            if not sl or sl.startswith('###') or sl.startswith('##') or sl.startswith('---'):
                break
            if sl.startswith('- 🔹 **Why This Matters**'):
                # Include WTM as part of summary
                wtm_text = sl.replace('- 🔹 **Why This Matters**:', '').replace('- 🔹 **Why This Matters**: ', '').strip()
                if wtm_text:
                    summary_parts.append(wtm_text)
            elif sl.startswith('-') or sl.startswith('•'):
                pass  # skip bullets
            else:
                if sl not in summary_parts:
                    summary_parts.append(sl)
            i += 1
        summary = ' '.join(summary_parts) if summary_parts else ''
        current_items.append({'title': title, 'summary': summary})
        total_items += 1
        continue
    # Table row data: | index | title | summary | 
    m = re.match(r'^\|\s*(\d+)\s*\|\s*(.*?)\s*\|\s*(.*?)\s*\|\s*$', line)
    if m and current_section is not None:
        num = int(m.group(1))
        title = m.group(2).strip()
        summary = m.group(3).strip()
        if title and not title.startswith('---') and not title.startswith('指数'):
            current_items.append({'title': title, 'summary': summary})
            total_items += 1
        i += 1
        continue
    i += 1

if current_section and current_items:
    sections.append((current_section_icon, current_section, current_items))

SECTION_COLORS = {
    '国际政治': '#c0392b', '中国': '#c0392b', '亚太': '#c0392b',
    'AI': '#2980b9', '模型': '#2980b9',
    '科技': '#2980b9', '互联网': '#2980b9',
    '财经': '#d4a017', '市场': '#d4a017',
    '商业': '#d4a017', '创投': '#d4a017',
    '安全': '#c0392b', '隐私': '#c0392b', '监管': '#c0392b',
    '开源': '#2980b9', '开发者': '#2980b9',
    '科学': '#27ae60', '环境': '#27ae60', '健康': '#27ae60',
    '文化': '#8e44ad', '社会': '#8e44ad', '娱乐': '#8e44ad',
}

def escape(s):
    return s.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;').replace('"','&quot;').replace("'",'&#39;')

def section_html(name, icon, items, color):
    cards = []
    for idx, item in enumerate(items):
        title = escape(item['title'])
        summary = escape(item['summary'])
        cards.append(f'''
<div class="news-card">
  <div class="card-num">{idx+1}</div>
  <div class="card-body">
    <h3 class="card-title">{title}</h3>
    <p class="card-summary">{summary}</p>
  </div>
</div>''')
    return f'''
<div class="section" style="--sec-color:{color}">
  <h2 class="section-title"><span class="section-icon">{icon}</span> {escape(name)} <span class="section-count">{len(items)}条</span></h2>
  {''.join(cards)}
</div>'''

section_htmls = []
for icon, name, items in sections:
    color = '#c0392b'
    for k, v in SECTION_COLORS.items():
        if k in name:
            color = v
            break
    section_htmls.append(section_html(name, icon, items, color))

today = '2026-05-31'

html = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>蜂巢日报 · 晚间版 · {today}</title>
<style>
:root {{
  --accent-red: #c0392b;
  --accent-blue: #2980b9;
  --accent-gold: #d4a017;
  --accent-green: #27ae60;
  --accent-purple: #8e44ad;
  --ink: #1a1a1a;
  --ink-light: #666;
  --bg: #d4caba;
  --paper: #f4efe6;
  --card-bg: #ffffff;
}}
* {{ margin:0; padding:0; box-sizing:border-box; }}
body {{
  font-family: "PingFang SC", "Noto Serif CJK SC", Georgia, serif;
  background: var(--bg); color: var(--ink); line-height: 1.6;
  padding: 10px; min-height: 100vh; font-size: 14px;
}}
.wrapper {{
  max-width: 900px; margin: 0 auto; background: var(--paper);
  box-shadow: 0 4px 20px rgba(0,0,0,0.1);
}}
.topnav {{
  display: flex; justify-content: space-between; align-items: center;
  padding: 8px 14px; background: #1a1a2e; color: #fff;
  font-size: 12px; flex-wrap: wrap; gap: 4px;
}}
.topnav a {{ color: #c9a96e; text-decoration: none; }}
.masthead {{
  text-align: center; padding: 18px 0 8px;
  border-bottom: 2px solid #1a1a2e; margin: 0 16px 10px;
}}
.masthead h1 {{
  font-size: 2em; font-weight: 900; letter-spacing: 0.15em;
  color: #1a1a2e;
}}
.masthead .sub {{
  font-size: 0.75em; color: var(--ink-light);
  letter-spacing: 0.3em; margin-top: 2px;
}}
.content {{ padding: 10px 16px 20px; }}
.section {{
  margin-bottom: 16px; padding: 10px 12px;
  background: var(--card-bg); border-radius: 6px;
  border-left: 4px solid var(--sec-color, var(--accent-red));
}}
.section-title {{
  font-size: 1.1em; color: var(--sec-color, var(--accent-red));
  margin-bottom: 8px; padding-bottom: 4px;
  border-bottom: 1px solid #eee;
}}
.section-icon {{ margin-right: 4px; }}
.section-count {{
  font-size: 0.65em; color: var(--ink-light);
  font-weight: normal; margin-left: 6px;
}}
.news-card {{
  display: flex; gap: 8px; padding: 6px 0;
  border-bottom: 1px solid #f0ece4;
}}
.news-card:last-child {{ border-bottom: none; }}
.card-num {{
  flex-shrink: 0; width: 22px; height: 22px;
  background: var(--sec-color, var(--accent-red));
  color: #fff; border-radius: 50%;
  display: flex; align-items: center; justify-content: center;
  font-size: 0.75em; font-weight: bold; margin-top: 2px;
}}
.card-body {{ flex: 1; }}
.card-title {{
  font-size: 0.9em; font-weight: 600; margin-bottom: 2px;
  line-height: 1.4;
}}
.card-summary {{
  font-size: 0.78em; color: var(--ink-light);
  line-height: 1.5;
}}
.footer {{
  text-align: center; padding: 14px; font-size: 0.72em;
  color: var(--ink-light);
  border-top: 1px solid #ddd; margin-top: 10px;
}}
@media (prefers-color-scheme: dark) {{
  body {{ background: #2a2520; color: #e8e0d0; }}
  .wrapper {{ background: #1e1a16; }}
  .masthead h1 {{ color: #c9a96e; }}
  .section {{ background: #2a2520; }}
  .news-card {{ border-color: #3a3530; }}
  .card-summary {{ color: #a09888; }}
  .card-title {{ color: #e8e0d0; }}
  .section-count {{ color: #888; }}
}}
@media (max-width: 600px) {{
  body {{ padding: 4px; font-size: 13px; }}
  .content {{ padding: 8px; }}
  .masthead h1 {{ font-size: 1.4em; }}
}}
</style>
</head>
<body>
<div class="wrapper">
<div class="topnav">
  <span>&#x1f30e; 每日晚间全球新闻简报</span>
  <span>{today}</span>
  <span><a href="evening.html">&#x1f4f0; 晚间版</a></span>
</div>
<div class="masthead">
  <h1>&#x1f4f0; 蜂巢日报</h1>
  <div class="sub">晚间版 · 全天复盘 + 趋势解读</div>
</div>
<div class="content">
  {''.join(section_htmls)}
</div>
<div class="footer">
  &#xa9; 2026 蜂巢日报 · 全球视野 每日新知<br>
  数据来源Reuters/BBC/Guardian/AP/Al Jazeera/TechCrunch/Wired/澎湃新闻等20+来源<br>
  自动采集生成 · 数据截至北京时间19:30
</div>
</div>
</body>
</html>'''

with open(OUTPUT, 'w', encoding='utf-8') as f:
    f.write(html)

print(f"Newspaper HTML generated: {OUTPUT}")
print(f"Total items: {total_items}, Sections: {len(sections)}")
for icon, name, items in sections:
    print(f"  - {icon} {name}: {len(items)} items")