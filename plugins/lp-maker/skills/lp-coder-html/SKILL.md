---
name: lp-coder-html
description: >
  This skill should be used when the user wants to compile the strategy, copy, design tokens, mockup, and interaction specs into a production-ready static HTML + Tailwind landing page. It writes a complete buildable project to `lp-workspace/04-implementation/html/` with `index.html`, `styles/main.css` (compiled Tailwind, NOT the CDN script), `styles/tailwind.config.js`, `scripts/main.js`, and an `assets/` folder. Triggers include "LP HTML作って", "コーディングして", "コーディング", "実装して", "本番コード生成", "static HTMLで作って", "build landing page", "implement LP", "code the LP", "HTML出力", or when the orchestrator (`lp-maker`) reaches Tier 4 Step 1 for a brief whose `project.deliveryFormat` is "static-html". Make sure to use this skill whenever the design phase is complete and the user wants real, shippable code (NOT the mockup, which is a comp). For Next.js delivery use `lp-coder-nextjs` instead.
---

# lp-coder-html

This skill is the workhorse of the implementation tier. It takes everything decided upstream — the strategic narrative, the section structure, every word of copy, the design tokens, the visual mockup, and the interaction specs — and emits a complete, production-grade, self-contained static HTML site. Unlike the mockup (CDN Tailwind, decorative, single file, comp-level), this output is shippable: compiled Tailwind, semantic HTML5, mobile-first responsive, accessible by default, with all interactions wired in vanilla JavaScript, image lazy-loading, critical CSS inlined, and zero console errors. For most briefs this is the final code deliverable — only briefs that explicitly demand CMS, A/B testing, or server-rendered SEO route to `lp-coder-nextjs`.

The work here is NOT cosmetic translation. Mockup-to-production is where amateur LPs collapse: arbitrary `[#xxxxxx]` colors leak in, divs masquerade as buttons, the H1 gets duplicated, `<img>` tags ship without `alt`, scroll handlers thrash the main thread, and forms submit nothing. This skill prevents every one of those failures by reading from structured inputs (not eyeballing the mockup) and verifying against an explicit quality checklist before reporting done.

## When to use this skill

Run this skill when:
- `lp-workspace/02-strategy/ia.json`, `02-strategy/copy.json`, `03-design/design-tokens.json`, `03-design/mockup.html`, `03-design/interactions.json` ALL exist
- `lp-workspace/00-brief.json.project.deliveryFormat` is `"static-html"`, `"html"`, or unset (default)
- The orchestrator (`lp-maker`) reaches Tier 4 Step 1
- The user says "コーディングして" / "LPを実装して" / "本番コード生成" / "build the LP" / "implement the LP" / "ship-ready HTML"
- The mockup was reviewed and the user wants the real build

Do NOT use this skill when:
- Any required input is missing — halt and route to the owning upstream skill
- `deliveryFormat` is `"nextjs"` or `"hybrid"` — route to `lp-coder-nextjs`
- The user only wants a visual comp (route to `visual-mockup-designer`)
- The user wants to fix one bug in already-shipped code — edit the file directly

## Inputs

Required:
1. `lp-workspace/02-strategy/ia.json` — section list, IDs, order, types. WHY: every section in IA must appear as a `<section id="...">` in the same order; downstream SEO and analytics skills join on IDs.
2. `lp-workspace/02-strategy/copy.json` — every visible word. WHY: copy is the LP from the visitor's perspective; the mockup may have shortened or paraphrased — always use `copy.json` as the source of truth.
3. `lp-workspace/03-design/design-tokens.json` — colors, type, spacing, radii, shadows, breakpoints, `tailwindConfig`. WHY: the tailwind config goes verbatim into `styles/tailwind.config.js`; every utility class on the page expresses these tokens.
4. `lp-workspace/03-design/mockup.html` — structural reference. WHY: the mockup is the visual ground truth for layout; the production build must match its component composition, not invent a new one.
5. `lp-workspace/03-design/interactions.json` — animation and interaction specs. WHY: each spec becomes a vanilla JS implementation; ignoring the spec means the LP feels static and dead even if it looks good.

Optional (read if present):
6. `lp-workspace/00-brief.json` — `project.language` for `<html lang>`, `business.productOrService` for fallback title, `project.deliveryFormat` for branching.
7. `lp-workspace/03-design/image-spec.json` — image filenames, dimensions, alt text. WHY: lets `<img>` tags ship with correct `width`/`height` (prevents CLS) and meaningful `alt`.
8. `lp-workspace/04-implementation/images/` — actual generated images, if `image-asset-generator` already ran. WHY: if real images exist, reference them; otherwise reference planned filenames so a later asset swap works.

If any required input is missing, halt:

```
LP実装には以下が必要です：
- lp-workspace/02-strategy/ia.json [✓ or 不足 → lp-information-architect]
- lp-workspace/02-strategy/copy.json [✓ or 不足 → copywriting-generator]
- lp-workspace/03-design/design-tokens.json [✓ or 不足 → design-system-builder]
- lp-workspace/03-design/mockup.html [✓ or 不足 → visual-mockup-designer]
- lp-workspace/03-design/interactions.json [✓ or 不足 → ui-microinteraction-designer]
```

## Process

### Step 1. Validate upstream and load all inputs

Read all five required JSONs/HTML. Confirm:
- `ia.json.sections` is non-empty and every section has `id`, `type`, `order`.
- `copy.json.sections` covers every IA section ID (warn on orphans before continuing).
- `design-tokens.json` has `color.primary` (full scale), `typography.fontFamily`, `spacing`, and a `tailwindConfig` block.
- `mockup.html` parses (well-formed).
- `interactions.json` lists interactions with `id`, `target`, `type`, `library`, and motion params.

WHY validate before generating: an invalid input now means broken code later — much cheaper to halt and ask than to ship a half-correct build.

### Step 2. Plan the output directory

Target structure:

```
lp-workspace/04-implementation/html/
├── index.html                # semantic, accessible, mobile-first
├── styles/
│   ├── tailwind.config.js    # tokens injected verbatim from design-tokens
│   └── main.css              # compiled Tailwind output + custom rules
├── scripts/
│   └── main.js               # vanilla JS for every interaction
├── assets/
│   ├── images/               # symlink or copies from 04-implementation/images
│   └── fonts/                # local font files if self-hosted (else Google Fonts link)
├── package.json              # dev deps: tailwindcss, postcss, autoprefixer; build script
├── postcss.config.js
└── README.md                 # how to run/build (dev: `npm install && npm run build`)
```

If `lp-workspace/04-implementation/html/` already exists, copy each existing file to `<name>.backup` before overwriting. WHY: workspace convention guarantees the user can revert.

### Step 3. Write `styles/tailwind.config.js` from design tokens

Open `design-tokens.json` → take the `tailwindConfig` field if present and write it verbatim to `styles/tailwind.config.js`, prepending the `content` paths:

```js
/** @type {import('tailwindcss').Config} */
module.exports = {
  content: ['./index.html', './scripts/**/*.js'],
  theme: {
    extend: {
      // ...verbatim from design-tokens.tailwindConfig.theme.extend...
    },
  },
  plugins: [],
};
```

If `tailwindConfig` is not embedded in the tokens file, build the `extend` block manually from the raw token fields (colors, fontFamily, fontSize, spacing, borderRadius, boxShadow, screens).

WHY compiled Tailwind, not CDN: CDN Tailwind ships ~3MB of unused CSS and forks every visitor's first-paint into a runtime evaluation. Compiled Tailwind purges unused classes and ships ~10–30KB. CDN is fine for mockups; production never.

### Step 4. Write the semantic HTML5 skeleton (`index.html`)

Structure:

```html
<!doctype html>
<html lang="{brief.project.language || 'ja'}">
  <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>{copy.meta.title || business.productOrService}</title>
    <meta name="description" content="{copy.meta.description || '(filled by on-page-seo)'}">

    <!-- Open Graph / Twitter — placeholders for on-page-seo to fill -->
    <meta property="og:title" content="{copy.meta.title}">
    <meta property="og:description" content="{copy.meta.description}">
    <meta property="og:image" content="/assets/images/og-image.png">
    <meta property="og:type" content="website">
    <meta name="twitter:card" content="summary_large_image">

    <!-- Preconnect / fonts -->
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@400;500;700&display=swap" rel="stylesheet">

    <!-- Critical CSS inlined (above-the-fold rules only — see Step 6) -->
    <style>/* critical CSS injected here */</style>

    <!-- Full stylesheet, deferred -->
    <link rel="preload" href="/styles/main.css" as="style" onload="this.onload=null;this.rel='stylesheet'">
    <noscript><link rel="stylesheet" href="/styles/main.css"></noscript>
  </head>
  <body class="bg-neutral-50 text-neutral-900 font-body">
    <a href="#main" class="sr-only focus:not-sr-only focus:absolute focus:top-2 focus:left-2 bg-primary-600 text-white px-4 py-2 rounded">メインコンテンツへスキップ</a>

    <header>...</header>
    <main id="main">
      <section id="hero">...</section>
      <!-- iterate ia.json.sections in order -->
    </main>
    <footer>...</footer>

    <script src="/scripts/main.js" defer></script>
  </body>
</html>
```

Rules:
- ONE `<h1>` total, inside the Hero section. WHY: multiple H1s confuse screen readers and Google's heading hierarchy.
- Landmarks: `<header>`, `<nav>`, `<main>`, one or more `<section>` (each with `aria-labelledby` pointing at its heading id), `<footer>`. WHY: screen-reader users navigate by landmarks; without them the page is a wall.
- Every section heading is `<h2>`; subsections use `<h3>`. Never skip a level.
- Use `<article>` for testimonials and case study cards. WHY: screen readers can navigate articles AND Google treats `<article>` as semantically standalone content that may be indexed independently.
- Use `<button>` for actions (open menu, toggle FAQ, submit form). Use `<a>` only for navigation. NEVER style a `<div>` as a button.
- FAQ items: native `<details>`/`<summary>` (accessible by default, works without JS).
- All images: `<img>` with `width`, `height`, `alt`, `loading="lazy"` below the fold, `loading="eager" fetchpriority="high"` for the hero image. `srcset` and `sizes` for responsive. WHY: width/height prevents CLS; lazy below-fold defers ~70% of image bytes; `fetchpriority="high"` on hero shaves LCP.
- Skip link to `#main` for keyboard users.
- `lang="ja"` for Japanese (or appropriate ISO code).

### Step 5. Render each section from IA order, with copy from copy.json

For each `ia.json.sections[]` in order, emit a `<section id="{id}" aria-labelledby="{id}-heading">`. Inside, pull every text fragment from `copy.json.sections[id].content` — never paraphrase, never invent.

Apply Tailwind utility classes per section type, matching the layouts from `mockup.html` but tightening for production:
- Mobile-first ordering: base classes target the smallest viewport; `md:`/`lg:`/`xl:` prefixes add desktop refinements.
- Vertical spacing: `py-16 md:py-24` on each section.
- Use the design-token scales: `bg-primary-50`, `text-neutral-900`, `rounded-lg`, etc. NEVER ship `bg-[#xxxxxx]` or `text-[14px]` arbitrary values.
- Two-tone background alternation (white / neutral-50) for visual rhythm.
- Container: `max-w-7xl mx-auto px-4 md:px-6 lg:px-8`.

Section-by-section essentials (Hero/Pricing/Testimonials etc. follow the same layout intent as the mockup; this skill upgrades them to production):
- **Hero** — H1 (`text-4xl md:text-6xl font-bold leading-tight`), subhead, primary CTA `<button>` or `<a>` with `bg-primary-600 hover:bg-primary-700 focus-visible:ring-2 focus-visible:ring-primary-300`. Hero image with `fetchpriority="high"` and `width`/`height`.
- **Social proof / testimonials** — `<article>` wrappers; quotes in `<blockquote>` with `<cite>` for attribution. WHY: blockquote+cite gives screen readers and crawlers explicit attribution semantics.
- **FAQ** — `<details>` per item with rotation animation on `[open]` chevron via Tailwind's `group` + `group-open:rotate-180`.
- **CTA blocks** — focusable button with descriptive label, never "Click here" (`Click here` violates WCAG 2.4.4: link purpose).
- **Footer** — landmarks for legal links, contact, social. Reserve a stable `<div id="legal-disclosure">` for `legal-compliance-checker` to populate 特商法表記.

WHY pull from `copy.json` not `mockup.html`: the mockup is a comp; copy may have been edited after the mockup was generated. The JSON is the source of truth.

### Step 6. Inline critical CSS, defer the rest

Inline only the above-the-fold rules needed before the main stylesheet loads:
- `:root` font-family + base size
- `body` background + text color
- Header + Hero layout (display, flex/grid, basic spacing)
- Hero typography (h1 size, weight, line-height)
- Primary CTA button base styles

Keep critical CSS under ~10KB. WHY: more than ~14KB defeats TCP slow-start advantage. The rest of the stylesheet loads via `<link rel="preload" ... onload>` so it doesn't block first paint.

### Step 7. Implement `scripts/main.js` — wire every interaction

Read `interactions.json`. For each interaction spec, implement in vanilla JS (no jQuery). Common patterns:

```js
// Mobile menu toggle
const menuButton = document.querySelector('[data-menu-toggle]');
const menu = document.querySelector('[data-menu]');
menuButton?.addEventListener('click', () => {
  const open = menu.classList.toggle('hidden') === false;
  menuButton.setAttribute('aria-expanded', String(open));
});

// IntersectionObserver-based scroll reveal (respects prefers-reduced-motion)
const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
if (!reduced) {
  const io = new IntersectionObserver((entries) => {
    for (const e of entries) {
      if (e.isIntersecting) {
        e.target.classList.add('in-view');
        io.unobserve(e.target);
      }
    }
  }, { rootMargin: '0px 0px -10% 0px' });
  document.querySelectorAll('[data-reveal]').forEach((el) => io.observe(el));
}

// Smooth scroll for anchor links
document.querySelectorAll('a[href^="#"]').forEach((a) => {
  a.addEventListener('click', (e) => {
    const id = a.getAttribute('href');
    if (id?.length > 1) {
      e.preventDefault();
      document.querySelector(id)?.scrollIntoView({ behavior: reduced ? 'auto' : 'smooth' });
    }
  });
});
```

Rules:
- Use `IntersectionObserver` for scroll-triggered effects — NEVER `scroll` event listeners (jank). 
- Respect `prefers-reduced-motion` everywhere — branch and use instant transitions if reduced.
- Animate `transform` and `opacity` only. NEVER `width/height/top/left` — those trigger layout/paint.
- Use `requestAnimationFrame` for any per-frame animation; never `setInterval` for animation.
- Add `aria-expanded`, `aria-controls`, `aria-hidden` correctly on toggles.
- Defer the script (`<script defer>` already in HTML), and wrap in an IIFE or use modules.
- ZERO console errors and zero unhandled promise rejections.

`animation-implementer` may later swap simple JS for GSAP/AOS where the spec calls for it; this skill ships a working baseline.

### Step 8. Forms — minimal client-side validation baseline

If any IA section is `form`, `pricing-with-form`, or `lead-capture`, emit a working `<form>` with:
- Each input wrapped in `<label>` (visible) with `for`/`id` association
- `required`, `type="email"`, `inputmode`, `autocomplete` attributes
- `aria-invalid="false"` initially; flip to `true` on validation failure
- `aria-describedby` linking to an error `<p id="...-error" class="hidden text-danger-600 text-sm">`
- Inline validation on `blur` and `input` (debounced), NOT just on submit
- Honeypot field (visually hidden via `sr-only`)
- Submit handler that POSTs to a configurable endpoint (placeholder: `data-endpoint="/api/lead"`); `form-builder` skill will harden this further

WHY ship baseline now: even the minimal form must be working code so the user can test the page end-to-end without waiting for `form-builder`. `form-builder` upgrades it; this skill ensures it doesn't ship broken.

### Step 9. Build setup — `package.json` and Tailwind compile

Emit `package.json`:

```json
{
  "name": "lp-html",
  "private": true,
  "scripts": {
    "build": "tailwindcss -i ./styles/input.css -o ./styles/main.css --minify",
    "dev": "tailwindcss -i ./styles/input.css -o ./styles/main.css --watch"
  },
  "devDependencies": {
    "tailwindcss": "^3.4.0",
    "postcss": "^8.4.0",
    "autoprefixer": "^10.4.0"
  }
}
```

Emit `styles/input.css`:

```css
@tailwind base;
@tailwind components;
@tailwind utilities;

/* Custom rules that Tailwind can't express */
@layer base {
  html { scroll-behavior: smooth; }
  @media (prefers-reduced-motion: reduce) {
    html { scroll-behavior: auto; }
    *, *::before, *::after { animation-duration: 0.01ms !important; transition-duration: 0.01ms !important; }
  }
}

@layer utilities {
  .in-view { @apply opacity-100 translate-y-0; }
}
```

Run the compile (the user will run `npm install && npm run build` per the README). The skill itself only needs to write the source files; document the build commands in `README.md`.

### Step 10. Assets — link planned images, copy real ones if available

If `lp-workspace/04-implementation/images/` exists and has files, reference those by path (`/assets/images/{filename}`) and either copy or symlink them into `04-implementation/html/assets/images/`. If they don't yet exist, reference the filenames from `image-spec.json` so a later run of `image-asset-generator` slots them in.

### Step 11. README.md — how to build and deploy

Emit a short README inside `04-implementation/html/`:

```markdown
# {project name} LP

## Develop
```
npm install
npm run dev    # watches Tailwind input.css → main.css
```
Open `index.html` in your browser (or serve via `npx serve .` for proper relative paths).

## Build for production
```
npm run build
```
Output: `styles/main.css` (minified). Deploy `index.html`, `styles/`, `scripts/`, `assets/` as static files to Vercel / Cloudflare Pages / GitHub Pages / S3.

## What's where
- `index.html` — single page with all sections
- `styles/tailwind.config.js` — design tokens mapped to utility classes
- `scripts/main.js` — interactions (menu, scroll reveal, smooth scroll, FAQ, form)
- `assets/images/` — referenced images (some may be placeholders until image-asset-generator runs)
```

### Step 12. Report back

```
LP実装を生成しました：
ディレクトリ: lp-workspace/04-implementation/html/
ファイル数: index.html / styles/{tailwind.config.js, input.css} / scripts/main.js / package.json / README.md
セクション: [N] 件すべて IA順で実装
インタラクション: interactions.json の [N] 件すべて vanilla JS で結線
アクセシビリティ: skip link / semantic landmarks / ARIA / alt text すべて配置
パフォーマンス: critical CSS inline / lazy-loaded below-fold images / deferred JS

次のステップ:
1. cd lp-workspace/04-implementation/html && npm install && npm run build
2. responsive-optimizer / a11y-auditor / animation-implementer / form-builder で品質を引き上げ
3. performance-optimizer → seo → llmo → qa → deploy
```

## Output

**Files written** (under `lp-workspace/04-implementation/html/`):
- `index.html` — semantic HTML5, mobile-first, full sections from IA in `copy.json` voice
- `styles/tailwind.config.js` — design tokens injected verbatim
- `styles/input.css` — Tailwind directives + custom rules
- `styles/main.css` — compiled output (after `npm run build`)
- `scripts/main.js` — vanilla JS for every interaction
- `assets/images/` — real or placeholder images
- `package.json`, `postcss.config.js`
- `README.md`

## Quality checks

Before declaring done:
- [ ] `index.html` parses as valid HTML5 (no unclosed tags, proper nesting)
- [ ] Exactly one `<h1>`, located inside `#hero`
- [ ] Heading levels never skip (h1 → h2 → h3, never h1 → h3)
- [ ] `<html lang="ja">` (or matching `brief.project.language`)
- [ ] `<meta name="viewport">` present and correct
- [ ] Landmarks present: `<header>`, `<nav>`, `<main>`, `<footer>`; every `<section>` has `aria-labelledby`
- [ ] Skip-to-main link is the first focusable element
- [ ] No `<div>` styled as a button — all actions are `<button>` or `<a>`
- [ ] All images have `width`, `height`, `alt`; below-the-fold images have `loading="lazy"`; hero has `fetchpriority="high"`
- [ ] No arbitrary `[#xxxxxx]` or `[12px]` Tailwind values — every utility maps to a design token
- [ ] `styles/tailwind.config.js` reflects `design-tokens.json` (colors, fontFamily, spacing, radii, shadows, screens)
- [ ] `scripts/main.js` respects `prefers-reduced-motion` (verified by branch present)
- [ ] All interactions animate `transform`/`opacity` only — no layout-property animations
- [ ] FAQ uses native `<details>`/`<summary>`
- [ ] Forms have associated `<label>`, `aria-invalid`, `aria-describedby`, honeypot, and a real submit handler
- [ ] OG/Twitter meta placeholders present (to be filled by `on-page-seo`)
- [ ] `README.md` documents `npm install && npm run build`
- [ ] No `console.log` left in `scripts/main.js`; no `TODO` left in `index.html`
- [ ] If overwriting prior implementation, `.backup` files exist

If any check fails, do NOT report success — fix it.

## References

- `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/workspace-schema.md` — backup and reporting rules
- `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/schemas/ia.schema.json`, `copy.schema.json`, `design-tokens.schema.json` — input contracts
- `skills/visual-mockup-designer/SKILL.md` — upstream; the layout reference
- `skills/design-system-builder/SKILL.md` — upstream; provides the Tailwind config
- `skills/copywriting-generator/SKILL.md` — upstream; source of every visible word
- `skills/ui-microinteraction-designer/SKILL.md` — upstream; interaction specs
- `skills/image-asset-generator/SKILL.md` — sibling; provides real image assets
- `skills/responsive-optimizer/SKILL.md` — downstream; audits and fixes responsive issues
- `skills/animation-implementer/SKILL.md` — downstream; upgrades animations with libraries where specified
- `skills/form-builder/SKILL.md` — downstream; hardens forms (validation, spam protection, endpoints)
- `skills/a11y-auditor/SKILL.md` — downstream; WCAG 2.1 AA pass
- `skills/performance-optimizer/SKILL.md` — downstream; Core Web Vitals
- `skills/on-page-seo/SKILL.md` — downstream; fills OG/Twitter/meta
- `skills/lp-coder-nextjs/SKILL.md` — alternative delivery path for dynamic/SSR briefs
