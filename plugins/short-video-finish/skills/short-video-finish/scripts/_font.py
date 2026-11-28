"""字幕・シートの文字に使う日本語フォントを探す。環境変数 SHORT_VIDEO_FONT があればそれを使う。"""
import glob, os

CANDIDATES = [
    "/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc",           # macOS
    "/System/Library/Fonts/Hiragino Sans GB.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",     # Linux（Noto CJK）
    "/usr/share/fonts/noto-cjk/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/google-noto-cjk/NotoSansCJK-Bold.ttc",
    "C:/Windows/Fonts/meiryob.ttc",                            # Windows
    "C:/Windows/Fonts/YuGothB.ttc",
]

def find_font():
    env = os.environ.get("SHORT_VIDEO_FONT")
    if env:
        if os.path.exists(env): return env
        raise SystemExit(f"SHORT_VIDEO_FONT のフォントが見つからない: {env}")
    for p in CANDIDATES:
        if os.path.exists(p): return p
    hits = glob.glob("/usr/share/fonts/**/*CJK*.tt[cf]", recursive=True)
    return hits[0] if hits else None
