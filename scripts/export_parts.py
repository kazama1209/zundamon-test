"""
PSDファイルから必要なパーツを抽出してPNG化するスクリプト

使用方法:
    python scripts/export_parts.py [psdファイルのパス]

例:
    python scripts/export_parts.py zundamon.psd
    python scripts/export_parts.py assets/zundamon.psd

注意:
    このスクリプトを実行する前に、scripts/inspect_psd.py でPSD構造を確認し、
    以下のレイヤー名を実際のPSD構造に合わせて調整してください。
"""
import sys
from pathlib import Path
from psd_tools import PSDImage
from PIL import Image

OUT = Path("assets")
OUT.mkdir(exist_ok=True)

def find_layer_by_name(psd, target_name, exact_match=True):
    """
    PSD内からレイヤーを名前で検索
    
    Args:
        psd: PSDImageオブジェクト
        target_name: 検索するレイヤー名
        exact_match: Trueなら完全一致、Falseなら部分一致
    
    Returns:
        見つかったレイヤーのリスト
    """
    found = []
    for layer in psd.descendants():
        if exact_match:
            if layer.name == target_name:
                found.append(layer)
        else:
            if target_name in layer.name:
                found.append(layer)
    return found

def find_group_by_name(psd, target_name, exact_match=True):
    """
    PSD内からグループを名前で検索
    
    Args:
        psd: PSDImageオブジェクト
        target_name: 検索するグループ名
        exact_match: Trueなら完全一致、Falseなら部分一致
    
    Returns:
        見つかったグループのリスト
    """
    found = []
    for layer in psd.descendants():
        if layer.is_group():
            if exact_match:
                if layer.name == target_name:
                    found.append(layer)
            else:
                if target_name in layer.name:
                    found.append(layer)
    return found

def export_group(group, output_name, canvas_size):
    """
    グループ全体を合成してPNGとして書き出す
    
    Args:
        group: グループレイヤーオブジェクト
        output_name: 出力ファイル名（拡張子なし）
        canvas_size: キャンバスサイズ (width, height)
    """
    try:
        # グループ全体を合成
        img = group.composite()
        
        # 透明なキャンバスを作成
        canvas = Image.new("RGBA", canvas_size, (0, 0, 0, 0))
        
        # グループのオフセット位置に貼り付け
        if hasattr(group, 'offset'):
            offset = group.offset
        else:
            offset = (0, 0)
        
        canvas.paste(img, offset, img if img.mode == "RGBA" else None)
        
        # PNGとして保存
        output_path = OUT / f"{output_name}.png"
        canvas.save(output_path)
        print(f"  ✓ 保存: {output_path}")
        return True
        
    except Exception as e:
        print(f"  ✗ エラー ({group.name}): {e}")
        return False

def export_layer(layer, output_name, canvas_size):
    """
    レイヤーをPNGとして書き出す
    
    Args:
        layer: レイヤーオブジェクト
        output_name: 出力ファイル名（拡張子なし）
        canvas_size: キャンバスサイズ (width, height)
    """
    try:
        # レイヤーが非表示の場合はスキップ
        if not layer.visible:
            print(f"  警告: {layer.name} は非表示のためスキップします")
            return False
        
        # レイヤー画像を取得
        img = layer.composite()
        
        # 透明なキャンバスを作成
        canvas = Image.new("RGBA", canvas_size, (0, 0, 0, 0))
        
        # レイヤーのオフセット位置に貼り付け
        if hasattr(layer, 'offset'):
            offset = layer.offset
        else:
            # offsetが取得できない場合は左上に配置
            offset = (0, 0)
        
        canvas.paste(img, offset, img if img.mode == "RGBA" else None)
        
        # PNGとして保存
        output_path = OUT / f"{output_name}.png"
        canvas.save(output_path)
        print(f"  ✓ 保存: {output_path}")
        return True
        
    except Exception as e:
        print(f"  ✗ エラー ({layer.name}): {e}")
        return False

def export_base_layers(psd, base_layer_names, canvas_size):
    """
    ベースレイヤーを合成してbase.pngとして書き出す
    
    Args:
        psd: PSDImageオブジェクト
        base_layer_names: ベースレイヤー名のリスト
        canvas_size: キャンバスサイズ
    """
    canvas = Image.new("RGBA", canvas_size, (0, 0, 0, 0))
    found_any = False
    
    for layer_name in base_layer_names:
        layers = find_layer_by_name(psd, layer_name, exact_match=False)
        for layer in layers:
            if layer.visible:
                try:
                    img = layer.composite()
                    if hasattr(layer, 'offset'):
                        offset = layer.offset
                    else:
                        offset = (0, 0)
                    canvas.paste(img, offset, img if img.mode == "RGBA" else None)
                    found_any = True
                    print(f"  ✓ ベースに追加: {layer.name}")
                except Exception as e:
                    print(f"  ✗ ベース追加エラー ({layer.name}): {e}")
    
    if found_any:
        output_path = OUT / "base.png"
        canvas.save(output_path)
        print(f"  ✓ 保存: {output_path}")
        return True
    else:
        print(f"  ✗ 警告: ベースレイヤーが見つかりませんでした")
        return False

def main():
    if len(sys.argv) < 2:
        print("使用方法: python scripts/export_parts.py <psdファイルのパス>")
        print("\n例:")
        print("  python scripts/export_parts.py zundamon.psd")
        sys.exit(1)
    
    psd_path = Path(sys.argv[1])
    
    if not psd_path.exists():
        print(f"エラー: ファイルが見つかりません: {psd_path}")
        sys.exit(1)
    
    print(f"PSDファイルを読み込み中: {psd_path}")
    
    try:
        psd = PSDImage.open(str(psd_path))
        canvas_size = (psd.width, psd.height)
        print(f"キャンバスサイズ: {canvas_size[0]} x {canvas_size[1]}")
        print("=" * 60)
        
        # ===== 実際のPSD構造に合わせて設定 =====
        # PSD構造に基づく設定（inspect_psd.pyの結果から）
        
        # ベースレイヤー（常時表示する部分）
        # 表示されているレイヤーを順番に合成
        BASE_LAYER_NAMES = [
            "尻尾的なアレ",
            "*スク水",
            "*いつもの服",
            "*基本",  # 左腕・右腕の基本
            "*ほっぺ",  # 顔色
            "*怒り眉",  # 眉
            "*枝豆通常",  # 枝豆
        ]
        
        # 目のグループ名（グループ全体を合成）
        EYE_OPEN_GROUP_NAME = "!目"  # 開いた目のグループ
        EYE_CLOSE_LAYER_NAME = "*UU"  # 閉じた目（レイヤー名）
        
        # 口のレイヤー名（出力名: PSD内のレイヤー名）
        # 「!口」グループ内の各レイヤー
        MOUTH_LAYERS = {
            "mouth_0": "*むふ",      # デフォルトの口（無音・閉じた口）
            "mouth_1": "*ほー",      # 半開き（弱音）
            "mouth_2": "*ほあー",    # 開いた口（強音、現在表示中）
            # 追加の口パーツ（オプション）
            "mouth_3": "*おほお",    # 大きく開いた口
            "mouth_4": "*はへえ",    # 横に広がった口
        }
        # ===== 設定終了 =====
        
        print("\n1. ベースレイヤーを合成中...")
        export_base_layers(psd, BASE_LAYER_NAMES, canvas_size)
        
        print("\n2. 目のレイヤーを抽出中...")
        # 開いた目: 「!目」グループ全体を合成（現在表示されているレイヤーのみ）
        eye_open_groups = find_group_by_name(psd, EYE_OPEN_GROUP_NAME, exact_match=True)
        if eye_open_groups:
            export_group(eye_open_groups[0], "eye_open", canvas_size)
        else:
            print(f"  ✗ 警告: '{EYE_OPEN_GROUP_NAME}' グループが見つかりませんでした")
            # フォールバック: 部分一致で検索
            eye_open_groups = find_group_by_name(psd, "目", exact_match=False)
            if eye_open_groups:
                for group in eye_open_groups:
                    if "閉" not in group.name and "UU" not in group.name:
                        export_group(group, "eye_open", canvas_size)
                        break
        
        # 閉じた目: 「*UU」レイヤーを含む「!目」グループを合成
        # まず「!目」グループを探す
        eye_groups = find_group_by_name(psd, "!目", exact_match=True)
        if eye_groups:
            eye_group = eye_groups[0]
            # 「*UU」レイヤーを探す
            uu_layer = None
            for layer in eye_group.descendants():
                if layer.name == EYE_CLOSE_LAYER_NAME:
                    uu_layer = layer
                    break
            
            if uu_layer:
                # 「*UU」レイヤーだけを表示状態にしてグループを合成
                # 元の表示状態を保存
                original_states = {}
                for layer in eye_group.descendants():
                    original_states[id(layer)] = layer.visible
                    # 「*UU」以外を非表示にする
                    layer.visible = (layer.name == EYE_CLOSE_LAYER_NAME)
                
                try:
                    export_group(eye_group, "eye_close", canvas_size)
                finally:
                    # 元の表示状態に戻す
                    for layer in eye_group.descendants():
                        if id(layer) in original_states:
                            layer.visible = original_states[id(layer)]
            else:
                print(f"  ✗ 警告: '{EYE_CLOSE_LAYER_NAME}' レイヤーが「!目」グループ内に見つかりませんでした")
        else:
            print(f"  ✗ 警告: 「!目」グループが見つかりませんでした")
        
        print("\n3. 口のレイヤーを抽出中...")
        # 口は「!口」グループ内の各レイヤー
        # 各口形状を個別に抽出するため、グループ全体ではなく個別レイヤーを処理
        mouth_groups = find_group_by_name(psd, "!口", exact_match=True)
        if not mouth_groups:
            print(f"  ✗ 警告: 「!口」グループが見つかりませんでした")
        else:
            mouth_group = mouth_groups[0]
            for output_name, psd_name in MOUTH_LAYERS.items():
                # 対象の口レイヤーを「!口」グループ内から探す
                target_layer = None
                for layer in mouth_group.descendants():
                    if layer.name == psd_name:
                        target_layer = layer
                        break
                
                if target_layer:
                    # 一時的にこのレイヤーだけを表示状態にしてグループを合成
                    # 元の表示状態を保存
                    original_states = {}
                    for layer in mouth_group.descendants():
                        original_states[id(layer)] = layer.visible
                        # 対象レイヤー以外を非表示にする
                        layer.visible = (layer.name == psd_name)
                    
                    try:
                        # グループ全体を合成（対象レイヤーのみ表示）
                        export_group(mouth_group, output_name, canvas_size)
                    finally:
                        # 元の表示状態に戻す
                        for layer in mouth_group.descendants():
                            if id(layer) in original_states:
                                layer.visible = original_states[id(layer)]
                else:
                    print(f"  ✗ 警告: '{psd_name}' が「!口」グループ内に見つかりませんでした")
        
        print("\n" + "=" * 60)
        print("抽出完了!")
        print(f"\n生成されたファイルは {OUT} ディレクトリに保存されました。")
        print("\n次のステップ:")
        print("1. 生成されたPNGファイルを確認")
        print("2. 必要に応じてレイヤー名を調整して再実行")
        print("3. python scripts/render_video.py で動画を生成")
        
    except Exception as e:
        print(f"エラーが発生しました: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
