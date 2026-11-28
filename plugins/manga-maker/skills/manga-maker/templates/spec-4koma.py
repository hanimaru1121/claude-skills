# manga-maker の spec（4コマのひな形）。1ページ・縦に4行・各行1コマ。
# 起承転結：1=状況 2=展開 3=ひねり（オチの前振り・大げさ） 4=オチ。最後に SUMMARY で学びを1〜3行。
TITLE = "いらっしゃいませ"
SERIES = "新人ハルの接客メモ ①"
STYLE = "Japanese 4-koma manga, clean line art with soft flat colors, slightly deformed cute proportions (about 5 heads tall)."
SETTING = "A small casual Japanese restaurant with wooden tables."
CHARACTERS = {
    "haru": {"sheet": "charsheet.png", "desc": "Haru: 20-year-old woman, black high ponytail, white short-sleeve shirt, navy waist apron, name tag."},
    "ken": {"sheet": "charsheet.png", "desc": "Ken: man in his 30s, black bandana, short light brown hair, white shirt, black waist apron."},
    "customers": {"sheet": "customers.png", "desc": "A middle-aged customer couple: man with gray hair, thin glasses, beige jacket; woman with short brown bob, pink-lavender cardigan."},
}
SUMMARY_TITLE = "POINT"
SUMMARY = [("案内", "入ってきたら3秒以内に、笑顔であいさつ＋人数確認")]

PAGES = [{"rows": [
    {"h": 400, "panels": [{"id": "k1", "motion": {"cam": "zoom_in", "drops": [[33, 30]]}, "kind": "wide", "cast": ["haru", "ken", "customers"],
        "prompt": "The entrance door on the right opens and the customer couple steps in. Haru on the left frozen stiff, cold sweat. Ken beside her relaxed.",
        "state": "The customers are just arriving; nobody is seated.",
        "bubbles": [{"pos": "tl", "style": "think", "lines": ["き、来た…！"]}]}]},
    {"h": 400, "panels": [{"id": "k2", "motion": {"cam": "pan_left"}, "kind": "wide", "cast": ["ken", "haru", "customers"],
        "prompt": "Ken steps forward with a bright smile and slight bow, gesturing toward the dining area. Haru small in the background watching.",
        "bubbles": [{"pos": "tl", "style": "say", "lines": ["いらっしゃいませ！", "何名様ですか？"], "dx": 280}, {"pos": "tr", "style": "say", "lines": ["２人です"], "small": True}]}]},
    {"h": 400, "panels": [{"id": "k3", "motion": {"cam": "zoom_in", "fx": ["shake", "flash", "pulse"]}, "kind": "wide", "cast": ["haru", "customers"],
        "prompt": "Comedic: Haru in the foreground on the left shouting at full volume with fists clenched, focus lines. In the background the couple is ALREADY seated, turning around startled.",
        "bubbles": [{"pos": "tl", "style": "shout", "lines": ["いらっしゃいませーっ!!"]}]}]},
    {"h": 400, "panels": [{"id": "k4", "motion": {"cam": "zoom_out", "fx": ["bob"], "sparkles": [[76, 54]]}, "kind": "wide", "cast": ["haru", "ken"],
        "prompt": "Ken on the right grinning with a thumbs up. Haru on the left blushing, embarrassed smile, scratching her head.",
        "bubbles": [{"pos": "tr", "style": "say", "lines": ["声は満点！", "次はタイミングな"]}, {"pos": "tl", "style": "say", "lines": ["は、はい…"], "small": True}]}]},
]}]
