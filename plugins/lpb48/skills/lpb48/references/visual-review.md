# Visual review — look at it before the user does

A page can pass every structural check and still look like every other AI-made page. This review is done by looking at real screenshots, not by reading the code. Run it at the end of `visual-mockup-designer` (before showing the mockup) and again in `lp-qa-checker` (on the implemented page).

## 1. Take screenshots

Use whatever can render a page in this environment, in this order of preference:
1. `python3 ${CLAUDE_PLUGIN_ROOT}/skills/lpb48/scripts/shoot.py <file-or-url> <out-dir>` — writes `desktop-first.png` (1440×900), `desktop-full.png`, `mobile-first.png` (390×844) and `mobile-full.png`. It uses Playwright if installed, otherwise headless Google Chrome.
2. A browser-control tool if one is connected (open the file, screenshot at both widths, scroll).
3. If nothing can render pages, say so plainly in the report and do the review from the HTML — but mark the result as "not visually verified".

Wait for animations (≥ 1.5 s) before capturing; force lazy images to load for full-page shots. Then actually **look** at the images (Read them).

## 2. Score six axes (1–5)

| Axis | 5 looks like | 1 looks like |
|---|---|---|
| First view | In 3 seconds: what, for whom, next step. Visual dominant and on-topic. | Small image, big empty area, CTA below the fold on mobile. |
| Direction | The chosen direction's signature is clearly visible; someone could name the style. | Generic template; could be any business. |
| Rhythm | Sections vary in pattern, density and background (rules in `layout-patterns.md`). | The same card row repeated. |
| Imagery | Every two sections have a visual; the core action is shown; photos share one grade. | Long text-only stretches, mismatched or placeholder images. |
| Typography | Clear hierarchy, comfortable line length, Japanese line breaks are natural (no single orphan character). | Everything similar size; awkward breaks like 「ま／す。」. |
| Mobile | Designed for the phone: readable, tappable, nothing overflowing, hero visual in the first screen. | Squeezed desktop. |

## 3. Generic-AI tells — any one of these costs a point on Direction

- three identical white cards with an icon in a circle, more than once
- soft gradient blobs or a random purple-to-blue gradient as decoration
- emoji used as icons
- everything centered
- cream background + terracotta accent when the brief did not ask for warmth
- "trusted by" logo rows with invented logos
- stock-photo handshakes, laptops on desks, pointing-at-whiteboard people

## 4. Decide

- **All six ≥ 4** → show it to the user, with the scores and the screenshots.
- **Any axis ≤ 3** → fix the cause (not the symptom) and review again. At most two rounds; if still below 4, show it anyway but say honestly which axis is weak and why (e.g. "no real photos yet — placeholders make Imagery a 2").

Record the result in `03-design/visual-review.json` (mockup) or `09-qa/visual-review.json` (implemented page): scores, issues found, what was changed, screenshot paths.
