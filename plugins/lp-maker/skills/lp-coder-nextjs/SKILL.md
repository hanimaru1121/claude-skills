---
name: lp-coder-nextjs
description: >
  This skill should be used when the user wants the landing page implemented as a Next.js 14+ App Router project — chosen when the LP needs CMS connection, A/B testing infrastructure, server-rendered SEO, edge personalization, ISR for dynamic content, or React-based component reuse with an existing app. It writes a complete Next.js project to `lp-workspace/04-implementation/nextjs/` with `app/page.tsx`, `app/layout.tsx`, per-section `components/`, `styles/globals.css`, `tailwind.config.ts`, and `next.config.js`. Triggers include "Next.jsで作って", "Reactで実装", "Next.js実装", "SSRで欲しい", "CMS連携前提で", "build with Next.js", "React landing page", "App Router で実装", or when `brief.project.deliveryFormat` is `"nextjs"` or `"hybrid"`. Make sure to use this skill INSTEAD of `lp-coder-html` whenever the brief explicitly demands Next.js — otherwise prefer the simpler HTML path.
---

# lp-coder-nextjs

This skill produces a Next.js 14+ App Router project as the implementation deliverable, used in place of `lp-coder-html` for briefs that need dynamic capability: CMS-driven copy, A/B testing branches, server-rendered SEO metadata that varies per request, edge personalization, ISR for time-bound content, or integration into an existing React codebase. The architectural decisions follow the modern Next.js orthodoxy: Server Components by default for free-by-default SSR + zero client JS for static blocks, Client Components only where browser-only APIs are required (forms, animations, intersection observers, prefers-reduced-motion checks), `next/image` for every image (free responsive + lazy + AVIF/WebP + CLS prevention), `next/font` for every font (zero layout shift, no external request), the Metadata API for SEO (replaces ad-hoc `<head>` manipulation), and TypeScript strict everywhere (catches null-deref before runtime, which on a paid traffic LP is the difference between revenue and 404).

This is NOT a port of `lp-coder-html`. The HTML build optimizes for shipping a single static folder; this build optimizes for being a real React application that can be extended.

## When to use this skill

Run this skill when:
- `lp-workspace/00-brief.json.project.deliveryFormat` is `"nextjs"` or `"hybrid"`
- All five required upstream files exist (ia/copy/design-tokens/mockup/interactions)
- The orchestrator (`lp-maker`) reaches Tier 4 Step 1 and routes to Next.js
- The user says "Next.jsで作って" / "build with Next.js" / "Reactで実装" / "CMS連携前提" / "A/Bテストする予定" / "SSRが欲しい"

Do NOT use this skill when:
- `deliveryFormat` is `"static-html"` or unset — route to `lp-coder-html` (default and simpler)
- The user has no CMS / A/B / SSR need and just wants a single page (route to `lp-coder-html`)
- Any required input is missing — halt and route to the owning upstream skill

## Inputs

Required:
1. `lp-workspace/02-strategy/ia.json` — sections to map to components.
2. `lp-workspace/02-strategy/copy.json` — every visible string (becomes typed props or constants).
3. `lp-workspace/03-design/design-tokens.json` — colors/type/spacing/radii/shadows/breakpoints + `tailwindConfig` block. WHY: gets translated to `tailwind.config.ts`.
4. `lp-workspace/03-design/mockup.html` — layout reference.
5. `lp-workspace/03-design/interactions.json` — interactions; complex ones use Framer Motion in Client Components.

Optional (read if present):
6. `lp-workspace/00-brief.json` — `project.language` for `<html lang>`, `project.deliveryFormat`, integration hints.
7. `lp-workspace/03-design/image-spec.json` — image dimensions for `next/image` sizing.
8. `lp-workspace/04-implementation/images/` — real images; if absent, reference filenames.

If any required input is missing, halt with pointers to the owning upstream skill.

## Process

### Step 1. Validate upstream and choose architecture mode

Read all required files. Decide:
- **Pure static Next.js** — every section is a Server Component, no client JS aside from forms/animations. WHY: smallest JS bundle (often under 30KB), best Core Web Vitals.
- **Hybrid** — most sections Server Components, but Hero/Pricing/Form are Client Components for in-view animations or form state.

State the choice and emit it as a comment block at the top of `app/page.tsx`. WHY: future maintainers need to know why a component is `"use client"`.

### Step 2. Scaffold the project tree

Target structure:

```
lp-workspace/04-implementation/nextjs/
├── app/
│   ├── layout.tsx            # root layout with <html lang>, font, metadata defaults
│   ├── page.tsx              # composes sections in IA order
│   ├── globals.css           # @tailwind directives + globals
│   ├── opengraph-image.tsx   # OG generator stub (filled by on-page-seo)
│   └── api/
│       └── lead/route.ts     # placeholder POST endpoint for form-builder
├── components/
│   ├── sections/
│   │   ├── Hero.tsx
│   │   ├── Problem.tsx
│   │   ├── Solution.tsx
│   │   ├── Benefits.tsx
│   │   ├── Features.tsx
│   │   ├── SocialProof.tsx
│   │   ├── CaseStudy.tsx
│   │   ├── Pricing.tsx
│   │   ├── Faq.tsx
│   │   ├── Cta.tsx
│   │   ├── Guarantee.tsx
│   │   └── ... (one file per ia.json section type used)
│   ├── ui/
│   │   ├── Button.tsx
│   │   ├── Container.tsx
│   │   └── SectionHeading.tsx
│   └── interactions/         # Client Component primitives
│       ├── Reveal.tsx        # IntersectionObserver fade-up wrapper
│       └── MobileNav.tsx
├── lib/
│   ├── copy.ts               # imports copy.json as typed constants
│   └── interactions.ts       # types for interaction config
├── public/
│   └── images/               # real or placeholder images
├── tailwind.config.ts
├── postcss.config.js
├── next.config.js
├── tsconfig.json             # strict: true
├── package.json
└── README.md
```

Back up any existing files to `<name>.backup` before overwriting.

### Step 3. `package.json` and `tsconfig.json` — strict mode is non-negotiable

`package.json`:

```json
{
  "name": "lp-nextjs",
  "private": true,
  "scripts": {
    "dev": "next dev",
    "build": "next build",
    "start": "next start",
    "lint": "next lint",
    "typecheck": "tsc --noEmit"
  },
  "dependencies": {
    "next": "^14.2.0",
    "react": "^18.3.0",
    "react-dom": "^18.3.0",
    "framer-motion": "^11.0.0"
  },
  "devDependencies": {
    "@types/node": "^20.0.0",
    "@types/react": "^18.3.0",
    "@types/react-dom": "^18.3.0",
    "typescript": "^5.4.0",
    "tailwindcss": "^3.4.0",
    "postcss": "^8.4.0",
    "autoprefixer": "^10.4.0",
    "eslint": "^8.57.0",
    "eslint-config-next": "^14.2.0"
  }
}
```

`tsconfig.json` with `"strict": true`, `"noUncheckedIndexedAccess": true`, `"noImplicitOverride": true`. WHY strict: paid-traffic LPs CANNOT ship with runtime null errors; strict TS catches the common patterns at compile time.

### Step 4. `tailwind.config.ts` — token injection

Translate `design-tokens.json.tailwindConfig` to TypeScript:

```ts
import type { Config } from 'tailwindcss';

const config: Config = {
  content: ['./app/**/*.{ts,tsx}', './components/**/*.{ts,tsx}'],
  theme: {
    extend: {
      colors: { /* from design-tokens */ },
      fontFamily: { /* from design-tokens */ },
      spacing: { /* from design-tokens */ },
      borderRadius: { /* from design-tokens */ },
      boxShadow: { /* from design-tokens */ },
      screens: { /* from design-tokens */ },
    },
  },
  plugins: [],
};
export default config;
```

### Step 5. `app/layout.tsx` — root layout, fonts, metadata defaults

```tsx
import type { Metadata } from 'next';
import { Noto_Sans_JP, Inter } from 'next/font/google';
import './globals.css';

const notoSansJp = Noto_Sans_JP({ subsets: ['latin'], weight: ['400', '500', '700'], variable: '--font-jp' });
const inter = Inter({ subsets: ['latin'], variable: '--font-en' });

export const metadata: Metadata = {
  title: { default: '...', template: '%s | ...' },
  description: '...',
  openGraph: {
    title: '...',
    description: '...',
    images: ['/opengraph-image'],
    type: 'website',
  },
  twitter: { card: 'summary_large_image' },
  // robots, alternates filled by on-page-seo
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="ja" className={`${notoSansJp.variable} ${inter.variable}`}>
      <body className="bg-neutral-50 text-neutral-900 font-body antialiased">
        <a href="#main" className="sr-only focus:not-sr-only focus:absolute focus:top-2 focus:left-2 bg-primary-600 text-white px-4 py-2 rounded">
          メインコンテンツへスキップ
        </a>
        {children}
      </body>
    </html>
  );
}
```

WHY `next/font`: the font CSS is self-hosted at build time, eliminating the Google Fonts request, the FOUT, and the layout shift. `variable` lets Tailwind reference it as `font-jp` / `font-en`.
WHY Metadata API: SEO meta is colocated with the route and type-checked. `on-page-seo` skill later edits this single object instead of hunting through `<head>`.

### Step 6. `app/page.tsx` — compose sections in IA order

```tsx
import { Hero } from '@/components/sections/Hero';
import { Problem } from '@/components/sections/Problem';
// ...iterate ia.json.sections in order

export default function Page() {
  return (
    <>
      <header>{/* MobileNav (client) + desktop nav */}</header>
      <main id="main">
        <Hero />
        <Problem />
        {/* ...one component per ia.json section in order */}
      </main>
      <footer>{/* legal links, social, copyright */}</footer>
    </>
  );
}
```

WHY one component per section: each section can be (a) reordered without code edit beyond `page.tsx`, (b) lazy-imported if it's heavy, (c) reused on another route. This is the unit of reuse for LP teams that build multiple landing pages.

### Step 7. One component per section type

For each `ia.json.sections[].type`, build a Server Component (default — no `"use client"` directive) that reads its copy from `lib/copy.ts` typed constants and renders semantic HTML:

```tsx
// components/sections/Hero.tsx
import Image from 'next/image';
import { Button } from '@/components/ui/Button';
import { copy } from '@/lib/copy';

export function Hero() {
  return (
    <section id="hero" aria-labelledby="hero-heading" className="py-16 md:py-24 bg-white">
      <div className="max-w-7xl mx-auto px-4 md:px-6 lg:px-8 grid gap-12 md:grid-cols-2 md:items-center">
        <div>
          <h1 id="hero-heading" className="text-4xl md:text-6xl font-bold leading-tight text-neutral-900">
            {copy.hero.headline}
          </h1>
          <p className="mt-6 text-lg md:text-xl text-neutral-600">{copy.hero.subhead}</p>
          <div className="mt-8 flex gap-4">
            <Button href={copy.hero.ctaPrimary.href}>{copy.hero.ctaPrimary.label}</Button>
            {copy.hero.ctaSecondary && (
              <Button href={copy.hero.ctaSecondary.href} variant="ghost">
                {copy.hero.ctaSecondary.label}
              </Button>
            )}
          </div>
        </div>
        <div className="relative aspect-[4/3]">
          <Image
            src="/images/hero.png"
            alt={copy.hero.heroImageAlt}
            fill
            sizes="(min-width: 768px) 50vw, 100vw"
            priority
            className="object-cover rounded-2xl"
          />
        </div>
      </div>
    </section>
  );
}
```

Rules across all section components:
- Server Component by default. Mark `"use client"` only when state, refs, browser APIs, or animation libraries are required.
- `<Image>` from `next/image` for every image. `priority` only for the hero image; everything else lazy by default.
- `<section id>` matches `ia.json.sections[].id`; `aria-labelledby` points to the heading's `id`.
- One `<h1>` total — only Hero has it; everything else is `<h2>` or deeper.
- Buttons: a typed `<Button>` UI component with `variant`, `size`, `href` (renders `<a>`) or `onClick` (renders `<button>`). Never `<div onClick>`.
- Testimonials use `<article>` + `<blockquote>` + `<cite>`.
- FAQ uses native `<details>`/`<summary>` (Server Component-friendly; no client JS needed for accessibility).
- Pull every string from `lib/copy.ts` — never hardcode user-facing text.
- All design-token Tailwind utilities; ZERO `[#xxxxxx]` arbitrary values.

### Step 8. Client components for interaction

For interactions from `interactions.json` that require browser-only APIs, build wrapper Client Components:

```tsx
// components/interactions/Reveal.tsx
'use client';
import { motion, useReducedMotion } from 'framer-motion';
import { ReactNode } from 'react';

export function Reveal({ children, delay = 0 }: { children: ReactNode; delay?: number }) {
  const reduced = useReducedMotion();
  if (reduced) return <>{children}</>;
  return (
    <motion.div
      initial={{ opacity: 0, y: 24 }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true, margin: '-10%' }}
      transition={{ duration: 0.5, delay }}
    >
      {children}
    </motion.div>
  );
}
```

WHY Framer Motion: in React it's the standard for declarative animation that respects React's render model; it auto-respects `prefers-reduced-motion` via the `useReducedMotion` hook. `animation-implementer` may swap to GSAP for specific complex specs.

Compose like: `<Reveal><Card>...</Card></Reveal>`.

### Step 9. Form component — typed, validated, server action ready

```tsx
'use client';
import { useState } from 'react';

export function LeadForm() {
  const [errors, setErrors] = useState<Record<string, string>>({});
  // real-time blur/input validation, honeypot, aria-invalid, aria-describedby
  async function onSubmit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const fd = new FormData(e.currentTarget);
    if (fd.get('website')) return; // honeypot
    const res = await fetch('/api/lead', { method: 'POST', body: fd });
    // handle success/failure
  }
  return <form onSubmit={onSubmit}>{/* labeled fields, errors, submit */}</form>;
}
```

Add `app/api/lead/route.ts` as a stubbed POST handler so submissions don't 404 locally. `form-builder` will harden validation rules, reCAPTCHA, and endpoint logic.

### Step 10. `next.config.js`, `postcss.config.js`, `globals.css`

`next.config.js`:

```js
/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  images: {
    formats: ['image/avif', 'image/webp'],
    // remotePatterns: [] — fill if images come from a CMS
  },
};
module.exports = nextConfig;
```

`globals.css`:

```css
@tailwind base;
@tailwind components;
@tailwind utilities;

@layer base {
  :root { color-scheme: light; }
  html { scroll-behavior: smooth; }
  @media (prefers-reduced-motion: reduce) {
    html { scroll-behavior: auto; }
  }
  body { font-family: var(--font-jp), var(--font-en), system-ui, sans-serif; }
}
```

### Step 11. README — how to dev, build, deploy

```markdown
# {project} LP (Next.js)

## Develop
npm install
npm run dev   # http://localhost:3000

## Build
npm run build
npm start

## Deploy
- Vercel: `vercel deploy --prod`
- Other: standard Next.js standalone output (configure `output: 'standalone'` if needed)

## Architecture
- Server Components by default for zero client JS
- Client Components in `components/interactions/` and any form
- next/image for all images, next/font for fonts
- Metadata API for SEO; opengraph-image.tsx for dynamic OG
```

### Step 12. Report back

```
Next.js LP実装を生成しました：
ディレクトリ: lp-workspace/04-implementation/nextjs/
構成: App Router / TypeScript strict / Tailwind + design tokens / Framer Motion
セクション: [N] 件 各 components/sections/*.tsx として実装
インタラクション: interactions.json の [N] 件 (Server で十分なものは静的、要ブラウザのみ Client)
SEO: Metadata API 配置済み (on-page-seo が後で埋める)
画像: next/image / フォント: next/font

次のステップ:
1. cd lp-workspace/04-implementation/nextjs && npm install && npm run dev
2. responsive-optimizer / a11y-auditor / animation-implementer / form-builder
3. performance-optimizer → seo → llmo → qa → deploy
```

## Output

**Files written** (under `lp-workspace/04-implementation/nextjs/`):
- `app/layout.tsx`, `app/page.tsx`, `app/globals.css`, `app/api/lead/route.ts`
- `components/sections/*.tsx` — one per IA section
- `components/ui/*.tsx`, `components/interactions/*.tsx`
- `lib/copy.ts` — typed re-export of `copy.json`
- `tailwind.config.ts`, `postcss.config.js`, `next.config.js`, `tsconfig.json`, `package.json`
- `public/images/` — real or placeholder
- `README.md`

## Quality checks

Before declaring done:
- [ ] `tsconfig.json` has `"strict": true`
- [ ] `app/layout.tsx` sets `<html lang>` and uses `next/font`
- [ ] `app/page.tsx` composes sections in `ia.json` order
- [ ] Exactly one `<h1>`, located in `<Hero>`; heading hierarchy never skips levels
- [ ] Every `<section>` has `id` matching `ia.json.sections[].id` and `aria-labelledby`
- [ ] Server Components are the default; `"use client"` only where necessary, with a one-line comment explaining why
- [ ] All images use `<Image>` from `next/image` with `alt`, `sizes`, and `priority` only on the hero
- [ ] No arbitrary `[#xxxxxx]` Tailwind values; all utilities map to tokens
- [ ] `tailwind.config.ts` reflects `design-tokens.json`
- [ ] Framer Motion usage wraps the `useReducedMotion` hook (or otherwise respects the media query)
- [ ] Forms have labels, `aria-invalid`/`aria-describedby`, honeypot, and a working `/api/lead` route stub
- [ ] Metadata API populated with sensible defaults (real values filled by `on-page-seo`)
- [ ] `npm run typecheck` and `npm run build` would succeed (verified by static review — no obvious type errors)
- [ ] `README.md` documents dev/build/deploy
- [ ] If overwriting prior implementation, `.backup` files exist

If any check fails, do NOT report success — fix it.

## References

- `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/workspace-schema.md`
- `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/schemas/ia.schema.json`, `copy.schema.json`, `design-tokens.schema.json`
- `skills/lp-coder-html/SKILL.md` — sibling; the simpler default path
- `skills/visual-mockup-designer/SKILL.md` — upstream; layout reference
- `skills/design-system-builder/SKILL.md` — upstream; tokens / Tailwind config
- `skills/copywriting-generator/SKILL.md` — upstream; copy
- `skills/ui-microinteraction-designer/SKILL.md` — upstream; interactions
- `skills/responsive-optimizer/SKILL.md` / `animation-implementer/SKILL.md` / `form-builder/SKILL.md` / `a11y-auditor/SKILL.md` — downstream siblings
- `skills/cms-integration/SKILL.md` — downstream; wires CMS into this Next.js project
