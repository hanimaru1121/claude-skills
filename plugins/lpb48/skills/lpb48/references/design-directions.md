# Design directions — pick one before any pixel is drawn

LPs made by AI tend to collapse into the same page: a two-column hero, then white rounded cards in rows of three, repeated four times, on a cream or pale-blue background. Nothing is wrong with each piece; the whole thing is forgettable. The fix is to commit to a **direction** first — a coherent visual idea that decides the hero, the rhythm of sections, the type, the color and the photography — and then let every downstream skill obey it.

`design-system-builder` scores these directions against the brief, shows the top 3 to the user, and records the chosen one in `03-design/design-tokens.json` → `direction`. `wireframe-generator`, `visual-mockup-designer`, `image-asset-planner` and `lp-coder-*` read it.

Each direction lists: **feel**, **fits**, **hero** (pattern id from `layout-patterns.md`), **section rhythm** (a default plan — adapt to the IA, but keep the variety), **type**, **color**, **imagery**, **signature** (the one detail that makes it recognisable), **avoid**.

---

## D01 Editorial magazine（雑誌の特集）
- **Feel**: a feature spread in a good magazine. Confident, calm, lots of air, big serif headlines.
- **Fits**: restaurants, cafés, salons, makers, local shops with a story, personal brands.
- **Hero**: H4 (statement headline, wide photo below) or H2 with a light gradient.
- **Section rhythm**: S03 zigzag → S09 pull-quote → S06 photo strip → S04 big numbers → S12 pricing table → S14 FAQ two-column.
- **Type**: serif display for headings (Noto Serif JP / Shippori Mincho + Playfair or Fraunces for Latin), sans body. Large size contrast (h1 ≥ 3.5× body).
- **Color**: paper white or warm off-white, ink near-black, one accent used sparingly (rules, numbers, links).
- **Imagery**: real photos, natural light, generous crops, one photo per idea. Captions in small caps.
- **Signature**: thin rules and section numbers (01 / 02 / 03) like a magazine's running heads.
- **Avoid**: rounded cards with shadows, icons in circles, gradients.

## D02 Deadpan corporate（大真面目な企業広告）
- **Feel**: a trust bank or insurance company — formal, symmetric, reassuring. Works straight for finance/B2B, and as parody when the product is absurd (the gap is the joke).
- **Fits**: professional services, B2B, finance, insurance; joke/parody products.
- **Hero**: H2 full-bleed photo with a navy overlay on the text side, or H1 split with the photo ≥ 55% width.
- **Section rhythm**: S07 full-bleed band (statement) → S05 numbered steps with photos → S04 big numbers with footnotes → S09 one large testimonial + two small → S11 pricing cards → S14 FAQ.
- **Type**: Mincho headings (Noto Serif JP / Shippori Mincho), Gothic body; tabular numerals for figures.
- **Color**: deep navy + antique gold + white; no more than one bright color.
- **Imagery**: polished stock-photo realism — people in suits, meeting rooms, straight faces.
- **Signature**: footnote marks (※1, ※2) and a seal-like badge; everything very orderly.
- **Avoid**: playful rounded shapes, emoji, pastel.

## D03 Bold type（文字が主役）
- **Feel**: a poster. The headline IS the design.
- **Fits**: launches, events, campaigns, recruiting, products with a sharp one-liner.
- **Hero**: H3 giant type (h1 at 8–12vw) with a small image or none.
- **Section rhythm**: S07 band with one oversized sentence → S08 marquee/ticker → S03 zigzag → S04 big numbers → S10 sticky split → S13 final CTA as a full-screen sentence.
- **Type**: heavy grotesk / Gothic (Noto Sans JP 900, M PLUS 1p 800, Inter Tight) with tight leading; body small and quiet.
- **Color**: two colors only (black + one loud color, or loud color background + black).
- **Imagery**: few, high-contrast, cut-outs or duotone.
- **Signature**: words that run off the edge of the screen.
- **Avoid**: more than two typefaces, centered small text blocks.

## D04 Cinematic photo（写真で見せる）
- **Feel**: a film trailer — each section is a full-screen scene.
- **Fits**: hotels, travel, restaurants with great food photos, events, real estate, anything that sells an experience.
- **Hero**: H2 full-bleed photo (or video poster) with dark gradient and white type.
- **Section rhythm**: S07 full-bleed photo bands alternating with short text → S06 photo strip → S09 quote over photo → S11 pricing → S13 final CTA over photo.
- **Type**: elegant sans or serif in white, small and spaced; let the photos talk.
- **Color**: taken from the photos; UI mostly black/white overlays.
- **Imagery**: the best photos available, large, consistent grade (warm or cool, not mixed).
- **Signature**: every second section is edge-to-edge image.
- **Avoid**: small thumbnails, cards, busy backgrounds behind text.

## D05 Warm handmade（手作りの温かさ）
- **Feel**: the shop owner made it with care. Friendly, slightly imperfect, human.
- **Fits**: bakeries, small cafés, classes, kids, community services, pet businesses.
- **Hero**: H6 collage (2–3 photos at angles) + handwritten-style accent, or H1 split.
- **Section rhythm**: S03 zigzag with taped photos → S05 steps → S09 testimonials as notes → S06 photo strip → S11 pricing → S14 FAQ.
- **Type**: rounded Gothic (Zen Maru Gothic, M PLUS Rounded 1c, Kosugi Maru) + one handwritten accent (Klee One, Yomogi) used for short notes only.
- **Color**: kraft paper, warm white, two earthy accents (e.g. tomato + olive).
- **Imagery**: candid real photos of hands, products, people; doodle underlines.
- **Signature**: hand-drawn underlines and arrows pointing at prices/CTAs.
- **Avoid**: glossy stock photos, corporate navy, perfect grids.

## D06 Clean product（アプリ・サービスを清潔に）
- **Feel**: a modern app or SaaS — the product UI is the hero.
- **Fits**: apps, online services, booking systems, tools, subscriptions.
- **Hero**: H5 device mock (phone/laptop showing the real screen) + concise copy.
- **Section rhythm**: S02 bento grid of features with mini-UI → S05 steps with screens → S04 big numbers → S09 one featured testimonial → S12 pricing table with comparison → S14 FAQ.
- **Type**: Inter / Noto Sans JP, medium weights, tight headings.
- **Color**: white + one saturated brand color + very light tinted surfaces.
- **Imagery**: screenshots or faithful mock UIs; people photos only in testimonials.
- **Signature**: UI fragments floating with subtle depth.
- **Avoid**: illustrations of generic people, stock photos of laptops.

## D07 Japanese modern（和モダン）
- **Feel**: restraint, emptiness, seasonal. 余白 is the luxury.
- **Fits**: ryokan, kaiseki, tea, craft, wellness, acupuncture, traditional arts.
- **Hero**: H4 with a vertical (縦書き) headline beside a tall photo, or H2 with very soft overlay.
- **Section rhythm**: S10 sticky split (vertical heading left) → S06 photo strip → S03 zigzag → S09 quote → S12 simple pricing list → S14 FAQ.
- **Type**: Mincho (Shippori Mincho, Noto Serif JP); vertical writing for short headings (`writing-mode: vertical-rl`).
- **Color**: sumi black, washi white, one traditional color (藍・朱・抹茶・柿).
- **Imagery**: still life, texture, hands, seasonal details; muted grade.
- **Signature**: vertical headings and a single red seal-like accent.
- **Avoid**: bright gradients, crowded grids, emoji.

## D08 Luxury dark（夜の高級感）
- **Feel**: a bar at night, a jewellery counter. Dark, glowing, slow.
- **Fits**: bars, clubs, premium beauty, high-end services, watches, fine dining.
- **Hero**: H2 full-bleed dark photo, gold or champagne type.
- **Section rhythm**: S07 band → S03 zigzag on dark → S06 photo strip → S09 quote → S11 pricing (single highlighted plan) → S13 final CTA.
- **Type**: high-contrast serif (Cormorant / Playfair + Shippori Mincho), widely spaced caps for labels.
- **Color**: near-black, charcoal, gold/champagne accent; check contrast carefully.
- **Imagery**: low-key lighting, reflections, close-ups.
- **Signature**: hairline gold borders and slow fade-ins.
- **Avoid**: white backgrounds, bright CTAs, busy layouts.

## D09 Playful pop（ポップに遊ぶ）
- **Feel**: a toy box — bright, bouncy, cheeky.
- **Fits**: kids, games, snacks, events for young people, joke products, communities.
- **Hero**: H6 collage with stickers/cut-outs, or H3 giant type in two colors.
- **Section rhythm**: S02 bento grid with mixed colors → S08 marquee → S05 steps as comic panels → S09 testimonials as speech bubbles → S11 pricing → S14 FAQ.
- **Type**: chunky rounded (M PLUS Rounded 1c 800, Dela Gothic One for display).
- **Color**: 3–4 saturated colors on white or a bright base; thick dark outlines.
- **Imagery**: cut-out photos with white borders, stickers, speech bubbles.
- **Signature**: thick outlines and offset solid shadows (no blur).
- **Avoid**: thin type, muted palettes, long paragraphs.

## D10 Clinic trust（医療・専門の安心）
- **Feel**: clean, calm, credible; nothing to worry about.
- **Fits**: clinics, dental, chiropractic, law, accounting, schools.
- **Hero**: H1 split with a real photo of the place/people (≥ 50% width), clear booking CTA.
- **Section rhythm**: S04 trust numbers → S03 zigzag (what we do) → S10 sticky split (doctor/expert message) → S05 steps (first visit flow) → S12 price table → S14 FAQ → access/map.
- **Type**: Noto Sans JP / Zen Kaku Gothic New; generous line-height.
- **Color**: white + one calm color (teal, blue, green) + soft tinted surfaces.
- **Imagery**: real staff and premises; never AI faces for real staff.
- **Signature**: credentials and numbers presented calmly with sources.
- **Avoid**: hype, red, countdown timers, before/after claims without basis.

## D11 Story longform（物語で読ませる）
- **Feel**: a letter or a personal essay — one column, read top to bottom.
- **Fits**: founders' services, coaching, crowdfunding, high-consideration offers, personal brands.
- **Hero**: H4 with a quiet portrait or scene photo; headline as a sentence.
- **Section rhythm**: single column text with S09 pull-quotes and full-width photos every 3–5 paragraphs → S04 numbers → S11 offer → S14 FAQ.
- **Type**: serif body at 18–20px, max line length ~38 Japanese characters.
- **Color**: off-white page, dark text, one accent for highlights (マーカー線).
- **Imagery**: documentary photos, captions in first person.
- **Signature**: marker-pen highlights on key sentences.
- **Avoid**: multi-column grids, icons, feature cards.

## D12 Bento grid（弁当箱で一覧）
- **Feel**: everything at a glance in tidy boxes of different sizes.
- **Fits**: multi-feature services, coworking, schools with many courses, menus with many items.
- **Hero**: H5 or H1 with a bento of 4–6 tiles (photo, number, quote, UI).
- **Section rhythm**: S02 bento (features) → S07 band → S05 steps → S02 bento (voices + numbers mixed) → S12 pricing table → S14 FAQ.
- **Type**: clean sans, strong weight contrast.
- **Color**: neutral base, tiles in 2–3 tints of one hue + one accent tile.
- **Imagery**: mixed: photos, numbers, small UI, icons — each tile a different kind.
- **Signature**: tiles of different spans (2×2, 1×2, 1×1) — never a uniform grid.
- **Avoid**: three equal cards in a row.

---

## How to score directions against the brief

For each direction give 0–3 on: industry fit, tone fit (`brand.tone`), price point, available imagery (does the brief have photos? D04/D08 need strong photos; D03/D11 survive without), and target persona. Add +2 if a reference site the user gave clearly belongs to that direction. Show the **top 3** — and make sure they are visibly different from each other (not D02, D10 and D06 all saying "clean and blue").

Present each as: name, one-line feel, why it fits this brief, what the hero will look like, and its signature. If a quick hero-only preview can be rendered (one small HTML per direction, screenshot), show those three images — a picture decides faster than words.

## When the user wants more polish

If the `lp-parts-scout` plugin is installed, offer to run it after the direction is chosen: it collects real-world examples per part (hero, pricing, CTA, footer…) that match the direction and writes `design-brief.md`. Treat that brief as a stronger reference than this file for the parts it covers.
