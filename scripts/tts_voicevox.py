import os
import sys
import requests
from pathlib import Path

# VOICEVOXのURL（環境変数で指定可能、デフォルトは自動検出）
VOICEVOX_URL = os.getenv("VOICEVOX_URL", None)
SPEAKER_ID = int(os.getenv("VOICEVOX_SPEAKER_ID", "3"))  # ずんだもん（環境でIDが違う場合あり）

# テキスト（コマンドライン引数で指定可能）
if len(sys.argv) > 1:
    text = " ".join(sys.argv[1:])
else:
    text = "こんにちはなのだ。今日はずんだもんで口パク動画を作るのだ。VOICEVOXという音声合成エンジンを使って、ずんだもんの声で話してもらうのだ。それから、音声の音量に合わせて口の形を変えて、自然な口パクアニメーションを作るのだ。まばたきも自動で入れて、より生き生きとした動画になるのだ。みんなに見てもらえるように、きれいな動画を作るのだ。"

def detect_voicevox_url():
    """VOICEVOXのURLを自動検出"""
    candidates = [
        "http://voicevox:50021",  # Docker Compose内から
        "http://localhost:50021",  # ホストから
        "http://127.0.0.1:50021",  # ホストから（別形式）
    ]
    
    for url in candidates:
        try:
            response = requests.get(f"{url}/speakers", timeout=2)
            if response.status_code == 200:
                print(f"VOICEVOXを検出: {url}")
                return url
        except (requests.exceptions.RequestException, requests.exceptions.Timeout):
            continue
    
    return None

def main():
    # VOICEVOXのURLを決定
    if VOICEVOX_URL:
        voicevox = VOICEVOX_URL
        print(f"環境変数からVOICEVOX URLを取得: {voicevox}")
    else:
        print("VOICEVOXのURLを自動検出中...")
        voicevox = detect_voicevox_url()
        if not voicevox:
            print("エラー: VOICEVOXエンジンに接続できませんでした。")
            print("\n確認事項:")
            print("1. docker compose up -d voicevox でVOICEVOXが起動しているか")
            print("2. 環境変数 VOICEVOX_URL でURLを指定するか")
            print("   例: VOICEVOX_URL=http://localhost:50021 python scripts/tts_voicevox.py")
            sys.exit(1)
    
    print(f"テキスト: {text}")
    print(f"スピーカーID: {SPEAKER_ID}")
    print("音声生成中...")
    
    try:
        # 音声クエリを生成
        q = requests.post(
            f"{voicevox}/audio_query",
            params={"text": text, "speaker": SPEAKER_ID},
            timeout=30
        ).json()
        
        # 音声を合成
        wav = requests.post(
            f"{voicevox}/synthesis",
            params={"speaker": SPEAKER_ID},
            json=q,
            timeout=60
        ).content
        
        # ファイルに保存
        out = Path("outputs/audio.wav")
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(wav)
        
        print(f"✓ 保存完了: {out}")
        
    except requests.exceptions.RequestException as e:
        print(f"エラー: VOICEVOXへのリクエストに失敗しました: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"エラーが発生しました: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
