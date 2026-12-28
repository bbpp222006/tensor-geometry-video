from pathlib import Path
import json
import os
import re
import subprocess as sp
import time
import warnings
import imageio_ffmpeg
import jieba
import numpy as np
import torch
from kokoro import KModel, KPipeline
from pypinyin import load_phrases_dict

os.chdir(Path(__file__).resolve().parent)
warnings.filterwarnings("ignore", category=UserWarning)
warnings.filterwarnings("ignore", category=FutureWarning)

# Fix Chinese polyphone G2P and prosodic word grouping for Kokoro/misaki
load_phrases_dict(
    {
        "总长度": [["zǒng"], ["cháng"], ["dù"]],
        "无限长": [["wú"], ["xiàn"], ["cháng"]],
        "得请出": [["děi"], ["qǐng"], ["chū"]],
        "每只": [["měi"], ["zhī"]],
        "十只": [["shí"], ["zhī"]],
        "百万只": [["bǎi"], ["wàn"], ["zhī"]],
        "只背": [["zhǐ"], ["bēi"]],
        "经典欧几里得几何": [["jīng"], ["diǎn"], ["ōu"], ["jǐ"], ["lǐ"], ["dé"], ["jǐ"], ["hé"]],
        "欧几里得几何": [["ōu"], ["jǐ"], ["lǐ"], ["dé"], ["jǐ"], ["hé"]],
    }
)
for _w in [
    "总长度",
    "无限长",
    "得请出",
    "每只",
    "十只",
    "百万只",
    "只背",
    "经典欧几里得几何",
    "欧几里得几何",
    "比特米",
]:
    jieba.add_word(_w, freq=100000)

ff = imageio_ffmpeg.get_ffmpeg_exe()
R = 24000
MODEL_DIR = Path(r"C:\Users\glider\Documents\deepseek-harness\default-workspace\models\Kokoro-82M-v1.1-zh")
REPO_ID = "hexgrad/Kokoro-82M-v1.1-zh"
VOICE_NAME = "zm_030"  # Deep, authoritative Chinese male narrator voice
SPEED = 1.25  # Balanced popular-science cadence tuned for zm_030

script = '''假设桌面上有三个微型基站 A、B、C，|两两相距一米，摆成一个标准等边三角形。|现在它们要完成一个极其简单的任务：|三个人共享 1 比特的随机密码。|为了传这 1 比特，你必须在桌面上铺设光纤。|怎么连，光纤总长度最短？
最笨的办法，A 连 B、B 连 C，一共用掉 2 米。|懂点几何的同学马上会说，|在三角形正中心放一个分线器！|这就是大名鼎鼎的费马点，|三条线夹角 120 度，总长度大约是 1.732 米。|在经典欧几里得几何里，|物理线网绝对不可能比 1.732 米更短。
但 2026 年底一篇轰动数学界与计算机界的论文，|却扔下了一颗炸弹：|如果你把一百万次共享任务打包在一起，|允许节点做精妙的代数联合编码，|那么平摊到每一次共享 1 比特上的成本，|竟然能打破 1.732，一路压到 1.5！|而且在这套代数张量几何模型下，|1.5 是绝对红线，|绝不可能压到 1.499。|等等，这个 1.5 的单位到底是什么？
要懂这个单位，得请出计算机史上最著名的两位快递员。|第一位，是背着信封的鸽子。|互联网历史上真有一份著名的愚人节实验文档，|叫 RFC 1149 鸽子协议。|假设每只鸽子只背一张 1 比特纸条：|1 只鸽子飞 10 米，和 10 只鸽子各飞 1 米，|消耗的鸽子总飞行里程，都是 10 比特·米！
第二位快递员，是高速公路上装满硬盘的大卡车。|大家常拿它聊带宽，但今天我们算空间搬运总账：|把 1000 TB 硬盘拉 100 公里，|和把 100 TB 拉 1000 公里，|就像物流算吨·公里一样，|消耗的都是数据量乘以距离。|把这辆卡车缩小一亿倍搬进芯片里，|公里变成米，TB 变成比特，|这就是“比特·米”！
现在再看三角形就不违和了。|1.732 米是只派一只鸽子时的单次物理最短路；|而 1.5 比特·米，是当你派出百万只鸽子、|允许它们在半路交换加密纸条时，|平摊到每同步 1 比特上的平均飞行里程！
为什么非要把比特和米硬乘在一起？|因为单看哪一个，都是半瞎的。|经典信息论是空间盲，|鸽子飞过客厅和飞去火星，它都只算 1 比特，|完全不管芯片布线和量子传输的距离成本；|经典几何学是信息盲，|它以为卡车拉的是不能混合编码的死砖头。|而比特·米把两者合二为一，|甚至在金融和机器学习里，|也能变成衡量全网多体共振的几何尺子。
最后留一个细思极恐的彩蛋：|边长 1 米的等边三角形，周长是 3 米，|而极限 1.5 比特·米，|不多不少恰好等于它的半周长！|这难道只是巧合吗？|下一集，我们不需要任何高深公式，|只需要拿出一把无限长的剪刀，|在桌面上随机切一刀，|你会亲眼看见 1.5 是怎么从剪刀缝里自己掉出来的。|我们下期见！'''.splitlines()


def decode(f, af="anull"):
    return np.frombuffer(
        sp.check_output(
            [ff, "-loglevel", "error", "-i", str(f), "-af", af, "-ac", "1", "-ar", str(R), "-f", "f32le", "-"]
        ),
        "<f4",
    )


def spoken(s: str) -> str:
    replacements = [
        ("2026", "二零二六"),
        ("1149", "一一四九"),
        ("1.732", "一点七三二"),
        ("1.499", "一点四九九"),
        ("1.5", "一点五"),
        ("1000", "一千"),
        ("100", "一百"),
        ("120", "一百二十"),
        ("10", "十"),
        ("2 米", "两米"),
        ("3 米", "三米"),
        ("1 米", "一米"),
        ("1 比特", "一比特"),
        ("1 只", "一只"),
        ("比特·米", "比特米"),
        ("·", ""),
        ("RFC", "R F C"),
        ("TB", "T B"),
        ("“", ""),
        ("”", ""),
    ]
    out = s
    for a, b in replacements:
        out = out.replace(a, b)
    # Remove stray ASCII spaces between Chinese characters to avoid awkward mid-phrase breaks
    out = re.sub(r"(?<=[\u4e00-\u9fff])\s+(?=[\u4e00-\u9fff])", "", out)
    out = re.sub(r"\s+", " ", out).strip()
    return out


def trim_and_fade(a: np.ndarray, lead_ms: int = 35, tail_ms: int = 55) -> np.ndarray:
    if len(a) == 0:
        return a
    idx = np.where(np.abs(a) > 0.006)[0]
    if len(idx) > 0:
        s0 = max(0, int(idx[0]) - int(R * lead_ms / 1000))
        s1 = min(len(a), int(idx[-1]) + int(R * tail_ms / 1000))
        a = a[s0:s1].copy()
    fade = min(int(R * 0.012), len(a) // 4)
    if fade > 0:
        ramp = 0.5 * (1.0 - np.cos(np.linspace(0.0, np.pi, fade, dtype=np.float32)))
        a[:fade] *= ramp
        a[-fade:] *= ramp[::-1]
    return a.astype(np.float32)


def main():
    assert torch.cuda.is_available(), "CUDA GPU is required for local GPU TTS synthesis"
    device = "cuda"
    gpu_name = torch.cuda.get_device_name(0)
    print(f"[TTS] Loading local Kokoro-82M-v1.1-zh on {gpu_name} ({device})...")
    t0 = time.time()

    model = KModel(
        repo_id=REPO_ID,
        config=str(MODEL_DIR / "config.json"),
        model=str(MODEL_DIR / "kokoro-v1_1-zh.pth"),
    ).to(device).eval()

    en_pipe = KPipeline(lang_code="a", repo_id=REPO_ID, model=False)
    letter_ipa = {
        "A": "ˈA",
        "B": "bˈi",
        "C": "sˈi",
        "R": "ˈɑɹ",
        "F": "ˈɛf",
        "T": "tˈi",
    }

    def en_callable(text: str) -> str:
        tokens = text.strip().split()
        if tokens and all(tok.upper() in letter_ipa for tok in tokens):
            return " ".join(letter_ipa[tok.upper()] for tok in tokens)
        res = next(en_pipe(text), None)
        return res.phonemes if res is not None else text

    zh_pipe = KPipeline(lang_code="z", repo_id=REPO_ID, model=model, en_callable=en_callable)
    voice_pt = str(MODEL_DIR / "voices" / f"{VOICE_NAME}.pt")
    print(f"[TTS] Model loaded in {time.time() - t0:.2f}s | voice={VOICE_NAME} | speed={SPEED}")

    Path("audio").mkdir(exist_ok=True)
    pads = lambda sec: np.zeros(round(R * sec), dtype=np.float32)

    t_synth = time.time()
    all_scene_chunks = []
    total_lines = 0
    for i, line_group in enumerate(script):
        parts = line_group.split("|")
        chunks = []
        for j, p in enumerate(parts):
            txt = spoken(p)
            segs = [audio.cpu().numpy() for _, _, audio in zh_pipe(txt, voice=voice_pt, speed=SPEED)]
            wav = trim_and_fade(np.concatenate(segs) if segs else np.zeros(int(R * 0.5), dtype=np.float32))
            # Natural pause strictly attached to the end of THIS subtitle's clip
            if j == len(parts) - 1:
                pause = 0.65
            elif p[-1] in "。！？":
                pause = 0.28
            elif p[-1] in "，：、；":
                pause = 0.14
            else:
                pause = 0.16
            chunk = np.concatenate([wav, pads(pause)])
            if j == 0:
                lead = 1.60 if i == 0 else 0.35
                chunk = np.concatenate([pads(lead), chunk])
            chunks.append(chunk)
            total_lines += 1
        all_scene_chunks.append((parts, chunks))

    synth_elapsed = time.time() - t_synth
    print(f"[TTS] Synthesized {total_lines} exact subtitle clips on GPU in {synth_elapsed:.2f}s (VRAM peak: {torch.cuda.max_memory_allocated()/1e6:.1f} MB)")

    # Normalize loudness consistently across all scenes using global RMS + peak safety
    all_wavs = np.concatenate([c for _, chunks in all_scene_chunks for c in chunks])
    active = all_wavs[np.abs(all_wavs) > 0.01]
    target_rms = 0.14
    cur_rms = float(np.sqrt(np.mean(active ** 2))) if len(active) > 0 else 0.1
    gain = min(target_rms / cur_rms, 0.88 / max(float(np.abs(all_wavs).max()), 1e-6))

    rows = []
    start_samples = 0
    for i, (parts, chunks) in enumerate(all_scene_chunks):
        scene_wav = np.clip(np.concatenate(chunks) * gain, -0.95, 0.95).astype(np.float32)
        out_file = f"audio/scene_{i+1:02}.wav"
        # Save lossless PCM WAV so zero MP3 encoder padding drift is introduced!
        sp.run(
            [
                ff, "-y", "-loglevel", "error",
                "-f", "f32le", "-ar", str(R), "-ac", "1", "-i", "-",
                "-c:a", "pcm_s16le", out_file,
            ],
            input=scene_wav.tobytes(),
            check=True,
        )
        n = len(decode(out_file))
        assert n == len(scene_wav), f"Sample count mismatch in scene {i+1}: {n} vs {len(scene_wav)}"
        d = n / R
        # Exact sample-accurate subtitle timestamps (0 ms drift!)
        cum_samples = np.cumsum([0] + [len(c) for c in chunks])
        times = cum_samples / R
        subs = [
            {"text": p, "start": float(times[j]), "end": float(times[j + 1])}
            for j, p in enumerate(parts)
        ]
        rows.append(
            {
                "scene": i + 1,
                "file": out_file,
                "start": start_samples / R,
                "duration": d,
                "samples": n,
                "subtitles": subs,
            }
        )
        start_samples += n
        print(f"  Scene {i+1:02d}: {d:6.3f}s ({len(parts)} subtitles, exact sample-locked)")

    total_sec = start_samples / R
    timeline = {
        "engine": "Kokoro-82M-v1.1-zh (Local GPU)",
        "gpu": gpu_name,
        "voice": VOICE_NAME,
        "speed": SPEED,
        "alignment": "exact-per-subtitle-wav",
        "sample_rate": R,
        "total": total_sec,
        "scenes": rows,
    }
    Path("timeline.json").write_text(json.dumps(timeline, ensure_ascii=False, indent=2), encoding="utf8")
    print(f"[TTS] Done! Total duration: {total_sec:.3f}s ({int(total_sec//60):02d}:{total_sec%60:06.3f})")


if __name__ == "__main__":
    main()
