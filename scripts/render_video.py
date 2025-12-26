import math
import random
import subprocess
from pathlib import Path
import numpy as np
from PIL import Image
from pydub import AudioSegment
from tqdm import tqdm

FPS = 30
BLINK_MIN_SEC = 1.5  # まばたきの最小間隔（秒）- 短めに設定
BLINK_MAX_SEC = 4.0  # まばたきの最大間隔（秒）
BLINK_CLOSE_FRAMES = 3  # 30fpsなら0.1秒くらい
BLINK_FIRST_SEC = 0.5  # 最初のまばたきまでの時間（秒）- 早めに発生させる

ASSETS = Path("assets")
OUTDIR = Path("outputs")
FRAMES_DIR = OUTDIR / "frames"
AUDIO_PATH = OUTDIR / "audio.wav"
VIDEO_PATH = OUTDIR / "zundamon.mp4"

# 口素材（0=閉, 1=半開, 2=開, 3=大きく開, 4=横に広がる）
# 利用可能な口パーツを自動検出（存在するものだけ使用）
MOUTH_FILES = []
for i in range(10):  # mouth_0 から mouth_9 まで確認
    mouth_path = ASSETS / f"mouth_{i}.png"
    if mouth_path.exists():
        MOUTH_FILES.append(mouth_path)
    else:
        break  # 連番が途切れたら終了

if len(MOUTH_FILES) == 0:
    raise FileNotFoundError("口パーツが見つかりません。assets/ ディレクトリに mouth_*.png を配置してください。")

print(f"口パーツを {len(MOUTH_FILES)} 個検出しました: {[p.name for p in MOUTH_FILES]}")

def rms_envelope(audio: AudioSegment, fps: int) -> np.ndarray:
    """fpsに合わせて音量(RMS)をフレームごとに取る"""
    mono = audio.set_channels(1)
    samples = np.array(mono.get_array_of_samples()).astype(np.float32)
    # pydub samples are in int16 range typically
    max_abs = np.max(np.abs(samples)) if len(samples) else 1.0
    samples /= max_abs

    frame_len = int(mono.frame_rate / fps)
    n_frames = int(math.ceil(len(samples) / frame_len))
    env = np.zeros(n_frames, dtype=np.float32)

    for i in range(n_frames):
        chunk = samples[i * frame_len : (i + 1) * frame_len]
        if len(chunk) == 0:
            env[i] = 0.0
        else:
            env[i] = float(np.sqrt(np.mean(chunk * chunk)))

    return env

def mouth_index_from_env(v: float, num_mouths: int) -> int:
    """
    音量→口パーツの段階に変換（閾値は後で調整しやすい）
    
    Args:
        v: 音量値（0.0〜1.0）
        num_mouths: 利用可能な口パーツの数
    
    Returns:
        口パーツのインデックス（0〜num_mouths-1）
    """
    # 音量を0.0〜1.0の範囲に正規化（実際の値に応じて調整）
    # 5段階の場合の閾値例
    if num_mouths == 5:
        if v < 0.05:
            return 0  # 閉
        elif v < 0.12:
            return 1  # 半開
        elif v < 0.25:
            return 2  # 開
        elif v < 0.40:
            return 3  # 大きく開
        else:
            return 4  # 横に広がる
    elif num_mouths == 3:
        # 3段階の場合（後方互換性）
        if v < 0.08:
            return 0
        elif v < 0.18:
            return 1
        else:
            return 2
    else:
        # その他の場合：均等に分割
        index = int(v * num_mouths)
        return min(index, num_mouths - 1)

def build_blink_mask(n_frames: int, fps: int) -> np.ndarray:
    """まばたきするフレームをTrueにする"""
    mask = np.zeros(n_frames, dtype=bool)
    
    # 最初のまばたきを早めに発生させる
    t = BLINK_FIRST_SEC
    
    blink_count = 0
    while True:
        start = int(t * fps)
        if start >= n_frames:
            break
        
        # まばたきのフレームを設定
        for k in range(BLINK_CLOSE_FRAMES):
            if start + k < n_frames:
                mask[start + k] = True
        
        blink_count += 1
        
        # 次のまばたきまでの間隔を追加
        t += random.uniform(BLINK_MIN_SEC, BLINK_MAX_SEC)
    
    print(f"まばたきを {blink_count} 回生成しました（合計 {np.sum(mask)} フレーム）")
    return mask

def main():
    OUTDIR.mkdir(exist_ok=True)
    FRAMES_DIR.mkdir(parents=True, exist_ok=True)

    base = Image.open(ASSETS / "base.png").convert("RGBA")
    eye_open = Image.open(ASSETS / "eye_open.png").convert("RGBA")
    eye_close = Image.open(ASSETS / "eye_close.png").convert("RGBA")
    mouths = [Image.open(p).convert("RGBA") for p in MOUTH_FILES]

    audio = AudioSegment.from_file(AUDIO_PATH)
    duration_sec = len(audio) / 1000.0
    n_frames = int(math.ceil(duration_sec * FPS))

    env = rms_envelope(audio, FPS)
    # envがn_framesより短いことがあるので合わせる
    if len(env) < n_frames:
        env = np.pad(env, (0, n_frames - len(env)))
    else:
        env = env[:n_frames]

    blink = build_blink_mask(n_frames, FPS)

    # ちょっとだけ滑らかに（ガタつき防止）
    # 単純な移動平均
    w = 5
    env_smooth = np.convolve(env, np.ones(w)/w, mode="same")

    for i in tqdm(range(n_frames)):
        frame = Image.new("RGBA", base.size, (0, 0, 0, 0))
        frame.alpha_composite(base)

        # 目
        frame.alpha_composite(eye_close if blink[i] else eye_open)

        # 口
        mi = mouth_index_from_env(float(env_smooth[i]), len(mouths))
        frame.alpha_composite(mouths[mi])

        frame_path = FRAMES_DIR / f"{i:06d}.png"
        frame.save(frame_path)

    # ffmpegで動画化（音声つき）
    cmd = [
        "ffmpeg", "-y",
        "-r", str(FPS),
        "-i", str(FRAMES_DIR / "%06d.png"),
        "-i", str(AUDIO_PATH),
        "-c:v", "libx264",
        "-pix_fmt", "yuv420p",
        "-shortest",
        str(VIDEO_PATH),
    ]
    subprocess.run(cmd, check=True)
    print("saved:", VIDEO_PATH)

if __name__ == "__main__":
    main()
