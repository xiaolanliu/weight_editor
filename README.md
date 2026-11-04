# 机器人权重编辑博客

公开博客：<https://robot-weight-editing.xiaolanliu-xjtu.chatgpt.site/>

此仓库为私有源码，公开展示仅由 Sites 提供。GitHub Pages 在转为私有后不再作为发布渠道。

页面从两个具体编辑开始，介绍离线分析模型如何根据失败轨迹选择动作头，再讨论 π0.5 的 LIBERO Spatial 与 Qwen 的 RoboTwin 结果。π0.5 仅讨论 Spatial。页面不提供仓库入口、内部证书或原始档案下载。

## 本地阅读

```bash
python3 -m http.server 8080 --directory docs
```

- `docs/`：唯一的公开静态目录；包括交互所需的聚合数据、实验图像和字体。
- `research/`：私有的聚合记录、来源、文章历史与验证回执，不包含在发布包中。
- `scripts/`：导出、字体更新及数据和浏览器检查。
- `.openai/hosting.json`：已登记的 Sites 身份与静态目录，后续沿用此ID。

```bash
python3 scripts/export_results.py --pi-project /path/to/edit_pi --qwen-project /path/to/weight_space
python3 scripts/update_font.py
python3 scripts/verify.py
```

字体子集更新需要访问 Google Fonts。网页运行时没有外部字体或第三方脚本请求。部署使用 Sites 的 source helper；先用 `scripts/build_site.py` 将 `docs/` 复制到 `dist/`，只打包这一静态输出，不打包私有研究档案。模型权重和完整逐回合轨迹不在本仓库中。
