"""Build the isolated internal report, standalone HTML and offline deployment ZIP."""
import base64
import hashlib
import json
from pathlib import Path
import re
import shutil
import urllib.parse
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / 'docs'
OUT = ROOT / 'intranet'
OUT.mkdir(exist_ok=True)
(OUT / 'assets').mkdir(exist_ok=True)
(OUT / 'data').mkdir(exist_ok=True)

html = (DOCS / 'index.html').read_text()
html = html.replace('<title>从失败动作出发，直接修改模型权重</title>', '<title>机器人模型权重编辑 · 阶段研究汇报</title>')
html = re.sub(r'<link rel="icon"[^>]+>', '', html)
html = html.replace('href="style.css"', 'href="report.css"')
html = html.replace('<script src="social.js" defer></script>', '').replace('<script src="views.js" defer></script>', '')
html = re.sub(r'<header>.*?</header>', '''<header><nav class="shell report-nav" aria-label="汇报导航"><span class="report-label">机器人模型权重编辑</span><div class="report-links"><a href="#edits">编辑方法</a><a href="#overview">主要结论</a><a href="#pi05">Spatial</a><a href="#qwen">RoboTwin</a><a href="#explorer">任务明细</a></div><div class="report-tools"><button type="button" id="print-report">打印 / PDF</button></div></nav></header>''', html, flags=re.S)
html = re.sub(r'<section class="shell essay-opening">.*?</section>', '''<section class="report-hero"><div class="shell hero-inner"><p class="report-kicker">阶段研究汇报 · 机器人模型权重编辑</p><h1>从失败轨迹出发，<br>探索机器人模型的局部修正</h1><p class="essay-lead">让分析模型定位失败原因，自行选择权重修改位置。两种架构的实验都将干预落在动作头：π0.5修改一个夹爪偏置，Qwen修改两行夹爪输出权重。</p><div class="hero-meta"><span>实验结果截至 2026.11.04</span><span>π0.5 / LIBERO Spatial</span><span>Qwen / RoboTwin</span></div></div></section>''', html, flags=re.S)
html = html.replace('<section id="edits" class="shell editing-first">', '<section id="edits" class="shell editing-first"><div class="section-heading"><p class="section-number">编辑方法</p><h2>具体修改直接作用于动作输出</h2></div>')
overview = '''<section id="overview" class="section overview"><div class="shell"><div class="reading-text"><p class="section-number">主要结论</p><h2>局部修正有效，但收益有明确边界</h2><p>修改在离线分析阶段完成，不经过梯度训练；评测时使用固定权重。当前证据支持继续研究有约束的局部修正，尚不支持直接替换通用模型权重。</p></div><div class="overview-grid"><article class="overview-item"><h3>π0.5 · Spatial前两轮</h3><strong>+4.5 / +2.5 <small>pp</small></strong><p>两轮点估计均为正，但配对检验均未达0.05阈值，尚不能确认稳定提升。</p></article><article class="overview-item"><h3>Qwen · 目标提锅任务</h3><strong>0% → 36%</strong><p>同一修改在两批不同场景种子中均从0/50提高到18/50。</p></article><article class="overview-item risk"><h3>Qwen · 全部50项任务</h3><strong>−2.56 <small>pp</small></strong><p>总体成功率45.12%→42.56%；2项改善、9项退化、39项持平。</p></article></div><p class="decision-note"><strong>阶段判断：</strong>动作头提供了可解释、可核查的干预位置；下一阶段的重点是保留目标收益，同时约束其他任务的退化。</p></div></section>'''
html = html.replace('<section id="reasoning"', overview + '\n<section id="reasoning"', 1)
for old, new in {
    '修改位置，是模型分析之后选出来的': '分析模型根据失败轨迹，自行将修改转向动作头',
    '改一个偏置后，成功率提高了多少？': '单参数编辑：前两轮正向变化，稳定性仍待验证',
    '提锅的关键，不是一直开爪': '目标任务改善可复现，全量任务存在退化',
    '哪些任务得到了帮助，哪些没有？': '逐任务核查收益与退化',
    '06 · 这次尝试留下的问题': '06 · 阶段判断与下一步',
    '本文只讨论前两轮。': '本次汇报仅采用前两轮结果。',
    '本文是2026年11月4日结果快照': '本次汇报使用2026年11月4日结果快照',
}.items():
    html = html.replace(old, new)
# Keep the attribution and model identifier as text; the report makes no external requests.
html = re.sub(r'<a href="https?://[^\"]+">(.*?)</a>', r'\1', html)
results = (DOCS / 'data/results.js').read_text()
data = json.loads(results.split('=', 1)[1].strip().rstrip(';'))
cards = []
for r in data['spatial_rounds']['rounds']:
    n = r['n']
    rows = ''.join(f'<div class="round-line {cls}"><span>{name}</span><i><b style="width:{100*r[key]/n:.1f}%"></b></i><strong>{100*r[key]/n:.1f}%</strong></div>' for name, key, cls in [('原模型', 'baseline', ''), ('修改后', 'edited', 'edited')])
    cards.append(f'<article class="round-card"><h3>第{r["round"]}轮 · {n}对场景</h3>{rows}<p>{r["baseline"]}/{n} → {r["edited"]}/{n} · +{r["delta_pp"]:.1f} pp · p={r["p"]:.4f}</p></article>')
html = html.replace('<div class="reading-text"><p>首轮点估计', '<div class="round-comparison" aria-label="Spatial前两轮配对结果">' + ''.join(cards) + '</div><div class="reading-text"><p>首轮点估计', 1)
next_steps = '''<div class="shell"><div class="next-steps"><article><h3>扩大正常状态覆盖</h3><p>将退化任务中的正确闭爪状态加入分析，检查目标方向在这些状态上的响应。</p></article><article><h3>约束修改幅度与作用范围</h3><p>比较不同扰动约束下的提锅收益与非目标任务损失，避免仅按修改行数判断风险。</p></article><article><h3>重新独立验证</h3><p>固定方案和统计口径后，用新的场景与策略随机种子验证，保留全量任务检查。</p></article></div></div>'''
html = html.replace('</article></main>', next_steps + '</article></main>')
html = re.sub(r'<footer.*?</footer>', '<footer class="shell report-footer"><span>机器人模型权重编辑 · 内部汇报版</span><span>结果快照：2026.11.04 · 汇报版制作：2026.11.05</span><a href="#main">返回开头 ↑</a></footer>', html, flags=re.S)
html = '\n'.join(line.rstrip() for line in html.splitlines()) + '\n'
# Only local assets are permitted, including for future edits of the source blog.
assert not re.search(r'(?:href|src)=["\'](?:https?:)?//', html)
assert not re.search(r'github|\bstar\b|busuanzi|第三轮|libero.long', html, re.I)
(OUT / 'index.html').write_text(html)
(OUT / 'data/results.js').write_text(results)
app = (DOCS / 'app.js').read_text() + "\ndocument.querySelector('#print-report').addEventListener('click',()=>window.print());\n"
(OUT / 'app.js').write_text(app)
for name in ('qwen-baseline.jpg', 'qwen-edited.jpg', 'FONT_LICENSE.txt'):
    shutil.copy2(DOCS / 'assets' / name, OUT / 'assets' / name)

# An independent font subset keeps newly added report text readable without a network.
chars = ''.join(sorted(set(c for c in html + app + results if c >= ' ' and c not in '\\<>')))
font_path = OUT / 'assets/report-cjk.ttf'
stamp = OUT / 'assets/font-characters.sha256'
digest = hashlib.sha256(chars.encode()).hexdigest()
if not font_path.exists() or not stamp.exists() or stamp.read_text().strip() != digest:
    url = 'https://fonts.googleapis.com/css2?family=Noto+Sans+SC:wght@400&text=' + urllib.parse.quote(chars)
    with urllib.request.urlopen(url, timeout=40) as response:
        font_css = response.read().decode()
    urls = re.findall(r'url\(([^)]+)\)', font_css)
    assert len(urls) == 1
    with urllib.request.urlopen(urls[0], timeout=40) as response:
        font = response.read()
    assert font[:4] == b'\x00\x01\x00\x00'
    font_path.write_bytes(font)
    stamp.write_text(digest + '\n')

css = (OUT / 'report.css').read_text()
font_data = base64.b64encode(font_path.read_bytes()).decode()
inline_css = css.replace('assets/report-cjk.ttf', 'data:font/ttf;base64,' + font_data)
standalone = html.replace('<link rel="stylesheet" href="report.css">', '<style>' + inline_css + '</style>')
standalone = standalone.replace('<script src="data/results.js" defer></script><script src="app.js" defer></script>', '')
standalone = standalone.replace('</body>', '<script>' + results + '\n' + app + '</script></body>')
for name in ('qwen-baseline.jpg', 'qwen-edited.jpg'):
    standalone = standalone.replace('src="assets/' + name + '"', 'src="data:image/jpeg;base64,' + base64.b64encode((OUT / 'assets' / name).read_bytes()).decode() + '"')
single = OUT / '机器人权重编辑_汇报版.html'
single.write_text(standalone)
files = ['index.html', 'report.css', 'app.js', 'data/results.js', 'assets/report-cjk.ttf', 'assets/FONT_LICENSE.txt', 'assets/qwen-baseline.jpg', 'assets/qwen-edited.jpg', 'README.txt', single.name]
archive = OUT / '机器人权重编辑_内网汇报包.zip'
with zipfile.ZipFile(archive, 'w', zipfile.ZIP_DEFLATED) as z:
    for name in files:
        z.write(OUT / name, name)
print(f'Internal report: {OUT / "index.html"}')
print(f'Offline HTML: {single} ({single.stat().st_size:,} bytes)')
print(f'Deployment archive: {archive} ({archive.stat().st_size:,} bytes)')
