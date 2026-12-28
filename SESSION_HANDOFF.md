# 《当信息有了长度：欧几里得张量几何入门》工作区交接文档

> **用途**：本文件汇总了自 `default-workspace`（原会话 `session-8e259526-82be-4604-9214-f62a8e4cd56c`）迁入「张量几何视频」工作区（`D:\codex\张量几何视频`）的全部背景、制作规范、本地工具链与当前进度。在「张量几何视频」工作区的新会话中直接 `@SESSION_HANDOFF.md` 即可无缝接续制作。

---

## 1. 用户偏好与内容红线
- **背景**：光电工科研究生，偏好简体中文，喜欢**直观物理/工程类比**（光纤、平行光余弦投影、海关边境线、芯片布线、鸽子协议、硬盘卡车）+ **零黑盒严谨数学推导**（明确区分严格定理与类比边界，不跳步、不夸大）。
- **视频制作风格**：
  - **不要人声 TTS 配音**，采用 **紧凑内嵌硬字幕 + 44.1 kHz 立体声氛围 BGM + 画面同步动态音效**；
  - 视觉延续 **3Blue1Brown 深蓝网格霓虹风**（`#0B0F1A` 背景，青/金/翠绿/紫/珊瑚红变量同色映射，`1280×720` · `30 fps`）。
- **事实核查红线**：
  - RFC 1149 是 1990 年愚人节实验文档（非正式标准）；
  - `1.732 → 1.5 bit·m` 的突破严格限定在**代数张量 / 量子纠缠导线**（支持线性叠加与多拷贝渐近子秩）模型下，而非经典单向鸽子。

---

## 2. 四集系列规划与理论映射
对应 OpenAI 2026 年 11–12 月预印本《张量渐近谱中的欧几里得几何》4 大核心定理（定理 1 欧氏价格与平均宽度、定理 2 谱空间欧氏平直子空间、定理 3 CAT(0) 曲率障碍与 Kirszbraun 封杀路由器、定理 4 平均宽度唯一性）：

1. **EP01（已完成交付）**：《当信息有了长度：什么是「比特·米」？》——抛出单位 `bit·m` 与 `1.732 vs 1.5` 悬念。
2. **EP02（当前阶段，已拆分为上下两个半场视频）**：《随机切一刀！为什么三角形的极限恰好是 1.5？》——零黑盒讲透**定理 1 的二维三角形特例**：
   - **EP02 上半场（证明下界 $\ge 1.5\text{ bit·m}$，ManimCE 核心场景已完成）**：
     - Scene 02（[ep2_scene02_manim.py](video_ep2_random_cut/manim_scenes/ep2_scene02_manim.py)）：方框动态拉伸推挤 + 单根木棍动态旋转积分（含实时曲线与累积积分阴影坐标轴）+ 等边三角形迎光面/背光面双遍铺满与小范围旋转联动；
     - Scene 03（[ep2_scene03_manim.py](video_ep2_random_cut/manim_scenes/ep2_scene03_manim.py)）：复杂路由网与逐变量展开 + 单刀海关底线 3 拍拆解 + 需求动态扫描积分 + 4 类导线分色扫描叠加 + 整体面积对比与随机竖切/扫描积分验证；
     - Scene 04（[ep2_scene04_manim.py](video_ep2_random_cut/manim_scenes/ep2_scene04_manim.py)）：持续慢旋激光 + 动态柯西填空与交叉移项锁死 `1.5` 地板 + 统一 `N=1` 标尺的三方案供给 vs 需求积分对比（方案 ③ 每边 `0.5 bit` 严丝合缝）。
   - **EP02 下半场（证明存在性 / 打破 1.732 逼近 1.5，待制作 ManimCE）**：
     - Scene 05–07：扔掉中心路由器，三外边各拉 `N` 根线（总花销 `3N bit·m`，共享整数 `I, J, K ∈ [0, m-1]`，`m=2^N`）→ 3D 立方体切出斜平面 `I+J+K=S`（隔板法留存 `m(m+1)/2 ≈ 2^(2N-1)` 项）→ 完全平方拆解 `(I+J+K-S)² = f_A(I,K) + f_B(I,J) + f_C(J,K)`（无三字母项，各自乘 `ε` 幂次滤波）→ 实测 `N=1 (1.89) → N=10 (1.579，击穿 1.732) → N→∞ (1.500)`；
     - Scene 08 结尾反转：三方异或锁 `A ⊕ B ⊕ C = 0` 卡住“两体色盲”激光刀，引出 EP03。
3. **EP03（待开始）**：《张量谱与弯曲空间》——施特拉森渐近谱 + CAT(0) 马鞍面与 Kirszbraun 焊死隐藏路由器后门（定理 1 真身 + 定理 3）。
4. **EP04（待开始）**：《从芯片布线到金融危机》——全局定理 2 & 定理 4、算术张量几何延伸与理论边界。

---

## 3. 本机 D 盘工具链（均已部署验证，不占 C 盘）
- **硬件**：NVIDIA GeForce RTX 4080 SUPER (16 GB VRAM)
- **ManimCE 独立 Conda 环境**：`D:\minoconda\envs\manim`
  - Python `3.12.16` · **`ManimCE v0.22.1`** · `pycairo` · `manimpango` · `moderngl` · `scipy` · 内置 `D:\minoconda\envs\manim\Scripts\ffmpeg.exe`
  - 激活钩子已配置（`D:\minoconda\envs\manim\etc\conda\activate.d\miktex_path.bat/.ps1`），运行 `conda activate manim` 自动把 MiKTeX 加入 `PATH`。
- **轻量 LaTeX 引擎**：`D:\tools\MiKTeX`（MiKTeX 25.12 + `dvisvgm 3.4.3`，清华 CTAN 镜像源，已开启按需自动装包并预装 `standalone / preview / amsmath / xcolor / physics / cancel / ctex / xecjk`）。
- **网络注意事项**：Windows 系统代理 `socks=127.0.0.1:11451` 会导致 Python/pip/curl 异常；命令行下载时清空 `HTTP_PROXY`/`HTTPS_PROXY` 并设 `NO_PROXY="*"`，优先使用清华镜像源。

---

## 4. 已迁移文件清单（均在 `D:\codex\张量几何视频\` 下）
- **EP01 交付物**（`video_ep1_bit_meter\`）：
  - 最终成片：`video_ep1_bit_meter\ep1_bgm_only.mp4`（`1280×720`, 30 fps, `02:16.53`, 9.96 MB, 64 条紧凑字幕 + 立体声 BGM + 153 处动态 SFX）
  - 16:9 封面图：`video_ep1_bit_meter\ep1_cover_16x9.png`
  - 参考渲染脚本：`video_ep1_bit_meter\render_ep1_bgm.py`
- **EP02 当前资产**（`video_ep2_random_cut\`）：
  - 完整分镜剧本：`video_ep2_random_cut\script_ep2.md`
  - 图文动态分镜文档：`video_ep2_random_cut\EP02_分镜与动态说明.md`
  - PIL 版 8 幕渲染脚本 & 审片图：`video_ep2_random_cut\render_ep2_bgm.py`、`preview_storyboard.png`、`preview_scene02_3stages.png`
  - **ManimCE 实测样片（最新进度）**：
    - 源码：`video_ep2_random_cut\manim_scenes\ep2_scene02_manim.py`
    - 720p30 样片：`video_ep2_random_cut\manim_scenes\media\videos\ep2_scene02_manim\720p30\CauchyScene02.mp4`（25.5s，已通过 `ffmpeg -xerror` 质检）

---

## 5. 下一步待办
1. 用户验收 ManimCE 样片 `CauchyScene02.mp4` 后，确认 **EP02 全部 8 幕**是否统一采用 **ManimCE 渲染 + 紧凑内嵌硬字幕 + 立体声 BGM & 动态音效**（可复用 `render_ep2_bgm.py` 的立体声 BGM 与 SFX 合成管线）；
2. 渲染交付最终成片 `ep2_bgm_only.mp4`（FFmpeg `-xerror` 全片质检）并生成 EP02 16:9 封面图。
