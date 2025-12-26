# ずんだもん口パク動画生成プロジェクト

2D素材（PNG）をPythonでフレーム合成し、ffmpegで動画化するプロジェクトです。

## 機能

- **口パク**: 音声の音量（RMS）から口の開きを推定して、口画像を切り替える
- **まばたき**: 一定間隔＋ランダムで目を閉じるフレームを混ぜる
- **音声生成**: VOICEVOX ENGINEでずんだもん音声を生成（オプション）
- **PSD対応**: PSDファイルから自動的にパーツを抽出

## 前提条件

- Docker と Docker Compose がインストールされていること
- ずんだもんのPSDファイル、または既に分割されたPNGパーツがあること

## ディレクトリ構成

```
zundamon-test/
  assets/
    zundamon.psd          # ずんだもんのPSDファイル（オプション）
    base.png              # 体＋顔のベース
    eye_open.png          # 目：開
    eye_close.png         # 目：閉
    mouth_0.png           # 口：閉（*むふ）
    mouth_1.png           # 口：半開（*ほー）
    mouth_2.png           # 口：開（*ほあー）
    mouth_3.png           # 口：大きく開（*おほお）
    mouth_4.png           # 口：横に広がる（*はへえ）
  scripts/
    inspect_psd.py        # PSD構造確認
    export_parts.py       # PSDからパーツ抽出
    check_speakers.py     # VOICEVOXスピーカー確認
    tts_voicevox.py       # VOICEVOXで音声生成
    render_video.py       # 動画レンダリング
  outputs/
    audio.wav             # 生成された音声
    frames/               # 生成されたフレーム画像（連番PNG）
      000000.png
      000001.png
      ...
    zundamon.mp4          # 最終的な動画
  docker-compose.yml      # Docker Compose設定
  Dockerfile              # アプリコンテナの定義
  requirements.txt        # Python依存パッケージ
  README.md
```

## セットアップ

### 1. リポジトリの準備

```bash
# リポジトリをクローンまたはダウンロード
git clone <repository-url>
cd zundamon-test
```

### 2. 素材の準備

#### 方法A: PSDファイルから自動抽出（推奨）

PSDファイルがある場合は、以下の手順で自動的にPNGパーツを抽出できます：

```bash
# Dockerコンテナに入る
docker compose run --rm app bash

# 1. PSD構造を確認
python scripts/inspect_psd.py zundamon.psd
# （または実際のPSDファイルのパスを指定）

# 2. 出力されたレイヤー名を確認し、scripts/export_parts.py のレイヤー名を調整
# （必要に応じてエディタで編集）

# 3. パーツを抽出
python scripts/export_parts.py zundamon.psd
```

抽出されたPNGファイルは `assets/` ディレクトリに保存されます。

#### 方法B: 手動でPNGファイルを配置

既にPNGファイルが準備されている場合は、`assets/` ディレクトリに以下のファイルを配置してください：

- `base.png`: ずんだもんのベース画像（体＋顔）
- `eye_open.png`: 開いた目の画像
- `eye_close.png`: 閉じた目の画像
- `mouth_0.png`: 閉じた口の画像
- `mouth_1.png`: 半開きの口の画像
- `mouth_2.png`: 開いた口の画像

### 3. Docker Composeで起動

```bash
# VOICEVOXエンジンを起動（初回はイメージのダウンロードに時間がかかります）
docker compose up -d voicevox

# 起動を確認（数秒待ってから）
docker compose ps voicevox

# アプリコンテナに入る
docker compose run --rm app bash
```

**注意**: VOICEVOXエンジンの起動には数秒〜数十秒かかることがあります。`docker compose logs voicevox` でログを確認できます。

## 使用方法

### 1. （オプション）VOICEVOXで音声生成

#### デフォルトのテキストで生成

```bash
python scripts/tts_voicevox.py
```

デフォルトでは以下のテキストが使用されます：
```
こんにちはなのだ。今日はずんだもんで口パク動画を作るのだ。VOICEVOXという音声合成エンジンを使って、ずんだもんの声で話してもらうのだ。それから、音声の音量に合わせて口の形を変えて、自然な口パクアニメーションを作るのだ。まばたきも自動で入れて、より生き生きとした動画になるのだ。みんなに見てもらえるように、きれいな動画を作るのだ。
```

#### カスタムテキストで生成

```bash
# コマンドライン引数でテキストを指定
python scripts/tts_voicevox.py "こんにちは、ずんだもんです。今日は良い天気なのだ。"

# 長いテキストも指定可能
python scripts/tts_voicevox.py "あなたの好きなテキストをここに入力できます。ずんだもんが話してくれるのだ。"
```

音声ファイルは `outputs/audio.wav` に保存されます。

#### スピーカーIDの確認

スピーカーIDが環境によって異なる場合があります。確認するには：

```bash
# スピーカー一覧を確認
python scripts/check_speakers.py
```

デフォルトのスピーカーID（ずんだもん）は `3` です。異なる場合は、`scripts/tts_voicevox.py` の `SPEAKER_ID` を変更するか、環境変数で指定してください：

```bash
VOICEVOX_SPEAKER_ID=1 python scripts/tts_voicevox.py "テキスト"
```

### 2. 動画生成

既存の音声ファイル（`outputs/audio.wav`）を使用して動画を生成します：

```bash
python scripts/render_video.py
```

生成された動画は `outputs/zundamon.mp4` に保存されます。

#### 動画生成の流れ

1. 音声ファイルを読み込み、音量エンベロープを計算
2. まばたきのタイミングを自動生成
3. 各フレームごとに：
   - ベース画像を配置
   - 音量に応じて口の形状を選択
   - まばたきのタイミングで目を閉じる
4. フレーム画像を連番で保存
5. ffmpegで動画と音声を合成

**注意**: 初回実行時はフレーム生成に時間がかかります（音声の長さによります）。

## カスタマイズ

### 音声テキストの変更

`scripts/tts_voicevox.py` のデフォルトテキストを変更するか、コマンドライン引数で指定：

```bash
# 方法1: コマンドライン引数で指定（推奨）
python scripts/tts_voicevox.py "新しいテキスト"

# 方法2: スクリプト内のデフォルトテキストを編集
# scripts/tts_voicevox.py の14行目を編集
```

### 口パクの閾値調整

`scripts/render_video.py` の `mouth_index_from_env()` 関数内の閾値を調整できます：

```python
def mouth_index_from_env(v: float, num_mouths: int) -> int:
    if num_mouths == 5:
        if v < 0.05:      # この値を調整
            return 0  # 閉
        elif v < 0.12:    # この値を調整
            return 1  # 半開
        elif v < 0.25:    # この値を調整
            return 2  # 開
        # ...
```

音量の閾値を調整することで、口パクの感度を変更できます。

### まばたきの頻度調整

`scripts/render_video.py` の以下の定数を調整できます：

- `BLINK_MIN_SEC`: まばたきの最小間隔（秒、デフォルト: 1.5）
- `BLINK_MAX_SEC`: まばたきの最大間隔（秒、デフォルト: 4.0）
- `BLINK_FIRST_SEC`: 最初のまばたきまでの時間（秒、デフォルト: 0.5）
- `BLINK_CLOSE_FRAMES`: まばたきで目を閉じるフレーム数（デフォルト: 3）

### フレームレートの変更

`scripts/render_video.py` の `FPS` 定数を変更することで、動画のフレームレートを変更できます（デフォルト: 30fps）。

### 口パーツの追加

PSDファイルに複数の口形状がある場合、`scripts/export_parts.py` の `MOUTH_LAYERS` に追加：

```python
MOUTH_LAYERS = {
    "mouth_0": "*むふ",      # デフォルトの口
    "mouth_1": "*ほー",      # 半開き
    "mouth_2": "*ほあー",    # 開いた口
    "mouth_3": "*おほお",    # 大きく開いた口
    "mouth_4": "*はへえ",    # 横に広がった口
    # 追加の口パーツ
    "mouth_5": "*あ",        # 例：追加
}
```

追加後、`python scripts/export_parts.py assets/zundamon.psd` を再実行してください。

## トラブルシューティング

### VOICEVOXに接続できない

```bash
# VOICEVOXが起動しているか確認
docker compose ps voicevox

# ログを確認
docker compose logs voicevox

# 再起動
docker compose restart voicevox

# 環境変数でURLを指定
VOICEVOX_URL=http://localhost:50021 python scripts/tts_voicevox.py
```

### 音声ファイルが見つからない

`outputs/audio.wav` が存在するか確認：

```bash
ls -lh outputs/audio.wav
```

存在しない場合は、先に `python scripts/tts_voicevox.py` を実行してください。

### まばたきが発生しない

動画が短い場合、まばたきが発生しないことがあります。`scripts/render_video.py` の `BLINK_FIRST_SEC` を小さくするか、`BLINK_MIN_SEC` を小さくしてください。

### 口パクが不自然

音量の閾値を調整してください。`scripts/render_video.py` の `mouth_index_from_env()` 関数内の閾値を変更します。

### PSDからパーツが抽出できない

1. `python scripts/inspect_psd.py assets/zundamon.psd` でレイヤー名を確認
2. `scripts/export_parts.py` のレイヤー名を実際のPSD構造に合わせて調整
3. 再実行

## 改善のヒント

1. **口パーツを増やす**: 3段階から5〜7段階に増やすと見た目が大幅に改善されます
2. **まばたきを滑らかに**: 閉→半閉→閉→半閉→開の4〜5フレームにするとより自然になります
3. **音声解析の改善**: 低音・高音の分析や、VOICEVOXのアクセント句情報を活用するとより自然な口パクが可能です
4. **テキストの調整**: 句読点を適切に入れることで、より自然な音声が生成されます

## 使用例

### 基本的な使用例

```bash
# 1. 音声生成
python scripts/tts_voicevox.py "こんにちは、ずんだもんです"

# 2. 動画生成
python scripts/render_video.py
```

### カスタムテキストで動画作成

```bash
# 長いテキストで音声生成
python scripts/tts_voicevox.py "ずんだもんは、VOICEVOXという音声合成エンジンで作られたキャラクターなのだ。今日は口パク動画を作ってみるのだ。音声に合わせて口が動いて、とても自然に見えるのだ。"

# 動画生成
python scripts/render_video.py
```

## ライセンス

このプロジェクトは、ずんだもんのPSDファイルを使用する場合、そのライセンスに従う必要があります。VOICEVOXのライセンスも確認してください。
