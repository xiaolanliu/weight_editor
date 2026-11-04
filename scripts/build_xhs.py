"""Prepare editable, data-grounded social cards and copy; no social posting."""
from pathlib import Path
import json
import re
import urllib.parse
import urllib.request

root=Path(__file__).resolve().parents[1];out=root/'promotion/xiaohongshu_20261104'
out.mkdir(parents=True,exist_ok=True)
css='''
@font-face{font-family:Note;src:url('assets/promo.ttf')}*{box-sizing:border-box}body{margin:0;background:#e0e5d8;font-family:Note,sans-serif;color:#344b3c}.card{width:1080px;height:1440px;background:#f8f9f2;position:relative;padding:70px 72px;overflow:hidden;margin:0 0 40px;display:flex;flex-direction:column}.kicker{font-size:24px;letter-spacing:3px;color:#809171;margin-bottom:38px}.page{position:absolute;right:72px;top:70px;color:#8e9c81;font:24px Georgia}h1,h2,h3,p{margin:0}h1{font-size:94px;line-height:1.32;letter-spacing:-4px}h2{font-size:76px;line-height:1.4;letter-spacing:-2px}h3{font-size:37px;line-height:1.6}.accent{color:#ce8954}.green{color:#7c9669}.lead{font-size:33px;line-height:1.9;margin-top:30px;color:#6b7d60}.foot{margin-top:auto;border-top:1px solid #d8e1cd;padding-top:23px;font-size:24px;line-height:1.8;color:#89977b}.tag{display:inline-block;font-size:24px;border:1px solid #ccd9be;border-radius:7px;padding:8px 17px;margin-top:25px;align-self:flex-start}.hero-photo{width:936px;height:234px;object-fit:contain;margin-top:35px}.hero-number{font-size:112px;line-height:1.3;color:#c98552;letter-spacing:-3px}.hero-number small{font-size:34px;letter-spacing:0}.hero-stat{padding:27px 30px;background:#edf2e5;border-radius:12px;margin-top:30px}.hero-stat p{font-size:30px;line-height:1.8;margin-top:10px}.note{font-size:26px;line-height:1.85;color:#7c896e;margin-top:20px}.steps{margin-top:35px}.step{padding:24px 0;border-top:1px solid #dbe2d3;display:flex;gap:24px}.step b{font:40px Georgia;color:#b3bfa5}.step p{font-size:29px;line-height:1.85;color:#728367}.dark{background:#344b3c;color:#eaf0df;border-radius:12px;padding:28px;margin-top:26px}.dark p{font-size:28px;line-height:1.9}.code{font:24px/1.9 monospace;white-space:pre-wrap;overflow-wrap:anywhere;color:#dce9ce;margin-top:15px}.photo{border:1px solid #d8e1cd;border-radius:10px;background:#fffef9;overflow:hidden;margin-top:26px}.photo-label{display:flex;justify-content:space-between;font-size:27px;padding:17px 25px}.photo img{display:block;width:936px;height:234px;object-fit:contain}.big{font-size:108px;line-height:1.35;margin-top:24px;color:#c98552;letter-spacing:-3px}.big small{font-size:35px;letter-spacing:0}.chart{width:936px;height:auto;display:block;margin-top:20px}.stats{display:flex;gap:20px;margin-top:25px}.stats>div{flex:1;background:#edf2e5;border:1px solid #dce5d1;border-radius:9px;padding:19px}.stats b{font-size:47px;display:block;line-height:1.5}.stats span{font-size:25px;color:#7b8c6e}.warning{background:#f2e9dc;border-left:5px solid #cd8959;padding:22px 28px;margin-top:25px}.warning p{font-size:30px;line-height:1.8}.rounds{display:flex;gap:20px;margin-top:26px}.rounds>div{flex:1;background:#edf2e5;border-radius:9px;padding:20px 23px}.rounds strong{font-size:52px;color:#81996f;display:block}.rounds p{font-size:26px;margin-top:8px}.lesson{border-top:1px solid #dbe3d1;padding:25px 0}.lesson strong{font-size:36px;display:block;margin-bottom:10px}.lesson p{font-size:29px;line-height:1.85;color:#7b8c6c}.url{font:29px/1.8 monospace;overflow-wrap:anywhere;margin-top:20px}.endbox{background:#eaf0df;border:1px solid #d9e3cb;padding:28px;border-radius:12px;margin-top:25px}.endbox p{font-size:30px;line-height:1.85}.small-title{font-size:29px;color:#809171}.subtle{font-size:25px;color:#87947a;line-height:1.8;margin-top:15px}
'''
css += '.card>*{flex-shrink:0}#card-2 h2{font-size:70px;line-height:1.3}#card-2 .steps{margin-top:25px}#card-2 .step{padding:18px 0}#card-2 h3{font-size:32px;line-height:1.5}#card-2 .step p{font-size:25px;line-height:1.7}#card-2 .dark p{font-size:26px;line-height:1.7}#card-2 .note{font-size:24px;line-height:1.7}#card-3 h2{font-size:68px;line-height:1.3}#card-3 .photo{margin-top:18px}#card-3 .photo img{height:206px}#card-3 .photo-label{font-size:24px;padding:12px 25px}#card-3 .note{font-size:24px;line-height:1.7}#card-3 .dark{padding:20px;margin-top:20px}#card-3 .dark p{font-size:26px;line-height:1.6}#card-4 h2{font-size:70px;line-height:1.25}#card-4 .big{font-size:80px;margin-top:10px}#card-4 .stats{margin-top:15px}#card-4 .stats b{font-size:36px}#card-4 .stats span{font-size:22px}#card-4 .warning{padding:14px 22px;margin-top:15px}#card-4 .warning p{font-size:26px;line-height:1.7}#card-4 .note{font-size:24px;line-height:1.7;margin-top:10px}#card-5 h2,#card-6 h2{font-size:68px;line-height:1.3}#card-5 .rounds{margin-top:20px}#card-5 .rounds>div{padding:14px 20px}#card-5 .rounds strong{font-size:44px}#card-5 .rounds p{font-size:24px}#card-5 .warning{padding:16px 22px;margin-top:20px}#card-5 .warning p{font-size:27px;line-height:1.7}#card-5 .note{font-size:23px;line-height:1.7;margin-top:15px}#card-6 .lesson{padding:14px 0}#card-6 .lesson strong{font-size:32px;line-height:1.5;margin-bottom:6px}#card-6 .lesson p{font-size:26px;line-height:1.7}#card-6 .endbox{padding:20px;margin-top:20px}#card-6 .endbox p{font-size:26px;line-height:1.7}#card-6 .url{font-size:25px;line-height:1.6}#card-6 .subtle{font-size:24px;line-height:1.7}'

css += '#card-1 h1{font-size:86px}#card-1 .lead{font-size:30px;line-height:1.7}#card-1 .hero-photo{height:216px;margin-top:25px}#card-1 .hero-stat{padding:20px 27px;margin-top:20px}#card-1 .hero-number{font-size:96px}#card-1 .hero-stat p{font-size:28px;line-height:1.5}'

cards=[
'''<p class="kicker">具身智能 / 一次真实实验</p><h1>不重新训练，<br>让模型自己<br><span class="accent">改机器人权重</span></h1><p class="lead">模型分析失败轨迹后，<br>把修改位置转向了动作头。</p><img class="hero-photo" src="assets/qwen-edited.jpg"><div class="hero-stat"><div class="hero-number">0 → 36%<small> 提锅成功率</small></div><p>两批测试，各从0/50变为18/50。</p></div><p class="note">这是RoboTwin目标任务的局部收益。<br>全量表现下降，不是通用能力提升。</p>''',
'''<p class="kicker">01 / 模型为什么这样选</p><h2>从VLM骨干，<br>转向更直接的<br><span class="green">动作头输出</span></h2><div class="steps"><div class="step"><b>1</b><div><h3>先看失败发生在哪</h3><p>提锅时，还没靠近把手，双爪就闭合了。</p></div></div><div class="step"><b>2</b><div><h3>内部投影修改收益不充分</h3><p>模型继续沿动作与激活分析，自行调整干预位置。</p></div></div><div class="step"><b>3</b><div><h3>只写入固定的权重修改</h3><p>π0.5改1个偏置；Qwen改2行夹爪权重。推理时不覆盖动作。</p></div></div></div><div class="dark"><p>我们给的是改进目标，<br>修改位置由模型离线分析后选择。</p></div><p class="note">编辑阶段无反向传播；基础模型已训练，<br>分析仍需要校准数据与仿真。</p>''',
'''<p class="kicker">02 / 回到动作现场</p><h2>一次过早闭爪，<br><span class="accent">真的能被修正吗？</span></h2><div class="photo"><div class="photo-label"><span>原权重</span><span>400步 · 失败</span></div><img src="assets/qwen-baseline.jpg"></div><div class="photo"><div class="photo-label"><span>修改后</span><span>85步 · 成功</span></div><img src="assets/qwen-edited.jpg"></div><p class="note">同一提锅场景，种子140000。<br>三路相机真实终止帧，时间不同。</p><div class="dark"><p>前13步动作相同<br>第14步：夹爪动作首次不同<br>第17步：关节动作也开始变化</p></div>''',
'''<p class="kicker">03 / 最需要保留的反面结果</p><h2>提锅修好了，<br>全量却<span class="accent">退步了</span></h2><div class="big">−2.56<small> 个百分点</small></div><img class="chart" src="assets/qwen_full.svg"><div class="stats"><div><b>2 / 9 / 39</b><span>任务改善 / 退化 / 持平</span></div></div><div class="warning"><p>新增成功24场，丢失成功88场。<br>两项click对照不变，仍然漏掉了<br>抓取与交接任务的跨任务副作用。</p></div><p class="note">50任务，每任务每模型50场，共5000场。<br>差值95%区间：[−3.24, −1.88]个百分点。</p>''',
'''<p class="kicker">04 / π0.5 · LIBERO Spatial</p><h2>前两轮都有提高，<br><span class="green">仍不能叫稳定提升</span></h2><img class="chart" src="assets/spatial_two_rounds.svg"><div class="rounds"><div><span class="small-title">第一轮</span><strong>+4.5 pp</strong><p>276/400 → 294/400</p><p>配对 p=0.0535</p></div><div><span class="small-title">第二轮</span><strong>+2.5 pp</strong><p>262/400 → 272/400</p><p>配对 p=0.3019</p></div></div><div class="warning"><p>两轮点估计都为正，<br>但统计证据仍不足以确认稳定收益。</p></div><p class="note">本文只讨论前两轮。复用相同400个初态，<br>只换策略随机种子，不是800个独立初态。<br>第二轮为看到首轮结果后的追加复测。</p>''',
'''<p class="kicker">05 / 这次更想讨论什么</p><h2>能改哪几行，<br>也要看<span class="accent">影响了谁</span></h2><div class="steps"><div class="lesson"><strong>局部收益，要看复测</strong><p>目标任务救回了多少？换一批场景后，收益还在吗？</p></div><div class="lesson"><strong>正常对照，不能代替全量回归</strong><p>只看提锅与click，会漏掉其他任务的退化。</p></div><div class="lesson"><strong>不稳定与失败，也值得写出来</strong><p>明确编辑做到了什么，才能继续讨论该加哪些约束。</p></div></div><div class="endbox"><p>完整方法、真实案例与逐任务交互图表<br>已整理成博客，打开即可匿名阅读。</p><div class="url">xiaolanliu.github.io/<br>weight-editor-blog/</div></div><p class="subtle">你会先约束修改幅度，<br>还是补充更多正常状态来保护？</p>'''
]
html='<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>小红书图文素材</title><style>'+css+'</style><body>'
for i,body in enumerate(cards,1):
 html+=f'<section class="card" id="card-{i}"><span class="page">{i:02d} / 06</span>'+body+'<div class="foot">机器人权重编辑实验 · 2026.11.04<br>真实仿真数据 / 编辑阶段无梯度训练</div></section>'
html+='</body></html>'
(out/'cards.html').write_text(html)
caption='''不重训，能把机器人救回来吗？🤖

最近我们试了一件挺有意思的事：让模型自己看失败轨迹和激活，决定改哪些权重。

它先探索过VLM骨干，后来发现提锅时存在“还没靠近把手就闭爪”的问题，于是自行转向动作头的夹爪输出。

🧪 最直观的变化：
Qwen在RoboTwin的提锅任务，两批不同种子测试都从0/50变成18/50，也就是0%→36%。两项click对照的逐场成败保持一致。

但我们没有停在成功案例。
扩大到全部50项任务后，总体成功率反而从45.12%降到42.56%。提锅收益还在，其他抓取与交接任务却出现明显退化。

π0.5在LIBERO Spatial的前两轮分别提高4.5和2.5个百分点。两轮都为正，但检验未达到0.05阈值，仍不足以确认稳定提升。这里复用相同400个初态，不是800个独立初态。

这次更想讨论的是：一个有效的局部修复，怎样才能少伤到别的任务？

把方法、失败和逐任务涨跌都整理成了交互博客，不用登录就能看。欢迎做VLA、机器人和模型编辑的朋友一起交流～

#具身智能 #机器人 #大模型 #VLA #机器学习 #科研日常 #权重编辑
'''
(out/'正文_可直接复制.txt').write_text(caption)
(out/'标题与评论.txt').write_text('''推荐标题：不重训，能把机器人救回来吗？
备选标题1：让模型自己改权重，救回18场提锅
备选标题2：提锅变好了，机器人全量表现却降了

补充评论：
完整方法和可交互结果：https://xiaolanliu.github.io/weight-editor-blog/
图5仅讨论Spatial前两轮。两轮复用同一批400个初态，只改变策略随机种子，不应当作800个独立初态；目前不能确认稳定收益。

简短版：
不重新训练，让模型自己分析失败并修改动作头。Qwen提锅两批均从0/50提升到18/50，但全50任务成功率下降2.56个百分点。π0.5 Spatial前两轮点估计为正，稳定收益仍未证实。我们把成功与代价一起放进了交互博客，欢迎讨论。
''')
(out/'README.md').write_text('''# 小红书发布素材

建议按01→06顺序发布六张1080×1440竖图。01为封面，03为真实案例，04展示全量局限，05只讨论Spatial前两轮。正文和补充评论分别保存在两个txt文件中，可直接复制后按账号口吻微调。

图片由HTML排版、Matplotlib数据图和真实仿真帧组成，没有生成虚构实验照片。三路相机终止画面时间不同。Qwen两批18/50分别统计，不能把局部任务提升写成全部任务提升。

Spatial只使用前两轮；不宣称稳定提升，不将复用的初态当成独立样本。原数据和来源见私有项目的research目录。

cards.html为可编辑源稿，assets中保留字体许可和SVG图表。contact-sheet.png为浏览用总览，不建议代替六张原图上传。素材已准备，未代为发布任何帖子。
''')
chars=''.join(sorted({c for c in html if c>=' '}))
url='https://fonts.googleapis.com/css2?family=Noto+Sans+SC:wght@400&text='+urllib.parse.quote(chars)
with urllib.request.urlopen(url,timeout=30) as r:fontcss=r.read().decode()
fonturl=re.findall(r'url\(([^)]+)\)',fontcss)[0]
with urllib.request.urlopen(fonturl,timeout=30) as r:(out/'assets/promo.ttf').write_bytes(r.read())
print(f'Prepared6editable cards and copy. Caption length: {len(caption)}characters.')
