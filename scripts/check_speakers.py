import requests
import json

VOICEVOX = "http://voicevox:50021"  # compose内ならこれ。ホスト実行なら http://localhost:50021

try:
    response = requests.get(f"{VOICEVOX}/speakers")
    response.raise_for_status()
    speakers = response.json()
    
    print("利用可能なスピーカー一覧:")
    print("=" * 60)
    
    for speaker in speakers:
        print(f"\nスピーカー名: {speaker['name']}")
        print(f"スピーカーUUID: {speaker['speaker_uuid']}")
        for style in speaker['styles']:
            print(f"  - ID: {style['id']:3d} | スタイル: {style['name']}")
    
    print("\n" + "=" * 60)
    print("\nずんだもんを探す場合は、スピーカー名に「ずんだもん」が含まれるものを探してください。")
    
except requests.exceptions.ConnectionError:
    print(f"エラー: VOICEVOXエンジンに接続できませんでした。")
    print(f"URL: {VOICEVOX}")
    print("\n確認事項:")
    print("1. docker compose up -d voicevox でVOICEVOXが起動しているか")
    print("2. ホストから実行している場合は、VOICEVOX = 'http://localhost:50021' に変更してください")
except Exception as e:
    print(f"エラーが発生しました: {e}")
