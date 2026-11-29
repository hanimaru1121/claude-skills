# 英語・横書き版のひな形（絵は spec.py と同じ panels/ を使うので、画像は0枚）。
# 使い方：作業フォルダに spec.py と並べて spec_en.py として置き、compose.py spec_en.py → pages-en/・manga-en.pdf
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "spec.py"), encoding="utf-8").read())
LANG, OUT = "en", "-en"
TITLE = "Welcome!"
SERIES = "Haru's Service Notes #1"
SUMMARY_TITLE = "POINT"
SUMMARY = [("Greet", "Within 3 seconds: smile, greet, and ask how many")]
EN = {  # コマID → 吹き出しごとの行（spec.py の bubbles と同じ順）。位置も変えるときは ("tl", [...])
    "k1": [["Here", "they come...!"]],
    "k2": [["Welcome!", "How many?"], ["Two."]],
    "k3": [["WELCOME!!"]],
    "k4": [["Great voice!", "Now work on timing."], ["Y-yes..."]],
}
for pg in PAGES:
    for row in pg["rows"]:
        for p in row["panels"]:
            for b, t in zip(p.get("bubbles", []), EN.get(p["id"], [])):
                if isinstance(t, tuple):
                    b["pos"], t = t
                b["lines"] = t
