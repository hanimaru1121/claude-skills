---
name: conversion-tracking-setup
description: >
  This skill should be used when the user wants to wire conversion events into the analytics installed on a landing page — "コンバージョン計測", "CV計測", "GA4イベント設定", "conversion tracking", "event tracking", "data layer", "dataLayer push", "Meta Pixel events", "LinkedIn conversion", "TikTok pixel events", "Conversion API", "CAPI", "UTM persistence", "scroll depth tracking", "engaged time", "Clarity custom tags", "purchase event", "form submission event". It reads `02-strategy/strategy.json` to learn what counts as a CV, and writes both an event specification JSON and the actual JavaScript module that fires the events. Make sure to use this skill whenever `analytics-installer` has just run, whenever the user says "CVが計測されてない" / "events aren't firing", or whenever the orchestrator reaches Tier 8 Step 2 — because analytics installed without events is just a page-view counter.
---

# conversion-tracking-setup

This skill turns the strategic CV definition into actual firing events. `analytics-installer` puts the page-view tracking in place; this skill instruments every conversion, micro-conversion, and engagement signal the strategy named. Without this, GA4 reports "1,000 sessions" with no idea which sessions converted; with this, you can see CVR by source, by device, by UTM combination, and feed real conversions back to Meta/Google/LinkedIn so their bidding actually optimizes for revenue rather than clicks.

## When to use this skill

Run this skill when:
- `lp-workspace/02-strategy/strategy.json` exists (so we know what a CV is)
- `lp-workspace/08-cro/analytics-tags.html` exists (so we know what analytics stack to target)
- `lp-workspace/08-cro/cv-events.json` does NOT exist yet (or needs revision)
- The orchestrator reaches Tier 8 Step 2
- The user says "CVイベント実装", "data layer設定", "Pixel購入イベント", "UTMをfunnel全体で残したい", "scroll trackingを入れて"

Do NOT use this skill when:
- `strategy.json` is missing — halt and route to `lp-strategy-planner`
- `analytics-tags.html` is missing — halt and route to `analytics-installer`
- The user only wants analytics installation (use `analytics-installer`)
- The user wants to test multiple variants (use `ab-test-planner`)

## Inputs

Required:
1. `lp-workspace/02-strategy/strategy.json` — pulls `targetCV.primary`, `targetCV.primaryDefinition`, `targetCV.secondary[]`, `targetCV.microCV[]`. WHY: this is the contract the events must implement.
2. `lp-workspace/08-cro/analytics-tags.html` AND `lp-workspace/08-cro/analytics-install-report.json` — pulls list of installed tools. WHY: only fire events for tools actually on the page.
3. `lp-workspace/04-implementation/html/index.html` OR `04-implementation/nextjs/` — the DOM you will instrument.

Optional:
- `lp-workspace/02-strategy/conversion-flow.json` — pulls primary/secondary/micro CTA `sectionId` and `formId`. WHY: every CTA defined there becomes an event target here; alignment is mandatory.
- `lp-workspace/00-brief.json` — pulls `business.priceModel.value` for revenue parameters, `constraints.regulatoryDomain` for what PII you may NOT send to ad platforms.

If any required input is missing, halt with a clear message naming the missing file and the upstream skill.

## Process

### Step 1. Read inputs and map the CV catalog

Read all inputs. Build a single internal list of every event to fire:

| Source | Event | Type |
|---|---|---|
| `strategy.targetCV.primary` | 1 event | primary conversion |
| `strategy.targetCV.secondary[]` | N events | secondary conversions |
| `strategy.targetCV.microCV[]` | N events | micro-conversions |
| Standard LP signals | scroll depth, engaged time, video play | engagement |
| `conversion-flow.json` CTAs | every primary/secondary button click | interaction |

WHY a single catalog: one source of truth means one place to update naming or parameters. Drifting event names between GA4 and Meta is the #1 reason marketing dashboards disagree.

### Step 2. Decide event naming convention

Use snake_case with GA4's recommended event names where they exist (e.g. `generate_lead`, `sign_up`, `purchase`, `view_item`, `begin_checkout`). For everything else use snake_case verb_noun (e.g. `download_whitepaper`, `play_demo_video`, `submit_diagnostic`).

WHY GA4 recommended names: GA4 builds automatic reports (Monetization, Conversions) for recommended events. Custom names work but skip those reports.

Mirror the same name across GA4, GTM dataLayer, and (where applicable) Meta/LinkedIn/TikTok — even though each platform has its own canonical name, keeping the dataLayer push name aligned makes debugging trivial.

### Step 3. Specify every event in `cv-events.json`

For each event, write a complete spec:

```json
{
  "name": "generate_lead",
  "intent": "primary CV — 資料請求フォーム送信完了",
  "trigger": {
    "type": "form_submit",
    "selector": "#primary-contact-form",
    "successCondition": "POST /api/contact 200 AND /thanks page reached"
  },
  "parameters": {
    "value": 5000,
    "currency": "JPY",
    "lead_type": "whitepaper",
    "form_id": "primary-contact"
  },
  "platforms": {
    "ga4": {
      "send": true,
      "method": "gtag('event', 'generate_lead', {...})",
      "markAsConversion": true
    },
    "gtm": {
      "send": true,
      "dataLayerEvent": "lead_submitted"
    },
    "meta": {
      "send": true,
      "standardEvent": "Lead",
      "capi": true,
      "capiHashedParams": ["em", "ph"]
    },
    "linkedin": {
      "send": false
    },
    "clarity": {
      "send": true,
      "method": "clarity('set', 'cv', 'lead')"
    }
  }
}
```

WHY include the trigger selector and success condition: ambiguity here causes the most common conversion-tracking bug — the event fires on click instead of after the form actually succeeded, double-counting failed submissions and inflating CVR by 10–30%.

WHY include `markAsConversion: true`: in GA4, events do nothing in the Conversions report until you flag them as conversions in Admin → Events → "Mark as conversion". The report flags which events need this manual step.

### Step 4. Wire UTM persistence

UTMs land on the entry page in `?utm_source=...`. If the user navigates to /thanks via a multi-step funnel, the URL params are GONE — and so is the source attribution. Implement UTM persistence:

- On page load: parse `utm_source`, `utm_medium`, `utm_campaign`, `utm_term`, `utm_content`, plus `gclid` (Google ads), `fbclid` (Meta ads), `msclkid` (Bing), `li_fat_id` (LinkedIn), `ttclid` (TikTok)
- Store in `sessionStorage` (or `localStorage` for cross-session attribution with last-touch logic)
- On every conversion event, attach the stored UTMs as event parameters
- First-touch attribution: only write to storage if no value exists; never overwrite
- Last-touch attribution: always overwrite — pick one and document the choice

WHY this matters more than people realize: without persistence, all conversions on /thanks appear as `source: direct` because /thanks has no UTM in its URL. Marketing then concludes "ads don't work" when they actually do.

### Step 5. Implement scroll depth tracking

Fire `scroll_depth` events at 25 / 50 / 75 / 100 % milestones. Use a debounced scroll listener with a `Set` of fired milestones to ensure each fires exactly once per session.

WHY these specific thresholds: 25/50/75/100 is the GA4 enhanced-measurement default — using the same thresholds means data is comparable across LPs and to GA4's built-in benchmarks.

If GA4 enhanced measurement is ON, GA4 already fires these — in that case, the report should note "scroll_depth handled by GA4 enhanced measurement, skipping manual implementation" rather than double-firing.

### Step 6. Implement engaged time and interaction signals

GA4's `engagement_time_msec` is automatic but blunt. Add finer-grained signals:

- **engaged_time_buckets** — fire `engaged_30s`, `engaged_60s`, `engaged_180s` events for users who pass those thresholds with the tab focused. Use `visibilitychange` to pause/resume the timer.
- **video_engagement** — `video_start`, `video_25/50/75/100`, `video_complete` if the LP has video. Use the YouTube iframe API or HTML5 `<video>` events.
- **section_view** — `section_view` event when each major IA section enters viewport (IntersectionObserver, threshold 50% for 1+ second). Sends `section_id` from `ia.json`.

WHY engaged_time beats raw time-on-page: a user who opens the tab and walks away skews time metrics. Engaged time only counts when the tab is foregrounded and the user is active.

WHY section_view is high-value: lets you build funnel charts in GA4 without server-side analysis — "% who reached pricing section → % who clicked CTA".

### Step 7. Implement dead clicks and rage clicks (where Clarity isn't enough)

Clarity automatically detects dead clicks (clicks on non-interactive elements) and rage clicks (rapid repeat clicks on the same area). If Clarity is installed (per `analytics-install-report.json`), do NOT re-implement these — note the dependency.

If Clarity is NOT installed (Hotjar-only or Plausible-only setup), implement minimal detection:

- **dead_click** — click handler at document level; if `event.target` matches no interactive selector (`a`, `button`, `[role=button]`, form controls) AND no handler fires within 300ms, send `dead_click` with target text.
- **rage_click** — 3+ clicks within 500ms on overlapping coords → `rage_click` event.

WHY these matter: dead clicks reveal misleading UI (a heading that looks like a button isn't). Rage clicks reveal broken UI. Both inform the iteration roadmap that `iteration-planner` reads later.

### Step 8. Configure Microsoft Clarity custom tags

If Clarity is installed, set custom tags on every session for later filtering:

```js
clarity('set', 'plan', persona_plan);
clarity('set', 'utm_source', stored_utm_source);
clarity('set', 'cv_status', 'converted' | 'engaged' | 'bounced');
clarity('identify', userIdHash); // only if logged-in user — hashed, never raw
```

WHY: Clarity's filtering is more useful than its volume. Being able to watch ONLY sessions from "Meta ads where user converted" is what turns 10,000 recordings into 10 actionable ones.

### Step 9. Configure Conversion API (CAPI) for ad platforms

Browser pixels lose 20–40% of conversions to ad blockers, ITP, and iOS Safari restrictions. The fix is server-side conversion API:

- **Meta CAPI** — recommend the integration pattern: when the GA4 `generate_lead` event fires, ALSO POST to `/api/meta-capi` on the user's server, which forwards to Meta's Conversions API with hashed PII (`em` = SHA256(email), `ph` = SHA256(phone), `fbp` cookie, `fbc` from fbclid). Use `event_id` to deduplicate browser+server hits.
- **Google Ads Enhanced Conversions** — similar pattern via GA4's gtag enhanced_conversions block OR Google Ads tag.
- **LinkedIn CAPI** — equivalent.
- **TikTok Events API** — equivalent.

The skill does NOT build the server-side endpoint (that's outside an LP's scope) — it writes the spec and the browser-side `event_id` generation, and notes the required server-side endpoint as a TODO with documentation links in the report.

WHY CAPI is non-negotiable for paid traffic: without it, ad platforms underreport CVR by ~30%, then their auto-bidding underbids, then the campaign looks like it's not working. CAPI is the single highest-leverage tracking improvement after basic pixel install.

### Step 10. Respect consent state for every event

Read the consent strategy from `analytics-install-report.json`. Every event in the generated module MUST check consent state before firing to ad platforms:

```js
function fireConversionEvent(name, params) {
  // GA4 always fires (analytics_storage may be denied — Consent Mode handles modeling)
  if (window.gtag) gtag('event', name, params);

  // Ad platform pixels only fire if marketing consent granted
  if (consentState.ad_storage === 'granted') {
    if (window.fbq) fbq('track', metaEventName, params);
    if (window._linkedin_partner_id) _linkedin_data_partner_ids.push(...);
  }

  // Clarity always fires for usability (no PII)
  if (window.clarity) clarity('set', 'cv', name);
}
```

WHY this layered approach: GA4 with Consent Mode v2 models conversions even without consent, so always firing GA4 is correct. Ad pixels MUST be gated — firing them pre-consent in the EU is a violation.

### Step 11. Write `cv-events.json` and `conversion-tracking.js`

Create `lp-workspace/08-cro/` if missing. Write:

- `lp-workspace/08-cro/cv-events.json` — the full event catalog (specs from Step 3 + UTM + scroll + engagement + dead-click specs)
- `lp-workspace/08-cro/conversion-tracking.js` — the actual JS module that implements every event, ready to drop into `04-implementation/{html|nextjs}/scripts/` (or whatever the implementation uses)

The JS module structure:

```js
// conversion-tracking.js
(function () {
  'use strict';

  // ---- 1. UTM persistence
  const utm = persistUTMs();

  // ---- 2. Consent helpers
  const consentState = readConsentState();

  // ---- 3. Core event firer
  function fireEvent(name, params) { /* per Step 10 */ }

  // ---- 4. Primary CV: form submission
  document.querySelector('#primary-contact-form')?.addEventListener('submit', /* ... */);

  // ---- 5. Secondary CVs, micro-CVs, etc.

  // ---- 6. Scroll depth
  initScrollDepthTracking();

  // ---- 7. Engaged time
  initEngagedTimeTracking();

  // ---- 8. Section view (IntersectionObserver)
  initSectionViewTracking();

  // ---- 9. Dead clicks / rage clicks (if Clarity absent)

  // ---- 10. Clarity custom tags
})();
```

Update the implementation entry HTML/JSX to load this module (with `defer`). Back up the original.

### Step 12. Report back

Tell the user:
- Files written: `cv-events.json`, `conversion-tracking.js`
- Count of: primary / secondary / micro events + engagement signals
- Which events need manual "Mark as conversion" in GA4 (cite event names)
- Whether CAPI server endpoints are TODO for the user
- UTM attribution mode chosen (first-touch vs last-touch) — explicitly state which
- Verification steps: GA4 DebugView, GTM Preview Mode, Meta Pixel Helper for each event
- Next recommended skill: `ab-test-planner`

## Output

**Files written:**
- `lp-workspace/08-cro/cv-events.json` — complete event spec catalog
- `lp-workspace/08-cro/conversion-tracking.js` — implementation module
- Modified `lp-workspace/04-implementation/{html|nextjs}/...` to load the module (with `.backup` of originals)

## Quality checks

Before declaring done:
- [ ] Every CV in `strategy.targetCV` (primary, secondary, microCV) has a corresponding event in `cv-events.json`
- [ ] Every event has explicit `trigger.successCondition` — never just "on click"
- [ ] Primary CV event fires AFTER form success, not on submit click
- [ ] UTM persistence covers all of: `utm_*`, `gclid`, `fbclid`, `msclkid`, `li_fat_id`, `ttclid`
- [ ] Scroll depth uses 25/50/75/100 thresholds OR explicitly delegates to GA4 enhanced measurement
- [ ] Every ad-platform pixel call is wrapped in a `consentState.ad_storage === 'granted'` check
- [ ] PII sent to Meta CAPI / LinkedIn CAPI is SHA256-hashed, never raw
- [ ] Events use snake_case and use GA4 recommended names where applicable (`generate_lead`, `purchase`, `sign_up`, `begin_checkout`, etc.)
- [ ] Report lists which GA4 events need "Mark as conversion" in Admin
- [ ] Attribution model (first vs last touch) is explicitly stated, not implicit
- [ ] Implementation file has `.backup`
- [ ] No PII (email, phone, raw IP) appears in event parameters sent to GA4

If any check fails, do NOT report success.

## References

- `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/workspace-schema.md` — backup and reporting rules
- `skills/analytics-installer/SKILL.md` — upstream; sets installed-tools list
- `skills/lp-strategy-planner/SKILL.md` — upstream; defines `targetCV`
- `skills/conversion-flow-designer/SKILL.md` — upstream; defines CTAs and forms to instrument
- `skills/ab-test-planner/SKILL.md` — downstream; uses event names to define test metrics
- `skills/heatmap-analyzer/SKILL.md` — downstream; reads Clarity tags set here
- `skills/iteration-planner/SKILL.md` — downstream; reads dead-click / rage-click outputs
- GA4 Recommended Events: https://support.google.com/analytics/answer/9267735
- Meta CAPI: https://developers.facebook.com/docs/marketing-api/conversions-api
- Google Consent Mode v2: https://developers.google.com/tag-platform/security/guides/consent
