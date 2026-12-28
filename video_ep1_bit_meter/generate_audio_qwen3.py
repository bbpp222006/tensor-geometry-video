import json
import os
import subprocess as sp
import time
import warnings
from pathlib import Path

import imageio_ffmpeg
import numpy as np
import torch
from qwen_tts import Qwen3TTSModel

os.chdir(Path(__file__).resolve().parent)
warnings.filterwarnings("ignore")

ff = imageio_ffmpeg.get_ffmpeg_exe()
R = 24000
QWEN_MODEL_DIR = r"D:\ai_models\Qwen3-TTS-12Hz-1.7B-CustomVoice"
SPEAKER = "Uncle_Fu"
INSTRUCT = "用平静、理性、克制的标准普通话客观讲述，语调平稳自然，不要激动也不要刻意欢快，像冷静严谨的科学纪录片解说。"
BATCH_SIZE = 8

script = '''假设桌面上有三个微型基站 A、B、C，|两两相距一米，摆成一个标准等边三角形。|现在它们要完成一个极其简单的任务：|三个人共享 1 比特的随机密码。|为了传这 1 比特，你必须在桌面上铺设光纤。|怎么连，光纤总长度最短？
最笨的办法，A 连 B、B 连 C，一共用掉 2 米。|懂点几何的同学马上会说，|在三角形正中心放一个分线器！|这就是大名鼎鼎的费马点，|三条线夹角 120 度，总长度大约是 1.732 米。|在经典欧几里得几何里，|物理线网绝对不可能比 1.732 米更短。
但 2026 年底一篇轰动数学界与计算机界的论文，|却扔下了一颗炸弹：|如果你把一百万次共享任务打包在一起，|允许节点做精妙的代数联合编码，|那么平摊到每一次共享 1 比特上的成本，|竟然能打破 1.732，一路压到 1.5！|而且在这套代数张量几何模型下，|1.5 是绝对红线，|绝不可能压到 1.499。|等等，这个 1.5 的单位到底是什么？
要懂这个单位，得请出计算机史上最著名的两位快递员。|第一位，是背着信封的鸽子。|互联网历史上真有一份著名的愚人节实验文档，|叫 RFC 1149 鸽子协议。|假设每只鸽子只背一张 1 比特纸条：|1 只鸽子飞 10 米，和 10 只鸽子各飞 1 米，|消耗的鸽子总飞行里程，都是 10 比特·米！
第二位快递员，是高速公路上装满硬盘的大卡车。|大家常拿它聊带宽，但今天我们算空间搬运总账：|把 1000 TB 硬盘拉 100 公里，|和把 100 TB 拉 1000 公里，|就像物流算吨·公里一样，|消耗的都是数据量乘以距离。|把这辆卡车缩小一亿倍搬进芯片里，|公里变成米，TB 变成比特，|这就是“比特·米”！
现在再看三角形就不违和了。|1.732 米是只派一只鸽子时的单次物理最短路；|而 1.5 比特·米，是当你派出百万只鸽子、|允许它们在半路交换加密纸条时，|平摊到每同步 1 比特上的平均飞行里程！
为什么非要把比特和米硬乘在一起？|因为单看哪一个，都是半瞎的。|经典信息论是空间盲，|鸽子飞过客厅和飞去火星，它都只算 1 比特，|完全不管芯片布线和量子传输的距离成本；|经典几何学是信息盲，|它以为卡车拉的是不能混合编码的死砖头。|而比特·米把两者合二为一，|甚至在金融和机器学习里，|也能变成衡量全网多体共振的几何尺子。
最后留一个细思极恐的彩蛋：|边长 1 米的等边三角形，周长是 3 米，|而极限 1.5 比特·米，|不多不少恰好等于它的半周长！|这难道只是巧合吗？|下一集，我们不需要任何高深公式，|只需要拿出一把无限长的剪刀，|在桌面上随机切一刀，|你会亲眼看见 1.5 是怎么从剪刀缝里自己掉出来的。|我们下期见！'''.splitlines()


def decode_pcm(path, sr=R):
    return np.frombuffer(
        sp.check_output(
            [ff, "-loglevel", "error", "-i", str(path), "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"]
        ),
        "<f4",
    )


def trim_and_fade(a: np.ndarray, lead_ms: int = 25, tail_ms: int = 45) -> np.ndarray:
    a = np.asarray(a, dtype=np.float32)
    idx = np.where(np.abs(a) > 0.008)[0]
    if len(idx) > 0:
        s0 = max(0, int(idx[0]) - int(R * lead_ms / 1000))
        s1 = min(len(a), int(idx[-1]) + int(R * tail_ms / 1000))
        a = a[s0:s1].copy()
    fade = min(int(R * 0.010), len(a) // 4)
    if fade > 0:
        ramp = 0.5 * (1.0 - np.cos(np.linspace(0.0, np.pi, fade, dtype=np.float32)))
        a[:fade] *= ramp
        a[-fade:] *= ramp[::-1]
    return a


def is_sane_clip(wav: np.ndarray, text: str) -> bool:
    dur = len(wav) / R
    n_chars = max(4, len(text.replace(" ", "")))
    max_dur = max(3.5, n_chars * 0.52)
    min_dur = max(0.55, n_chars * 0.09)
    return (min_dur <= dur <= max_dur) and (float(np.abs(wav).max()) > 0.04)


def main():
    assert torch.cuda.is_available(), "CUDA GPU is required"
    gpu_name = torch.cuda.get_device_name(0)
    print(f"[TTS] Loading Qwen3-TTS-12Hz-1.7B-CustomVoice on {gpu_name}...")
    t0 = time.time()
    tts = Qwen3TTSModel.from_pretrained(
        QWEN_MODEL_DIR,
        device_map="cuda:0",
        dtype=torch.bfloat16,
        attn_implementation="sdpa",
    )
    print(f"[TTS] Loaded in {time.time()-t0:.2f}s | speaker={SPEAKER} | mode=per-subtitle batch={BATCH_SIZE}")

    flat_items = []
    for i, group in enumerate(script):
        parts = group.split("|")
        for j, p in enumerate(parts):
            flat_items.append((i, j, p))

    # Batch-synthesize all 64 subtitle segments on GPU
    t_gen = time.time()
    raw_clips = [None] * len(flat_items)
    for b0 in range(0, len(flat_items), BATCH_SIZE):
        batch = flat_items[b0 : b0 + BATCH_SIZE]
        texts = [item[2] for item in batch]
        wavs, sr = tts.generate_custom_voice(
            text=texts,
            language=["Chinese"] * len(batch),
            speaker=[SPEAKER] * len(batch),
            instruct=[INSTRUCT] * len(batch),
        )
        assert sr == R, f"Expected {R} Hz, got {sr}"
        for k, wav in enumerate(wavs):
            idx = b0 + k
            clip = trim_and_fade(wav)
            # Auto-retry single clip if autoregressive duration anomaly occurs
            retries = 0
            while not is_sane_clip(clip, texts[k]) and retries < 2:
                retries += 1
                print(f"  [Retry {retries}] S{batch[k][0]+1}.{batch[k][1]} dur={len(clip)/R:.2f}s")
                w_retry, _ = tts.generate_custom_voice(
                    text=texts[k],
                    language="Chinese",
                    speaker=SPEAKER,
                    instruct=INSTRUCT,
                )
                clip = trim_and_fade(w_retry[0])
            raw_clips[idx] = clip
        print(f"  Batch {b0//BATCH_SIZE + 1}/{(len(flat_items)+BATCH_SIZE-1)//BATCH_SIZE} done ({b0+len(batch)}/{len(flat_items)} clips, {time.time()-t_gen:.1f}s elapsed)")

    print(f"[TTS] All {len(flat_items)} clips synthesized in {time.time()-t_gen:.1f}s (peak VRAM: {torch.cuda.max_memory_allocated()/1e9:.2f} GB)")

    # Normalize loudness consistently across all clips
    all_cat = np.concatenate(raw_clips)
    active = all_cat[np.abs(all_cat) > 0.01]
    cur_rms = float(np.sqrt(np.mean(active ** 2))) if len(active) else 0.1
    gain = min(0.14 / cur_rms, 0.88 / max(float(np.abs(all_cat).max()), 1e-6))

    Path("audio").mkdir(exist_ok=True)
    pads = lambda sec: np.zeros(round(R * sec), dtype=np.float32)

    # Assemble 8 scenes with 100% sample-locked subtitle boundaries (0 ms drift!)
    rows = []
    start_samples = 0
    cursor = 0
    for i, group in enumerate(script):
        parts = group.split("|")
        chunks = []
        for j, p in enumerate(parts):
            wav = np.clip(raw_clips[cursor] * gain, -0.95, 0.95).astype(np.float32)
            cursor += 1
            if j == len(parts) - 1:
                pause = 0.55 if i < len(script) - 1 else 0.80
            elif p[-1] in "。！？":
                pause = 0.24
            elif p[-1] in "，：、；":
                pause = 0.10
            else:
                pause = 0.12
            chunk = np.concatenate([wav, pads(pause)])
            if j == 0:
                lead = 1.60 if i == 0 else 0.35
                chunk = np.concatenate([pads(lead), chunk])
            chunks.append(chunk)

        scene_wav = np.concatenate(chunks).astype(np.float32)
        out_file = f"audio/scene_{i+1:02}.wav"
        sp.run(
            [
                ff, "-y", "-loglevel", "error",
                "-f", "f32le", "-ar", str(R), "-ac", "1", "-i", "-",
                "-c:a", "pcm_s16le", out_file,
            ],
            input=scene_wav.tobytes(),
            check=True,
        )
        n = len(decode_pcm(out_file, R))
        assert n == len(scene_wav), f"Sample mismatch in scene {i+1}: {n} vs {len(scene_wav)}"

        cum_samples = np.cumsum([0] + [len(c) for c in chunks])
        times = cum_samples / R
        subs = [
            {"text": parts[j], "start": float(times[j]), "end": float(times[j + 1])}
            for j in range(len(parts))
        ]
        rows.append(
            {
                "scene": i + 1,
                "file": out_file,
                "start": start_samples / R,
                "duration": n / R,
                "samples": n,
                "subtitles": subs,
            }
        )
        start_samples += n
        print(f"  Scene {i+1:02d}: {n/R:6.3f}s ({len(parts)} exact sample-locked subtitles)")

    total_sec = start_samples / R
    timeline = {
        "engine": "Qwen3-TTS-12Hz-1.7B-CustomVoice (Local GPU)",
        "gpu": gpu_name,
        "voice": SPEAKER,
        "instruct": INSTRUCT,
        "alignment": "exact-per-subtitle-wav",
        "sample_rate": R,
        "total": total_sec,
        "scenes": rows,
    }
    Path("timeline.json").write_text(json.dumps(timeline, ensure_ascii=False, indent=2), encoding="utf8")
    print(f"[DONE] Total duration: {total_sec:.3f}s ({int(total_sec//60):02d}:{total_sec%60:06.3f})")


if __name__ == "__main__":
    main()
