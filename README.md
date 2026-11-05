# 机器人权重编辑博客

公开博客：<https://xiaolanliu.github.io/weight-editor-blog/>

此仓库保持私有。公开博客由独立的 GitHub Pages 发布仓库提供，仅包含压缩的HTML、CSS、JS、字体与实验图片，无需ChatGPT或GitHub登录。发布仓库不包含本项目源码、实验脚本、研究档案和源码映射；浏览器接收的前端文件本身仍可被查看。

页面从两个具体编辑开始，介绍离线分析模型如何根据失败轨迹选择动作头，再讨论 π0.5 的 LIBERO Spatial 与 Qwen 的 RoboTwin 结果。π0.5 仅讨论 Spatial。页面不提供仓库入口、内部证书或原始档案下载。

## 本地阅读

```bash
python3 -m http.server 8080 --directory docs
```

- `docs/`：网页维护目录；包含交互数据、实验图像和字体，经压缩构建后发布。
- `research/`：私有的聚合记录、来源、文章历史与验证回执，不包含在发布包中。
- `scripts/`：导出、字体更新及数据和浏览器检查。
- `.openai/hosting.json`：旧 Sites 发布身份与静态目录，保留以追踪历史。

```bash
python3 scripts/export_results.py --pi-project /path/to/edit_pi --qwen-project /path/to/weight_space
python3 scripts/update_font.py
python3 scripts/verify.py
```

字体子集更新需要访问 Google Fonts。字体本地加载；文末浏览量通过不蒜子官方脚本记录页面PV，刷新会累计，非独立访客数。统计从启用后开始，服务不可用时显示“—”。主发布使用独立的 GitHub Pages 产物仓库，只上传 `public-dist/` 中经过允许清单检查的文件，不上传私有研究档案。模型权重和完整逐回合轨迹不在本仓库中。

## 匿名发布

1. 使用 `scripts/build_public.py --esbuild /path/to/esbuild` 生成 `public-dist/`。
2. 本地验证压缩后的页面，随后运行 `GH_BIN=/path/to/gh python3 scripts/publish_public.py`。
3. 等待 GitHub Pages 构建，并用新的无登录浏览器上下文核验公开地址。

该流程只上传 `research/public-build.json` 中列出的9个发布文件。`weight_editor` 不改变私有状态。Sites保留为旧发布记录，不作为匿名访问的主入口。

## Star 计数

右上角的入口指向公开发布仓库 `xiaolanliu/weight-editor-blog`。Star数量从GitHub公开API读取，无令牌、Cookie或用户标识，缓存15分钟。暂时无法读取时显示“—”，链接仍可用；不会把点击链接计作成功Star。阅读博客无需登录，实际Star操作由GitHub处理。

## 小红书素材

`promotion/xiaohongshu_20261104/` 包含六张1080×1440竖图、可复制正文、标题与评论备选、可编辑HTML和准确SVG图表。Spatial只讨论前两轮，明确不证明稳定提升。素材已准备，未向社交平台自动发帖。

生成图片：先运行 `scripts/build_xhs.py`，再用包含matplotlib的Python运行 `scripts/plot_xhs.py`，最后使用Playwright执行 `scripts/render_xhs.cjs`。PNG与发布ZIP为本地生成文件，不进入公开网页目录。

## 内网汇报版

`intranet/` 为独立的内部汇报网页，采用深蓝与浅灰蓝配色，保留编辑方法、阶段结论、实验分析与逐任务交互，不加载对外推广或统计服务。此目录不在公开博客的发布允许清单内。

运行 `python3 scripts/build_intranet.py` 可生成静态目录、可离线双击的 `机器人权重编辑_汇报版.html` 和内网部署ZIP。单文件内嵌字体、图片与交互数据；内网部署方式见 `intranet/README.txt`。右上角可打印或另存为PDF。使用现有Playwright环境运行 `scripts/check_intranet.cjs` 检查静态目录与离线单文件。
