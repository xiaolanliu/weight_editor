# Weight Space Lab

π0.5 × LIBERO 与 Qwen × RoboTwin：直接权重编辑的技术博客、交互结果与来源记录。

**博客：<https://xiaolanliu.github.io/weight_editor/>**  
[完整文章](docs/article.md) · [聚合JSON](docs/data/results.json) · [逐任务CSV](docs/data/results.csv) · [来源SHA256](docs/data/provenance.json)

## 结果快照 · 2026-11-04

| 实验 | 原模型 → 编辑后 | 边界 |
|---|---|---|
| π0.5 / LIBERO Long独立 | 0/100 → 0/100 | 未观察到改善 |
| π0.5 / Spatial独立 | 276/400 → 294/400 | +4.5 pp；双侧配对p=0.0535，尚不足确认稳定提升 |
| Qwen / RoboTwin提锅 | 两批均0/50 → 18/50 | 两批分别统计；小范围click对照逐场保持 |
| Qwen / RoboTwin全部50项 | 1128/2500 → 1064/2500 | −2.56 pp；局部收益伴随全量退化 |

编辑阶段没有反向传播或优化器，但基础模型已训练、方向构造使用校准数据。以上不是架构性能排名，不能将子集结果当作完整基准平均。后续π0.5随机种子复测未并入这个快照。

## 本地查看

无需构建或安装前端依赖：

```bash
python3 -m http.server 8080 --directory docs
```

打开 <http://127.0.0.1:8080>。站内资产均为相对路径，可托管于GitHub Pages项目子路径；字体和数据均本地加载。

GitHub Pages配置：从默认分支`master`的`/docs`发布。

## 目录

- `docs/index.html`、`style.css`、`app.js`：中文博客与响应式交互页面。
- `docs/article.md`：完整文章。
- `docs/data/`：四组比较、80行逐任务聚合数据及来源哈希。
- `docs/assets/`：字体许可和真实实验图像。
- `scripts/export_results.py`：从原项目已验收文件重新导出快照，校验来源；不运行策略或仿真。
- `scripts/verify.py`：数据与资源检查。
- `scripts/browser_check.cjs`：桌面、手机布局及交互检查；需要可用的Playwright环境。

数据导出需要原始项目目录：

```bash
python3 scripts/export_results.py --pi-project /path/to/edit_pi --qwen-project /path/to/weight_space
python3 scripts/update_font.py  # 内容更新后补齐字体字符；需访问Google Fonts
python3 scripts/verify.py
```

本仓库不是完整实验归档，不包含模型权重、全部逐回合轨迹、仿真资产或运行环境。来源SHA标识已审阅文件，不能代替完整重跑所需依赖。真实图像仅用于解释指定案例；不作为总体提升的单独证据。
