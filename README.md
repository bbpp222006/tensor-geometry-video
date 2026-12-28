# 当信息有了长度：欧几里得张量几何入门（ManimCE 视频工程）

本仓库存放科普视频系列《当信息有了长度：欧几里得张量几何入门》的完整分镜剧本、PIL / ManimCE 渲染源码与关键审片图，对应预印本《张量渐近谱中的欧几里得几何》的 4 大核心定理。

## 系列规划与当前进度

| 集数 | 主题 | 对应定理 | 状态 |
| :---: | :--- | :--- | :---: |
| **EP01** | 《当信息有了长度：什么是「比特·米」？》 | 引出 `bit·m` 与 `1.732 vs 1.5` 悬念 | 已完成交付 |
| **EP02 上半场** | 《随机切一刀！证明三角形的 1.5 绝对下界》 | 定理 1（二维三角形下界：柯西投影 + 海关边境线积分 + 浪费对比） | Scene 02–04 ManimCE 已完成 |
| **EP02 下半场** | 《打破 1.732！用完全平方滤波构造 1.5 方案》 | 定理 1（二维三角形存在性：外框 $N$ 线 + $I+J+K=S$ + 完全平方拆分） | 剧本与分镜已完成，待制作 ManimCE |
| **EP03** | 《张量谱与弯曲空间》 | 定理 1 真身（施特拉森渐近谱）+ 定理 3（CAT(0) 与 Kirszbraun） | 待开始 |
| **EP04** | 《从芯片布线到金融危机》 | 定理 2（谱空间欧氏平直子空间）+ 定理 4（平均宽度唯一性） | 待开始 |

## 目录结构

```text
.
├── SESSION_HANDOFF.md                # 工作区交接文档、制作规范与本地工具链
├── video_ep1_bit_meter/              # EP01 渲染脚本、时间轴与封面图
└── video_ep2_random_cut/             # EP02 剧本、动态分镜说明与 ManimCE 场景
    ├── script_ep2.md                 # EP02 完整分镜剧本
    ├── EP02_分镜与动态说明.md          # 图文分镜与字幕时间轴说明
    ├── render_ep2_bgm.py             # BGM 与动态 SFX 合成参考管线
    └── manim_scenes/
        ├── ep2_scene02_manim.py      # Scene 02：柯西投影公式（CauchyScene02）
        ├── ep2_scene03_manim.py      # Scene 03：海关边境线与激光扫描（CustomsScene03）
        └── ep2_scene04_manim.py      # Scene 04：柯西填空与三方案积分对比（CauchyFillScene04）
```

## 本地渲染说明

环境要求：Python 3.12 + `ManimCE v0.22.1` + LaTeX（MiKTeX / TeX Live）+ `ffmpeg`。

```bash
cd video_ep2_random_cut/manim_scenes

# 渲染 EP02 上半场各幕（720p 30fps）
python -m manim -qm ep2_scene02_manim.py CauchyScene02
python -m manim -qm ep2_scene03_manim.py CustomsScene03
python -m manim -qm ep2_scene04_manim.py CauchyFillScene04
```

> 注：为保持仓库轻量，本仓库忽略了 `media/` 缓存及 `.mp4` / `.wav` / `.mp3` 大体积渲染产物，运行上述命令即可本地复现全部高清视频。
