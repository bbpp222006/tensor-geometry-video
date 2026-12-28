import json
import os
import re
import subprocess as sp
import wave
from math import ceil, cos, pi, sin
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.signal import butter, filtfilt

ROOT = Path(__file__).resolve().parent
PROJECT_ROOT = ROOT.parent
LOGO_PATH = PROJECT_ROOT / "logo.png"
MANIM_VID_DIR = ROOT / "manim_scenes" / "media" / "videos"
FFMPEG = r"D:\minoconda\envs\manim\Scripts\ffmpeg.exe"
SR = 44100
XFADE_DUR = 0.30

CLIPS = [
    ("scene01", MANIM_VID_DIR / "ep2_scene01_manim" / "720p30" / "IntroScene01.mp4"),
    ("scene02", MANIM_VID_DIR / "ep2_scene02_manim" / "720p30" / "CauchyScene02.mp4"),
    ("scene03", MANIM_VID_DIR / "ep2_scene03_manim" / "720p30" / "CustomsScene03.mp4"),
    ("scene04", MANIM_VID_DIR / "ep2_scene04_manim" / "720p30" / "CauchyFillScene04.mp4"),
]


def probe_duration(mp4_path: Path) -> float:
    proc = sp.run([FFMPEG, "-i", str(mp4_path)], capture_output=True, encoding="utf-8", errors="replace")
    m = re.search(r"Duration:\s*(\d+):(\d+):(\d+\.\d+)", proc.stderr or "")
    if not m:
        raise RuntimeError(f"Could not probe duration of {mp4_path}")
    return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))


# --- Procedural Studio SFX Helpers (consistent with EP01 / EP02 style) ---
def _mix_sfx(left, right, t_sec, sig, amp=1.0, pan=0.5):
    s0 = int(round(t_sec * SR))
    if s0 >= len(left) or s0 + len(sig) <= 0:
        return
    a = max(0, s0)
    b = min(len(left), s0 + len(sig))
    seg = sig[a - s0 : b - s0] * amp
    left[a:b] += seg * cos(pan * pi * 0.5)
    right[a:b] += seg * sin(pan * pi * 0.5)


def _bp_noise(n, f_lo, f_hi, seed=0):
    rng = np.random.default_rng(seed)
    x = rng.normal(0.0, 1.0, n)
    b, a = butter(3, [f_lo / (SR * 0.5), f_hi / (SR * 0.5)], btype="band")
    y = filtfilt(b, a, x)
    return y / max(float(np.abs(y).max()), 1e-6)


def sfx_ping(freq=880.0, dur=0.45, bright=0.3):
    t = np.arange(int(dur * SR), dtype=np.float64) / SR
    env = np.minimum(1.0, t / 0.005) * np.exp(-t * (6.5 / max(0.15, dur)))
    sig = np.sin(2 * pi * freq * t) + bright * np.sin(4 * pi * freq * t) * np.exp(-12 * t)
    return env * sig


def sfx_tick(freq=1400.0, dur=0.042):
    t = np.arange(int(dur * SR), dtype=np.float64) / SR
    env = np.minimum(1.0, t / 0.002) * np.exp(-t * 88.0)
    return env * np.sin(2 * pi * freq * t)


def sfx_whoosh(dur=0.45, f_start=300.0, f_end=1800.0, seed=1):
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    env = np.sin(pi * t / dur) ** 1.5
    noise = _bp_noise(n, min(f_start, f_end), max(f_start, f_end), seed=seed)
    f_inst = np.linspace(f_start, f_end, n)
    phase = 2 * pi * np.cumsum(f_inst) / SR
    return env * (0.78 * noise + 0.22 * np.sin(phase))


def sfx_laser_cut(dur=0.34, seed=7):
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    env = np.minimum(1.0, t / 0.008) * np.exp(-t * 10.0)
    noise = _bp_noise(n, 1100.0, 6200.0, seed=seed)
    f_inst = np.exp(np.linspace(np.log(2600.0), np.log(340.0), n))
    sweep = np.sin(2 * pi * np.cumsum(f_inst) / SR)
    return env * (0.60 * noise + 0.40 * sweep)


def sfx_boom(dur=0.85, f0=125.0, f1=48.0):
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    env = np.minimum(1.0, t / 0.006) * np.exp(-t * 4.2)
    f_inst = f1 + (f0 - f1) * np.exp(-t * 14.0)
    sub = np.sin(2 * pi * np.cumsum(f_inst) / SR)
    chime = 0.32 * np.exp(-t * 6.0) * (np.sin(2 * pi * 587.33 * t) + 0.6 * np.sin(2 * pi * 880.0 * t))
    return env * sub + chime


def sfx_card_pop(freq=523.25, dur=0.22):
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    env = np.minimum(1.0, t / 0.004) * np.exp(-t * 18.0)
    f_inst = freq * (0.85 + 0.15 * np.minimum(1.0, t / 0.025))
    return env * (0.8 * np.sin(2 * pi * np.cumsum(f_inst) / SR) + 0.25 * np.sin(4 * pi * freq * t))


def sfx_fusion_chord(dur=1.25):
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    env = np.minimum(1.0, t / 0.16) * np.exp(-t * 2.2)
    freqs = [293.66, 440.0, 587.33, 739.99, 880.0]
    sig = sum((1.0 / (1.0 + 0.2 * k)) * np.sin(2 * pi * f * t) for k, f in enumerate(freqs))
    return env * (sig / len(freqs)) * 2.2


def build_subtitles(offsets: dict, durs: dict) -> list:
    """Compact subtitles tightly locked to the actual ManimCE animation timestamps."""
    s1, s2, s3, s4 = offsets["scene01"], offsets["scene02"], offsets["scene03"], offsets["scene04"]

    # Local (start, end, text) per scene — synced to actual rendered animations
    local_subs = {
        "scene01": [
            (0.20, 3.20, "欢迎来到《当信息有了长度》EP02 上半场：随机切一刀！"),
            (3.75, 6.20, "上一集我们留下了一个细思极恐的巧合：边长 1 米的等边三角形，周长 3 米，"),
            (6.20, 8.40, "而信息搬运的极限，恰好是半周长 1.5 比特·米！"),
            (8.40, 10.60, "上半场我们零黑盒证明：为什么任何网络都压不到 1.5 以下？"),
            (10.60, 12.90, "全程只需要两样工具：一束平行光，和一把海关激光刀！"),
        ],
        "scene02": [
            (0.20, 2.80, "在切三角形之前，先花几十秒看懂柯西投影公式：只需两步。"),
            (3.00, 5.60, "先展开第一步：平行光照在长为 L 的直木棍上，"),
            (5.60, 8.60, "倾斜角为 θ 时，底部影子宽度正好是 L·|cos θ|。"),
            (8.60, 11.40, "把木棍角度归零，再匀速转过半圈 0° → 180° 求平均："),
            (11.40, 15.00, "观察右侧坐标轴，余弦绝对值围出的累积积分面积正好等于 2L！"),
            (15.00, 18.20, "利用对称性折半求积分，单根木棍的平均影子严格等于 2L / π。"),
            (18.60, 21.80, "再展开第二步：把木棍换成边长 1 米的等边三角形！"),
            (21.80, 25.40, "固定光照方向 θ，迎光面两条边把整体影子铺满第 1 遍；"),
            (25.40, 28.80, "背光面的底边，又把同一段影子严丝合缝铺满第 2 遍！"),
            (28.80, 32.80, "哪怕小幅旋转三角形，两遍影子之和也永远等于整体影子的 2 倍。"),
            (32.80, 36.60, "对三边影子求和，再把第一步的 2L_i / π 直接代入取平均："),
            (36.60, 41.20, "其中 P = L₁ + L₂ + L₃ 为周长；两边同时约掉因子 2，"),
            (41.20, 46.10, "三角形的平均影子宽度就是周长除以 π，即 3 / π！"),
        ],
        "scene03": [
            (0.30, 3.00, "现在让对手随便布线，目标让 A、B、C 三顶点共享 N 比特信息。"),
            (3.00, 5.50, "我们拿一把竖直激光刀切在位置 x，把桌面隔成左右两间房。"),
            (5.50, 8.60, "哪怕对手在房间里藏满紫色中转路由器，也绝不能隔空传信！"),
            (8.60, 13.60, "用 0/1 开关记录每一根导线和三角形是否被这一刀切中："),
            (13.60, 19.80, "左边只把被切中的导线容量相加，右边切穿三角形时至少需传 N 比特，"),
            (19.80, 22.80, "大白话：这一刀切断的所有导线总容量，死活不能少于 N 比特！"),
            (23.20, 26.80, "步骤 2：锁死激光方向，先算整趟扫描的「需求总账」。"),
            (26.80, 31.20, "激光从左向右匀速扫过，只有落在三角形影子里才记账 N 比特，"),
            (31.20, 34.40, "所以整趟扫描的总需求面积，就是高 N 乘宽 w_△(θ) 的金色矩形！"),
            (34.80, 38.40, "步骤 3：算「供给总账」的关键技巧——改按每根导线单独积分再叠加！"),
            (38.40, 46.80, "无论是长斜线、局部短线，还是经路由器折返的曲折折线、右侧斜线，"),
            (46.80, 50.80, "每根导线被扫到的区间正是它自己的影子，累加起来就是 Σ b_e · w_e(θ)！"),
            (51.40, 57.50, "步骤 4：把总供给面积和需求矩形叠在一起，任意竖切一刀，供给都 ≥ N！"),
            (57.50, 62.50, "于是把每一竖刀从左向右积分累加，总供给面积必然 ≥ 总需求面积！"),
            (62.50, 71.50, "逐个核对变量：全网所有导线「容量 × 影子」之和 ≥ N × 三角形影子宽！"),
            (71.50, 75.70, "这把不等式对任意角度 θ 都成立，下一幕直接转一圈代入柯西公式！"),
        ],
        "scene04": [
            (0.30, 3.60, "承接上一幕的不等式，既然对每个角度 θ 都成立，转一圈取平均照样成立！"),
            (3.60, 7.60, "把公式下移，直接把左侧柯西平均影子 2L_e/π 和 3/π 动态填空代入："),
            (7.60, 11.40, "两边干脆利落约掉分母 π，再把 2 和 N 左右交叉移项整理："),
            (11.40, 16.80, "每共享 1 比特，全网至少花费 1.5 比特·米——像引力一样锁死绝对地板！"),
            (17.40, 22.00, "把目标统一为 N = 1 比特，先扫出三张方案完全等高的金色需求矩形！"),
            (22.00, 26.20, "方案 ① 链条：每边 1 比特，左侧重叠顶出红块，浪费 33.3%！"),
            (26.20, 30.50, "方案 ② 费马点：右侧两根线依然重叠高出需求线，浪费 15.5%！"),
            (30.50, 35.60, "方案 ③ 外框三边：每根线只需 0.5 比特，0.5+0.5 严丝合缝零浪费！"),
            (35.60, 39.20, "悬念留给下半场：单线传不了 0.5 比特，怎么打包放大真正榨出 1.5？"),
        ],
    }

    all_subs = []
    for key, items in local_subs.items():
        base = offsets[key]
        cap = base + durs[key] - 0.10
        for t0, t1, txt in items:
            a = base + t0
            b = min(base + t1, cap)
            if b > a + 0.2:
                all_subs.append({"scene": key, "start": round(a, 3), "end": round(b, 3), "text": txt})
    return all_subs


def _fmt_ass_time(sec: float) -> str:
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = sec % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def write_ass(subs: list, out_ass: Path):
    header = """[Script Info]
ScriptType: v4.00+
PlayResX: 1280
PlayResY: 720
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Microsoft YaHei,22,&H00FFF8F3,&H000000FF,&H600B0F1A,&H600B0F1A,-1,0,0,0,100,100,0.5,0,3,6,0,2,36,36,12,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = [header]
    for sub in subs:
        lines.append(
            f"Dialogue: 0,{_fmt_ass_time(sub['start'])},{_fmt_ass_time(sub['end'])},Default,,0,0,0,,{sub['text']}\n"
        )
    out_ass.write_text("".join(lines), encoding="utf-8-sig")


def build_audio(total_sec: float, offsets: dict, subs: list, out_wav: Path):
    n_samples = int(ceil(total_sec * SR))
    left = np.zeros(n_samples, dtype=np.float64)
    right = np.zeros(n_samples, dtype=np.float64)

    # Warm stereo ambient progression (Cmaj9 -> Am9 -> Fmaj9 -> G6/9)
    chords = [
        (65.41, [130.81, 196.00, 246.94, 293.66, 329.63], [261.63, 329.63, 392.00, 493.88, 587.33, 493.88, 392.00, 329.63]),
        (55.00, [110.00, 164.81, 196.00, 246.94, 261.63], [220.00, 261.63, 329.63, 392.00, 493.88, 392.00, 329.63, 261.63]),
        (87.31, [130.81, 174.61, 220.00, 261.63, 329.63], [261.63, 329.63, 440.00, 523.25, 659.25, 523.25, 440.00, 329.63]),
        (98.00, [146.83, 196.00, 246.94, 293.66, 329.63], [246.94, 293.66, 392.00, 493.88, 587.33, 493.88, 392.00, 329.63]),
    ]

    bar_sec = 4.0
    bar_len = int(bar_sec * SR)
    pad_len = int(5.2 * SR)

    for bar_idx, s0 in enumerate(range(0, n_samples, bar_len)):
        bass_f, pad_freqs, arp_freqs = chords[bar_idx % len(chords)]
        seg_len = min(pad_len, n_samples - s0)
        t = np.arange(seg_len, dtype=np.float64) / SR
        env_pad = np.sin(pi * np.clip(t / 5.2, 0.0, 1.0)) ** 1.6
        pad_l = np.zeros(seg_len, dtype=np.float64)
        pad_r = np.zeros(seg_len, dtype=np.float64)
        for k, f in enumerate(pad_freqs):
            detune = 0.0022 * (k - 2)
            tone_l = np.sin(2 * pi * f * (1.0 - detune) * t + k * 0.5)
            tone_r = np.sin(2 * pi * f * (1.0 + detune) * t + k * 0.9)
            w_k = 0.24 / (1.0 + 0.14 * k)
            pad_l += w_k * tone_l
            pad_r += w_k * tone_r
        bass = 0.22 * np.sin(2 * pi * bass_f * t) * np.exp(-t * 0.35)
        left[s0 : s0 + seg_len] += env_pad * (pad_l + bass) * 0.34
        right[s0 : s0 + seg_len] += env_pad * (pad_r + bass) * 0.34

        step_sec = 0.5
        for n_i, f_note in enumerate(arp_freqs):
            n0 = s0 + int(n_i * step_sec * SR)
            if n0 >= n_samples:
                break
            note_len = min(int(1.05 * SR), n_samples - n0)
            tn = np.arange(note_len, dtype=np.float64) / SR
            env_n = np.minimum(1.0, tn / 0.012) * np.exp(-tn * 4.0)
            note = env_n * (np.sin(2 * pi * f_note * tn) + 0.20 * np.sin(4 * pi * f_note * tn) * np.exp(-7 * tn))
            pan = 0.32 + 0.36 * (n_i / max(1, len(arp_freqs) - 1))
            left[n0 : n0 + note_len] += note * 0.070 * cos(pan * pi * 0.5)
            right[n0 : n0 + note_len] += note * 0.070 * sin(pan * pi * 0.5)

    sfx_count = 0

    def add(t_sec, sig, amp=0.20, pan=0.5):
        nonlocal sfx_count
        _mix_sfx(left, right, t_sec, sig, amp=amp, pan=pan)
        sfx_count += 1

    # Subtle subtitle ticks
    for j, sub in enumerate(subs):
        if j > 0:
            add(sub["start"], sfx_tick(1350.0 + 110.0 * (j % 3), 0.04), amp=0.038, pan=0.45 + 0.10 * (j % 2))

    # Scene transitions
    for idx, key in enumerate(["scene02", "scene03", "scene04"], start=1):
        st = offsets[key]
        add(st - 0.12, sfx_whoosh(0.42, 300, 1550, seed=10 + idx), amp=0.14, pan=0.5)
        add(st + 0.05, sfx_ping(523.25 * (1.0 + 0.06 * idx), 0.38, 0.25), amp=0.09, pan=0.5)

    # Scene 01 SFX
    s1 = offsets["scene01"]
    add(s1 + 0.05, sfx_whoosh(0.85, 220, 1400, seed=1), amp=0.18, pan=0.5)
    for k, f in enumerate([523.25, 659.25, 783.99]):
        add(s1 + 4.3 + k * 0.18, sfx_ping(f, 0.42, 0.30), amp=0.13, pan=0.25 + k * 0.25)
    add(s1 + 6.4, sfx_boom(0.65, 115, 52), amp=0.16, pan=0.35)
    add(s1 + 8.6, sfx_card_pop(493.88, 0.24), amp=0.15, pan=0.72)
    add(s1 + 10.0, sfx_card_pop(587.33, 0.24), amp=0.14, pan=0.72)
    add(s1 + 11.1, sfx_card_pop(659.25, 0.24), amp=0.14, pan=0.72)

    # Scene 02 SFX (CauchyScene02)
    s2 = offsets["scene02"]
    add(s2 + 2.7, sfx_whoosh(0.65, 340, 1550, seed=21), amp=0.16, pan=0.35)  # Box stretch Step 1
    add(s2 + 10.4, sfx_whoosh(1.20, 400, 1150, seed=22), amp=0.13, pan=0.50)  # 0->pi integral sweep
    add(s2 + 16.5, sfx_ping(783.99, 0.55, 0.35), amp=0.17, pan=0.65)          # 2L/pi lock
    add(s2 + 19.6, sfx_whoosh(0.65, 1500, 360, seed=23), amp=0.16, pan=0.65)  # Box stretch Step 2
    add(s2 + 23.2, sfx_ping(587.33, 0.45, 0.30), amp=0.14, pan=0.55)          # Sunlit faces
    add(s2 + 26.8, sfx_ping(783.99, 0.45, 0.30), amp=0.14, pan=0.65)          # Shadowed face
    add(s2 + 40.4, sfx_laser_cut(0.30, seed=24), amp=0.20, pan=0.68)          # Cancel factor 2
    add(s2 + 42.2, sfx_fusion_chord(1.05), amp=0.19, pan=0.5)                 # 3/pi golden box

    # Scene 03 SFX (CustomsScene03)
    s3 = offsets["scene03"]
    add(s3 + 3.2, sfx_laser_cut(0.40, seed=31), amp=0.23, pan=0.35)           # Customs border laser cut
    add(s3 + 19.5, sfx_boom(0.65, 115, 52), amp=0.18, pan=0.65)               # Single-cut master line
    add(s3 + 27.6, sfx_whoosh(1.40, 280, 1280, seed=32), amp=0.14, pan=0.35)  # Demand laser scan
    add(s3 + 38.8, sfx_card_pop(440.0, 0.22), amp=0.13, pan=0.35)             # Wire 1
    add(s3 + 41.2, sfx_card_pop(523.25, 0.22), amp=0.13, pan=0.35)            # Wire 2
    add(s3 + 43.6, sfx_card_pop(587.33, 0.22), amp=0.13, pan=0.35)            # Wire 3 (zigzag)
    add(s3 + 46.0, sfx_card_pop(659.25, 0.22), amp=0.13, pan=0.35)            # Wire 4
    add(s3 + 58.2, sfx_whoosh(1.30, 320, 1400, seed=33), amp=0.14, pan=0.35)  # Step 4 integral sweep
    add(s3 + 62.0, sfx_fusion_chord(1.00), amp=0.18, pan=0.65)                # Master inequality lock

    # Scene 04 SFX (CauchyFillScene04)
    s4 = offsets["scene04"]
    add(s4 + 4.8, sfx_card_pop(523.25, 0.24), amp=0.15, pan=0.55)             # Cauchy fly-in 1
    add(s4 + 6.1, sfx_card_pop(659.25, 0.24), amp=0.15, pan=0.65)             # Cauchy fly-in 2
    add(s4 + 7.8, sfx_laser_cut(0.32, seed=41), amp=0.22, pan=0.62)           # Cancel pi slash
    add(s4 + 10.6, sfx_boom(0.90, 130, 48), amp=0.24, pan=0.55)               # 1.5 bit·m golden floor!
    add(s4 + 19.6, sfx_whoosh(1.10, 300, 1200, seed=42), amp=0.13, pan=0.50)  # Sync demand scan
    add(s4 + 22.8, sfx_card_pop(440.0, 0.22), amp=0.15, pan=0.25)             # Scheme 1 scan
    add(s4 + 26.8, sfx_card_pop(523.25, 0.22), amp=0.15, pan=0.50)            # Scheme 2 scan
    add(s4 + 31.0, sfx_card_pop(659.25, 0.24), amp=0.16, pan=0.75)            # Scheme 3 scan
    add(s4 + 34.8, sfx_fusion_chord(1.25), amp=0.20, pan=0.50)                # Zero waste / finale chord

    # Global fade-in (0.6s) and fade-out (1.8s)
    fi = min(n_samples, int(0.6 * SR))
    fo = min(n_samples, int(1.8 * SR))
    left[:fi] *= np.linspace(0.0, 1.0, fi)
    right[:fi] *= np.linspace(0.0, 1.0, fi)
    left[-fo:] *= np.linspace(1.0, 0.0, fo)
    right[-fo:] *= np.linspace(1.0, 0.0, fo)

    # Soft limiting for clean headroom
    peak = max(float(np.abs(left).max()), float(np.abs(right).max()), 1e-6)
    scale = min(0.88 / peak, 1.0)
    left = np.tanh(left * scale * 1.1) / np.tanh(1.1) * 0.88
    right = np.tanh(right * scale * 1.1) / np.tanh(1.1) * 0.88

    interleaved = np.empty(n_samples * 2, dtype=np.int16)
    interleaved[0::2] = np.clip(left * 32767.0, -32768, 32767).astype(np.int16)
    interleaved[1::2] = np.clip(right * 32767.0, -32768, 32767).astype(np.int16)

    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(interleaved.tobytes())
    return sfx_count


def build_watermark_png(out_png: Path):
    """Build a crisp transparent bottom-right watermark: [logo.png] powered by 425powerai."""
    if not LOGO_PATH.exists():
        raise FileNotFoundError(f"Missing logo file: {LOGO_PATH}")

    logo = Image.open(LOGO_PATH).convert("RGBA")
    bbox = logo.getbbox()
    if bbox:
        logo = logo.crop(bbox)

    target_h = 22
    scale = target_h / max(1, logo.height)
    target_w = max(1, int(round(logo.width * scale)))
    logo = logo.resize((target_w, target_h), Image.Resampling.LANCZOS)

    font_candidates = [
        r"C:\Windows\Fonts\msyhbd.ttc",
        r"C:\Windows\Fonts\msyh.ttc",
        r"C:\Windows\Fonts\segoeui.ttf",
    ]
    font = None
    for fp in font_candidates:
        if Path(fp).exists():
            font = ImageFont.truetype(fp, 14)
            break
    if font is None:
        font = ImageFont.load_default()

    label = "powered by 425powerai"
    tmp_draw = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    tb = tmp_draw.textbbox((0, 0), label, font=font)
    txt_w = tb[2] - tb[0]
    txt_h = tb[3] - tb[1]

    pad_x, pad_y, gap = 10, 6, 8
    pill_w = pad_x * 2 + target_w + gap + txt_w
    pill_h = max(target_h, txt_h) + pad_y * 2

    canvas = Image.new("RGBA", (pill_w, pill_h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(canvas)
    draw.rounded_rectangle(
        [0, 0, pill_w - 1, pill_h - 1],
        radius=8,
        fill=(11, 15, 26, 188),
        outline=(43, 67, 97, 210),
        width=1,
    )
    logo_y = (pill_h - target_h) // 2
    canvas.alpha_composite(logo, (pad_x, logo_y))
    txt_x = pad_x + target_w + gap
    txt_y = (pill_h - txt_h) // 2 - tb[1]
    draw.text((txt_x, txt_y), label, font=font, fill=(226, 232, 240, 235))

    canvas.save(out_png)
    return pill_w, pill_h


def main():
    durs = {}
    offsets = {}
    cur = 0.0
    for idx, (key, path) in enumerate(CLIPS):
        if not path.exists():
            raise FileNotFoundError(f"Missing clip: {path}")
        d = probe_duration(path)
        durs[key] = d
        offsets[key] = cur
        print(f"  [{key}] {path.name}: {d:.2f}s (start={cur:.2f}s)")
        cur += d - (XFADE_DUR if idx < len(CLIPS) - 1 else 0.0)

    total_sec = cur
    print(f"Total assembled duration: {total_sec:.2f}s ({int(total_sec//60):02d}:{total_sec%60:05.2f})")

    # 1. Build subtitles (.ass)
    subs = build_subtitles(offsets, durs)
    ass_path = ROOT / "ep2_part1_subs.ass"
    write_ass(subs, ass_path)
    print(f"Wrote {len(subs)} subtitles -> {ass_path.name}")

    # 2. Build 44.1 kHz stereo BGM + dynamic SFX
    wav_path = ROOT / "ep2_part1_bgm.wav"
    sfx_cnt = build_audio(total_sec, offsets, subs, wav_path)
    print(f"Synthesized stereo BGM + {sfx_cnt} dynamic SFX -> {wav_path.name}")

    # 2.5 Build bottom-right watermark PNG (logo.png + powered by 425powerai)
    wm_path = ROOT / "watermark_425powerai.png"
    wm_w, wm_h = build_watermark_png(wm_path)
    print(f"Built watermark overlay ({wm_w}x{wm_h}) -> {wm_path.name}")

    # 3. Assemble video with xfade transitions + burn ASS subtitles + bottom-right watermark + mux AAC audio
    out_mp4 = ROOT / "ep2_part1_lower_bound.mp4"
    o1 = offsets["scene02"]
    o2 = offsets["scene03"]
    o3 = offsets["scene04"]
    filter_complex = (
        f"[0:v][1:v]xfade=transition=fade:duration={XFADE_DUR}:offset={o1:.3f}[v01];"
        f"[v01][2:v]xfade=transition=fade:duration={XFADE_DUR}:offset={o2:.3f}[v012];"
        f"[v012][3:v]xfade=transition=fade:duration={XFADE_DUR}:offset={o3:.3f},"
        f"ass=ep2_part1_subs.ass[vsub];"
        f"[vsub][5:v]overlay=W-w-14:H-h-10,format=yuv420p[vout]"
    )

    cmd = [
        FFMPEG, "-y",
        "-i", str(CLIPS[0][1]),
        "-i", str(CLIPS[1][1]),
        "-i", str(CLIPS[2][1]),
        "-i", str(CLIPS[3][1]),
        "-i", str(wav_path),
        "-i", str(wm_path),
        "-filter_complex", filter_complex,
        "-map", "[vout]",
        "-map", "4:a",
        "-c:v", "libx264", "-profile:v", "high", "-preset", "medium", "-crf", "18",
        "-r", "30",
        "-c:a", "aac", "-b:a", "192k", "-ar", str(SR),
        "-movflags", "+faststart",
        "-shortest",
        str(out_mp4),
    ]
    print("Running FFmpeg assembly...")
    sp.run(cmd, cwd=str(ROOT), check=True)

    # 4. Full-stream FFmpeg -xerror integrity check
    qc = sp.run([FFMPEG, "-v", "error", "-xerror", "-i", str(out_mp4), "-f", "null", "-"], capture_output=True, encoding="utf-8", errors="replace")
    if qc.returncode != 0:
        raise RuntimeError(f"FFmpeg QC failed:\n{qc.stderr}")

    final_dur = probe_duration(out_mp4)
    size_mb = out_mp4.stat().st_size / (1024 * 1024)
    meta = {
        "file": out_mp4.name,
        "duration_sec": round(final_dur, 2),
        "size_mb": round(size_mb, 2),
        "subtitles_count": len(subs),
        "sfx_count": sfx_cnt,
        "ffmpeg_xerror_exit": qc.returncode,
        "scenes": [{"name": k, "start": round(offsets[k], 2), "duration": round(durs[k], 2)} for k, _ in CLIPS],
    }
    (ROOT / "qc_ep2_part1.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"SUCCESS: {out_mp4.name} | {final_dur:.2f}s | {size_mb:.2f} MB | QC=PASS")


if __name__ == "__main__":
    main()
