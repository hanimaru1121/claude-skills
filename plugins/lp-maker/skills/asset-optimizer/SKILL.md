---
name: asset-optimizer
description: >
  This skill should be used when the user wants to shrink the byte weight of the LP's static assets — images (convert to WebP/AVIF with JPEG/PNG fallback, resize to actual display sizes), SVG (minify, strip metadata), fonts (subset to used Unicode ranges, woff2 only, font-display swap), and JS/CSS (tree-shake hints, minification). Triggers include "image optimize", "画像最適化", "画像軽量化", "WebP", "AVIF", "SVG最適化", "SVGO", "font subset", "フォント軽量化", "サブセット化", "asset optimize", "アセット最適化", "ファイルサイズ削減", "軽量化", "tree shake", or when the orchestrator (`lp-maker`) reaches Tier 5 Step 3 after `lighthouse-fixer`. Make sure to use this skill AFTER `lighthouse-fixer` has prepared ``picture`` fallback markup, since this skill fills in the actual `.webp`/`.avif` files — especially critical for Japanese LPs because full CJK font files are 5MB+ and a subset drops them to ~150KB.
---

# asset-optimizer

This skill is the byte-budget enforcer. It takes the static assets that ship with the LP — every image, SVG, font file, and bundled JS/CSS — and shrinks them through format conversion, dimension matching, codec tuning, metadata stripping, and subsetting, without losing visible quality. The output is either edited-in-place asset files (where deterministic) or a runnable build script the user invokes (where heavy binary tooling like `sharp`, `svgo`, and `fonttools` is required).

Why care: assets are typically 80% of an LP's transferred bytes. A 4MB hero JPEG drops to 250KB as a quality-tuned AVIF; a 5MB Noto Sans JP woff2 drops to 150KB subset to just the characters actually on the page; an unminified SVG illustration is half metadata. Cutting asset weight by 70%+ shaves seconds off LCP, drops cellular data costs for users, and meaningfully reduces hosting bandwidth. Especially in Japanese contexts: a single full-CJK font can be larger than the rest of the entire page combined.

The byte-budget targets for a fast LP:
- Total page weight (compressed): < 1MB for the initial viewport, < 3MB total
- Hero image: < 200KB at 1× (largest variant)
- All web fonts combined: < 250KB
- Inline SVG icons: < 5KB each
- Main JS bundle: < 100KB minified+gzip

## When to use this skill

Run this skill when:
- `lp-workspace/04-implementation/html/assets/` (or `nextjs/public/`) exists with image and/or font files
- `lighthouse-fixer` has run and `lp-workspace/05-optimization/lighthouse.json` exists — its `<picture>` markup expects `.webp`/`.avif` files this skill creates
- The orchestrator (`lp-maker`) reaches Tier 5 Step 3
- The user says "画像最適化" / "WebP変換" / "フォント軽量化" / "asset optimize" / "ファイルサイズ削減" / "軽量化"

Do NOT use this skill when:
- Implementation doesn't exist — route to `lp-coder-html` or `lp-coder-nextjs`
- The user wants Core Web Vitals improvement OUTSIDE assets — route to `performance-optimizer`
- The user wants Lighthouse fixes — route to `lighthouse-fixer`
- The user wants new images generated from prompts — route to `image-asset-generator`

## Inputs

Required:
1. `lp-workspace/04-implementation/html/` OR `04-implementation/nextjs/` — for HTML to read references from and edit, and `assets/` (or `public/`) for the binary files. WHY: optimization is destructive-ish; we need to know which files are actually referenced before we touch them.

Optional:
2. `lp-workspace/04-implementation/images/` — common image dump if separated from the served assets dir.
3. `lp-workspace/03-design/image-spec.json` — declared display dimensions per image (the target for resize).
4. `lp-workspace/05-optimization/lighthouse.json` — to know which `<picture>` markup expects which formats.
5. `lp-workspace/00-brief.json` — `project.language` to choose font subset (Japanese needs CJK ranges, English Latin only).
6. `lp-workspace/03-design/design-tokens.json` — `typography.fontFamily` and weights actually used.

If implementation is missing, halt:

```
アセット最適化には実装ファイルが必要です：
- lp-workspace/04-implementation/html/ or nextjs/ [不足 → lp-coder-html or lp-coder-nextjs]
推奨: lighthouse-fixer を先に実行してください (picture markup が webp/avif を期待する形になります)
```

## Process

### Step 1. Inventory assets and their references

For every file under `assets/images/`, `assets/fonts/`, `assets/svg/` (or `public/` for Next.js):
- Record path, byte size, format (read magic bytes — don't trust extensions alone), and natural dimensions for raster.
- Grep the HTML and CSS for references to find: which images are used? At what `<img width="X">` and `sizes` rendered size? Which font weights / styles are actually invoked in CSS rules?
- For any asset NOT referenced anywhere, mark `unused: true` and log it (but don't delete without confirmation — it may be referenced from JS or future copy).

WHY before optimizing: dimension-matching needs the rendered size; font subsetting needs the actually-used weights; tree-shaking needs to know what's unused.

### Step 2. Decide: in-place edits vs. build script

This skill does both depending on what tooling can run here:

- **In-place (safe to do now):** SVG minification via text transforms; HTML edits to reference new asset filenames; CSS edits for `font-display: swap`, `@font-face` rewrites; manifest / build-script generation.
- **Build script (requires binary tooling):** raster image format conversion (sharp / cwebp / avifenc); font subsetting (fonttools / glyphhanger); raster resize.

For build-script tasks, write a runnable script at `lp-workspace/04-implementation/html/scripts/build/optimize-assets.mjs` (or `.sh`) that the user runs once with `npm run optimize:assets`. Also append the npm script to `package.json` and document in the README.

WHY mixed approach: aggressive raster optimization wants native binaries that may not be installed in every environment. We prepare everything deterministically and hand the user a single command.

### Step 3. Images — convert to WebP/AVIF with original fallback

For each referenced raster image (JPEG/PNG):

**A. Generate `.webp` and `.avif` variants** at the same and smaller dimensions. Quality settings (the script encodes these):
- AVIF: `quality 50` for photos, `quality 60` for graphics with text (slightly higher to keep text crisp)
- WebP: `quality 80` for photos, `quality 85` for graphics
- JPEG fallback (kept): `quality 82`, MozJPEG encoder, progressive
- PNG fallback (kept): pngquant `quality 65-90`, then oxipng `-O2`

WHY these settings: AVIF Q50 is visually indistinguishable from JPEG Q82 on photographic content while being 50%+ smaller. WebP Q80 is the published "barely-visible-difference" threshold.

**B. Generate responsive variants.** For each image referenced at >400px CSS width, emit at: original, 0.5×, and 0.25× (capped to natural size). Use these in `srcset`:

```html
<picture>
  <source type="image/avif" srcset="hero-400.avif 400w, hero-800.avif 800w, hero-1600.avif 1600w" sizes="(max-width: 768px) 100vw, 800px">
  <source type="image/webp" srcset="hero-400.webp 400w, hero-800.webp 800w, hero-1600.webp 1600w" sizes="(max-width: 768px) 100vw, 800px">
  <img src="hero-800.jpg" srcset="hero-400.jpg 400w, hero-800.jpg 800w, hero-1600.jpg 1600w" sizes="(max-width: 768px) 100vw, 800px" alt="..." width="800" height="600" loading="lazy">
</picture>
```

WHY srcset: the browser picks the smallest variant that fits the viewport AND DPR. A mobile user with 360px viewport gets the 400w variant instead of the 1600w — 16× fewer bytes for the same visual result.

**C. Resize to actual display sizes.** If `image-spec.json` (or the markup's `width`/`sizes`) says the image is rendered at max 400px wide but the source is 4000px wide, the largest variant should be ~800px wide (2× for retina), not the original. The script enforces this by capping the largest emitted dimension at 2× the declared max render width.

WHY: serving a 4000px image into a 400px slot is the single largest waste of bandwidth on most LPs. Lighthouse's "properly sized images" audit flags it.

**D. Strip EXIF and color profile data** unless the image is product photography that needs accurate color. WHY: EXIF (camera model, GPS, etc.) is private data and pure byte waste.

### Step 4. SVG — minify and clean

For every `.svg` file (referenced or inline):
- Strip XML declaration, DOCTYPE, comments, `<metadata>`, editor-specific namespaces (`sodipodi:`, `inkscape:`).
- Remove hidden / display:none elements.
- Convert inline `<style>` attributes to attributes where shorter (`style="fill:#fff"` → `fill="#fff"`).
- Collapse identical fills into a parent.
- Round coordinate decimals to 2 places.
- Remove unused defs and IDs.

The SVGO ruleset to apply (write to a config file under `04-implementation/html/scripts/build/svgo.config.mjs`):

```js
export default {
  multipass: true,
  plugins: [
    { name: 'preset-default', params: { overrides: { removeViewBox: false } } },
    'removeDimensions',          // prefer viewBox + CSS sizing
    'removeOffCanvasPaths',
    'reusePaths',
    'sortAttrs',
    { name: 'cleanupNumericValues', params: { floatPrecision: 2 } },
  ],
};
```

WHY `removeViewBox: false`: removing viewBox kills responsive scaling. The default SVGO preset strips it — we override.
WHY `removeDimensions`: width/height on the root SVG conflicts with CSS sizing; preferring viewBox-driven sizing is more flexible.

Inline SVGs in HTML are processed by an in-place text transform (the same rules, applied as a regex/parser pass).

### Step 5. Fonts — subset, woff2-only, font-display: swap

For each web font:

**A. Determine actual usage.**
- Which weights are referenced in CSS (`font-weight: 400`, `500`, `700`)? Drop everything else.
- Which styles (italic vs roman)? Drop unused.
- Which Unicode ranges are actually rendered? For Japanese: the text content from `copy.json` plus a baseline (digits, basic Latin, common punctuation, the 2,000-character JIS Level 1 set as safety margin).

**B. Subset.** The build script uses `pyftsubset` (fonttools) or `glyphhanger`. Example command embedded in script:

```bash
# For Japanese Noto Sans JP — subset to JIS Level 1 + Latin + digits + punctuation
pyftsubset NotoSansJP-Regular.otf \
  --unicodes="U+0020-007E,U+00A0-00FF,U+2000-206F,U+3000-303F,U+3040-309F,U+30A0-30FF,U+FF00-FFEF,U+4E00-9FFF" \
  --flavor=woff2 \
  --output-file=NotoSansJP-Regular-subset.woff2
```

For more aggressive subsetting (production-tuned): pass `--text-file=` with the actual page text concatenated. Drops Japanese fonts from ~5MB to ~150KB.

WHY subset CJK aggressively: a full Noto Sans JP regular is ~4.5MB. The JIS Level 1 + Latin subset above is ~600KB. A page-text-exact subset is ~50–150KB. The latter is the right answer for an LP where the visible characters are known.

**C. woff2 only.** Drop woff, ttf, otf, eot from `<link>` and `@font-face`. WHY: woff2 is supported by all browsers we ship to (>98% global per caniuse). Other formats are dead weight.

**D. `font-display: swap` on every `@font-face`.** Verify; if missing, edit the CSS in place.

**E. Preload the most critical font** (the one used for the LCP H1):

```html
<link rel="preload" href="/assets/fonts/NotoSansJP-Bold-subset.woff2" as="font" type="font/woff2" crossorigin>
```

WHY: critical-font preload shaves the font fetch into the earliest network window, often eliminating the FOUT entirely on fast connections. `crossorigin` is mandatory even for same-origin fonts (browser-spec quirk).

**F. Optional: self-host vs Google Fonts.** If currently using Google Fonts CDN, generate the self-host version and update CSS. WHY: self-hosted = no third-party DNS+TLS = ~200ms faster on cold first paint. Trade-off: cross-site cache benefit is lost (Chrome dropped that benefit in 2020 anyway for privacy reasons, so no cost in modern browsers).

### Step 6. JS / CSS — tree-shake hints, document minification

The actual minification typically happens at the user's build step (Tailwind's `--minify`, Next.js production build). This skill confirms and surfaces gaps:

**A. Confirm Tailwind purge is on.** Open `styles/tailwind.config.js` — `content` array should cover `./index.html` and `./scripts/**/*.js`. If a JSX/TSX path is listed for an HTML build, that's wrong; trim it. WHY: a misconfigured purge ships every Tailwind class (3MB+).

**B. Confirm `npm run build` minifies.** The `package.json` script should include `--minify` for Tailwind. If missing, add.

**C. Tree-shake JS hints.** Identify ES module imports that look unused. Identify default imports that pull whole libraries when a named import would do (`import _ from 'lodash'` vs `import debounce from 'lodash.debounce'`). Log recommendations; don't silently rewrite — that requires testing.

**D. Drop unused `<link>` and `<script>` tags.** If a stylesheet or script is referenced in `<head>` but its file is gone or its global isn't called anywhere, log for user removal.

**E. Compression.** Same as `lighthouse-fixer` — recommend Brotli on hosting.

### Step 7. Emit the optimization build script

Write `lp-workspace/04-implementation/html/scripts/build/optimize-assets.mjs`:

```js
#!/usr/bin/env node
// Auto-generated by asset-optimizer. Run: npm run optimize:assets
import sharp from 'sharp';
import { readdir, mkdir, copyFile, stat } from 'node:fs/promises';
import path from 'node:path';
import { execSync } from 'node:child_process';

const SRC = path.resolve('./assets/images');
const OUT = path.resolve('./assets/images');

const IMAGE_SPEC = {
  'hero.jpg':     { widths: [400, 800, 1600], avifQ: 50, webpQ: 80, jpgQ: 82 },
  'feature-1.png': { widths: [400, 800],      avifQ: 55, webpQ: 82, pngQ: 80 },
  // ...
};

for (const [filename, spec] of Object.entries(IMAGE_SPEC)) {
  const stem = path.parse(filename).name;
  const src = path.join(SRC, filename);
  for (const w of spec.widths) {
    await sharp(src).resize(w).avif({ quality: spec.avifQ }).toFile(path.join(OUT, `${stem}-${w}.avif`));
    await sharp(src).resize(w).webp({ quality: spec.webpQ }).toFile(path.join(OUT, `${stem}-${w}.webp`));
    if (spec.jpgQ) {
      await sharp(src).resize(w).jpeg({ quality: spec.jpgQ, mozjpeg: true, progressive: true }).toFile(path.join(OUT, `${stem}-${w}.jpg`));
    } else if (spec.pngQ) {
      await sharp(src).resize(w).png({ quality: spec.pngQ, compressionLevel: 9 }).toFile(path.join(OUT, `${stem}-${w}.png`));
    }
  }
}

// SVGs
execSync('npx svgo --config scripts/build/svgo.config.mjs --folder assets/svg --recursive', { stdio: 'inherit' });

// Fonts (requires pyftsubset / fonttools installed)
// See scripts/build/subset-fonts.sh
console.log('Run: bash scripts/build/subset-fonts.sh');
```

Add to `package.json`:

```json
"scripts": {
  "optimize:assets": "node scripts/build/optimize-assets.mjs",
  "optimize:svg":    "svgo --config scripts/build/svgo.config.mjs --folder assets/svg --recursive",
  "optimize:fonts":  "bash scripts/build/subset-fonts.sh"
}
```

Add dev deps to `package.json`:

```json
"devDependencies": {
  "sharp": "^0.33.0",
  "svgo": "^3.2.0"
}
```

And write `scripts/build/subset-fonts.sh` as a documented shell script with `pyftsubset` calls.

WHY a script the user runs: real raster encoding needs the native libraries that ship with sharp's prebuilt binaries. The skill emits the deterministic input (which file, what widths, what quality) and the user gets the optimized output by running one command.

### Step 8. Edit HTML/CSS to reference optimized assets

For each image that the build script will produce, edit the HTML to reference the new filenames (the `<picture>` / `srcset` markup from Step 3C). For SVGs, replace external `<img src="*.svg">` with inline `<svg>` if the SVG is small (<2KB and used once) — saves an HTTP request and is post-optimization small enough to inline. For fonts, rewrite `@font-face` to point at the subset woff2 paths.

If `lighthouse-fixer` already wrote the `<picture>` markup with the right filenames, this step is a no-op for images. Verify and log.

### Step 9. Measure and report sizes

For every asset processed, record:
- `original-size` (bytes, on disk now)
- `optimized-size` (predicted — the build script hasn't run yet for raster/font; size estimates for those come from format-quality heuristics. For SVG and HTML-edited files, the size is real and measured.)
- `savings-bytes` and `savings-percent`

After the user runs the build script, the actual numbers can be re-measured by re-running this skill (or a lightweight verification mode). Predicted numbers use these heuristics:
- AVIF Q50: ~25–35% of source JPEG bytes
- WebP Q80: ~50–60% of source JPEG bytes
- MozJPEG Q82: ~80% of standard JPEG bytes
- pngquant + oxipng: ~30–50% of source PNG bytes
- Subset Japanese woff2 (page-text-exact): ~3–5% of full font; (JIS Level 1): ~10–15%

### Step 10. Write `lp-workspace/05-optimization/asset-report.json`

```json
{
  "auditedAt": "2026-05-29T..",
  "implementation": "html",
  "scriptToRun": "cd lp-workspace/04-implementation/html && npm install && npm run optimize:assets && npm run optimize:svg && npm run optimize:fonts",
  "summary": {
    "totalBefore": 6234500,
    "totalAfterPredicted": 982400,
    "savingsBytes": 5252100,
    "savingsPercent": 84.2
  },
  "images": [
    {
      "source": "assets/images/hero.jpg",
      "originalSize": 2400000,
      "renderedDisplaySize": "800x600",
      "variantsEmitted": [
        { "path": "hero-400.avif", "predictedSize": 22000, "format": "avif", "quality": 50 },
        { "path": "hero-800.avif", "predictedSize": 65000, "format": "avif", "quality": 50 },
        { "path": "hero-1600.avif", "predictedSize": 180000, "format": "avif", "quality": 50 },
        { "path": "hero-400.webp", "predictedSize": 35000, "format": "webp", "quality": 80 },
        { "path": "hero-800.webp", "predictedSize": 120000, "format": "webp", "quality": 80 },
        { "path": "hero-1600.webp", "predictedSize": 320000, "format": "webp", "quality": 80 },
        { "path": "hero-800.jpg", "predictedSize": 180000, "format": "jpg", "quality": 82, "purpose": "fallback" }
      ],
      "savingsPercent": 88,
      "notes": "Source was 4000x3000; rendered at 800x600. Largest variant capped at 1600px (2x retina)."
    }
  ],
  "svgs": [
    {
      "source": "assets/svg/logo.svg",
      "originalSize": 8400,
      "optimizedSize": 1200,
      "savingsPercent": 86,
      "actions": ["stripped metadata", "rounded coords to 2dp", "merged identical fills"]
    }
  ],
  "fonts": [
    {
      "source": "assets/fonts/NotoSansJP-Regular.otf",
      "originalSize": 4500000,
      "subsetTo": "U+0020-007E,U+3040-309F,U+30A0-30FF,U+4E00-9FFF + page-text-exact",
      "outputFormat": "woff2",
      "predictedSize": 150000,
      "savingsPercent": 97,
      "weightsKept": ["400", "700"],
      "weightsDropped": ["100", "300", "500", "900"],
      "fontDisplay": "swap",
      "preloaded": true,
      "selfHosted": true
    }
  ],
  "js": [
    {
      "file": "scripts/main.js",
      "note": "Tailwind purge confirmed (./index.html, ./scripts/**/*.js). Minification happens at npm run build. No unused libraries detected."
    }
  ],
  "recommendations": [
    "Run the build script once: npm run optimize:assets && npm run optimize:svg && npm run optimize:fonts",
    "Enable Brotli on the hosting provider (Vercel and Cloudflare Pages enable it by default)",
    "Re-run lighthouse-fixer after the build script to confirm the modern-image-formats audit now passes"
  ]
}
```

### Step 11. Report back

```
アセット最適化準備が完了しました：
予測サイズ削減: [6.2MB] → [0.98MB] (-84%)

内訳:
- 画像: [N] 枚を avif/webp/jpg の <picture> 構造へ。表示サイズに合わせてリサイズ + 複数解像度の srcset。
- SVG: [N] 件を SVGO で最小化 (メタデータ除去 / 座標丸め / 識別子整理)。
- フォント: 日本語フォントをサブセット化 (5MB → 約150KB)。woff2 のみ、font-display:swap、critical 1件を preload。
- JS/CSS: Tailwind purge 確認済 / 最小化は npm run build 側 / 未使用ライブラリ無し。

ビルドスクリプト生成済:
  cd lp-workspace/04-implementation/html
  npm install
  npm run optimize:assets   # sharp で avif/webp/jpg 生成
  npm run optimize:svg      # svgo
  npm run optimize:fonts    # pyftsubset (fonttools 必要)

レポート: lp-workspace/05-optimization/asset-report.json

次のステップ:
1. 上記スクリプトを実行
2. lighthouse-fixer を再実行して modern-image-formats / properly-sized-images 監査の通過を確認
3. Tier 6 SEO へ
```

## Output

**Files modified:**
- `lp-workspace/04-implementation/html/index.html` (or `nextjs/`) — `<picture>` markup, `srcset`, font `@font-face` rewrites, font preload
- `lp-workspace/04-implementation/html/styles/*.css` — `font-display: swap`, subset font paths
- `lp-workspace/04-implementation/html/package.json` — added `optimize:*` scripts and devDeps
- SVG files in place — minified

**Files created:**
- `lp-workspace/04-implementation/html/scripts/build/optimize-assets.mjs` — sharp-based image script
- `lp-workspace/04-implementation/html/scripts/build/svgo.config.mjs` — SVGO config
- `lp-workspace/04-implementation/html/scripts/build/subset-fonts.sh` — pyftsubset script

**File written:** `lp-workspace/05-optimization/asset-report.json` — per-asset original-size / predicted-optimized-size / savings.

## Quality checks

Before declaring done:
- [ ] Every referenced raster image is mapped to a multi-format `<picture>` + responsive `srcset` in the HTML
- [ ] Image variants are capped at 2× declared render width (no 4000px source serving a 400px slot)
- [ ] Quality settings are sensible per use case (AVIF Q50 photo / Q60 graphic; WebP Q80 photo / Q85 graphic)
- [ ] Every SVG is processed: metadata stripped, coords rounded, hidden elements removed, `viewBox` preserved
- [ ] Every web font has `font-display: swap`
- [ ] Web fonts ship as woff2 only; legacy formats removed from `@font-face` and `<link>`
- [ ] Japanese fonts are subset (full Noto Sans JP NEVER ships as a 5MB file)
- [ ] At least one critical font is preloaded with `crossorigin`
- [ ] Unused font weights and styles are dropped
- [ ] `package.json` has `optimize:assets`, `optimize:svg`, `optimize:fonts` scripts; devDeps include `sharp` and `svgo`
- [ ] `scripts/build/optimize-assets.mjs` exists, is valid JS, and references real source files
- [ ] `scripts/build/svgo.config.mjs` preserves `viewBox`
- [ ] `scripts/build/subset-fonts.sh` exists and documents `pyftsubset` requirement
- [ ] Report JSON valid; per-asset before/after numbers (predicted clearly labeled where actual encoding hasn't run)
- [ ] User instructed to run the build script and re-verify
- [ ] `.backup` files exist for every original asset BEFORE optimization runs (so user can revert)

If any check fails, do NOT report success — fix it.

## References

- web.dev / Serve images in modern formats (https://web.dev/uses-webp-images/) — AVIF/WebP rationale
- web.dev / Serve responsive images (https://web.dev/serve-responsive-images/) — `srcset` and `sizes`
- sharp documentation (https://sharp.pixelplumbing.com/) — raster pipeline
- SVGO (https://github.com/svg/svgo) — SVG optimization
- fonttools / pyftsubset (https://fonttools.readthedocs.io/) — font subsetting
- Glyphhanger (https://github.com/zachleat/glyphhanger) — alternative subset tool
- web.dev / Reduce web font size (https://web.dev/reduce-webfont-size/) — subset and woff2 rationale
- `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/workspace-schema.md` — backup and reporting rules
- `skills/lp-coder-html/SKILL.md`, `skills/lp-coder-nextjs/SKILL.md` — upstream implementation
- `skills/performance-optimizer/SKILL.md` — sibling Tier 5; uses some of the same hints
- `skills/lighthouse-fixer/SKILL.md` — sibling Tier 5; expects this skill to fill `<picture>` files
- `skills/image-asset-generator/SKILL.md` — upstream; generates the source raster images that this skill optimizes
- `skills/design-system-builder/SKILL.md` — upstream; defines which font families and weights to keep
