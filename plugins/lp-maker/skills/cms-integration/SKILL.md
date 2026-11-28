---
name: cms-integration
description: >
  This skill should be used when the user wants the landing page's content to be editable without redeploying code — producing a CMS-specific API schema, TypeScript types, fetch/integration code that replaces hardcoded copy with CMS-driven content, a one-shot migration script that uploads the existing copy.json into the CMS, and webhook configuration for ISR rebuild (Next.js) or static-site rebuild trigger. Triggers include "CMS連携", "CMS化", "headless CMS", "ヘッドレスCMS", "microCMS", "Newt", "Contentful", "Sanity", "Strapi", "STUDIO", "WordPress headless", "コンテンツ更新したい", "編集できるようにして", "ノーコードで編集", "make content editable", "wire up CMS", or when the orchestrator (`lp-maker`) reaches Tier 10 Step 2 with a CMS-flagged brief. Make sure to use this skill whenever marketing wants edit autonomy, because shipping an LP without a CMS when one is needed turns every copy tweak into a developer ticket and that bottleneck kills iteration velocity.
---

# cms-integration

This skill makes the LP's content editable by non-developers. The work is not "install a CMS" — it is mapping the LP's actual sections (from `ia.json`) onto CMS content models, generating type-safe fetch code that replaces every hardcoded string with a CMS call, writing a migration script so the FIRST CMS entry already contains the LP's launch copy (not blanks), and configuring the webhook → rebuild loop so an editor's "Publish" button triggers either ISR (Next.js) or a static-site redeploy. Done right, marketing can A/B copy variants weekly without touching code. Done wrong, the CMS becomes a parallel source of truth that drifts from the static fallback and the editor confusion produces "the change isn't showing on prod" support tickets.

## When to use this skill

Run this skill when:
- `lp-workspace/02-strategy/ia.json` and `02-strategy/copy.json` exist
- `lp-workspace/04-implementation/{html|nextjs}/` exists (we need to wire INTO real code)
- User has chosen, or asks for guidance to choose, a CMS
- The orchestrator reaches Tier 10 Step 2 AND `brief.project.cms` is set
- The user says "CMS化", "後から編集できるようにして", "microCMSに繋いで", "make it editable"

Do NOT use this skill when:
- The LP is a one-off campaign with no expected copy changes (CMS adds operational cost; not worth it under ~2 edits/month)
- IA or copy is missing — halt and route to upstream
- The user wants to BUILD a CMS — this skill integrates with existing/SaaS CMSes
- The user wants a database (not a CMS) — that's a database conversation (Firebase, Postgres, etc.)

## Inputs

Required:
1. `lp-workspace/02-strategy/ia.json` — section list with `id`, `type`, fields. WHY: each IA section becomes a CMS model (or a repeating component within one model); the structure must be a faithful mapping or editors will mis-place content.
2. `lp-workspace/02-strategy/copy.json` — current copy keyed by section ID and field. WHY: this is the seed data for the migration script — the CMS launches with the SAME content as the static fallback, eliminating "the new version is blank" launch failures.
3. `lp-workspace/04-implementation/{html|nextjs}/` — the implementation to retrofit. WHY: we generate fetch code that targets the actual file layout; emitting code in a vacuum makes the integration the user's homework.

Optional:
4. `lp-workspace/00-brief.json` — `project.cms` (preferred CMS), `project.deliveryFormat`, `project.language` (for locale config). WHY: branch CMS choice and decide whether to enable i18n in the model schema.
5. `lp-workspace/03-design/image-spec.json` — image slots. WHY: media field definitions need known aspect ratios + alt text expectations.
6. `lp-workspace/02-strategy/objections.json`, `02-strategy/conversion-flow.json` — additional editable blocks (FAQ items, CTA copy variants).

If required inputs are missing, halt.

## Process

### Step 1. Pick the CMS (if not already chosen)

If `brief.project.cms` is unset, present a short menu with explicit reasoning:

```
CMSの候補（あなたの案件には ★ がおすすめ）：

★ microCMS — 日本語UI／月10000APIリクエスト無料／APIキー認証が直感的／非エンジニアでも触りやすい。日本向けLPで marketing が触る前提なら第一候補。
  Newt — microCMS と並ぶ国産。GraphQL/REST 両対応、プレビュー機能が強い。
  Contentful — グローバル定番。多言語・複数環境（dev/staging/prod）が必要なら最強だが料金が早めに上がる。
  Sanity — リアルタイムコラボとプレビュー体験が随一。スキーマがコード（TypeScript）で書ける／GROQ クエリ。
  Strapi — 自前でホストする選択肢。OSS／無料。インフラ運用ができるなら最も柔軟。
  STUDIO — ノーコードLP構築ツール。Code Export してホスティングに上げる運用も可能だが、別物として扱う。
  WordPress（ヘッドレス） — 既に WordPress 資産があるなら REST API / WPGraphQL で繋ぐ。
```

Default heuristic for the recommendation:
- Audience JP + marketing-led edits → microCMS
- Multi-locale + multi-env + budget OK → Contentful
- Engineering-led + schema-as-code preferred → Sanity
- Strict cost / self-host preference → Strapi
- WordPress already exists → WordPress headless

WHY explain reasoning: "we picked microCMS" without a sentence about why becomes a future migration regret. Make the trade-off visible.

### Step 2. Map IA sections → CMS content model

Convert `ia.json.sections[]` into a CMS schema. The structure depends on CMS philosophy:

- **microCMS / Newt / Contentful** — repeated component pattern. ONE "Landing Page" model whose body is a flexible list of "Section" components (hero, features, testimonial-set, pricing, faq, cta-block, footer). Editors pick a component type from a dropdown, fill its fields. WHY this pattern: editors should see a sectioned page, not 20 separate models — preserves the mental model of the LP.
- **Sanity** — same pattern using `array` of `reference` to component schemas defined in TypeScript.
- **Strapi** — Dynamic Zones perform the same role.
- **WordPress** — ACF Flexible Content fields, or Gutenberg blocks.

For each section type in `ia.json`, emit a component schema. Example for hero:

```yaml
component: hero
fields:
  - id: eyebrow
    type: text
    label: アイブロウ
    required: false
    maxLength: 30
  - id: headline
    type: text
    label: H1見出し
    required: true
    maxLength: 80
    validation: "改行は1回まで"
  - id: subhead
    type: textarea
    label: サブ見出し
    required: true
    maxLength: 200
  - id: primaryCtaLabel
    type: text
    label: 主要CTAボタン文言
    required: true
    maxLength: 24
  - id: primaryCtaUrl
    type: text
    label: 主要CTA遷移先
    required: true
  - id: heroImage
    type: media
    label: ヒーロー画像
    required: true
    constraints:
      maxWidth: 2400
      aspectRatio: "3:2"
      altRequired: true
  - id: socialProofLogos
    type: media[]
    label: ロゴ群
    maxItems: 8
```

Repeat for every section type in `ia.json`. WHY field-level constraints (`maxLength`, `aspectRatio`, `altRequired`): the CMS is also the QA gate for editor work. Without `altRequired`, accessibility regresses silently. Without `maxLength`, marketing pastes a 200-character "headline" that breaks the hero layout.

### Step 3. Emit CMS-specific schema files

Generate the actual schema definition in the CMS's native format. Save to `lp-workspace/10-deploy/cms-schema/`.

**For microCMS** — generate a JSON spec the user pastes into the microCMS dashboard ("API スキーマからの作成"). Also generate a `microcms-schema.md` walkthrough since microCMS schema can't be fully imported via API without their Enterprise tier:

```markdown
# microCMS schema setup

1. microCMSで新しいAPI「landing-page」を作成（API型: オブジェクト形式）
2. 以下のフィールドを順に追加：
   - sections: 繰り返しフィールド(カスタム)
     - hero（カスタム）
       - eyebrow: テキスト（30文字以内）
       - headline: テキスト（必須・80文字以内）
       - ...
     - features（カスタム）
       - ...
3. 「コンテンツ作成」→ migration script を実行して初期データを投入
```

**For Sanity** — emit ready-to-paste `schemas/landingPage.ts` and per-component `schemas/sections/hero.ts` etc.:

```ts
// schemas/sections/hero.ts
import { defineType, defineField } from 'sanity'

export const hero = defineType({
  name: 'hero',
  title: 'Hero',
  type: 'object',
  fields: [
    defineField({ name: 'eyebrow', title: 'Eyebrow', type: 'string', validation: r => r.max(30) }),
    defineField({ name: 'headline', title: 'H1 Headline', type: 'string', validation: r => r.required().max(80) }),
    defineField({ name: 'subhead', title: 'Subhead', type: 'text', validation: r => r.required().max(200) }),
    defineField({ name: 'primaryCtaLabel', title: 'Primary CTA Label', type: 'string', validation: r => r.required().max(24) }),
    defineField({ name: 'primaryCtaUrl', title: 'Primary CTA URL', type: 'url', validation: r => r.required() }),
    defineField({
      name: 'heroImage', title: 'Hero Image', type: 'image',
      options: { hotspot: true },
      fields: [defineField({ name: 'alt', type: 'string', validation: r => r.required() })],
    }),
  ],
})
```

**For Contentful** — emit a `contentful-export.json` compatible with `contentful-cli space import` so the user runs `contentful space import --content-file contentful-export.json`.

**For Strapi** — emit `src/components/sections/*.json` + `src/api/landing-page/content-types/landing-page/schema.json`.

**For WordPress (ACF)** — emit an ACF JSON export consumable via "Tools → Import".

### Step 4. Generate TypeScript types

Emit `cms-types.ts` for the implementation directory. Discriminated union by section component type:

```ts
// Auto-generated from CMS schema. Do not edit by hand — re-run cms-integration to regenerate.

export type HeroSection = {
  _type: 'hero'
  eyebrow?: string
  headline: string
  subhead: string
  primaryCtaLabel: string
  primaryCtaUrl: string
  heroImage: { url: string; alt: string; width: number; height: number }
  socialProofLogos?: { url: string; alt: string }[]
}

export type FeaturesSection = { _type: 'features'; title: string; items: FeatureItem[] }
// ... one per section component ...

export type Section = HeroSection | FeaturesSection /* | ... */

export type LandingPage = {
  meta: { title: string; description: string; ogImage?: { url: string } }
  sections: Section[]
}
```

WHY discriminated union: lets the renderer switch on `section._type` exhaustively. TypeScript will error if a new section component is added to the schema but not handled in the renderer — catches drift between CMS and code.

### Step 5. Generate fetch code

Branch by stack:

**For Next.js (App Router)** — emit `lib/cms.ts`:

```ts
// microCMS example — adapt to chosen CMS
import { createClient } from 'microcms-js-sdk'
import type { LandingPage } from './cms-types'

const client = createClient({
  serviceDomain: process.env.MICROCMS_SERVICE_DOMAIN!,
  apiKey: process.env.MICROCMS_API_KEY!,
})

export async function getLandingPage(): Promise<LandingPage> {
  return client.get<LandingPage>({
    endpoint: 'landing-page',
    queries: { fields: 'meta,sections' },
  })
}
```

And in `app/page.tsx`:

```tsx
import { getLandingPage } from '@/lib/cms'
import { Hero, Features, Pricing, FAQ /* ... */ } from '@/components/sections'

export const revalidate = 60 // ISR: rebuild at most every 60s, or via webhook

export default async function Page() {
  const lp = await getLandingPage()
  return (
    <main>
      {lp.sections.map((section, i) => {
        switch (section._type) {
          case 'hero': return <Hero key={i} {...section} />
          case 'features': return <Features key={i} {...section} />
          // ... exhaustive
          default: { const _exhaustive: never = section; return null }
        }
      })}
    </main>
  )
}
```

WHY `revalidate = 60` PLUS webhook (Step 6): the time-based ISR is a safety net for missed webhooks; the webhook gives near-instant publish. Belt + suspenders.

**For static HTML (Eleventy/Astro shim)** — static HTML can't fetch at runtime without breaking caching/SEO. The right pattern is build-time fetch. Offer the user a choice:

- **Astro shim** (recommended) — convert `04-implementation/html/` into an Astro project that fetches CMS data at build, outputs static HTML. Emit `astro.config.mjs`, `src/pages/index.astro` that renders the same sections.
- **Eleventy shim** — Eleventy data files (`_data/landingPage.js`) that fetch from CMS at build.
- **Custom build script** — `build.js` that fetches CMS, runs a Handlebars/Mustache template over `index.html`, writes the output.

Emit only the chosen variant. WHY Astro often: Astro outputs the same shippable static HTML the user already has, supports component islands if interactivity grows, and has first-class integrations for microCMS/Sanity/Contentful.

### Step 6. Webhook → rebuild configuration

For each (CMS, host) pair, emit a webhook setup guide:

| CMS | Host | Webhook target |
|---|---|---|
| microCMS | Vercel | Deploy Hook URL → microCMS の「Webhook」設定で Publish/Unpublish イベントに登録 |
| microCMS | Cloudflare Pages | Deploy webhook URL same |
| Sanity | Vercel | Sanity → API → Webhooks → POST to Vercel Deploy Hook on document.publish |
| Contentful | Vercel | Contentful → Settings → Webhooks → Vercel Deploy Hook |
| Strapi | Any | Strapi → Webhooks → POST to host build hook on entry.publish |

Generate the exact step-by-step in `cms-config.json`. WHY this matters: without the webhook, editors hit "Publish" and nothing visible happens for up to `revalidate` seconds (or never, on pure static). That feedback gap convinces editors the CMS is broken.

### Step 7. Migration script — seed CMS with current copy

Generate a one-shot script `migrate-copy.ts` (or `.mjs`) that reads `copy.json` and PUSHES it into the CMS so the CMS launches non-empty:

```ts
// migrate-copy.ts — run once: `npx tsx migrate-copy.ts`
import fs from 'node:fs'
import { createClient } from 'microcms-js-sdk'

const copy = JSON.parse(fs.readFileSync('lp-workspace/02-strategy/copy.json', 'utf8'))
const ia = JSON.parse(fs.readFileSync('lp-workspace/02-strategy/ia.json', 'utf8'))

const sections = ia.sections.map((s: any) => {
  const c = copy.sections[s.id]?.content || {}
  return { _type: s.type, ...c }
})

const client = createClient({
  serviceDomain: process.env.MICROCMS_SERVICE_DOMAIN!,
  apiKey: process.env.MICROCMS_API_KEY!,
})

await client.create({ endpoint: 'landing-page', content: { meta: copy.meta, sections } })
console.log('Migration complete.')
```

WHY a migration script: editors should never have to retype the launch copy. The CMS opens with content that matches the static fallback exactly.

### Step 8. Document fallback strategy

If CMS fetch fails (network, expired token, CMS outage), the LP must still render. Generate fallback logic:

```ts
export async function getLandingPage(): Promise<LandingPage> {
  try {
    return await client.get<LandingPage>({ endpoint: 'landing-page' })
  } catch (e) {
    console.error('CMS fetch failed, falling back to bundled JSON', e)
    return (await import('@/data/landing-page.fallback.json')).default as LandingPage
  }
}
```

Emit `data/landing-page.fallback.json` populated from `copy.json` + `ia.json`. WHY: at 3am the LP must not 500 because a CMS API key rotated. Static fallback is non-negotiable.

### Step 9. Write `cms-config.json`

Save the integration summary to `lp-workspace/10-deploy/cms-config.json`:

```json
{
  "cms": "microCMS",
  "model": "landing-page",
  "componentSchema": "lp-workspace/10-deploy/cms-schema/microcms-schema.md",
  "envVars": [
    { "name": "MICROCMS_SERVICE_DOMAIN", "scope": "production,preview" },
    { "name": "MICROCMS_API_KEY", "scope": "production,preview", "secret": true }
  ],
  "fetchCode": "lp-workspace/04-implementation/nextjs/lib/cms.ts",
  "fallbackData": "lp-workspace/04-implementation/nextjs/data/landing-page.fallback.json",
  "migrationScript": "lp-workspace/10-deploy/migrate-copy.ts",
  "webhook": {
    "from": "microCMS",
    "to": "Vercel Deploy Hook",
    "trigger": "publish,unpublish",
    "setupUrl": "https://document.microcms.io/manual/webhook"
  },
  "rebuildStrategy": "ISR (revalidate=60) + webhook-triggered redeploy",
  "previewMode": true
}
```

### Step 10. Report back

```
CMS連携の設定が完了しました：
CMS: {cms}
コンテンツモデル: landing-page（{N}コンポーネント）
コード変更: lib/cms.ts + cms-types.ts + app/page.tsx（{stack}）
スタティックフォールバック: data/landing-page.fallback.json
マイグレーション: 10-deploy/migrate-copy.ts
Webhook: {cms} → {host} 再ビルド

次の手順:
1. {cms} ダッシュボードでスキーマを作成（cms-schema/ 参照）
2. 環境変数 {N}件を {host} に設定
3. `npx tsx 10-deploy/migrate-copy.ts` を実行して初期データを投入
4. Webhookを {cms} 側に設定
5. プレビューURLで編集→反映を検証
6. post-launch-monitor で監視を設定
```

## Output

**Files written:**
- `lp-workspace/10-deploy/cms-config.json` — integration summary
- `lp-workspace/10-deploy/cms-schema/` — CMS-native schema (markdown walkthrough or JSON for import)
- `lp-workspace/10-deploy/migrate-copy.ts` — seed-data migration script
- `lp-workspace/04-implementation/{nextjs|html}/lib/cms.ts` (or `src/lib/cms.ts`)
- `lp-workspace/04-implementation/{nextjs|html}/lib/cms-types.ts`
- `lp-workspace/04-implementation/{nextjs|html}/data/landing-page.fallback.json`
- `lp-workspace/04-implementation/{nextjs|html}/app/page.tsx` (Next.js) OR Astro/Eleventy shim files (HTML)

Back up any existing same-named file with `.backup`.

## Quality checks

Before declaring done:
- [ ] CMS choice explicitly justified (audience, edit volume, budget, locale needs)
- [ ] Every IA section maps to a CMS component (no orphan sections)
- [ ] Every component field has `maxLength` / `required` / `altRequired` constraints where applicable
- [ ] TypeScript types are a discriminated union by `_type` (exhaustiveness-checkable)
- [ ] Fetch code includes try/catch + bundled fallback
- [ ] `landing-page.fallback.json` is populated from `copy.json` (not blank)
- [ ] Migration script reads `copy.json` + `ia.json` and writes one CMS entry
- [ ] Webhook setup documents BOTH publish and unpublish triggers
- [ ] ISR `revalidate` set sensibly (60s default) for Next.js
- [ ] Env vars listed with `secret: true` for API keys
- [ ] Preview mode flagged on if CMS supports it (microCMS draft key, Sanity preview, Contentful preview API)
- [ ] If overwriting prior config, `.backup` files exist

If any check fails, do NOT report success.

## References

- `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/workspace-schema.md` — backup and reporting rules
- `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/schemas/ia.schema.json`, `copy.schema.json` — input contracts
- `skills/lp-information-architect/SKILL.md` — upstream; section structure
- `skills/copywriting-generator/SKILL.md` — upstream; seed copy
- `skills/lp-coder-nextjs/SKILL.md` — upstream; Next.js code to wire into
- `skills/lp-coder-html/SKILL.md` — upstream; static HTML to shim with Astro/Eleventy
- `skills/deployment-helper/SKILL.md` — sibling; sets up the host that receives webhooks
- `skills/post-launch-monitor/SKILL.md` — downstream; monitors CMS fetch errors
- microCMS docs: https://document.microcms.io
- Newt docs: https://www.newt.so/docs
- Contentful Content Model docs: https://www.contentful.com/developers/docs/concepts/data-model/
- Sanity schema docs: https://www.sanity.io/docs/schema-types
- Strapi Dynamic Zones: https://docs.strapi.io/dev-docs/api/content-types#dynamic-zones
- Astro + headless CMS: https://docs.astro.build/en/guides/cms/
