import json
import os
import subprocess as sp
import sys
import time
import wave
from functools import lru_cache
from math import ceil, cos, pi, sin, sqrt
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
    "#38BDF8",  # Cyan
    "#34D399",  # Emerald
    "#FBBF24",  # Amber Gold
    "#A78BFA",  # Violet
    "#F87171",  # Coral Red
    "#F3F8FF",  # Bright White
    "#A7BCD6",  # Muted Slate
    "#0B0F1A",  # Deep Navy Background
)

titles = [
    "随机切一刀 · EP02",
    "平行光影子：柯西周长公式",
    "海关边境线：每一刀的底线",
    "柯西填空：1.5 红线与浪费在哪",
    "打破 1.732：扔掉中心路由器",
    "神奇切片：只留下 I + J + K = S",
    "完全平方魔法：逼近 1.5",
    "剪刀卡住了？ / 下集预告",
]

script = '''上一集我们留下了一个细思极恐的巧合：|边长 1 米的等边三角形，周长是 3 米，|而信息搬运的极限，恰好是半周长 1.5 比特·米！|今天我们要一次拆穿两个魔术：|第一，为什么任何网络都压不到 1.5 以下？|第二，凭什么能打破 1.732、真正逼近 1.5？|全程不靠黑盒，只需要一束平行光和一个完全平方公式。
在切三角形之前，先花十秒钟看懂柯西投影公式。|整个推导只需两步：先算一根木棍，再拼成三角形！|先放大第一步：平行光照在长为 L 的直木棍上，|倾斜角为 θ 时，底部影子宽度正好是 L·|cos θ|。|把角度 θ 从 0 转到 π 求平均，对余弦做个简单积分：|sin(π/2) 等于 1，平均影子严格等于 2L / π！|再放大第二步：把木棍换成边长 1 米的等边三角形。|固定光照方向 θ，迎光面两条边把影子铺满第 1 遍；|背光面底边，又把同一段影子严丝合缝铺满第 2 遍！|因此每个角度下，三边影子之和恒等于整体影子的 2 倍。|两边转一圈取平均，直接代入第一步的 2L / π：|约掉两边的 2，三角形平均影子就是周长除以 π，即 3 / π！
现在让对手随便布线，哪怕藏一百个中转路由器也没关系。|我们拿一把激光刀切穿三角形，把 A 和 B、C 隔在墙两边。|不管左右房间藏了多少路由器，它们都不能隔空传信息。|要让两边共享 N 比特，跨过这条边境线的导线总容量，|死活不能少于 N 比特！|接下来把激光刀方向锁死，从左往右匀速扫过整张桌面。|只要激光落在三角形的影子里，就必须记账 N 比特，|所以整趟扫描的总需求，等于 N 乘以三角形的影子宽。|而每一根导线被扫到的区间，正好就是它自己的影子长度，|逐根累加起来，总供给一定大于等于总需求！
刚才的不等式对每个角度都成立，转一圈求平均照样成立！|把刚证完的柯西公式直接做填空塞进去：|单根导线平均影子是 2L / π，三角形平均影子是 3 / π。|两边约掉 π，把 2 除到右边，|每比特成本大于等于 1.5 比特·米，像引力一样锁死地板！|顺便一眼看穿为什么费马点压不到 1.5：|链条和费马点在很多角度下，会一刀切中两根线，造成容量过剩；|而沿着三角形外框拉线，任何一刀进一次、出一次，|永远不多不少、恰好切中两条边，一滴水分都不剩！|问题是：真能从外框里榨出每份 2 比特吗？
先说句大实话：死板的经典单向鸽子，很难打破 1.732。|但进入代数张量与量子纠缠的世界，玩法彻底变了！|第一步，直接把中间的费马点路由器扔进垃圾桶。|我们在三条外边上各拉 N 根线，总花销 3N 比特·米。|N 根线能表示 2^N 个编号，记作 m = 2^N。|于是三条边各自共享一个随机整数：I、J 和 K。|此时系统处于所有 (I, J, K) 组合的巨大叠加态里。|痛点来了：A 只看得见 I 和 K，B 只看 I 和 J，C 只看 J 和 K，|谁都看不见第三个数，三个人现在还是一盘散沙！
想象一个神奇的切片：假设我们把所有不满足|I + J + K = m - 1 的组合全部清零！|剩下的点，刚好铺在三维立方体的一个三角形斜切面上。|奇迹瞬间发生：因为三数之和已经固定，|A 只要看一眼手里的 I 和 K，就能唯一算出 J；|B 和 C 也一样，三个人看到的标签瞬间一一对齐！|那这个斜切面上到底留下了多少个完美对齐的状态？|用高中隔板法一数，足足有 m(m+1)/2 个，约等于 2^(2N-1)！|取个对数，三个人竟然共享了将近 2N - 1 比特！
可没人能同时看见 I、J、K，三个人怎么联手完成过滤？|答案藏在初中背烂了的完全平方公式里！|把 (I + J + K - S)² 彻底展开，仔细看每一项：|竟然没有任何一项，同时包含 I、J、K 三个字母！|每一项最多只含两个字母，刚好分给 A、B、C 各自在家算。|三人各自给状态乘上极小数的对应次方，不需要额外拉一根线，|相乘后，总系数自动合成 ε 的 (I + J + K - S)² 次方！|当 ε 趋近于 0，所有不相等的干扰项瞬间归零，唯有等式项存活！|代入真实数字：N = 1 时成本 1.89，反而不如费马点；|但只要打包到 N = 10，成本直接跌到 1.579，轻松击穿 1.732！|当 N 趋近无穷，3N 除以 2N-1，严丝合缝撞上 1.5！
到这里，等边三角形的 1.5 悬案终于彻底水落石出！|但别急着庆祝，随机激光刀其实藏着一个致命弱点：|每一刀只能把世界切成两半，它是个天生的“两体色盲”。|一旦任务换成三方异或密码锁 A ⊕ B ⊕ C = 0，|任意两人都看不出半点规律，激光刀瞬间就会失灵！|更麻烦的是，如果对手在空间里藏了极其狡猾的中转站，|怎么证明不存在“作弊后门”？|下一集，我们请出施特拉森渐近谱与弯曲马鞍面空间，下期见！'''.splitlines()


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
            dur = max(1.20, 0.45 + chars * 0.092)
            if p[-1] in "。！？":
                dur += 0.16
            elif p[-1] in "，：；、":
                dur += 0.05
            # Breathing room on key visual beats
            if i == 0 and j == 0:
                dur += 1.45  # Opening title card
            elif i == 1 and j in (1, 4, 5, 10, 11):
                dur += 0.45  # Overview hold, integral sweep, 2L/pi lock, Cauchy plug-in & cancel 2
            elif i == 2 and j in (1, 5):
                dur += 0.45  # Laser cut & sweep start
            elif i == 3 and j in (4, 8):
                dur += 0.50  # 1.5 lock & 3-layout comparison
            elif i == 4 and j == 2:
                dur += 0.45  # Toss router out
            elif i == 5 and j in (2, 7):
                dur += 0.45  # 3D cube slice & combinatorics
            elif i == 6 and j in (3, 7, 10):
                dur += 0.50  # Quadratic split, eps->0, 1.5 hit
            elif i == 7 and j == 4:
                dur += 0.45  # Scissor bounce on XOR lock
            elif i == 7 and j == len(parts) - 1:
                dur += 1.65  # EP03 teaser card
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
        "episode": "EP02",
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


def sfx_tick(freq=1400.0, dur=0.045):
    t = np.arange(int(dur * SR), dtype=np.float64) / SR
    env = np.minimum(1.0, t / 0.002) * np.exp(-t * 85.0)
    return env * np.sin(2 * pi * freq * t)


def sfx_whoosh(dur=0.45, f_start=300.0, f_end=1800.0, seed=1):
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    env = np.sin(pi * t / dur) ** 1.5
    noise = _bp_noise(n, min(f_start, f_end), max(f_start, f_end), seed=seed)
    f_inst = np.linspace(f_start, f_end, n)
    phase = 2 * pi * np.cumsum(f_inst) / SR
    return env * (0.78 * noise + 0.22 * np.sin(phase))


def sfx_laser_cut(dur=0.36, seed=7):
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


def sfx_reject_bounce(dur=0.35, seed=19):
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    env = np.minimum(1.0, t / 0.005) * np.exp(-t * 11.0)
    thud = 0.7 * np.sin(2 * pi * (190.0 - 95.0 * t / dur) * t)
    buzz = 0.3 * np.sin(2 * pi * 310.0 * t) * np.sin(2 * pi * 28.0 * t)
    return env * (thud + buzz)


def sfx_fusion_chord(dur=1.25):
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    env = np.minimum(1.0, t / 0.16) * np.exp(-t * 2.2)
    freqs = [293.66, 440.0, 587.33, 739.99, 880.0]
    sig = sum((1.0 / (1.0 + 0.2 * k)) * np.sin(2 * pi * f * t) for k, f in enumerate(freqs))
    return env * (sig / len(freqs)) * 2.2


def build_bgm_and_sfx(timeline: dict, out_wav: str = "bgm_only.wav"):
    total_sec = timeline["total"]
    n_samples = int(ceil(total_sec * SR))
    left = np.zeros(n_samples, dtype=np.float64)
    right = np.zeros(n_samples, dtype=np.float64)

    # Warm stereo ambient progression (Cmaj9 -> Am9 -> Fmaj9 -> G6/9, fresh EP02 key)
    chords = [
        (65.41, [130.81, 196.00, 246.94, 293.66, 329.63], [261.63, 329.63, 392.00, 493.88, 587.33, 493.88, 392.00, 329.63]),
        (55.00, [110.00, 164.81, 196.00, 246.94, 261.63], [220.00, 261.63, 329.63, 392.00, 493.88, 392.00, 329.63, 261.63]),
        (87.31, [130.81, 174.61, 220.00, 261.63, 329.63], [261.63, 329.63, 440.00, 523.25, 659.25, 523.25, 440.00, 329.63]),
        (98.00, [146.83, 196.00, 246.94, 293.66, 329.63], [246.94, 293.66, 392.00, 493.88, 587.33, 493.88, 392.00, 293.63]),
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
            env_n = np.minimum(1.0, tn / 0.010) * np.exp(-tn * 3.8)
            bell = np.sin(2 * pi * f_note * tn) + 0.22 * np.sin(4 * pi * f_note * tn) * np.exp(-tn * 9.0)
            pan = 0.35 + 0.30 * (n_i % 2)
            left[n0 : n0 + note_len] += env_n * bell * 0.085 * cos(pan * pi * 0.5)
            right[n0 : n0 + note_len] += env_n * bell * 0.085 * sin(pan * pi * 0.5)

    sfx_count = 0
    scenes = timeline["scenes"]

    def add(t_sec, sig, amp=0.22, pan=0.5):
        nonlocal sfx_count
        _mix_sfx(left, right, t_sec, sig, amp=amp, pan=pan)
        sfx_count += 1

    # Global subtitle ticks & scene transition whooshes
    for idx, sc in enumerate(scenes):
        st = sc["start"]
        subs = sc["subtitles"]
        if idx > 0:
            add(st - 0.10, sfx_whoosh(0.38, 320, 1500, seed=10 + idx), amp=0.14, pan=0.5)
            add(st + 0.04, sfx_ping(523.25 * (1.0 + 0.05 * (idx % 4)), 0.35, 0.25), amp=0.09, pan=0.5)
        for j, sub in enumerate(subs):
            if idx == 0 and j == 0:
                continue
            add(st + sub["start"], sfx_tick(1350.0 + 110.0 * (j % 3), 0.04), amp=0.042, pan=0.45 + 0.1 * (j % 2))

    # Scene-specific content-synced SFX
    # Scene 1: Opening swell + 3 triangle vertex chimes + 2 suspense cards
    s1 = scenes[0]
    add(0.05, sfx_whoosh(0.85, 220, 1400, seed=1), amp=0.18, pan=0.5)
    for k, f in enumerate([523.25, 659.25, 783.99]):
        add(1.45 + k * 0.18, sfx_ping(f, 0.45, 0.3), amp=0.14, pan=0.25 + k * 0.25)
    add(s1["subtitles"][4]["start"], sfx_card_pop(493.88, 0.24), amp=0.16, pan=0.72)
    add(s1["subtitles"][5]["start"], sfx_card_pop(659.25, 0.24), amp=0.16, pan=0.72)

    # Scene 2: Overview -> Zoom Step 1 (integral) -> Zoom Step 2 (sunlit/shadowed + cancel 2)
    s2 = scenes[1]
    add(s2["start"] + s2["subtitles"][2]["start"], sfx_whoosh(0.50, 350, 1600, seed=21), amp=0.16, pan=0.35)
    add(s2["start"] + s2["subtitles"][4]["start"], sfx_whoosh(0.95, 420, 1180, seed=22), amp=0.13, pan=0.50)
    add(s2["start"] + s2["subtitles"][5]["start"], sfx_ping(783.99, 0.55, 0.35), amp=0.17, pan=0.65)
    add(s2["start"] + s2["subtitles"][6]["start"], sfx_whoosh(0.50, 350, 1600, seed=23), amp=0.16, pan=0.35)
    add(s2["start"] + s2["subtitles"][7]["start"], sfx_ping(587.33, 0.45, 0.3), amp=0.15, pan=0.55)
    add(s2["start"] + s2["subtitles"][8]["start"], sfx_ping(783.99, 0.45, 0.3), amp=0.15, pan=0.65)
    add(s2["start"] + s2["subtitles"][11]["start"] + 0.08, sfx_laser_cut(0.28, seed=24), amp=0.20, pan=0.68)
    add(s2["start"] + s2["subtitles"][11]["start"] + 0.25, sfx_fusion_chord(0.95), amp=0.19, pan=0.5)

    # Scene 3: Laser cut + sweep scan
    s3 = scenes[2]
    add(s3["start"] + s3["subtitles"][1]["start"] + 0.15, sfx_laser_cut(0.42, seed=31), amp=0.25, pan=0.5)
    add(s3["start"] + s3["subtitles"][4]["start"], sfx_boom(0.65, 115, 52), amp=0.19, pan=0.5)
    add(s3["start"] + s3["subtitles"][5]["start"] + 0.1, sfx_whoosh(1.4, 280, 1300, seed=32), amp=0.15, pan=0.5)

    # Scene 4: Pi cancel slash + 1.5 boom + 3-layout cards
    s4 = scenes[3]
    add(s4["start"] + s4["subtitles"][3]["start"] + 0.1, sfx_laser_cut(0.30, seed=41), amp=0.22, pan=0.45)
    add(s4["start"] + s4["subtitles"][4]["start"], sfx_boom(0.85, 130, 48), amp=0.25, pan=0.5)
    for k, f in enumerate([440.0, 523.25, 659.25]):
        add(s4["start"] + s4["subtitles"][6]["start"] + k * 0.24, sfx_card_pop(f, 0.24), amp=0.16, pan=0.25 + 0.25 * k)

    # Scene 5: Toss router + 3 outer wire bundles
    s5 = scenes[4]
    add(s5["start"] + s5["subtitles"][2]["start"] + 0.12, sfx_whoosh(0.55, 1400, 220, seed=51), amp=0.20, pan=0.5)
    for k, f in enumerate([523.25, 659.25, 783.99]):
        add(s5["start"] + s5["subtitles"][3]["start"] + k * 0.18, sfx_ping(f, 0.42, 0.35), amp=0.15, pan=0.3 + 0.2 * k)

    # Scene 6: 3D plane slice + 3 alignment chimes
    s6 = scenes[5]
    add(s6["start"] + s6["subtitles"][1]["start"] + 0.1, sfx_whoosh(0.75, 500, 2200, seed=61), amp=0.18, pan=0.35)
    for k, f in enumerate([587.33, 739.99, 880.0]):
        add(s6["start"] + s6["subtitles"][4]["start"] + k * 0.22, sfx_ping(f, 0.42, 0.35), amp=0.15, pan=0.68)
    add(s6["start"] + s6["subtitles"][8]["start"], sfx_fusion_chord(0.95), amp=0.18, pan=0.5)

    # Scene 7: Quadratic split + eps->0 filter + 3 bar pops + 1.5 hit
    s7 = scenes[6]
    add(s7["start"] + s7["subtitles"][3]["start"], sfx_fusion_chord(0.9), amp=0.17, pan=0.5)
    add(s7["start"] + s7["subtitles"][7]["start"], sfx_whoosh(0.85, 1800, 360, seed=71), amp=0.16, pan=0.4)
    add(s7["start"] + s7["subtitles"][8]["start"], sfx_card_pop(392.0, 0.24), amp=0.15, pan=0.68)
    add(s7["start"] + s7["subtitles"][9]["start"], sfx_card_pop(659.25, 0.26), amp=0.18, pan=0.74)
    add(s7["start"] + s7["subtitles"][10]["start"], sfx_boom(0.95, 130, 48), amp=0.25, pan=0.5)

    # Scene 8: XOR lock + scissor bounce + EP03 teaser chord
    s8 = scenes[7]
    add(s8["start"] + s8["subtitles"][3]["start"], sfx_ping(329.63, 0.45, 0.2), amp=0.16, pan=0.5)
    add(s8["start"] + s8["subtitles"][4]["start"] + 0.1, sfx_reject_bounce(0.38, seed=81), amp=0.24, pan=0.5)
    add(s8["start"] + s8["subtitles"][7]["start"], sfx_fusion_chord(1.35), amp=0.20, pan=0.5)

    # Fade in/out + peak normalize
    fade_in = int(0.8 * SR)
    fade_out = int(1.6 * SR)
    left[:fade_in] *= np.linspace(0.0, 1.0, fade_in)
    right[:fade_in] *= np.linspace(0.0, 1.0, fade_in)
    left[-fade_out:] *= np.linspace(1.0, 0.0, fade_out)
    right[-fade_out:] *= np.linspace(1.0, 0.0, fade_out)

    peak = max(float(np.abs(left).max()), float(np.abs(right).max()), 1e-6)
    scale = 0.86 / peak
    stereo = np.stack([left * scale, right * scale], axis=1)
    pcm = np.clip(stereo * 32767.0, -32768, 32767).astype("<i2")

    with wave.open(out_wav, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())
    return out_wav, sfx_count


# --- Precomputed 3B1B Dark-Grid Canvas ---
_y, _x = np.mgrid[:H, :W]
_base = np.clip(1 - ((_x - W / 2) ** 2 + (_y - H * 0.45) ** 2) ** 0.5 / 940, 0, 1) ** 1.35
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
    if mono and any(ord(ch) > 127 and ch not in "·±×÷∞→επθ²" for ch in s):
        mono = False
    f = font(max(1, round(z)), mono)
    b = f.getbbox(s)
    w = b[2] - b[0]
    h = b[3] - b[1]
    x -= {"mm": w / 2, "lm": 0, "rm": w}[a]
    d.text((round(x - b[0]), round(y - b[1] - h / 2)), s, c, font=f)


def rich_text(x, y, parts, z=26, a="lm"):
    """Render multi-color inline math/text tokens with sub/sup/bar/big/lims styles.
    Each item: (text, color) | (text, color, style) | (lo_text, hi_text, color, 'lims').
    """
    items = []
    total_w = 0.0
    for tok in parts:
        if len(tok) == 4 and tok[3] == "lims":
            lo, hi, col, _ = tok
            sz = max(12, round(z * 0.56))
            f = font(sz, False)
            adv = max(f.getlength(lo), f.getlength(hi)) + 2
            items.append(("lims", (lo, hi), col, f, adv, 0.0))
            total_w += adv
            continue
        s = tok[0]
        col = tok[1]
        st = tok[2] if len(tok) > 2 else None
        sz = z
        dy = 0.0
        if st == "sub":
            sz = max(12, round(z * 0.66))
            dy = z * 0.26
        elif st == "sup":
            sz = max(12, round(z * 0.66))
            dy = -z * 0.30
        elif st == "big":
            sz = round(z * 1.28)
        f = font(sz, False)
        adv = f.getlength(s)
        items.append((s, col, st, f, adv, dy))
        total_w += adv
    cx = x - {"lm": 0.0, "mm": total_w / 2.0, "rm": total_w}[a]
    for it in items:
        if it[0] == "lims":
            _, (lo, hi), col, f, adv, _ = it
            for txt, yoff in ((hi, -z * 0.34), (lo, z * 0.34)):
                b = f.getbbox(txt)
                h = b[3] - b[1]
                d.text((round(cx) - b[0], round(y + yoff - b[1] - h / 2)), txt, col, font=f)
            cx += adv
            continue
        s, col, st, f, adv, dy = it
        b = f.getbbox(s)
        h = b[3] - b[1]
        tx = round(cx)
        ty = round(y + dy - b[1] - h / 2)
        d.text((tx - b[0], ty), s, col, font=f)
        if st == "bar":
            by = round(y - z * 0.56)
            d.line([(cx + 1, by), (cx + adv - 1, by)], col, 2)
        cx += adv


def box(x, y, w, h, c="#263A54", fill="#101D30", r=16, lw=2):
    d.rounded_rectangle((x, y, x + w, y + h), r, fill, c, lw)


def dot(x, y, r, c=A, stroke=None, w=2):
    d.ellipse((x - r, y - r, x + r, y + r), c, stroke, w)


def line(a, b, c, w=3):
    d.line([a, b], c, w)


def dashed_line(a, b, c, w=3, dash=14, gap=10):
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = max(1e-6, (dx * dx + dy * dy) ** 0.5)
    ux, uy = dx / L, dy / L
    pos = 0.0
    while pos < L:
        p0 = (a[0] + ux * pos, a[1] + uy * pos)
        p1 = (a[0] + ux * min(L, pos + dash), a[1] + uy * min(L, pos + dash))
        d.line([p0, p1], c, w)
        pos += dash + gap


def mix(a, b, t):
    return tuple(u + (v - u) * t for u, v in zip(a, b))


def clip(t):
    return min(1.0, max(0.0, t))


def ease_out_back(t):
    t = clip(t) - 1
    return 1 + 2.70158 * t ** 3 + 1.70158 * t * t


def wire(a, b, c, t, w=4):
    line(a, b, c, w)
    k = t % 1
    for j in range(7):
        dot(*mix(a, b, max(0, k - 0.014 * (6 - j))), 1.2 + j * 0.55, c if j < 5 else A)


def eq_tri_pts(cx, cy, r):
    # Top vertex A, bottom-left B, bottom-right C
    return [
        (cx, cy - r),
        (cx - r * sqrt(3) / 2, cy + r * 0.5),
        (cx + r * sqrt(3) / 2, cy + r * 0.5),
    ]


def draw_node(x, y, lbl, c=C, r=14, t=0.0, dx=0, dy=0, lbl_size=26):
    dot(x, y, r + 6 + 2.5 * sin(t * 3), None, "#345371", 2)
    dot(x, y, r, D, c, 4)
    dot(x, y, max(4, r * 0.42), A)
    if lbl:
        text(x + dx, y + dy, lbl, lbl_size, A, mono=True)


def draw_padlock(cx, cy, c=F, scale=1.0):
    w, h = 24 * scale, 20 * scale
    d.arc((cx - 12 * scale, cy - 26 * scale, cx + 12 * scale, cy - 2 * scale), 180, 0, c, max(2, int(4 * scale)))
    d.rounded_rectangle((cx - w, cy - 12 * scale, cx + w, cy + h), int(6 * scale), "#142238", c, max(2, int(3 * scale)))
    dot(cx, cy + 2 * scale, 4 * scale, Y)
    line((cx, cy + 5 * scale), (cx, cy + 12 * scale), Y, max(2, int(3 * scale)))


def draw(rows, n, t):
    global d
    im = bg.copy()
    d = ImageDraw.Draw(im, "RGBA")
    r = rows[n - 1]
    dur = r["duration"]
    u = clip(t / max(0.01, dur))
    subs = r["subtitles"]
    s = next((j for j, x in enumerate(subs) if t < x["end"]), len(subs) - 1)

    def beat(idx, span=0.8):
        return clip((t - subs[min(idx, len(subs) - 1)]["start"]) / span)

    # Top header bar (skip on opening card & final EP03 teaser card)
    if (n != 1 or t >= 1.35) and not (n == 8 and s == len(subs) - 1 and beat(len(subs) - 1, 0.7) > 0.35):
        d.rectangle((0, 0, W, 86), (11, 15, 26, 205))
        line((56, 86), (W - 56, 86), "#1E2D45", 2)
        dot(72, 43, 6, C)
        text(94, 43, titles[n - 1], 29, A, "lm")
        text(W - 56, 43, f"{n:02d} / 08", 23, M, "rm", mono=True)

    # ==================== SCENE 01: Opening + Dual Suspense ====================
    if n == 1:
        if t < 1.35:
            k = ease_out_back(t / 0.65)
            text(640, 232, "当信息有了长度 · EP02", 34 * clip(t / 0.35), C)
            text(640, 345, "随机切一刀！", 86 * k, A)
            text(640, 442, "为什么三角形的极限恰好是 1.5？", 34 * clip((t - 0.3) / 0.5), Y)
        else:
            # Left: Unit equilateral triangle
            pts = eq_tri_pts(310, 372, 165)
            for j in range(3):
                wire(pts[j], pts[(j + 1) % 3], C if s < 2 else Y, t * 0.45 + j * 0.33, 4)
            draw_node(*pts[0], "A", Y if s >= 2 else C, 14, t, 0, -36)
            draw_node(*pts[1], "B", Y if s >= 2 else C, 14, t, -34, 10)
            draw_node(*pts[2], "C", Y if s >= 2 else C, 14, t, 34, 10)
            text(196, 330, "1 m", 22, M, mono=True)
            text(424, 330, "1 m", 22, M, mono=True)
            text(310, 492, "1 m", 22, M, mono=True)
            if s >= 1:
                box(155, 526, 310, 62, "#355170", "#0E1A2C", 14)
                text(310, 557, "周长 P = 3 m  →  半周长 1.5", 23, Y)

            # Right: Two suspense cards + tools
            if s >= 3:
                box(600, 128, 610, 132, F if s >= 4 else "#2C425E", "#131B2E", 18)
                text(632, 164, "魔术 1  /  绝对下界", 22, F, "lm")
                text(632, 214, "为什么任何网络都压不到 1.5 以下？", 28, A, "lm")
            if s >= 5:
                box(600, 286, 610, 132, G, "#11222A", 18)
                text(632, 322, "魔术 2  /  代数突破", 22, G, "lm")
                text(632, 372, "凭什么能打破 1.732、逼近 1.5？", 28, A, "lm")
            if s >= 6:
                box(600, 446, 292, 132, C, "#0F1E33", 18)
                text(746, 486, "工具 ①", 22, C)
                text(746, 534, "一束平行激光", 27, A)
                box(918, 446, 292, 132, P, "#1A1633", 18)
                text(1064, 486, "工具 ②", 22, P)
                text(1064, 534, "完全平方公式", 27, A)

    # ==================== SCENE 02: Cauchy Projection Formula ====================
    elif n == 2:
        # --- PHASE 1 (s = 0..1): Global 2-Step Overview + Bottom Result Formulas ---
        if s <= 1:
            # Left overview card: Step 1
            box(58, 118, 536, 476, C, "#0F1B2D", 18, 2)
            text(326, 152, "步骤 1：单根长为 L 的直木棍", 25, C)
            th = 0.56 + 0.16 * sin(t * 1.1)
            scx, scy, half_l = 326, 300, 112
            dx, dy = half_l * cos(th), half_l * sin(th)
            p0, p1 = (scx - dx, scy - dy), (scx + dx, scy + dy)
            for rx in range(160, 500, 42):
                line((rx, 186), (rx, 434), (56, 189, 248, 38), 2)
                line((rx, 206), (rx - 5, 196), (56, 189, 248, 85), 2)
                line((rx, 206), (rx + 5, 196), (56, 189, 248, 85), 2)
            line(p0, p1, Y, 6)
            dot(*p0, 6, A)
            dot(*p1, 6, A)
            text(scx + 18, scy - 28, "L", 26, Y, mono=True)
            sx0, sx1 = min(p0[0], p1[0]), max(p0[0], p1[0])
            line((130, 444), (522, 444), "#3B5370", 2)
            dashed_line(p0, (p0[0], 444), (251, 191, 36, 110), 2, 7, 6)
            dashed_line(p1, (p1[0], 444), (251, 191, 36, 110), 2, 7, 6)
            line((sx0, 444), (sx1, 444), C, 8)
            text(326, 478, "影子宽度 = L · |cos θ|", 24, M)
            box(116, 510, 420, 62, Y if s == 1 else C, "#10243C", 14, 3 if s == 1 else 2)
            text(326, 541, "转一圈平均影子 = 2L / π", 27, Y)

            # Right overview card: Step 2
            box(628, 118, 594, 476, Y, "#0F1B2D", 18, 2)
            text(925, 152, "步骤 2：等边三角形（迎光面 + 背光面）", 25, Y)
            rot = 0.16 + 0.08 * sin(t * 0.9)
            rcx, rcy, rr = 925, 302, 108
            tpts = []
            for k in range(3):
                ang = -pi / 2 + rot + k * 2 * pi / 3
                tpts.append((rcx + rr * cos(ang), rcy + rr * sin(ang)))
            for rx in range(740, 1120, 42):
                line((rx, 186), (rx, 434), (251, 191, 36, 36), 2)
            line(tpts[0], tpts[1], Y, 6)
            line(tpts[0], tpts[2], Y, 6)
            line(tpts[1], tpts[2], C, 6)
            for pt in tpts:
                dot(*pt, 7, A, D, 2)
            text(812, 245, "迎光面", 23, Y)
            text(925, 404, "背光面", 23, C)
            xs = [p[0] for p in tpts]
            x_min, x_max = min(xs), max(xs)
            line((696, 440), (1106, 440), "#354D68", 2)
            line((696, 464), (1106, 464), "#354D68", 2)
            line((x_min, 440), (x_max, 440), Y, 7)
            text(1118, 440, "第1遍", 19, Y, "lm")
            line((x_min, 464), (x_max, 464), C, 7)
            text(1118, 464, "第2遍", 19, C, "lm")
            text(925, 496, "所有边影子之和 = 2 × 整体影子宽度", 22, A)
            box(690, 518, 470, 58, Y, "#211B10", 14, 3 if s == 1 else 2)
            text(925, 547, "平均影子宽度 = P / π = 3 / π", 27, Y)

        # --- PHASE 2 (s = 2..5): Zoomed Step 1 (Left Diagram + Right 3B1B Derivation) ---
        elif s <= 5:
            # Left enlarged diagram panel
            box(56, 108, 528, 494, C, "#0F1B2D", 18, 2)
            text(320, 140, "步骤 1 放大：单根直木棍投影", 25, C)
            if s == 2:
                th = 0.56 + 0.05 * sin(t * 2.2)
            elif s == 3:
                th = 0.30 + 0.62 * (0.5 + 0.5 * sin((t - subs[3]["start"]) * 2.2))
            elif s == 4:
                span4 = max(0.5, subs[4]["end"] - subs[4]["start"])
                th = clip((t - subs[4]["start"]) / span4) * pi
            else:
                th = pi / 5.4
            scx, scy, half_l = 320, 298, 134
            dx, dy = half_l * cos(th), half_l * sin(th)
            p0, p1 = (scx - dx, scy - dy), (scx + dx, scy + dy)
            # Parallel cyan light rays
            for rx in range(118, 535, 44):
                line((rx, 168), (rx, 452), (56, 189, 248, 36), 2)
                line((rx, 188), (rx - 5, 178), (56, 189, 248, 90), 2)
                line((rx, 188), (rx + 5, 178), (56, 189, 248, 90), 2)
            # Horizontal reference line & angle arc theta (Violet P)
            dashed_line((scx - 150, scy), (scx + 150, scy), "#425B7A", 2, 8, 6)
            deg = int(round(th * 180.0 / pi))
            if 4 < deg < 176:
                arc_r = 56
                d.arc((scx - arc_r, scy - arc_r, scx + arc_r, scy + arc_r), 0, deg, P, 4)
                ang_mid = th * 0.5
                text(scx + (arc_r + 24) * cos(ang_mid), scy + (arc_r + 24) * sin(ang_mid), "θ", 25, P)
            # Stick (Amber Gold Y) with subtle pulse when s==2
            stick_w = 8 if s == 2 else 6
            line(p0, p1, Y, stick_w)
            dot(*p0, 7, A, Y, 2)
            dot(*p1, 7, A, Y, 2)
            # Place L label cleanly perpendicular to stick
            nx, ny = -sin(th), cos(th)
            if ny > 0:
                nx, ny = -nx, -ny
            text(scx + nx * 28, scy + ny * 28, "L", 28, Y, mono=True)
            # Vertical projection lines & Cyan shadow bar w(theta)
            sx0, sx1 = min(p0[0], p1[0]), max(p0[0], p1[0])
            line((102, 460), (538, 460), "#3B5370", 2)
            dashed_line(p0, (p0[0], 460), (251, 191, 36, 125), 2, 7, 6)
            dashed_line(p1, (p1[0], 460), (251, 191, 36, 125), 2, 7, 6)
            line((sx0, 460), (sx1, 460), C, 10)
            line((sx0, 450), (sx0, 470), C, 3)
            line((sx1, 450), (sx1, 470), C, 3)
            rich_text(320, 496, [("w(", C), ("θ", P), (")", C)], 26, "mm")
            # Live numeric telemetry linked to left diagram
            box(106, 526, 428, 56, "#2B4361", "#0C1626", 12)
            rich_text(
                320,
                554,
                [
                    ("θ", P),
                    (f" = {deg:3d}°   →   ", M),
                    ("w(θ)", C),
                    (f" = {abs(cos(th)):.2f} · ", A),
                    ("L", Y),
                ],
                22,
                "mm",
            )

            # Right step-by-step 3B1B derivation panel
            box(606, 108, 618, 494, "#2B4361", "#0F1B2D", 18, 2)
            text(915, 140, "公式推导：颜色与左图变量一一对应", 24, A)
            # Variable color legend pill
            box(636, 166, 558, 38, "#22364F", "#0B1422", 10, 1)
            rich_text(
                915,
                185,
                [
                    ("● L ", Y),
                    ("木棍长度     ", M),
                    ("● θ ", P),
                    ("倾斜角     ", M),
                    ("● w(θ) ", C),
                    ("影子宽度", M),
                ],
                18,
                "mm",
            )

            # Step 1: Projection formula
            act1 = s in (2, 3)
            box(636, 216, 558, 64, C if act1 else "#22364F", "#102338" if act1 else "#0D1726", 12, 3 if act1 else 1)
            text(654, 248, "① 投影：", 21, M, "lm")
            rich_text(
                754,
                248,
                [
                    ("w(", C), ("θ", P), (")", C),
                    ("  =  ", A),
                    ("L", Y),
                    (" · |cos ", A), ("θ", P), ("|", A),
                ],
                26,
                "lm",
            )

            # Step 2 & 3: Average integral 0..pi -> symmetry 0..pi/2
            if s >= 4:
                act2 = (s == 4)
                box(636, 292, 558, 128, P if act2 else "#22364F", "#171530" if act2 else "#0D1726", 12, 3 if act2 else 1)
                text(654, 316, "② 转半圈求平均 (0 → π)，再利用对称性折半：", 19, M, "lm")
                rich_text(
                    662,
                    352,
                    [
                        ("w", C, "bar"),
                        ("  =  (1/π) ", A),
                        ("∫", A, "big"),
                        ("0", "π", M, "lims"),
                        (" ", A),
                        ("L", Y),
                        (" |cos ", A), ("θ", P), ("| d", A), ("θ", P),
                    ],
                    24,
                    "lm",
                )
                if s > 4 or beat(4, 0.9) > 0.45:
                    rich_text(
                        684,
                        396,
                        [
                            ("=  (2", A), ("L", Y), ("/π) ", A),
                            ("∫", A, "big"),
                            ("0", "π/2", M, "lims"),
                            (" cos ", A), ("θ", P), (" d", A), ("θ", P),
                        ],
                        24,
                        "lm",
                    )

            # Step 4: Antiderivative evaluation & final lock
            if s >= 5:
                box(636, 432, 558, 66, G, "#102826", 12, 2)
                text(654, 465, "③ 求值：", 21, G, "lm")
                rich_text(
                    752,
                    465,
                    [
                        ("(2", A), ("L", Y), ("/π) · [sin ", A), ("θ", P), ("]", A),
                        ("0", "π/2", M, "lims"),
                        (" = ", A),
                        ("2L / π", Y),
                    ],
                    25,
                    "lm",
                )
                box(636, 512, 558, 70, Y, "#211B10", 14, 3)
                rich_text(
                    915,
                    547,
                    [
                        ("结论 1：单根木棍平均影子  ", A),
                        ("w", C, "bar"),
                        (" = ", A),
                        ("2L / π", Y),
                    ],
                    26,
                    "mm",
                )

        # --- PHASE 3 (s = 6..11): Zoomed Step 2 (Left Triangle + Right Cauchy Proof) ---
        else:
            # Left enlarged triangle diagram
            box(56, 108, 528, 494, Y, "#0F1B2D", 18, 2)
            text(320, 140, "步骤 2 放大：迎光面 + 背光面双遍铺满", 24, Y)
            rot = 0.16 + (0.12 * sin(t * 1.1) if s == 6 else 0.0)
            rcx, rcy, rr = 320, 304, 128
            tpts = []
            for k in range(3):
                ang = -pi / 2 + rot + k * 2 * pi / 3
                tpts.append((rcx + rr * cos(ang), rcy + rr * sin(ang)))
            # Parallel golden light rays
            for rx in range(118, 535, 44):
                line((rx, 168), (rx, 452), (251, 191, 36, 36), 2)
                line((rx, 188), (rx - 5, 178), (251, 191, 36, 85), 2)
                line((rx, 188), (rx + 5, 178), (251, 191, 36, 85), 2)
            # Edges: (0,1)=L1, (0,2)=L2 sunlit (Gold); (1,2)=L3 shadowed (Cyan)
            sun_w = 8 if s == 7 else 6
            shd_w = 8 if s == 8 else 6
            line(tpts[0], tpts[1], Y if s >= 7 else C, sun_w)
            line(tpts[0], tpts[2], Y if s >= 7 else C, sun_w)
            line(tpts[1], tpts[2], C if s >= 8 else "#4C6A88", shd_w)
            for pt in tpts:
                dot(*pt, 7, A, D, 2)
            # Edge labels color-matched to right formulas
            m01 = mix(tpts[0], tpts[1], 0.5)
            m02 = mix(tpts[0], tpts[2], 0.5)
            m12 = mix(tpts[1], tpts[2], 0.5)
            rich_text(m01[0] - 28, m01[1] - 12, [("L", Y), ("1", Y, "sub")], 25, "mm")
            rich_text(m02[0] + 28, m02[1] - 12, [("L", Y), ("2", Y, "sub")], 25, "mm")
            rich_text(m12[0], m12[1] + 24, [("L", C), ("3", C, "sub")], 25, "mm")
            if s >= 7:
                text(178, 226, "迎光面", 22, Y)
            if s >= 8:
                text(320, 412, "背光面", 22, C)
            # Vertical dashed projection lines from all 3 vertices
            xs = [p[0] for p in tpts]
            x_min, x_mid, x_max = min(xs), tpts[0][0], max(xs)
            for pt in tpts:
                dashed_line(pt, (pt[0], 492), (167, 188, 214, 95), 2, 6, 6)
            # Two shadow screens showing exact 2x coverage
            line((96, 460), (484, 460), "#354D68", 2)
            line((96, 492), (484, 492), "#354D68", 2)
            if s >= 7:
                line((x_min, 460), (x_mid - 2, 460), Y, 8)
                line((x_mid + 2, 460), (x_max, 460), "#F59E0B", 8)
                dot(x_mid, 460, 4, A)
                text(496, 460, "第1遍", 19, Y, "lm")
            if s >= 8:
                line((x_min, 492), (x_max, 492), C, 8)
                text(496, 492, "第2遍", 19, C, "lm")
            # Overall triangle shadow width bracket (Emerald Green G)
            line((x_min, 528), (x_max, 528), G, 4)
            line((x_min, 518), (x_min, 538), G, 3)
            line((x_max, 518), (x_max, 538), G, 3)
            rich_text(320, 562, [("整体影子宽度  ", M), ("w", G), ("△", G, "sub"), ("(θ)", G)], 23, "mm")

            # Right step-by-step Cauchy derivation panel
            box(606, 108, 618, 494, "#2B4361", "#0F1B2D", 18, 2)
            text(915, 140, "柯西周长公式：一步步代入约分", 24, A)
            box(636, 166, 558, 38, "#22364F", "#0B1422", 10, 1)
            rich_text(
                915,
                185,
                [
                    ("● 迎光面 ", Y), ("w", M), ("1", M, "sub"), (", w", M), ("2", M, "sub"), ("    ", M),
                    ("● 背光面 ", C), ("w", M), ("3", M, "sub"), ("    ", M),
                    ("● 整体 ", G), ("w", G), ("△", G, "sub"),
                ],
                18,
                "mm",
            )

            # Row 1: Sunlit faces
            if s >= 7:
                act = (s == 7)
                box(636, 214, 558, 52, Y if act else "#22364F", "#211B10" if act else "#0D1726", 12, 3 if act else 1)
                text(652, 240, "① 迎光面：", 20, Y, "lm")
                rich_text(
                    766, 240,
                    [("w", Y), ("1", Y, "sub"), ("(θ) + w", Y), ("2", Y, "sub"), ("(θ)", Y), ("  =  ", A), ("w", G), ("△", G, "sub"), ("(θ)", G)],
                    24, "lm",
                )
            # Row 2: Shadowed face
            if s >= 8:
                act = (s == 8)
                box(636, 276, 558, 52, C if act else "#22364F", "#102338" if act else "#0D1726", 12, 3 if act else 1)
                text(652, 302, "② 背光面：", 20, C, "lm")
                rich_text(
                    766, 302,
                    [("w", C), ("3", C, "sub"), ("(θ)", C), ("  =  ", A), ("w", G), ("△", G, "sub"), ("(θ)", G)],
                    24, "lm",
                )
            # Row 3: Sum = 2 * w_tri
            if s >= 9:
                act = (s == 9)
                box(636, 338, 558, 54, G if act else "#22364F", "#102826" if act else "#0D1726", 12, 3 if act else 1)
                text(652, 365, "③ 相加：", 20, G, "lm")
                rich_text(
                    746, 365,
                    [("w", Y), ("1", Y, "sub"), (" + w", Y), ("2", Y, "sub"), (" + ", A), ("w", C), ("3", C, "sub"), ("  =  ", A), ("2", F), (" · ", A), ("w", G), ("△", G, "sub"), ("(θ)", G)],
                    24, "lm",
                )
            # Row 4: Average & plug in Step 1 (2L/pi), then cancel 2 on s == 11
            if s >= 10:
                act = (s >= 10)
                box(636, 402, 558, 96, P if s == 10 else F, "#171530" if s == 10 else "#1E141B", 12, 2)
                rich_text(
                    652, 424,
                    [("④ 转一圈取平均，代入步骤 1（", M), ("w", C, "bar"), ("i", C, "sub"), (" = 2", M), ("L", Y), ("i", Y, "sub"), (" / π）：", M)],
                    19, "lm",
                )
                rich_text(
                    664, 468,
                    [
                        ("2", F), (" · ", A), ("w", G, "bar"), ("△", G, "sub"),
                        ("  =  ", A),
                        ("2", F), ("(", A), ("L", Y), ("1", Y, "sub"), ("+L", Y), ("2", Y, "sub"), ("+", A), ("L", C), ("3", C, "sub"), (")/π", A),
                        ("  =  ", A),
                        ("2", F), ("P", Y), (" / π", A),
                    ],
                    25, "lm",
                )
                if s >= 11:
                    k = beat(11, 0.38)
                    # Crisp coral-red slashes cancelling the 2 on left (x=664..679) and right (x=1026..1041)
                    line((661, 483), mix((661, 483), (682, 453), k), F, 4)
                    line((1002, 483), mix((1002, 483), (1023, 453), k), F, 4)
            # Final Cauchy formula lock
            if s >= 11:
                box(636, 512, 558, 70, Y, "#211B10", 14, 3)
                rich_text(
                    915, 547,
                    [
                        ("柯西公式：", Y),
                        ("w", G, "bar"), ("△", G, "sub"),
                        (" = ", A),
                        ("P / π = 3 / π", Y),
                    ],
                    28, "mm",
                )

    # ==================== SCENE 03: Customs Border + Laser Scan ====================
    elif n == 3:
        pts = eq_tri_pts(410, 336, 152)
        # Hidden routers & spiderweb wires
        routers = [(355, 310), (465, 320), (410, 385), (275, 255), (535, 275)]
        web_edges = [
            (pts[0], routers[0]), (pts[0], routers[1]), (pts[0], routers[3]),
            (pts[1], routers[0]), (pts[1], routers[2]), (pts[1], routers[3]),
            (pts[2], routers[1]), (pts[2], routers[2]), (pts[2], routers[4]),
            (routers[0], routers[1]), (routers[0], routers[2]), (routers[1], routers[2]),
            (routers[1], routers[4]),
        ]
        # Draw triangle outline faintly
        for j in range(3):
            line(pts[j], pts[(j + 1) % 3], "#334D69", 2)
        for ea, eb in web_edges:
            line(ea, eb, "#5B7499", 3)
        for rx, ry in routers:
            dot(rx, ry, 8, "#1B2940", P, 3)
        draw_node(*pts[0], "A", C, 13, t, 0, -34)
        draw_node(*pts[1], "B", C, 13, t, -34, 6)
        draw_node(*pts[2], "C", C, 13, t, 34, 6)

        if s < 5:
            # Diagonal customs border laser cut
            if s >= 1:
                k = beat(1, 0.55)
                la, lb = (230, 150), (545, 520)
                lcur = mix(la, lb, k)
                dashed_line(la, lcur, F, 5, 16, 10)
                if k > 0.7:
                    # Sparks at intersection zone
                    for sp_pt in [(365, 308), (410, 362), (455, 415)]:
                        dot(*sp_pt, 7 + 2 * sin(t * 14), Y, F, 2)
                    box(112, 126, 150, 44, C, "#0F2036", 10)
                    text(187, 148, "左房间 L", 21, C)
                    box(500, 126, 158, 44, G, "#102826", 10)
                    text(579, 148, "右房间 R", 21, G)
            # Right explanation panel
            box(715, 132, 506, 444, "#29405C", "#0F1B2D", 18)
            text(968, 174, "海关边境线原理", 28, F)
            text(968, 228, "• 刀切穿三角形 → 拆散 A 与 {B, C}", 23, A)
            if s >= 2:
                text(968, 282, "• 左右路由器无法隔空传信息", 23, M)
            if s >= 3:
                text(968, 336, "• 唯一通道 = 被切断的跨墙导线", 23, C)
            if s >= 4:
                box(755, 392, 426, 136, Y, "#1F1A10", 16)
                text(968, 434, "每一刀的死底线", 22, Y)
                text(968, 486, "跨线容量之和  ≥  N bit", 32, A)
        else:
            # Fixed-angle vertical laser sweeping left to right
            scan_u = clip((t - subs[5]["start"]) / max(0.5, subs[-1]["end"] - subs[5]["start"]))
            lx = 195 + 430 * scan_u
            line((lx, 118), (lx, 512), F, 4)
            # Triangle shadow range x in [278, 542]
            tx0, tx1 = pts[1][0], pts[2][0]
            # Highlight demand shadow bar
            box(715, 128, 506, 464, "#29405C", "#0F1B2D", 18)
            text(968, 168, "锁死方向 θ：激光从左扫到右", 26, C)

            # Bottom demand ruler on left
            line((195, 534), (625, 534), "#36506D", 3)
            if lx > tx0:
                line((tx0, 534), (min(lx, tx1), 534), Y, 9)
            text(410, 566, "三角形影子区间 w_△(θ)", 22, Y)

            # Right live accounting
            box(750, 214, 436, 92, Y, "#1C1A12", 14)
            text(968, 242, "右边：整趟扫描需求总账", 21, Y)
            text(968, 278, "N  ×  w_△(θ)", 29, A)
            if s >= 8:
                box(750, 326, 436, 92, C, "#0F2238", 14)
                text(968, 354, "左边：逐根导线影子累加供给", 21, C)
                text(968, 390, "Σ  b_e · w_e(θ)", 29, A)
            if s >= 9:
                box(750, 442, 436, 118, G, "#102826", 16)
                text(968, 476, "单方向总账不等式", 22, G)
                text(968, 522, "Σ b_e · w_e(θ)  ≥  N · w_△(θ)", 26, A)

    # ==================== SCENE 04: Cauchy Plug-in + 3-Layout Waste ====================
    elif n == 4:
        if s < 5:
            # Big clean step-by-step algebra proof on center stage
            box(116, 122, 1048, 468, "#29405C", "#0F1B2D", 20)
            text(640, 166, "转一圈求平均  →  代入柯西公式填空", 28, C)
            rich_text(
                640, 232,
                [("Σ  b", A), ("e", A, "sub"), (" · ", A), ("w", C, "bar"), ("e", C, "sub"), ("    ≥    N · ", A), ("w", Y, "bar"), ("△", Y, "sub")],
                36, "mm",
            )
            if s >= 1:
                text(640, 290, "↓  代入：单根木棍 2L/π ，三角形 3/π", 24, M)
            if s >= 2:
                text(640, 354, "Σ  b_e · (2L_e / π)    ≥    N · (3 / π)", 36, Y)
            if s >= 3:
                # Cyan cancellation slashes over the two pi's
                k = beat(3, 0.4)
                line((598, 372), mix((598, 372), (630, 336), k), F, 5)
                line((962, 372), mix((962, 372), (994, 336), k), F, 5)
                text(640, 412, "两边约掉 π，除以 2N ：", 25, C)
            if s >= 4:
                k = ease_out_back(beat(4, 0.6))
                box(260, 448, 760, 110, Y, "#211B0F", 18, 3)
                text(640, 503, "全网总比特·米 / N  ≥  3/2 = 1.5", 42 * min(1.06, max(0.2, k)), Y)
        else:
            # Top lock-in banner + 3 side-by-side layout waste comparison cards
            box(220, 104, 840, 56, Y, "#1E1910", 14)
            text(640, 132, "绝对地板：1.5 bit·m  ｜  三种布线的“切面浪费”对比", 25, Y)

            cards = [
                ("方案 1：链条 A-B-C", "2.0 bit·m", "浪费 33.3%", F, "chain"),
                ("方案 2：费马点路由器", "1.732 bit·m", "浪费 15.5%", Y, "star"),
                ("方案 3：外框三边 (2 bit)", "1.5 bit·m", "零浪费！恒切 2 边", G, "frame"),
            ]
            for idx, (ctitle, cval, cbadge, ccol, cmode) in enumerate(cards):
                cx = 236 + idx * 404
                x0 = cx - 186
                highlight = (idx < 2 and s >= 6) or (idx == 2 and s >= 7)
                box(x0, 180, 372, 414, ccol if highlight else "#263A54", "#101C2E", 18, 3 if highlight else 2)
                text(cx, 214, ctitle, 24, A)
                # Mini triangle layout
                mpts = eq_tri_pts(cx, 338, 76)
                mo = (cx, 338)
                for j in range(3):
                    line(mpts[j], mpts[(j + 1) % 3], "#2D425A", 2)
                if cmode == "chain":
                    line(mpts[0], mpts[1], ccol, 5)
                    line(mpts[1], mpts[2], ccol, 5)
                elif cmode == "star":
                    for p in mpts:
                        line(mo, p, ccol, 5)
                    dot(*mo, 7, D, ccol, 3)
                else:
                    for j in range(3):
                        wire(mpts[j], mpts[(j + 1) % 3], G, t * 0.5 + j * 0.33, 5)
                for p in mpts:
                    dot(*p, 7, D, A, 2)
                # Laser cut crossing all 3 layouts synchronously
                cut_x = cx - 22 + 12 * sin(t * 1.4)
                dashed_line((cut_x - 35, 248), (cut_x + 48, 424), F, 3, 10, 8)
                text(cx, 466, cval, 36, ccol, mono=True)
                box(cx - 140, 506, 280, 56, ccol, "#0C1524", 12)
                text(cx, 534, cbadge, 23, ccol)

    # ==================== SCENE 05: Toss Router + N Outer Wires ====================
    elif n == 5:
        # Honesty boundary banner
        box(76, 104, 1128, 54, "#2F4968", "#101D30", 14)
        text(360, 131, "经典单向鸽子：难破 1.732", 22, M)
        text(640, 131, "vs", 22, Y, mono=True)
        text(925, 131, "代数张量 / 量子导线：允许叠加滤波", 22, G)

        # Left: Triangle with router tossed out & 3 thick N-wire edges
        pts = eq_tri_pts(370, 386, 160)
        o = (370, 386)
        if s < 2:
            for p in pts:
                line(o, p, "#476585", 4)
            dot(*o, 16, D, Y, 4)
            text(370, 422, "费马点路由器", 20, Y)
        elif s == 2:
            # Toss router animation
            k = beat(2, 0.75)
            ox, oy = o[0] + 220 * k, o[1] - 180 * k + 140 * k * k
            dot(ox, oy, max(4, 16 * (1 - 0.5 * k)), D, F, 4)
            line((ox - 16, oy - 16), (ox + 16, oy + 16), F, 4)
            line((ox - 16, oy + 16), (ox + 16, oy - 16), F, 4)
        # Outer N-wire bundles
        edge_cols = [C, G, P]
        edge_lbls = ["I  (0 ~ m-1)", "J  (0 ~ m-1)", "K  (0 ~ m-1)"]
        edge_lpos = [(158, 336), (370, 518), (568, 336)]
        for j in range(3):
            pa, pb = pts[j], pts[(j + 1) % 3]
            if s >= 3:
                # 3 parallel strands representing N wires
                dx, dy = pb[0] - pa[0], pb[1] - pa[1]
                L = (dx * dx + dy * dy) ** 0.5
                nx, ny = -dy / L, dx / L
                for off in (-6, 0, 6):
                    line((pa[0] + nx * off, pa[1] + ny * off), (pb[0] + nx * off, pb[1] + ny * off), edge_cols[j], 3)
                wire(pa, pb, A, t * 0.55 + j * 0.33, 2)
                if s >= 5:
                    text(*edge_lpos[j], edge_lbls[j], 20, edge_cols[j], mono=True)
            else:
                line(pa, pb, "#324963", 2)

        draw_node(*pts[0], "A", C, 14, t, 0, -36)
        draw_node(*pts[1], "B", G, 14, t, -34, 10)
        draw_node(*pts[2], "C", P, 14, t, 34, 10)

        # Right panel: Cost & Visibility Cards
        box(655, 184, 558, 404, "#29405C", "#0F1B2D", 18)
        if s >= 3:
            box(688, 210, 492, 68, Y, "#201A10", 14)
            text(934, 244, "三外边各拉 N 根线  →  总花销 3N bit·m", 24, Y)
        if s >= 4:
            text(934, 312, "每边共享编号范围：0, 1, …, m-1  (m = 2^N)", 21, A)
        if s >= 7:
            text(934, 362, "痛点：每人只看得见相邻两条边", 24, F)
            vis = [
                ("A 看见 (I, K)", "看不见 J", C),
                ("B 看见 (I, J)", "看不见 K", G),
                ("C 看见 (J, K)", "看不见 I", P),
            ]
            for idx, (v1, v2, vc) in enumerate(vis):
                vy = 406 + idx * 54
                box(698, vy, 472, 44, vc, "#0D1726", 10)
                text(825, vy + 22, v1, 22, vc)
                text(1055, vy + 22, v2, 21, M)

    # ==================== SCENE 06: 3D Lattice Slice I+J+K=S ====================
    elif n == 6:
        # Left: Isometric 3D cube lattice (m = 4, S = 3)
        box(58, 114, 578, 480, "#29405C", "#0F1B2D", 18)
        text(347, 148, "三维状态立方体 (I, J, K)  ｜  示例 m = 4", 24, C)
        ox, oy = 347, 466
        step = 54

        def iso(ii, jj, kk):
            # Isometric projection
            x = ox + (ii - jj) * step * 0.86
            y = oy - (ii + jj) * step * 0.44 - kk * step * 0.92
            return (x, y)

        # Axes
        line(iso(0, 0, 0), iso(3.4, 0, 0), C, 2)
        line(iso(0, 0, 0), iso(0, 3.4, 0), G, 2)
        line(iso(0, 0, 0), iso(0, 0, 3.4), P, 2)
        text(*iso(3.7, 0, 0), "I", 24, C, mono=True)
        text(*iso(0, 3.7, 0), "J", 24, G, mono=True)
        text(*iso(0, 0, 3.65), "K", 24, P, mono=True)

        # Golden triangular slice plane I+J+K = 3
        if s >= 1:
            tri_plane = [iso(3, 0, 0), iso(0, 3, 0), iso(0, 0, 3)]
            d.polygon(tri_plane, (251, 191, 36, 46))
            for j in range(3):
                line(tri_plane[j], tri_plane[(j + 1) % 3], Y, 3)

        # Draw 4x4x4 lattice points back-to-front
        pts_3d = []
        for ii in range(4):
            for jj in range(4):
                for kk in range(4):
                    pts_3d.append((ii + jj - kk, ii, jj, kk))
        pts_3d.sort()
        for _, ii, jj, kk in pts_3d:
            px, py = iso(ii, jj, kk)
            on_slice = (ii + jj + kk == 3)
            if s >= 1:
                if on_slice:
                    dot(px, py, 8.5, Y, A, 2)
                else:
                    dot(px, py, 3.2, (90, 120, 155, 70))
            else:
                dot(px, py, 5.5, (56, 189, 248, 170))

        if s >= 1:
            text(347, 560, "金色斜切面：I + J + K = m - 1", 25, Y)

        # Right: Alignment deduction + Combinatorics count
        box(666, 114, 556, 480, "#29405C", "#0F1B2D", 18)
        text(944, 152, "只要锁死 I + J + K = S", 27, Y)
        ded = [
            ("A 看见 (I, K)", "→  唯一算出 J = S - I - K", C),
            ("B 看见 (I, J)", "→  唯一算出 K = S - I - J", G),
            ("C 看见 (J, K)", "→  唯一算出 I = S - J - K", P),
        ]
        for idx, (d1, d2, dc) in enumerate(ded):
            if s >= 4:
                dy = 198 + idx * 66
                box(696, dy, 496, 52, dc, "#0D1726", 12)
                text(786, dy + 26, d1, 21, dc)
                text(1028, dy + 26, d2, 20, A)
        if s >= 7:
            box(696, 412, 496, 156, Y, "#201A10", 16)
            text(944, 444, "高中隔板法：切面上的存活状态数", 22, Y)
            text(944, 490, "M = m(m+1)/2  ≈  2^(2N-1)", 28, A)
            if s >= 8:
                text(944, 536, "等价共享信息量  ≈  2N - 1 bit !", 26, G)

    # ==================== SCENE 07: Quadratic Split & Hitting 1.5 ====================
    elif n == 7:
        # Top: Full 3-color quadratic expansion
        box(58, 102, 1164, 174, P if s <= 4 else "#2B4260", "#0F1B2D", 18)
        text(640, 134, "初中完全平方公式：拆分 (I + J + K - S)²", 25, Y)
        if s >= 2:
            # 3 colored boxes showing f_A, f_B, f_C
            parts_q = [
                ("f_A(I, K) = I² + 2IK - 2SI", C, 256),
                ("f_B(I, J) = J² + 2IJ - 2SJ", G, 640),
                ("f_C(J, K) = K² + 2JK - 2SK + S²", P, 1024),
            ]
            for qtxt, qcol, qx in parts_q:
                box(qx - 180, 162, 360, 56, qcol, "#0D1726", 12)
                text(qx, 190, qtxt, 19, qcol)
            text(448, 190, "+", 28, A, mono=True)
            text(832, 190, "+", 28, A, mono=True)
        if s >= 3:
            text(640, 248, "没有任何一项同时包含 I、J、K！每人只需在自己家里算一份！", 23, A)

        # Bottom-left: Local scaling & eps -> 0 filter
        box(58, 294, 558, 304, C if 5 <= s <= 7 else "#263A54", "#0F1B2D", 18)
        text(337, 326, "三人各自乘以 ε 幂次（零额外拉线）", 23, C)
        if s >= 5:
            mpts = eq_tri_pts(220, 444, 78)
            for j in range(3):
                line(mpts[j], mpts[(j + 1) % 3], "#3D5878", 3)
            draw_node(*mpts[0], "ε^fA", C, 12, t, 0, -28, 20)
            draw_node(*mpts[1], "ε^fB", G, 12, t, -42, 8, 20)
            draw_node(*mpts[2], "ε^fC", P, 12, t, 42, 8, 20)
        if s >= 6:
            text(468, 404, "相乘总系数：", 21, M)
            text(468, 444, "ε^(I+J+K-S)²", 25, Y)
        if s >= 7:
            box(345, 480, 246, 86, G, "#102826", 12)
            text(468, 506, "ε → 0 时：", 21, G)
            text(468, 540, "仅 I+J+K=S 存活!", 22, A)
        text(337, 582, "注：Border restriction (ε→0) 经多块渐近摊薄为严格限制", 15, "#6E85A1")

        # Bottom-right: Real numerical bar chart 1.89 -> 1.579 -> 1.500
        box(646, 294, 576, 304, Y if s >= 8 else "#263A54", "#0F1B2D", 18)
        text(934, 326, "单比特成本实测：3N / (2N - 1)", 24, Y)
        # Axes & reference lines (y maps 1.35..2.00 to 546..362)
        def y_val(v):
            return 546 - (v - 1.35) / (2.00 - 1.35) * 184

        y_1732 = y_val(1.732)
        y_1500 = y_val(1.500)
        dashed_line((690, y_1732), (1186, y_1732), F, 2, 10, 8)
        text(1182, y_1732 - 14, "费马点 1.732", 18, F, "rm")
        dashed_line((690, y_1500), (1186, y_1500), Y, 2, 10, 8)
        text(1182, y_1500 - 14, "极限 1.500", 18, Y, "rm")
        line((690, 546), (1186, 546), "#456080", 2)

        bars = [
            ("N = 1", 1.893, "1.89", F, 8),
            ("N = 10", 1.579, "1.579", G, 9),
            ("N → ∞", 1.500, "1.500", Y, 10),
        ]
        for idx, (blbl, bval, btxt, bcol, req_s) in enumerate(bars):
            if s >= req_s:
                bx = 768 + idx * 164
                by = y_val(bval)
                k = ease_out_back(beat(req_s, 0.5))
                bh = max(4, (546 - by) * min(1.0, max(0.05, k)))
                d.rounded_rectangle((bx - 42, 546 - bh, bx + 42, 546), 8, bcol)
                text(bx, 546 - bh - 18, btxt, 24, bcol, mono=True)
                text(bx, 570, blbl, 22, A, mono=True)

    # ==================== SCENE 08: XOR Lock Jam + EP03 Teaser ====================
    elif n == 8:
        if s < len(subs) - 1 or beat(len(subs) - 1, 0.7) <= 0.35:
            pts = eq_tri_pts(400, 354, 154)
            for j in range(3):
                line(pts[j], pts[(j + 1) % 3], "#36506E", 3)
            # Padlocks at A, B, C
            for j, p in enumerate(pts):
                if s >= 3:
                    draw_padlock(p[0], p[1], [C, G, P][j], 1.05)
                    text(p[0] + [0, -44, 44][j], p[1] + [-42, 6, 6][j], "ABC"[j], 26, A, mono=True)
                else:
                    draw_node(*p, "ABC"[j], C, 14, t, [0, -34, 34][j], [-34, 8, 8][j])

            if s >= 3:
                box(262, 336, 276, 62, Y, "#1F1910", 14)
                text(400, 367, "A ⊕ B ⊕ C = 0", 29, Y)

            # Scissor attempts cut and bounces back on s >= 4
            if s >= 4:
                kb = beat(4, 0.9)
                # Move in to x=530 then bounce back to x=595
                sx = 660 - 135 * min(1.0, kb * 2.0) + 65 * max(0.0, (kb - 0.5) * 2.0)
                sy = 354
                for sign in (-1, 1):
                    ang = sign * (18 + 8 * sin(t * 10))
                    line((sx - 74, sy - ang), (sx + 48, sy + ang), A, 6)
                    dot(sx + 60, sy + ang, 14, None, F, 5)
                dot(sx, sy, 6, Y)
                if kb >= 0.45:
                    # Impact spark + red warning stamp
                    dot(510, 354, 12, Y, F, 3)
                    box(715, 164, 495, 134, F, "#261218", 18, 3)
                    text(962, 206, "两体割集色盲！", 36, F)
                    text(962, 260, "任意两人看都完全随机，一刀切无效", 22, A)
            else:
                box(715, 164, 495, 134, G, "#102826", 18)
                text(962, 210, "三角形 1.5 悬案告破！", 30, G)
                text(962, 260, "但随机激光刀藏着致命弱点…", 23, A)

            if s >= 5:
                box(715, 336, 495, 224, P, "#18142C", 18)
                text(962, 382, "下一集终极升级", 26, P)
                text(962, 438, "• 施特拉森渐近谱（真多体尺子）", 23, A)
                text(962, 488, "• CAT(0) 马鞍面弯曲空间", 23, C)
                text(962, 532, "彻底焊死隐藏路由器的作弊后门！", 22, Y)
        else:
            # Clean EP03 teaser card
            k = ease_out_back(beat(len(subs) - 1, 0.8))
            text(640, 222, "下集预告 · EP03", 38, C)
            text(640, 344, "张量谱与弯曲空间", 78 * min(1.03, max(0.3, k)), Y)
            text(640, 444, "施特拉森渐近谱  +  CAT(0) 马鞍面焊死路由器后门", 29, A)
            text(640, 520, "当信息有了长度 · 未完待续", 23, M)

    # Soft bloom glow (matching EP01)
    small = im.resize((320, 180), Image.Resampling.BILINEAR).point(lambda v: max(0, v - 54))
    glow = small.filter(ImageFilter.GaussianBlur(3.4))
    im = ImageChops.add(im, glow.point(lambda v: v * 0.62).resize((W, H), Image.Resampling.BILINEAR))
    d = ImageDraw.Draw(im, "RGBA")

    # Compact hard-burned subtitle bar (622..698) with cyan progress line
    if (n != 1 or t >= 1.35) and not (n == 8 and s == len(subs) - 1 and beat(len(subs) - 1, 0.7) > 0.35):
        sub_obj = subs[s]
        a = sub_obj["text"]
        lines = [a]
        if len(a) > 29:
            j = min(
                range(len(a) - 29, 30),
                key=lambda idx: (a[idx - 1] not in "，。；：、", abs(idx - len(a) / 2)),
            )
            lines = [a[:j], a[j:]]
        d.rounded_rectangle((115, 622, 1165, 698), 18, (3, 8, 18, 222), (74, 108, 148, 120), 1)
        sub_age = t - sub_obj["start"]
        sub_prog = clip(sub_age / max(0.01, sub_obj["end"] - sub_obj["start"]))
        d.line((135, 694, 135 + 1010 * sub_prog, 694), (56, 189, 248, 165), 2)
        alpha = int(255 * clip(sub_age / 0.12))
        txt_col = (243, 248, 255, alpha)
        for j, line_txt in enumerate(lines):
            text(640, 658 + (j - (len(lines) - 1) / 2) * 33, line_txt, 28, txt_col)

    return Image.blend(bg, im, min(1.0, t / 0.28, (dur - t) / (0.65 if n == 8 else 0.22)))


def render_previews(timeline):
    rows = timeline["scenes"]
    prev_dir = Path("preview")
    prev_dir.mkdir(exist_ok=True)
    # Pick the most visually informative climax subtitle index for each scene
    pick_sub = [6, 11, 9, 8, 8, 8, 10, 5]
    thumbs = []
    for i, r in enumerate(rows):
        subs = r["subtitles"]
        si = min(pick_sub[i], len(subs) - 1)
        t_sample = subs[si]["start"] + (subs[si]["end"] - subs[si]["start"]) * 0.55
        im = draw(rows, i + 1, t_sample)
        out_p = prev_dir / f"scene_{i+1:02d}.png"
        im.save(out_p)
        thumbs.append(im.resize((640, 360), Image.Resampling.LANCZOS))
        print(f"  Saved {out_p} (t={t_sample:.2f}s / {r['duration']:.2f}s)")

    # Also export the 3 dynamic stages of Scene 02 for direct review
    s2_subs = rows[1]["subtitles"]
    s2_stages = [
        ("scene_02_1_overview.png", 1),
        ("scene_02_2_step1.png", 5),
        ("scene_02_3_step2.png", 11),
    ]
    s2_thumbs = []
    for fname, si in s2_stages:
        ts = s2_subs[si]["start"] + (s2_subs[si]["end"] - s2_subs[si]["start"]) * 0.55
        im = draw(rows, 2, ts)
        im.save(prev_dir / fname)
        s2_thumbs.append(im.resize((640, 360), Image.Resampling.LANCZOS))
    strip = Image.new("RGB", (3 * 640 + 4 * 16, 360 + 32), (8, 12, 22))
    for idx, th in enumerate(s2_thumbs):
        strip.paste(th, (16 + idx * (640 + 16), 16))
    strip.save("preview_scene02_3stages.png")
    print("  Saved preview_scene02_3stages.png (3-stage Scene 02 derivation strip)")

    # Assemble 2x4 storyboard contact sheet (2560x720 -> or 1280x1440 for crisp 2-col x 4-row readability)
    cols, r_cnt = 2, 4
    pad = 16
    sheet = Image.new("RGB", (cols * 640 + (cols + 1) * pad, r_cnt * 360 + (r_cnt + 1) * pad), (8, 12, 22))
    for idx, th in enumerate(thumbs):
        c_i, r_i = idx % cols, idx // cols
        sheet.paste(th, (pad + c_i * (640 + pad), pad + r_i * (360 + pad)))
    sheet.save("preview_storyboard.png")
    print("  Saved preview_storyboard.png (2x4 contact sheet)")


def main():
    t0 = time.time()
    timeline = build_reading_timeline()
    rows = timeline["scenes"]
    total = timeline["total"]
    sub_cnt = sum(len(s["subtitles"]) for s in rows)
    print(f"[1/3] Compact timeline ready: {total:.2f}s ({int(total//60):02d}:{total%60:05.2f}), 8 scenes, {sub_cnt} subtitles")

    if "--preview" in sys.argv:
        render_previews(timeline)
        print(f"[PREVIEW] Done in {time.time() - t0:.2f}s")
        return

    bgm_wav, sfx_count = build_bgm_and_sfx(timeline, "bgm_only.wav")
    print(f"[2/3] Stereo BGM + {sfx_count} content-synced SFX synthesized: {bgm_wav} ({SR} Hz stereo)")

    out_mp4 = "ep2_bgm_only.mp4"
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
