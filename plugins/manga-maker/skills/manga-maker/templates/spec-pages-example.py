# manga-maker の spec（8ページの例：飲食店の新人マニュアル）
# 行は上から順。各行のコマは「右から左」の順（日本の漫画の読み順）。
# h=行の高さ(px)。1行に置くコマ数でコマの幅が決まる（ページ内側は600px）。
# cast=そのコマに出る人物（CHARACTERS のキー）。出ない人物の設定画は渡らない。
# state=場面の状態（時間帯・料理の有無・誰がいないか）。つじつまの崩れを防ぐ。
# bubbles: pos=tl/tr/bl/br、style=say/think/off/narr/shout、small/size/dx/dy で調整。lines は縦書きの1列ずつ（右の列から読む）。

TITLE = "新人ハル、はじめてのホール"
SERIES = "新人ハルの接客メモ 特別編"
STYLE = "Japanese manga, clean line art with soft flat colors, warm and friendly."
SETTING = "A small cozy Japanese teishoku (set meal) restaurant with a wooden interior."
CHARACTERS = {
    "haru": {"sheet": "charsheet.png", "desc": "Haru: 20-year-old woman, black high ponytail, white short-sleeve shirt, navy waist apron, white name tag."},
    "ken": {"sheet": "charsheet.png", "desc": "Ken: man in his 30s, black bandana, short light brown hair, white short-sleeve shirt, black waist apron."},
    "customer_man": {"sheet": "customers.png", "desc": "Customer man: about 55, gray hair, thin glasses, beige jacket over light blue shirt."},
    "customer_woman": {"sheet": "customers.png", "desc": "Customer woman: about 50, short brown bob, pearl earrings, pink-lavender cardigan."},
}
SUMMARY_TITLE = "今日のポイント"
SUMMARY = [('案内', '入ってきたら3秒以内に、笑顔であいさつ＋人数確認'),
 ('注文', '最後に必ず復唱。言い直しはその場で直す'),
 ('提供', '料理名を言ってから置く'),
 ('移動', '急がない。足元とお盆の真ん中を見る'),
 ('見送り', '「ありがとうございました、またお越しくださいませ」')]

PAGES = [{'rows': [{'h': 420,
            'panels': [{'id': '1a',
                        'kind': 'wide',
                        'cast': ['haru'],
                        'prompt': 'Exterior of a small cozy Japanese teishoku (set meal) restaurant in the morning before '
                                  'opening, wooden facade, plain indigo noren curtain with NO letters, potted plants. Haru '
                                  'stands in front of the entrance holding her shoulder bag strap with both hands, looking up at '
                                  'the shop, nervous but determined. Wide establishing shot. Leave empty sky/space in the '
                                  'upper-left.',
                        'bubbles': [{'pos': 'tl', 'style': 'think', 'lines': ['今日から本番…！']}]}]},
           {'h': 420,
            'panels': [{'id': '1b',
                        'kind': 'half',
                        'cast': ['haru'],
                        'prompt': 'Close-up of Haru in the staff back room tying her navy waist apron behind her back, '
                                  'determined clenched expression, small sparkle. Vertical composition. Leave empty space in the '
                                  'upper-right.',
                        'bubbles': [{'pos': 'tr', 'style': 'say', 'lines': ['よしっ']}]},
                       {'id': '1c',
                        'kind': 'half',
                        'cast': ['ken'],
                        'prompt': 'Ken arriving in the restaurant dining area, smiling broadly and raising one hand in greeting '
                                  'toward the viewer. Vertical composition, knees-up shot. Leave empty space in the upper-left.',
                        'state': 'before opening hours, the dining area is EMPTY — no customers at all, no Haru in this panel, '
                                 'only Ken alone.',
                        'bubbles': [{'pos': 'tl', 'style': 'say', 'lines': ['おはよう！', '今日はホールを', '一通りやってみるぞ']}]}]}]},
 {'rows': [{'h': 273,
            'panels': [{'id': '2a',
                        'kind': 'wide',
                        'cast': ['haru', 'ken', 'customer_man', 'customer_woman'],
                        'prompt': 'The customer couple (from the customer reference sheet) enters through the sliding door on '
                                  'the left. Haru on the right greets them with a bright natural smile and a slight bow. Ken '
                                  'small in the far background nodding. Leave empty space in the upper-right above Haru and '
                                  'upper-left above the couple.',
                        'bubbles': [{'pos': 'tr', 'style': 'say', 'lines': ['いらっしゃいませ！', '何名様ですか？']},
                                    {'pos': 'tl', 'style': 'say', 'lines': ['２人です'], 'small': True}]}]},
           {'h': 273,
            'panels': [{'id': '2b',
                        'kind': 'half',
                        'cast': ['haru', 'customer_man', 'customer_woman'],
                        'prompt': 'Haru walking ahead, turning back and gesturing with an open hand toward a table, guiding the '
                                  'customer couple behind her. Leave empty space in the upper-right.',
                        'bubbles': [{'pos': 'tr', 'style': 'say', 'lines': ['こちらのお席へ', 'どうぞ']}]},
                       {'id': '2c',
                        'kind': 'half',
                        'cast': ['ken'],
                        'prompt': 'Close-up of Ken peeking from behind the kitchen counter, impressed small smile, giving a '
                                  'subtle thumbs up. Leave empty space in the upper-left.',
                        'state': 'the customers have just sat down and NOTHING has been ordered yet — no food, no trays, no rice '
                                 'bowls anywhere; tables are bare. Only Ken is visible in this panel (no customers, no Haru).',
                        'bubbles': [{'pos': 'tl', 'style': 'think', 'lines': ['お、できてる']}]}]},
           {'h': 273,
            'panels': [{'id': '2d',
                        'kind': 'wide',
                        'cast': ['haru', 'customer_man', 'customer_woman'],
                        'prompt': 'The customer couple seated at a wooden table, smiling. Haru standing at the table placing two '
                                  'glasses of water and a closed menu booklet (no text on it). Leave empty space in the '
                                  'upper-left and upper-right.',
                        'bubbles': [{'pos': 'tr', 'style': 'say', 'lines': ['お冷やとメニューです', 'お決まりになりましたら', 'お呼びください']}]}]}]},
 {'rows': [{'h': 273,
            'panels': [{'id': '3a',
                        'kind': 'wide',
                        'cast': ['customer_man', 'customer_woman'],
                        'prompt': 'The customer man at the table raising his hand high to call staff, cheerful. His wife beside '
                                  'him looking at the menu. Leave empty space in the upper-right.',
                        'bubbles': [{'pos': 'tr', 'style': 'say', 'lines': ['すみませーん']}]}]},
           {'h': 273,
            'panels': [{'id': '3b',
                        'kind': 'half',
                        'cast': ['haru', 'customer_man', 'customer_woman'],
                        'prompt': 'Haru hurrying over to the table holding a small handheld electronic order terminal, slightly '
                                  'panicked face, motion lines. Leave empty space in the upper-right.',
                        'state': "nothing has been ordered yet — the customers' table has ONLY two glasses of water and a menu. "
                                 'NO food, no trays, no bowls anywhere in the restaurant.',
                        'bubbles': [{'pos': 'tr', 'style': 'say', 'lines': ['は、はい！']}]},
                       {'id': '3c',
                        'kind': 'half',
                        'cast': ['customer_woman'],
                        'prompt': 'Close-up of the customer wife pointing at an open menu (no readable text) and talking quickly '
                                  'with a friendly face. Leave empty space in the upper-left.',
                        'bubbles': [{'pos': 'tl', 'style': 'say', 'lines': ['生姜焼き定食と', '唐揚げ定食', 'ご飯は両方大盛りで', 'あと…']}]}]},
           {'h': 273,
            'panels': [{'id': '3d',
                        'kind': 'wide',
                        'cast': ['haru'],
                        'prompt': 'Comedic shot: Haru overwhelmed, swirly spiral eyes, sweat drops, frantically tapping a '
                                  'handheld order terminal, small chibi-like exaggeration, background with dizzy effect lines. '
                                  'Leave empty space in the upper-left.',
                        'bubbles': [{'pos': 'tl', 'style': 'think', 'lines': ['は、速い…！']}]}]}]},
 {'rows': [{'h': 273,
            'panels': [{'id': '4a',
                        'kind': 'wide',
                        'cast': ['haru', 'ken'],
                        'prompt': 'Ken leaning in from behind Haru and whispering calm advice into her ear, Haru listening with '
                                  'wide eyes, side view, close two-shot. Leave empty space in the upper-right.',
                        'state': "the order is still being taken — NO food anywhere. The customers' table in the background has "
                                 'only two glasses of water and a menu.',
                        'bubbles': [{'pos': 'tr', 'style': 'say', 'lines': ['落ち着いて', '注文は最後に必ず復唱'], 'small': True}]}]},
           {'h': 273,
            'panels': [{'id': '4b',
                        'kind': 'wide',
                        'cast': ['haru', 'customer_man', 'customer_woman'],
                        'prompt': 'Haru standing calmly at the table reading from her handheld order terminal, polite '
                                  'expression. The customer couple listening; the man raising a finger as if correcting one '
                                  'detail. Leave empty space in the upper-right and upper-left.',
                        'bubbles': [{'pos': 'tr',
                                     'style': 'say',
                                     'lines': ['生姜焼き定食と唐揚げ定食', 'ご飯はどちらも', '大盛りでよろしいですか？'],
                                     'small': True},
                                    {'pos': 'tl', 'style': 'say', 'lines': ['あ、唐揚げは', '普通盛りで'], 'small': True}]}]},
           {'h': 273,
            'panels': [{'id': '4c',
                        'kind': 'half',
                        'cast': ['haru'],
                        'prompt': 'Close-up of Haru with a relieved bright smile, bowing slightly, holding the order terminal. '
                                  'Leave empty space in the upper-right.',
                        'state': 'the order was just taken — NO food anywhere; the table has only two glasses of water and a '
                                 'menu.',
                        'bubbles': [{'pos': 'tr', 'style': 'say', 'lines': ['かしこまりました！']}]},
                       {'id': '4d',
                        'kind': 'half',
                        'cast': ['ken'],
                        'prompt': 'Ken with arms crossed, nodding with a knowing smile, one eye closed. Leave empty space in the '
                                  'upper-left.',
                        'state': 'no food anywhere. Only Ken in this panel, standing near the kitchen counter; no customers.',
                        'bubbles': [{'pos': 'tl', 'style': 'say', 'lines': ['な？', '復唱すれば', '間違いが防げる']}]}]}]},
 {'rows': [{'h': 420,
            'panels': [{'id': '5a',
                        'kind': 'half',
                        'cast': ['haru', 'ken'],
                        'prompt': 'Kitchen pass-through window: two steaming Japanese set meals on trays (ginger pork shogayaki '
                                  'set with rice, miso soup, cabbage; fried chicken karaage set with rice, miso soup), Haru '
                                  'reaching to take a tray with both hands, careful focused face. Leave empty space in the '
                                  'upper-right.',
                        'bubbles': [{'pos': 'tr', 'style': 'off', 'lines': ['生姜焼き', '唐揚げ上がり！']}]},
                       {'id': '5b',
                        'kind': 'half',
                        'cast': ['haru'],
                        'prompt': 'Haru carrying a tray with a set meal carefully with both hands, walking slowly through the '
                                  'dining area, concentrating. Leave empty space in the upper-left.',
                        'bubbles': [{'pos': 'tl', 'style': 'think', 'lines': ['料理名を', '言ってから置く…']}]}]},
           {'h': 420,
            'panels': [{'id': '5c',
                        'kind': 'wide',
                        'cast': ['haru', 'customer_man', 'customer_woman'],
                        'prompt': 'Haru placing a ginger pork set meal tray in front of the smiling customer wife at the table, '
                                  'the husband looking at the food happily. Warm appetizing food. Leave empty space in the '
                                  'upper-right and upper-left.',
                        'bubbles': [{'pos': 'tr', 'style': 'say', 'lines': ['お待たせいたしました', '生姜焼き定食です']},
                                    {'pos': 'tl', 'style': 'say', 'lines': ['わあ、', 'おいしそう']}]}]}]},
 {'rows': [{'h': 273,
            'panels': [{'id': '6a',
                        'kind': 'wide',
                        'cast': ['haru'],
                        'prompt': 'Action comedic shot: Haru rushing with a tray of water glasses, tripping slightly, the '
                                  'glasses tilting and water splashing in mid-air, strong motion lines, shocked face. Leave '
                                  'empty space in the upper-left.',
                        'bubbles': [{'pos': 'tl', 'style': 'shout', 'lines': ['わっ'], 'dx': 150}]}]},
           {'h': 273,
            'panels': [{'id': '6b',
                        'kind': 'half',
                        'cast': ['ken'],
                        'prompt': "Close-up: Ken's hand firmly steadying the tray from the side, saving the glasses, Ken calm. "
                                  'Leave empty space in the upper-right.',
                        'bubbles': [{'pos': 'tr', 'style': 'say', 'lines': ['おっと']}]},
                       {'id': '6c',
                        'kind': 'half',
                        'cast': ['haru'],
                        'prompt': 'Haru with a shocked then relieved face, apologizing with a quick bow, sweat drops. Leave '
                                  'empty space in the upper-left.',
                        'bubbles': [{'pos': 'tl', 'style': 'say', 'lines': ['す、すみません！']}]}]},
           {'h': 273,
            'panels': [{'id': '6d',
                        'kind': 'wide',
                        'cast': ['haru', 'ken'],
                        'prompt': 'Ken calmly explaining with one index finger raised, gentle serious face; Haru listening '
                                  'earnestly and nodding. Two-shot in the dining area. Leave empty space in the upper-right '
                                  'above Ken and upper-left above Haru.',
                        'bubbles': [{'pos': 'tr', 'style': 'say', 'lines': ['急がなくていい', '足元とお盆の', '真ん中を見て歩く'], 'small': True},
                                    {'pos': 'tl', 'style': 'say', 'lines': ['はい…！']}]}]}]},
 {'rows': [{'h': 273,
            'panels': [{'id': '7a',
                        'kind': 'wide',
                        'cast': ['haru', 'customer_man', 'customer_woman'],
                        'prompt': 'At the restaurant register counter, Haru handing back a receipt with both hands politely, the '
                                  'customer couple standing at the counter satisfied. Leave empty space in the upper-right.',
                        'bubbles': [{'pos': 'tr', 'style': 'say', 'lines': ['ありがとうございます', 'レシートのお返しです'], 'small': True}]}]},
           {'h': 273,
            'panels': [{'id': '7b',
                        'kind': 'half',
                        'cast': ['customer_woman'],
                        'prompt': 'Close-up of the customer wife smiling warmly at Haru. Leave empty space in the upper-right.',
                        'bubbles': [{'pos': 'tr', 'style': 'say', 'lines': ['あなた、', '感じいいわね', 'また来るわ']}]},
                       {'id': '7c',
                        'kind': 'half',
                        'cast': ['haru'],
                        'prompt': 'Close-up of Haru, eyes sparkling and moved, slight blush, sparkle effects. Leave empty space '
                                  'in the upper-left.',
                        'bubbles': [{'pos': 'tl', 'style': 'think', 'lines': ['…！']}]}]},
           {'h': 273,
            'panels': [{'id': '7d',
                        'kind': 'wide',
                        'cast': ['haru', 'ken', 'customer_man', 'customer_woman'],
                        'prompt': 'At the entrance, Haru bowing deeply as the customer couple walks out the door waving, Ken '
                                  'beside her also bowing. Leave empty space in the upper-right.',
                        'bubbles': [{'pos': 'tr', 'style': 'say', 'lines': ['ありがとうございました！', 'またお越しくださいませ！']}]}]}]},
 {'rows': [{'h': 420,
            'panels': [{'id': '8a',
                        'kind': 'wide',
                        'cast': ['haru', 'ken'],
                        'prompt': 'After closing time, the restaurant dining area with warm dim lights, chairs partly on tables. '
                                  'Haru and Ken sitting at a table, Haru writing in a small notebook happily, Ken with a cup of '
                                  'tea smiling. Leave empty space in the upper-right above Ken and upper-left above Haru.',
                        'state': 'after closing — the customers have gone home. ONLY Haru and Ken, the two of them alone at the '
                                 'table. No other people.',
                        'bubbles': [{'pos': 'tr', 'style': 'say', 'lines': ['初日にしては', '上出来だ']},
                                    {'pos': 'tl', 'style': 'say', 'lines': ['明日も', 'がんばります！']}]}]}]}]
