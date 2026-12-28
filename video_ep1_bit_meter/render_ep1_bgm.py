import json
import os
import subprocess as sp
import time
import wave
from functools import lru_cache
from math import ceil, cos, pi, sin
from pathlib import Path

import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
from scipy.signal import butter, filtfilt

os.chdir(Path(__file__).resolve().parent)

ff = imageio_ffmpeg.get_ffmpeg_exe()
W, H = 1280, 720
FPS = 30
SR = 44100  # Stereo CD-quality audio for clean BGM + dynamic SFX

C, G, Y, P, F, A, M, D = (
    "#38BDF8",
    "#34D399",
    "#FBBF24",
    "#A78BFA",
    "#F87171",
    "#F3F8FF",
    "#A7BCD6",
    "#0B0F1A",
)

titles = [
    "当信息有了长度 · EP01",
    "最短的光纤，怎么铺？",
    "换一种算法，能更省吗？",
    "第一位快递员  /  信鸽",
    "第二位快递员  /  硬盘卡车",
    "每共享 1 比特，搬多远？",
    "两个视角，各漏掉了什么？",
    "藏在半周长里的秘密",
]

script = '''假设桌面上有三个微型基站 A、B、C，|两两相距一米，摆成一个标准等边三角形。|现在它们要完成一个极其简单的任务：|三个人共享 1 比特的随机密码。|为了传这 1 比特，你必须在桌面上铺设光纤。|怎么连，光纤总长度最短？
最笨的办法，A 连 B、B 连 C，一共用掉 2 米。|懂点几何的同学马上会说，|在三角形正中心放一个分线器！|这就是大名鼎鼎的费马点，|三条线夹角 120 度，总长度大约是 1.732 米。|在经典欧几里得几何里，|物理线网绝对不可能比 1.732 米更短。
但 2026 年底一篇轰动数学界与计算机界的论文，|却扔下了一颗炸弹：|如果你把一百万次共享任务打包在一起，|允许节点做精妙的代数联合编码，|那么平摊到每一次共享 1 比特上的成本，|竟然能打破 1.732，一路压到 1.5！|而且在这套代数张量几何模型下，|1.5 是绝对红线，|绝不可能压到 1.499。|等等，这个 1.5 的单位到底是什么？
要懂这个单位，得请出计算机史上最著名的两位快递员。|第一位，是背着信封的鸽子。|互联网历史上真有一份著名的愚人节实验文档，|叫 RFC 1149 鸽子协议。|假设每只鸽子只背一张 1 比特纸条：|1 只鸽子飞 10 米，和 10 只鸽子各飞 1 米，|消耗的鸽子总飞行里程，都是 10 比特·米！
第二位快递员，是高速公路上装满硬盘的大卡车。|大家常拿它聊带宽，但今天我们算空间搬运总账：|把 1000 TB 硬盘拉 100 公里，|和把 100 TB 拉 1000 公里，|就像物流算吨·公里一样，|消耗的都是数据量乘以距离。|把这辆卡车缩小一亿倍搬进芯片里，|公里变成米，TB 变成比特，|这就是“比特·米”！
现在再看三角形就不违和了。|1.732 米是只派一只鸽子时的单次物理最短路；|而 1.5 比特·米，是当你派出百万只鸽子、|允许它们在半路交换加密纸条时，|平摊到每同步 1 比特上的平均飞行里程！
为什么非要把比特和米硬乘在一起？|因为单看哪一个，都是半瞎的。|经典信息论是空间盲，|鸽子飞过客厅和飞去火星，它都只算 1 比特，|完全不管芯片布线和量子传输的距离成本；|经典几何学是信息盲，|它以为卡车拉的是不能混合编码的死砖头。|而比特·米把两者合二为一，|甚至在金融和机器学习里，|也能变成衡量全网多体共振的几何尺子。
最后留一个细思极恐的彩蛋：|边长 1 米的等边三角形，周长是 3 米，|而极限 1.5 比特·米，|不多不少恰好等于它的半周长！|这难道只是巧合吗？|下一集，我们不需要任何高深公式，|只需要拿出一把无限长的剪刀，|在桌面上随机切一刀，|你会亲眼看见 1.5 是怎么从剪刀缝里自己掉出来的。|我们下期见！'''.splitlines()


def build_reading_timeline():
    """Build a crisp, compact silent-reading timeline tightly locked to visual beats."""
    rows = []
    cur_start = 0.0
    for i, group in enumerate(script):
        parts = group.split("|")
        subs = []
        t = 0.0
        for j, p in enumerate(parts):
            chars = len(p.replace(" ", ""))
            # Snappy, compact silent-reading pace (~1.2s - 2.4s per line)
            dur = max(1.15, 0.42 + chars * 0.095)
            if p[-1] in "。！？":
                dur += 0.16
            elif p[-1] in "，：；、":
                dur += 0.05
            # Compact breathing room only on major visual beats
            if i == 0 and j == 0:
                dur += 1.55  # Opening title card + triangle reveal
            elif i == 1 and j == 2:
                dur += 0.40  # Fermat point morph
            elif i == 2 and j == 5:
                dur += 0.50  # 1.732 slash -> 1.5 reveal
            elif i == 4 and j == 6:
                dur += 0.55  # Truck -> GPU chip zoom
            elif i == 6 and j == 7:
                dur += 0.55  # Split-screen -> bit*m core merge
            elif i == 7 and j == 6:
                dur += 0.55  # Scissor cut animation
            elif i == 7 and j == len(parts) - 1:
                dur += 1.60  # Next episode teaser card
            if j == len(parts) - 1 and i < len(script) - 1:
                dur += 0.25
            subs.append({"text": p, "start": round(t, 4), "end": round(t + dur, 4)})
            t += dur
        rows.append(
            {
                "scene": i + 1,
                "start": round(cur_start, 4),
                "duration": round(t, 4),
                "subtitles": subs,
            }
        )
        cur_start += t

    timeline = {
        "mode": "bgm-sfx-compact-subtitles",
        "fps": FPS,
        "sample_rate": SR,
        "total": round(cur_start, 4),
        "scenes": rows,
    }
    Path("timeline_bgm.json").write_text(
        json.dumps(timeline, ensure_ascii=False, indent=2), encoding="utf8"
    )
    return timeline


# --- Procedural Studio SFX Helpers ---
def _mix_sfx(left, right, t_sec, sig, amp=1.0, pan=0.5):
    """Mix a mono signal into stereo buffers at t_sec with pan in [0, 1]."""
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


def _lp_noise(n, f_cut, seed=0):
    rng = np.random.default_rng(seed)
    x = rng.normal(0.0, 1.0, n)
    b, a = butter(3, f_cut / (SR * 0.5), btype="low")
    y = filtfilt(b, a, x)
    return y / max(float(np.abs(y).max()), 1e-6)


def sfx_ping(freq=880.0, dur=0.45, bright=0.3):
    t = np.arange(int(dur * SR), dtype=np.float64) / SR
    env = np.minimum(1.0, t / 0.005) * np.exp(-t * (6.5 / max(0.15, dur)))
    sig = np.sin(2 * pi * freq * t) + bright * np.sin(4 * pi * freq * t) * np.exp(-12 * t)
    return env * sig


def sfx_tick(freq=1400.0, dur=0.045):
    t = np.arange(int(dur * SR), dtype=np.float64) / SR
    env = np.minimum(1.0, t / 0.002) * np.exp(-t * 85.0)
    return env * np.sin(2 * pi * freq * t)


def sfx_whoosh(dur=0.45, f_start=300.0, f_end=1800.0, seed=1):
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    env = np.sin(pi * t / dur) ** 1.5
    noise = _bp_noise(n, min(f_start, f_end), max(f_start, f_end), seed=seed)
    # Add subtle tonal sweep
    f_inst = np.linspace(f_start, f_end, n)
    phase = 2 * pi * np.cumsum(f_inst) / SR
    return env * (0.78 * noise + 0.22 * np.sin(phase))


def sfx_slash(dur=0.32, seed=7):
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    env = np.minimum(1.0, t / 0.008) * np.exp(-t * 11.5)
    noise = _bp_noise(n, 900.0, 5200.0, seed=seed)
    f_inst = np.exp(np.linspace(np.log(2200.0), np.log(320.0), n))
    sweep = np.sin(2 * pi * np.cumsum(f_inst) / SR)
    return env * (0.65 * noise + 0.35 * sweep)


def sfx_boom(dur=0.85, f0=125.0, f1=48.0):
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    env = np.minimum(1.0, t / 0.006) * np.exp(-t * 4.2)
    f_inst = f1 + (f0 - f1) * np.exp(-t * 14.0)
    sub = np.sin(2 * pi * np.cumsum(f_inst) / SR)
    chime = 0.32 * np.exp(-t * 6.0) * (np.sin(2 * pi * 587.33 * t) + 0.6 * np.sin(2 * pi * 880.0 * t))
    return env * sub + chime


def sfx_wing_flap(dur=0.19, seed=3):
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    env = np.sin(pi * t / dur) ** 1.8
    air = _bp_noise(n, 180.0, 950.0, seed=seed)
    thump = 0.35 * np.sin(2 * pi * 115.0 * t) * np.exp(-t * 18.0)
    return env * (0.75 * air + thump)


def sfx_truck_hum(dur=3.5, seed=11):
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    env = np.minimum(1.0, t / 0.35) * np.minimum(1.0, (dur - t) / 0.45)
    engine = (
        0.50 * np.sin(2 * pi * 68.0 * t)
        + 0.30 * np.sin(2 * pi * 136.0 * t)
        + 0.12 * np.sin(2 * pi * 204.0 * t)
    )
    rumble = 0.28 * _lp_noise(n, 240.0, seed=seed)
    return env * (engine + rumble)


def sfx_zoom_chip(dur=0.95, seed=15):
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    env = np.sin(pi * t / dur) ** 1.1
    f_inst = np.exp(np.linspace(np.log(220.0), np.log(2400.0), n))
    sweep = np.sin(2 * pi * np.cumsum(f_inst) / SR)
    shimmer = 0.35 * _bp_noise(n, 1200.0, 4800.0, seed=seed)
    return env * (0.65 * sweep + shimmer)


def sfx_card_pop(freq=523.25, dur=0.22):
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    env = np.minimum(1.0, t / 0.004) * np.exp(-t * 18.0)
    f_inst = freq * (0.85 + 0.15 * np.minimum(1.0, t / 0.025))
    return env * (0.8 * np.sin(2 * pi * np.cumsum(f_inst) / SR) + 0.25 * np.sin(4 * pi * freq * t))


def sfx_scissor_snip(dur=0.16, seed=9):
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    noise = _bp_noise(n, 2400.0, 9500.0, seed=seed)
    blade = (
        0.55 * noise * np.exp(-t * 36.0)
        + 0.30 * np.sin(2 * pi * 3100.0 * t) * np.exp(-t * 48.0)
        + 0.20 * np.sin(2 * pi * 4650.0 * t) * np.exp(-t * 60.0)
    )
    return blade * np.minimum(1.0, t / 0.003)


def sfx_fusion_chord(dur=1.25):
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    env = np.minimum(1.0, t / 0.18) * np.exp(-t * 2.2)
    freqs = [293.66, 440.0, 587.33, 739.99, 880.0]  # D major resonant shimmer
    sig = sum((1.0 / (1.0 + 0.2 * k)) * np.sin(2 * pi * f * t) for k, f in enumerate(freqs))
    return env * (sig / len(freqs)) * 2.2


def build_bgm_and_sfx(timeline: dict, out_wav: str = "bgm_only.wav"):
    """Synthesize warm stereo ambient BGM + rich content-synced dynamic SFX."""
    total_sec = timeline["total"]
    n_samples = int(ceil(total_sec * SR))
    left = np.zeros(n_samples, dtype=np.float64)
    right = np.zeros(n_samples, dtype=np.float64)

    # 1) Ambient BGM bed (Dmaj9 -> Bm9 -> Gmaj9 -> A6/9, warm & unobtrusive)
    chords = [
        (73.42, [146.83, 220.00, 277.18, 329.63, 369.99], [293.66, 369.99, 440.00, 554.37, 659.25, 554.37, 440.00, 369.99]),
        (61.74, [123.47, 185.00, 220.00, 277.18, 293.66], [246.94, 293.66, 369.99, 440.00, 554.37, 440.00, 369.99, 293.66]),
        (98.00, [146.83, 196.00, 246.94, 293.66, 369.99], [293.66, 369.99, 493.88, 587.33, 739.99, 587.33, 493.88, 369.99]),
        (110.00, [164.81, 220.00, 277.18, 329.63, 369.99], [277.18, 329.63, 440.00, 554.37, 659.25, 554.37, 440.00, 329.63]),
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
            vib = 0.0022 * np.sin(2.0 * pi * (0.35 + 0.07 * k) * t)
            ph_l = 2.0 * pi * (f * 0.9985) * t + vib
            ph_r = 2.0 * pi * (f * 1.0015) * t - vib
            w = 0.044 / (1.0 + 0.15 * k)
            pad_l += w * (0.78 * np.sin(ph_l) + 0.16 * np.sin(2.0 * ph_l) + 0.06 * np.sin(3.0 * ph_l))
            pad_r += w * (0.78 * np.sin(ph_r) + 0.16 * np.sin(2.0 * ph_r) + 0.06 * np.sin(3.0 * ph_r))

        env_bass = np.minimum(1.0, t / 0.25) * np.exp(-0.32 * t)
        bass = 0.095 * env_bass * (0.85 * np.sin(2.0 * pi * bass_f * t) + 0.15 * np.sin(4.0 * pi * bass_f * t))
        left[s0 : s0 + seg_len] += env_pad * pad_l + bass
        right[s0 : s0 + seg_len] += env_pad * pad_r + bass

        step_sec = 0.5
        for step_idx, f in enumerate(arp_freqs):
            a0 = s0 + int(step_idx * step_sec * SR)
            if a0 >= n_samples:
                break
            note_len = min(int(1.7 * SR), n_samples - a0)
            tn = np.arange(note_len, dtype=np.float64) / SR
            attack = np.minimum(1.0, tn / 0.012)
            decay = np.exp(-2.8 * tn)
            tone = (
                0.70 * np.sin(2.0 * pi * f * tn)
                + 0.22 * np.sin(4.0 * pi * f * tn) * np.exp(-3.5 * tn)
                + 0.08 * np.sin(6.0 * pi * f * tn) * np.exp(-6.0 * tn)
            )
            vel = 0.058 if step_idx in (0, 4) else 0.040
            pan = 0.35 + 0.30 * (step_idx / max(1, len(arp_freqs) - 1))
            sig = vel * attack * decay * tone
            left[a0 : a0 + note_len] += sig * (1.0 - pan)
            right[a0 : a0 + note_len] += sig * pan

    # 2) Dynamic Content-Synced SFX Layer
    scenes = timeline["scenes"]
    sfx_count = 0

    def add(t_abs, sig, amp=0.14, pan=0.5):
        nonlocal sfx_count
        _mix_sfx(left, right, t_abs, sig, amp=amp, pan=pan)
        sfx_count += 1

    # Subtle tactile subtitle switch tick + scene transition shimmer
    for idx, sc in enumerate(scenes):
        if idx > 0:
            add(sc["start"], sfx_whoosh(0.42, 320, 1450, seed=100 + idx), amp=0.075, pan=0.5)
            add(sc["start"] + 0.04, sfx_ping(880.0, 0.55, 0.35), amp=0.065, pan=0.55)
        for j, sub in enumerate(sc["subtitles"]):
            if idx == 0 and j == 0:
                continue
            add(sc["start"] + sub["start"], sfx_tick(1550.0, 0.032), amp=0.022, pan=0.5)

    # Scene 1: Title swell + 3 triangle vertex pings + 1 bit reveal chime
    s1 = scenes[0]
    add(s1["start"] + 0.15, sfx_whoosh(1.25, 180, 950, seed=1), amp=0.085, pan=0.5)
    for k, f in enumerate([587.33, 739.99, 880.00]):  # D5, F#5, A5
        add(s1["start"] + 1.55 + k * 0.68, sfx_ping(f, 0.45, 0.35), amp=0.11, pan=0.3 + 0.2 * k)
    add(s1["start"] + s1["subtitles"][2]["start"] + 0.85, sfx_fusion_chord(0.85), amp=0.12, pan=0.68)

    # Scene 2: A->B->C fiber zip + Fermat point router lock-in & digital counter ticks
    s2 = scenes[1]
    add(s2["start"] + 0.25, sfx_whoosh(0.70, 420, 1300, seed=21), amp=0.08, pan=0.35)
    add(s2["start"] + 1.15, sfx_whoosh(0.70, 520, 1500, seed=22), amp=0.08, pan=0.45)
    t_fermat = s2["start"] + s2["subtitles"][2]["start"]
    add(t_fermat + 0.35, sfx_card_pop(739.99, 0.26), amp=0.14, pan=0.35)
    add(t_fermat + 0.45, sfx_ping(1174.66, 0.60, 0.4), amp=0.10, pan=0.65)
    for k in range(6):
        add(t_fermat + 0.15 + k * 0.18, sfx_tick(1200 + k * 90, 0.04), amp=0.055, pan=0.72)

    # Scene 3: 1,000,000 task bar electronic ticks + red slash across 1.732 + dramatic 1.5 boom!
    s3 = scenes[2]
    t_bar = s3["start"] + s3["subtitles"][2]["start"]
    for k in range(18):
        add(t_bar + k * 0.18, sfx_tick(950 + k * 55, 0.035), amp=0.042, pan=0.2 + 0.6 * (k / 17.0))
    t_slash = s3["start"] + s3["subtitles"][5]["start"]
    add(t_slash, sfx_slash(0.36, seed=31), amp=0.18, pan=0.30)
    add(t_slash + 0.34, sfx_boom(0.95, 130.0, 46.0), amp=0.20, pan=0.70)

    # Scene 4: Pigeon wing flaps + 10-pigeon flock pop & synchronized flutter
    s4 = scenes[3]
    add(s4["start"] + 0.40, sfx_wing_flap(0.22, seed=41), amp=0.12, pan=0.30)
    add(s4["start"] + 1.15, sfx_wing_flap(0.22, seed=42), amp=0.10, pan=0.32)
    t_flock = s4["start"] + s4["subtitles"][4]["start"]
    for k in range(5):
        add(t_flock + k * 0.065, sfx_card_pop(659.25 + k * 65, 0.14), amp=0.065, pan=0.22 + 0.10 * k)
    t_fly = s4["start"] + s4["subtitles"][5]["start"]
    for k in range(5):
        add(t_fly + k * 0.45, sfx_wing_flap(0.20, seed=43 + k), amp=0.11, pan=0.25 + 0.10 * k)

    # Scene 5: Highway truck engine hum -> shrink-into-GPU sci-fi sweep -> golden chip power-up
    s5 = scenes[4]
    t_zoom = s5["start"] + s5["subtitles"][6]["start"]
    hum_dur = max(1.5, min(9.0, t_zoom - s5["start"] - 0.2))
    add(s5["start"] + 0.20, sfx_truck_hum(hum_dur, seed=51), amp=0.09, pan=0.35)
    add(t_zoom, sfx_zoom_chip(1.05, seed=52), amp=0.15, pan=0.45)
    add(t_zoom + 0.95, sfx_fusion_chord(1.10), amp=0.15, pan=0.65)
    for k in range(4):
        add(t_zoom + 1.10 + k * 0.11, sfx_ping(1174.66 + k * 140, 0.25, 0.4), amp=0.06, pan=0.35)

    # Scene 6: Three ascending comparison cards (2.0 -> 1.732 -> golden 1.5!)
    s6 = scenes[5]
    card_freqs = [523.25, 659.25, 880.00]
    for j in range(3):
        tc = s6["start"] + s6["subtitles"][j]["start"] + 0.05
        add(tc, sfx_card_pop(card_freqs[j], 0.24), amp=0.13, pan=0.72)
        if j == 2:
            add(tc + 0.08, sfx_fusion_chord(0.95), amp=0.14, pan=0.72)

    # Scene 7: Split-screen space ping & brick thud -> magnetic merge into bit·m + 3 badges
    s7 = scenes[6]
    add(s7["start"] + 0.35, sfx_card_pop(440.0, 0.22), amp=0.10, pan=0.25)
    add(s7["start"] + 0.50, sfx_card_pop(554.37, 0.22), amp=0.10, pan=0.75)
    add(s7["start"] + s7["subtitles"][3]["start"] + 0.2, sfx_ping(1318.5, 0.55, 0.4), amp=0.09, pan=0.25)
    add(s7["start"] + s7["subtitles"][5]["start"] + 0.2, sfx_boom(0.45, 95.0, 52.0), amp=0.11, pan=0.75)
    t_merge = s7["start"] + s7["subtitles"][7]["start"]
    add(t_merge + 0.35, sfx_whoosh(0.85, 260, 1600, seed=71), amp=0.13, pan=0.50)
    add(t_merge + 0.95, sfx_fusion_chord(1.30), amp=0.17, pan=0.50)
    for k, f in enumerate([587.33, 739.99, 880.00]):
        add(t_merge + 1.10 + k * 0.12, sfx_card_pop(f, 0.20), amp=0.10, pan=0.25 + 0.25 * k)

    # Scene 8: 3 golden edges -> ÷2 = 1.5 reveal -> 3 rhythmic metallic scissor snips -> EP02 outro sting
    s8 = scenes[7]
    for k, f in enumerate([587.33, 659.25, 739.99]):
        add(s8["start"] + 0.55 + k * 1.10, sfx_ping(f, 0.50, 0.35), amp=0.10, pan=0.30 + 0.12 * k)
    t_half = s8["start"] + s8["subtitles"][2]["start"]
    add(t_half + 0.05, sfx_boom(0.75, 115.0, 50.0), amp=0.15, pan=0.72)
    t_snip = s8["start"] + s8["subtitles"][6]["start"]
    for k in range(3):
        add(t_snip + 0.22 + k * 0.62, sfx_scissor_snip(0.18, seed=81 + k), amp=0.22, pan=0.62 - 0.16 * k)
    t_outro = s8["start"] + s8["duration"] * 0.87
    add(t_outro, sfx_whoosh(0.55, 350, 1800, seed=89), amp=0.11, pan=0.50)
    add(t_outro + 0.12, sfx_fusion_chord(1.50), amp=0.16, pan=0.50)

    # Smooth fade-in (1.2s) and fade-out (2.2s)
    fi = min(int(1.2 * SR), n_samples // 4)
    fo = min(int(2.2 * SR), n_samples // 3)
    fade_in = 0.5 * (1.0 - np.cos(np.linspace(0.0, pi, fi)))
    fade_out = 0.5 * (1.0 + np.cos(np.linspace(0.0, pi, fo)))
    left[:fi] *= fade_in
    right[:fi] *= fade_in
    left[-fo:] *= fade_out
    right[-fo:] *= fade_out

    # Soft peak-safe normalization
    peak = max(float(np.abs(left).max()), float(np.abs(right).max()), 1e-6)
    gain = 0.84 / peak
    stereo = np.stack([np.clip(left * gain, -0.96, 0.96), np.clip(right * gain, -0.96, 0.96)], axis=1)
    pcm16 = (stereo * 32767.0).astype("<i2")

    with wave.open(out_wav, "wb") as w:
        w.setparams((2, 2, SR, 0, "NONE", ""))
        w.writeframes(pcm16.tobytes())
    return out_wav, sfx_count


# Pre-render static background grid
_y, _x = np.mgrid[:H, :W]
_base = np.exp(-((_x - 550) ** 2 / 370000 + (_y - 315) ** 2 / 115000))
bg = Image.fromarray((np.array([11, 15, 26]) + _base[:, :, None] * [4, 16, 29]).astype("uint8"))
del _x, _y, _base
_bg_d = ImageDraw.Draw(bg, "RGBA")
for _gx in range(0, W, 40):
    _bg_d.line((_gx, 0, _gx, H), (120, 170, 212, 12))
for _gy in range(0, H, 40):
    _bg_d.line((0, _gy, W, _gy), (120, 170, 212, 12))
for _gx in range(80, W, 160):
    for _gy in range(120, 610, 160):
        _bg_d.ellipse((_gx - 1, _gy - 1, _gx + 1, _gy + 1), (148, 200, 235, 55))
del _bg_d


@lru_cache(200)
def font(z, mono):
    return ImageFont.truetype("C:/Windows/Fonts/" + ("consolab.ttf" if mono else "msyhbd.ttc"), z)


d = None


def text(x, y, s, z=30, c=A, a="mm", mono=False):
    f = font(max(1, round(z)), mono)
    b = f.getbbox(s)
    w = b[2] - b[0]
    h = b[3] - b[1]
    x -= {"mm": w / 2, "lm": 0, "rm": w}[a]
    d.text((round(x - b[0]), round(y - b[1] - h / 2)), s, c, font=f)


def box(x, y, w, h, c="#263A54", fill="#101D30", r=16):
    d.rounded_rectangle((x, y, x + w, y + h), r, fill, c, 2)


def dot(x, y, r, c=A, stroke=None, w=2):
    d.ellipse((x - r, y - r, x + r, y + r), c, stroke, w)


def line(a, b, c, w=3):
    d.line([a, b], c, w)


def mix(a, b, t):
    return tuple(u + (v - u) * t for u, v in zip(a, b))


def clip(t):
    return min(1.0, max(0.0, t))


def ease_in_out_cubic(t):
    t = clip(t)
    return 4 * t ** 3 if t < 0.5 else 1 - 4 * (1 - t) ** 3


def ease_out_back(t):
    t = clip(t) - 1
    return 1 + 2.70158 * t ** 3 + 1.70158 * t * t


def wire(a, b, c, t, w=4):
    line(a, b, c, w)
    k = t % 1
    for j in range(8):
        dot(*mix(a, b, max(0, k - 0.01 * (7 - j))), 1 + j * 0.57, c if j < 6 else A)


def tri(cx, t, mode="base", q=3):
    pts = [(cx, 164), (cx - 200, 510.41), (cx + 200, 510.41)]
    o = (cx, 395)
    for j, a in enumerate(pts):
        b = pts[(j + 1) % 3]
        line(a, b, "#38536C", 2)
        if mode == "star":
            wire(o, a, C, t * 0.63 + j / 3)
        elif j < q and not (mode == "chain" and j == 2):
            wire(a, mix(a, b, clip(q - j)), {"base": C, "chain": G, "gold": Y}[mode], t * 0.46 - j * 0.33)
    if mode == "star":
        d.arc((cx - 50, 345, cx + 50, 445), -90, 30, Y, 3)
        text(cx + 76, 363, "120°", 22, Y)
        text(cx - 74, 280, "0.577 m", 23, A, mono=True)
        dot(*o, 18, D, C, 4)
        dot(*o, 9, A)
    for j, (x, y) in enumerate(pts):
        if mode == "base" and j > q + 0.5:
            continue
        c = Y if mode == "gold" else C
        dot(x, y, 21 + 3 * sin(t * 3 + j), None, "#345371")
        dot(x, y, 14, D, c, 4)
        dot(x, y, 6, A)
        text(x + [0, -40, 40][j], y + [-40, 0, 0][j], "ABC"[j], 30, A, mono=True)
    if mode in ("base", "gold") and q >= 3:
        for dx, y in [(-153, 319), (153, 319), (0, 550)]:
            text(cx + dx, y, "1 m", 26, M, mono=True)


def bird(x, y, k, t):
    def p(u, v):
        return (x + u * k, y + v * k)

    def poly(c, *v):
        d.polygon([p(*a) for a in v], c)

    flap = 65 + 25 * sin(t * 6)
    poly("#92BFE5", (-8, 2), (18, -flap), (33, -flap + 20), (23, -24), (20, 6))
    poly("#C1DDFA", (-21, 1), (-85, -17), (-78, -2), (-87, 6), (-64, 16), (-26, 14))
    d.ellipse((*p(-45, -15), *p(42, 25)), A)
    poly(A, (5, 19), (36, -37), (61, -25), (41, 11), (22, 20))
    dot(*p(47, -26), 17 * k, A)
    dot(*p(52, -30), 3.4 * k, D)
    poly(Y, (62, -28), (79, -22), (61, -19))
    poly("#D1E7FA", (14, 0), (-16, 13), (-43, 1), (-66, -27), (-33, -22))
    poly(
        "white",
        (14, 1),
        (-21, 3),
        (-50, -20),
        (-76, -flap),
        (-47, -flap + 15),
        (-61, -flap - 5),
        (-24, -flap + 15),
        (-31, -flap - 7),
        (-4, -flap + 19),
    )
    line(p(-8, 23), p(-8, 39), Y, 2)
    d.rectangle((*p(-36, 35), *p(20, 70)), Y)
    poly("#FFE088", (-36, 35), (-8, 55), (20, 35))
    if k > 0.55:
        text(*p(-8, 54), "0/1", 21 * k, D, mono=True)


def truck(x, y, k, brick=False):
    def p(u, v):
        return (x + k * u, y + k * v)

    def rect(a, b, u, v, c, o=None):
        d.rounded_rectangle((*p(a, b), *p(u, v)), max(1, int(5 * k)), c, o, max(1, int(3 * k)))

    rect(-290, -40, 287, -18, "#4D6682")
    rect(-300, -215, 123, -48, "#142842", P if brick else C)
    rect(136, -177, 223, -40, P if brick else C)
    d.polygon([p(218, -171), p(249, -149), p(279, -86), p(289, -37), p(216, -37)], P if brick else C)
    d.polygon([p(186, -151), p(237, -151), p(260, -99), p(186, -99)], "#10233C")
    rect(150, -150, 176, -100, "#193650")
    rect(272, -72, 295, -55, Y)
    rect(184, -86, 210, -81, D)
    for i in range(8):
        for j in range(4):
            u = -286 + i * 50
            v = -201 + j * 37
            rect(u, v, u + 44, v + 30, "#A36974" if brick else "#24425C", M if brick else "#427895")
            if not brick:
                rect(u + 6, v + 7, u + 35, v + 10, M)
                dot(*p(u + 35, v + 22), 3 * k, G if (i + j) % 4 else Y)
    for u in (-242, -177, 67, 225):
        for r, c in [(33, D), (25, M), (19, "#23405C"), (8, A)]:
            dot(*p(u, -7), k * r, c)


def chip(t, k):
    for j in range(4):
        def p(x, y):
            return 355 + k * (x * cos(j * pi / 2) - y * sin(j * pi / 2)), 350 + k * (x * sin(j * pi / 2) + y * cos(j * pi / 2))

        for i in range(-4, 5):
            a, b, e = p(123, i * 23), p(153, i * 23), p(214, i * 39)
            line(a, b, Y, 3)
            wire(b, e, Y, t + i / 9, 3)
            dot(*e, 5, Y)
    for a, c in [(125, C), (111, "#34506C"), (93, Y)]:
        box(355 - a * k, 350 - a * k, 2 * a * k, 2 * a * k, c, r=round(k * 14))
    text(355, 350, "GPU", 54 * k, Y, mono=True)


def draw(rows, n, t):
    global d
    r = rows[n - 1]
    dur = r["duration"]
    u = clip(t / dur)
    subs = r["subtitles"]
    s = max((i for i, v in enumerate(subs) if v["start"] <= t), default=0)
    beat = lambda i, l=0.9: ease_in_out_cubic((t - subs[i]["start"]) / l)

    im = bg.copy()
    d = ImageDraw.Draw(im, "RGBA")
    text(56, 53, f"0{n} / 08", 24, C, "lm", True)
    text(206, 52, titles[n - 1], 33, A, "lm")
    text(1222, 53, "欧几里得张量几何   /   EP 01", 19, M, "rm")
    line((55, 91), (1225, 91), "#2A3A50", 2)
    line((55, 91), (55 + 1170 * u, 91), C, 3)

    if n == 1:
        if t < 1.45:
            text(640, 329, "当信息有了长度", 80, A)
            text(640, 430, "EP 01    /    从「鸽子协议」到「比特·米」", 31, C)
        else:
            tri(640 - 254 * beat(2, 0.85), t, "base", 3 * ease_in_out_cubic((t - 1.45) / 2.2))
            if beat(2, 0.85) > 0.96:
                text(922, 240, "共享随机密码", 34, M)
                text(922, 350, "1 bit", 103, Y, mono=True)
                text(922, 470, "光纤总长度最短是多少？", 30, A)
    elif n == 2:
        h = beat(2, 1.2)
        tri(355, t, "star" if h > 0.35 else "chain", 2 * ease_in_out_cubic(t / 1.9))
        text(930, 206, "光纤总长度", 29, M)
        text(930, 313, "2.0 m" if not h else ("√3 ≈ 1.732 m" if h == 1 else f"{2 - 0.268 * h:.3f} m"), 59, C if h else G)
        text(930, 448, "费马点  /  三路分线" if h > 0.35 else "A → B → C", 32, A)
    elif n == 3:
        text(344, 310, "1.732 m", 90, M, mono=True)
        text(344, 190, "物理线网", 29, M)
        h = beat(5, 0.65)
        if h:
            line((145, 377), mix((145, 377), (550, 237), h), F, 9)
        if h > 0.5:
            text(913, 307, "1.5 ?", max(1, 147 * ease_out_back((h - 0.5) * 2)), Y, mono=True)
            text(913, 190, "每比特平均成本", 29, Y)
        else:
            text(910, 306, "?", 155, Y)
        a = beat(2, 3.2)
        text(640, 479, f"打包  {int(a * 1e6):,}  次任务", 29, A)
        for i in range(80):
            d.rectangle((161 + i * 12, 524, 169 + i * 12, 540), G if i < 80 * a else "#314256")
    elif n == 4:
        text(945, 166, "RFC 1149 · 鸽子协议 (1990)", 30, Y)
        h = beat(5, 2.4)
        bird(202 + 310 * h, 252 + 6 * sin(t * 3), 1.22, t)
        for i in range(11):
            line((98 + i * 51, 361), (98 + i * 51, 345 if i % 5 == 0 else 352), M, 2)
        line((98, 361), (608, 361), M, 2)
        text(353, 387, "10 m", 24, C, mono=True)
        text(948, 277, "1 bit × 10 m = 10 bit·m", 34, C, mono=True)
        if s >= 4:
            for j in range(10):
                bird(122 + j % 5 * 96 + 54 * h, 459 + j // 5 * 70, 0.38, t + j)
            text(948, 476, "10 bit × 1 m = 10 bit·m", 34, G, mono=True)
            text(355, 583, "每只飞 1 m", 22, G)
    elif n == 5:
        h = beat(6, 1.9)
        if h < 0.5:
            k = 1 - 1.85 * h
            line((80, 491), (671, 491), C, 3)
            for j in range(7):
                x = 80 + (j * 85 - t * 135) % 560
                line((x, 515), (x + 34, 515), M, 4)
            truck(319 + 73 * clip(t / 10), 489 - 26 * k, k)
            text(943, 222, "1000 TB × 100 km", 37, C, mono=True)
            text(943, 299, "100 TB × 1000 km", 37, M, mono=True)
            text(943, 438, "100,000 TB·km", 48, Y, mono=True)
        else:
            chip(t, 0.08 + 0.92 * ease_out_back(2 * h - 1))
            text(943, 212, "数据量  ×  距离", 31, M)
            text(943, 333, "bit · m", 92, Y, mono=True)
            text(943, 448, "比特·米", 39, A)
    elif n == 6:
        tri(326, t, "star")
        text(930, 169, "每比特成本   /   bit·m / bit", 28, M)
        for j, (a, b, c) in enumerate([("点对点连线", "2.0", G), ("费马点路由器", "1.732", C), ("多拷贝编码极限", "1.5", Y)]):
            if s < j:
                continue
            y = 254 + j * 114
            box(658, y - 45, 548, 90, c, "#28251D" if j == 2 else "#111E30")
            text(686, y, a, 27, A, "lm")
            text(1175, y, b + " bit·m", 35, c, "rm", True)
    elif n == 7:
        h = beat(7, 1.35)
        if h < 0.4:
            for x, c, label in [(60, F, "经典信息论（空间盲）"), (670, P, "经典几何学（信息盲）")]:
                box(x, 137, 550, 432, c)
                text(x + 275, 193, label, 30, c)
            for j, a in enumerate(["客厅  /  1 m", "地球 → 火星"]):
                y = 300 + 154 * j
                text(107, y - 34, a, 23, M, "lm")
                wire((110, y + 30), (376, y + 30), F, t * 0.35)
                bird(151 + 170 * (0.5 - 0.5 * cos(t * 1.6)), y + 6, 0.42, t)
                text(496, y, "1 bit", 48, A, mono=True)
            dot(111, 484, 14, C)
            dot(375, 484, 12, F)
            truck(925 + 35 * sin(t), 408, 0.62, True)
            line((731, 426), (1154, 426), P, 4)
            text(945, 498, "1.732 m  /  砖块不能编码", 25, M)
        else:
            k = ease_in_out_cubic((h - 0.4) / 0.6)
            for j, c in enumerate([F, P]):
                dot(640 + (j * 2 - 1) * 310 * (1 - k), 292, 120, None, c, 3)
            if k > 0.75:
                text(640, 290, "bit · m", 52, Y, mono=True)
                for j, a in enumerate(["芯片布线", "量子纠缠", "金融网络"]):
                    x = 300 + j * 340
                    wire((640, 415), (x, 485), [C, P, G][j], t * 0.5)
                    box(x - 118, 486, 236, 77, [C, P, G][j])
                    text(x, 524, a, 30)
    else:
        if u < 0.87:
            tri(366, t, "gold", 3 * ease_in_out_cubic(t / 3.6))
            text(936, 217, "1 + 1 + 1 = 3", 47, M, mono=True)
            if s >= 2:
                text(936, 316, "÷ 2", 37, C)
                text(936, 437, "1.5", 124 * ease_out_back(beat(2, 0.85)), Y, mono=True)
            if s >= 6:
                z = beat(6, 2.2)
                x = 668 - 505 * z
                y = 378
                for j in range(int(22 * z)):
                    line((674 - j * 24, y), (661 - j * 24, y), A, 3)
                for sign in (-1, 1):
                    v = sign * (19 + 14 * sin(6 * t))
                    line((x - 90, y - v), (x + 59, y + v), A, 7)
                    dot(x + 72, y + v, 17, None, C, 6)
                dot(x, y, 7, Y)
        else:
            text(640, 253, "下集预告：EP02", 40, C)
            text(640, 384, "随机切一刀！", 81, Y)

    # Soft bloom glow
    small = im.resize((320, 180), Image.Resampling.BILINEAR).point(lambda v: max(0, v - 54))
    glow = small.filter(ImageFilter.GaussianBlur(3.4))
    im = ImageChops.add(im, glow.point(lambda v: v * 0.64).resize((W, H), Image.Resampling.BILINEAR))
    d = ImageDraw.Draw(im, "RGBA")

    # Compact, sleek embedded hard-burned subtitle bar
    if (n != 1 or t >= 1.45) and not (n == 8 and u >= 0.87):
        sub_obj = subs[s]
        a = sub_obj["text"]
        lines = [a]
        if len(a) > 28:
            j = min(range(len(a) - 28, 29), key=lambda idx: (a[idx - 1] not in "，。；：、", abs(idx - len(a) / 2)))
            lines = [a[:j], a[j:]]
        # Sleeker vertical footprint (622..698)
        d.rounded_rectangle((115, 622, 1165, 698), 18, (3, 8, 18, 220), (74, 108, 148, 120), 1)
        sub_age = t - sub_obj["start"]
        sub_prog = clip(sub_age / max(0.01, sub_obj["end"] - sub_obj["start"]))
        d.line((135, 694, 135 + 1010 * sub_prog, 694), (56, 189, 248, 165), 2)
        alpha = int(255 * clip(sub_age / 0.12))
        txt_col = (243, 248, 255, alpha)
        for j, line_txt in enumerate(lines):
            text(640, 658 + (j - (len(lines) - 1) / 2) * 33, line_txt, 29, txt_col)

    return Image.blend(bg, im, min(1.0, t / 0.30, (dur - t) / (0.70 if n == 8 else 0.24)))


def main():
    t0 = time.time()
    timeline = build_reading_timeline()
    rows = timeline["scenes"]
    total = timeline["total"]
    print(f"[1/3] Compact timeline ready: {total:.2f}s ({int(total//60):02d}:{total%60:05.2f}), 8 scenes, 64 subtitles")

    bgm_wav, sfx_count = build_bgm_and_sfx(timeline, "bgm_only.wav")
    print(f"[2/3] Stereo BGM + {sfx_count} content-synced SFX synthesized: {bgm_wav} ({SR} Hz stereo)")

    out_mp4 = "ep1_bgm_only.mp4"
    cmd = [
        ff, "-y", "-v", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-i", bgm_wav,
        "-c:v", "libx264", "-preset", "fast", "-crf", "17", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", str(SR), "-ac", "2",
        "-movflags", "+faststart",
        out_mp4,
    ]
    p = sp.Popen(cmd, stdin=sp.PIPE)
    total_frames = 0
    for j, r in enumerate(rows):
        f_start = ceil(FPS * r["start"])
        f_end = ceil(FPS * (rows[j + 1]["start"] if j < len(rows) - 1 else total))
        for k in range(f_start, f_end):
            frame = draw(rows, j + 1, k / FPS - r["start"])
            p.stdin.write(frame.tobytes())
            total_frames += 1
        print(f"  Rendered Scene {j+1:02d}/08 ({f_end - f_start} frames)")
    p.stdin.close()
    assert p.wait() == 0, "FFmpeg encoding failed"
    print(f"[3/3] Encoded {out_mp4} ({total_frames} frames) in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
