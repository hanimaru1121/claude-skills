# 場面の部品（src/components/blocks.tsx）

どの部品も `{...p}`（cues・duration）を渡して使う。`at` は「この場面の中で何文目（0始まり）が話し始めたら出すか」。
色味は `tone`: `neutral | accent | ok | ng | wait | warn`（ok＝緑・良い、ng＝赤・注意、wait＝黄・保留）。

| 部品 | 向いている内容 | 主な引数 |
|---|---|---|
| `TitleBlock` | 各話の冒頭 | `ep`, `title: string[]`（最後の行が大きく強調）, `sub`, `emojis`, `chip`（既定「第N話」） |
| `BigNumber` | 1つの数字を印象づける（料金・期限・回数） | `heading`, `value`, `prefix`/`suffix`（¥, 時, 回）, `unit`, `unitTone`, `chips`, `callout` |
| `Rows` | 条件の一覧・料金表 | `heading`, `rows: {emoji,title,sub,value,tone,at}[]`, `focus`（話している行を強調） |
| `Steps` | 手順・流れ | `heading`, `steps: {emoji,text,sub,at}[]`, `callout` |
| `Versus` | 比較（OK/NG、プランA/B、以前/以後） | `left`/`right: {emoji,title,big,lines,tone,at}`, `note` |
| `Equation` | 計算の見える化（A＋B−C＝合計） | `terms: {label,value,at}[]`, `result` |
| `Bars` | 段階・ランク（横棒） | `bars: {label,sub,value,display,at}[]` |
| `ChipCloud` | キーワードを散らす（持ち物・対象など） | chips の配列 |
| `WeekStrip` | 曜日・スケジュール | `marks: {day,label,tone,at}[]` |
| `Route` | 移動・送迎・A→B | `from`/`to: {emoji,label}`, `mover`, `big` |
| `Alert` | 禁止・罰則・重要な注意 | `emoji`, `heading`, `lines`, `tone`, `note` |
| `Message` | 締めの一言・気持ちを伝える | `lines`, `emojis` |
| `Callout` | どの部品にも付けられる補足の吹き出し | `{emoji,text,sub,tone,at,delay}` |

土台（src/components/ui.tsx）：`Stage`（場面の配置枠。上下は字幕・ヘッダーのため空ける）、`Heading`、`Chip`、`Card`、`Note`。
動き（src/lib/anim.ts）：`useSpring(delay)`、`useProgress(delay, length)`、`fadeUp(p)`、`pop(p)`、`draw(p)`（SVG の線を描く）。

## 作るときのコツ（前回直したところ）
- 大きい数字は桁数でサイズを自動調整しているが、`prefix`＋5桁以上は念のため静止画で確認
- 計算式（Equation）の値は折り返さないので、値は短く（「$1,000」など）
- 見出しは1行13字程度まで。長いと2行に割れて下の要素と近づく
- 絵文字は環境で絵柄が変わる（📕に英字が入る等）。気になったら別の絵文字に
- 字幕（caption）は tts と同じ内容を、見やすい表記で。字幕だけで内容が伝わるように（無音で見る人が多い）
