"""
PSDファイルの構造を確認するスクリプト

使用方法:
    python scripts/inspect_psd.py [psdファイルのパス]

例:
    python scripts/inspect_psd.py zundamon.psd
    python scripts/inspect_psd.py assets/zundamon.psd
"""
import sys
from pathlib import Path
from psd_tools import PSDImage

def walk(layer, indent=0):
    """レイヤー構造を再帰的に表示"""
    visible = "✓" if layer.visible else "✗"
    layer_type = "group" if layer.is_group() else "layer"
    print("  " * indent + f"{visible} {layer.name} ({layer_type})")
    
    if layer.is_group():
        for l in layer:
            walk(l, indent + 1)

def main():
    if len(sys.argv) < 2:
        print("使用方法: python scripts/inspect_psd.py <psdファイルのパス>")
        print("\n例:")
        print("  python scripts/inspect_psd.py zundamon.psd")
        sys.exit(1)
    
    psd_path = Path(sys.argv[1])
    
    if not psd_path.exists():
        print(f"エラー: ファイルが見つかりません: {psd_path}")
        sys.exit(1)
    
    print(f"PSDファイルを読み込み中: {psd_path}")
    print("=" * 60)
    
    try:
        psd = PSDImage.open(str(psd_path))
        print(f"キャンバスサイズ: {psd.width} x {psd.height}")
        print(f"レイヤー構造:")
        print("=" * 60)
        
        walk(psd)
        
        print("=" * 60)
        print("\n次のステップ:")
        print("1. 上記のレイヤー名を確認")
        print("2. scripts/export_parts.py のレイヤー名を実際のPSD構造に合わせて調整")
        print("3. python scripts/export_parts.py を実行してパーツを抽出")
        
    except Exception as e:
        print(f"エラーが発生しました: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
