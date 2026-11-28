---
name: post-launch-monitor
description: >
  This skill should be used when the user wants to set up monitoring, dashboards, and alerts for a just-launched landing page — producing a configured monitoring stack covering uptime checks, performance regression, frontend error tracking, an analytics dashboard template (Looker Studio), an alert rule book (CVR drops, traffic spikes, 5xx, slow LCP, broken forms), and weekly+monthly reporting playbooks. Triggers include "監視設定", "公開後モニタリング", "post-launch monitoring", "uptime", "稼働監視", "UptimeRobot", "Better Uptime", "Sentry", "エラー監視", "ダッシュボード", "Looker Studio", "アラート設定", "CVRアラート", "週次レポート", or when the orchestrator (`lp-maker`) reaches Tier 10 Step 3. Make sure to use this skill whenever the LP has just been deployed, because an LP without monitoring fails silently and silent failure means the team hears about a broken form from an angry customer call instead of a Slack alert.
---

# post-launch-monitor

This skill is the "alarm system" for the live LP. The launch button gets pressed and immediately the team needs to know: is the URL reachable, is performance stable, are errors firing, is conversion holding to forecast, and is the form actually receiving submissions. The work here is to wire those signals into a small set of always-on monitors (uptime, perf, errors), an always-fresh dashboard (Looker Studio + GA4/Clarity), and a small set of high-quality alerts that page the right person ONLY when something material is wrong — not at 4am because Lighthouse scored 89 instead of 90.

## When to use this skill

Run this skill when:
- `lp-workspace/02-strategy/strategy.json` exists with defined KPIs
- `lp-workspace/08-cro/cv-events.json` exists with instrumented events
- LP is either deployed (preferred) or about to be deployed
- The orchestrator reaches Tier 10 Step 3
- The user says "監視設定して", "ダッシュボード作って", "アラート組んで", "post-launch ops"

Do NOT use this skill when:
- KPIs are not yet defined — halt and route to `lp-strategy-planner`
- CV events are not yet instrumented — halt and route to `conversion-tracking-setup`
- The LP is not deployed and the user is asking about local dev — irrelevant
- The user wants product analytics for a multi-page app (Mixpanel/Amplitude full setup) — this is LP-scoped

## Inputs

Required:
1. `lp-workspace/02-strategy/strategy.json` — `targetCV.primary`, `kpis[]` with `target` and `currentBaseline` (drives alert thresholds). WHY: an alert at "CVR dropped to 2.1%" is noise unless we know the target was 2.5%. Without KPI context every alert is anchorless.
2. `lp-workspace/08-cro/cv-events.json` — event names, parameters, conversion definitions. WHY: alerts on "no `generate_lead` events in 4 hours" only work if we know the event name and which value to watch.
3. `lp-workspace/00-brief.json` — `project.domain`, `goal.audience.country` (drives PageSpeed test region), `business.contact` (for who-to-page in escalation), `project.deliveryFormat` (Next.js → also watch SSR errors via Sentry server-side).

Optional:
4. `lp-workspace/05-optimization/perf-report.json` — current Core Web Vitals baseline; alert thresholds anchor against this, not an abstract "good" threshold.
5. `lp-workspace/06-seo/keywords.json` — primary KW; Search Console position monitoring uses these.
6. `lp-workspace/08-cro/ab-test-plan.json` — active tests; dashboard should show test variant splits.
7. `lp-workspace/10-deploy/deploy-guide.md` — host (drives where to read 5xx logs from).

If required inputs are missing, halt and route.

## Process

### Step 1. Inventory what to monitor

Read inputs. List the signals that matter for THIS LP:

| Signal | Source | Why it matters |
|---|---|---|
| URL availability | Uptime check (UptimeRobot / Better Uptime) | Down = 0 conversions. Single highest impact metric. |
| TLS certificate expiry | Same uptime tool's SSL check | Expired cert = browser warning = bounce |
| Core Web Vitals trend | PageSpeed Insights API, web.dev measure, CrUX | LCP regression of 200ms eats CVR; catch early |
| Frontend JS errors | Sentry / LogRocket | Console errors mean some users see broken UI silently |
| 5xx server errors | Host logs (hosting dashboard, CloudWatch) | Spikes mean deploy regression or origin failure |
| CV event volume | GA4 / GTM Server | Drop = analytics broken OR funnel broken — equally critical |
| Form submission success rate | Form endpoint provider + GA4 thank-you page hit | The classic "tracking says lead, endpoint says 0" mismatch |
| Traffic anomalies | GA4 (sessions, source/medium) | Bot wave, sudden viral traffic, ad campaign live |
| Search Console position for primary KW | GSC | SEO regression after deploy/CMS migration |
| Heatmap recordings | Microsoft Clarity | Qualitative companion to quantitative metrics |

For each, note priority (P0 = page someone, P1 = Slack channel, P2 = weekly review).

WHY map signals before tools: choosing tools first ("we use Datadog") tends to bend the monitoring strategy to the tool's strengths. Strategy first, tools picked for fit.

### Step 2. Configure uptime monitoring

Recommend based on team size and budget:

| Tool | Free tier | Best for |
|---|---|---|
| **UptimeRobot** | 50 monitors / 5-min interval / unlimited alerts | Default for small teams; Slack/Discord/email/SMS |
| **Better Uptime** | 10 monitors / 3-min / status page / Heartbeat | Pretty status page, on-call rotation |
| **Pingdom** | Paid | Enterprise — real browser checks |
| **Cronitor** | Free for 5 monitors | Cron-job monitoring + uptime; good if you also have scheduled tasks |

Default recommendation: **UptimeRobot for 99% of single-LP launches**. Emit config:

```json
{
  "monitors": [
    {
      "type": "HTTPS",
      "url": "https://{domain}/",
      "interval": 300,
      "timeout": 30,
      "expectedStatus": 200,
      "keywordToFind": "{primary headline first 30 chars}",
      "alertContacts": ["{slack-webhook}", "{email}"],
      "notes": "keyword check catches blank-page-200 failures that pure status checks miss"
    },
    {
      "type": "HTTPS",
      "url": "https://{domain}/thank-you",
      "interval": 600,
      "expectedStatus": 200,
      "notes": "thank-you page existence — its 404 means form redirect breaks"
    },
    {
      "type": "SSL",
      "url": "https://{domain}",
      "expiryWarningDays": 14
    },
    {
      "type": "Ping",
      "url": "{domain}",
      "interval": 300
    }
  ]
}
```

WHY the keyword check: a misconfigured CDN can return `200 OK` with an empty body. Pure status monitoring misses this. Keyword presence in body catches blank-200 failures and stale-cache responses.

### Step 3. Configure performance regression monitoring

Emit a scheduled PageSpeed Insights check using GitHub Actions (cheap, free, version-controlled):

```yaml
# .github/workflows/perf-check.yml
name: Daily PageSpeed check
on:
  schedule: [{ cron: '0 1 * * *' }]  # 10am JST
  workflow_dispatch:

jobs:
  psi:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Run PSI
        run: |
          curl -s "https://www.googleapis.com/pagespeedonline/v5/runPagespeed?url=https://{domain}/&strategy=mobile&category=performance&category=accessibility&category=best-practices&category=seo&key=${{ secrets.PSI_API_KEY }}" \
            > psi-mobile.json
          node scripts/check-psi.js psi-mobile.json
      - name: Notify on regression
        if: failure()
        run: |
          curl -X POST -H 'Content-type: application/json' --data '{"text":"PageSpeed regression on {domain}: see workflow run"}' ${{ secrets.SLACK_WEBHOOK }}
```

Emit a `scripts/check-psi.js` that compares against baseline thresholds derived from `perf-report.json`:

```js
const fs = require('node:fs')
const data = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'))
const lcp = data.lighthouseResult.audits['largest-contentful-paint'].numericValue
const cls = data.lighthouseResult.audits['cumulative-layout-shift'].numericValue
const inp = data.loadingExperience?.metrics?.INTERACTION_TO_NEXT_PAINT_MS?.percentile

const thresholds = { lcp: 2500, cls: 0.1, inp: 200 } // CWV "good" thresholds
const failed = []
if (lcp > thresholds.lcp) failed.push(`LCP ${lcp}ms > ${thresholds.lcp}`)
if (cls > thresholds.cls) failed.push(`CLS ${cls.toFixed(3)} > ${thresholds.cls}`)
if (inp && inp > thresholds.inp) failed.push(`INP ${inp}ms > ${thresholds.inp}`)

if (failed.length) {
  console.error('Perf regression:', failed.join(', '))
  process.exit(1)
}
console.log('Perf OK', { lcp, cls, inp })
```

WHY GitHub Actions over a paid service: zero new tool to learn, runs in the same repo as the LP, free for 2000 minutes/month (a daily 1-min check is 30 min/month). For teams already on SpeedCurve / Calibre, route there instead — recommend them where budget/maturity fits.

### Step 4. Configure error tracking

Emit Sentry init code for the LP. Branch by stack:

**For Next.js** — emit `sentry.client.config.ts`, `sentry.server.config.ts`, `sentry.edge.config.ts`:

```ts
// sentry.client.config.ts
import * as Sentry from '@sentry/nextjs'

Sentry.init({
  dsn: process.env.NEXT_PUBLIC_SENTRY_DSN,
  tracesSampleRate: 0.1,
  replaysSessionSampleRate: 0.0,
  replaysOnErrorSampleRate: 1.0,
  environment: process.env.VERCEL_ENV ?? 'development',
  integrations: [Sentry.replayIntegration({ maskAllText: true, blockAllMedia: true })],
})
```

**For static HTML** — emit Sentry browser SDK snippet for `<head>`:

```html
<script src="https://browser.sentry-cdn.com/7.x/bundle.tracing.replay.min.js" crossorigin="anonymous"></script>
<script>
  Sentry.init({
    dsn: '{SENTRY_DSN}',
    integrations: [Sentry.browserTracingIntegration(), Sentry.replayIntegration({maskAllText:true, blockAllMedia:true})],
    tracesSampleRate: 0.1,
    replaysSessionSampleRate: 0,
    replaysOnErrorSampleRate: 1.0,
  })
</script>
```

WHY `replaysOnErrorSampleRate: 1.0`: zero-rate session replay is cheap, but on errors capture the full session so you can SEE what the user did. This is the diff between "we got an error, no idea what triggered it" and "I can watch the user click the broken button".

WHY `maskAllText: true` + `blockAllMedia: true`: privacy by default. Forms must never leak PII to Sentry replays. Users can selectively `data-sentry-unmask` non-PII elements if they need to see them.

Alternative: LogRocket (better for replay-heavy use, more expensive), Datadog RUM (if already on Datadog).

### Step 5. Build the analytics dashboard

Generate a Looker Studio dashboard template. Looker Studio is free, native GA4 integration, embeddable, and the de-facto dashboard for LP analytics.

Emit `dashboard-template.md` with a documented structure:

```markdown
# {project name} LP Dashboard

## Data sources
- GA4 property: {ga4-property-id}
- Search Console: {domain} (optional)
- Microsoft Clarity: linked via GA4 export (optional)

## Page 1: Daily pulse (top of dashboard)
- Scorecard: sessions (today vs prior 7-day avg)
- Scorecard: primary CV count (today vs target)
- Scorecard: CVR (today vs target)
- Scorecard: LCP p75 (CrUX last 28 days)
- Line: sessions × 30 days
- Line: CVR × 30 days
- Bar: traffic source/medium × 30 days

## Page 2: Funnel
- Funnel chart: page_view → scroll_50 → CTA_click → form_start → form_submit → generate_lead
- Table: drop-off % per step
- Heatmap: device × step completion

## Page 3: Channel & content
- Pivot: source/medium × CVR × sessions
- Table: utm_campaign performance
- Bar: landing page section engagement (scroll depth events)

## Page 4: Tech health
- Scorecard: % sessions with JS errors (Sentry → GA4 integration)
- Line: 5xx count × 7 days
- Table: top error messages with count + affected users
```

Also generate a Looker Studio config JSON that documents the report sections so the user can recreate it (Looker Studio doesn't have a robust import-from-JSON API, but the structured spec makes manual recreation 15 minutes instead of an hour). Provide the URL of a public template if a known good one exists for the user's industry.

### Step 6. Define the alert rule book

Emit alert rules into the monitoring config. Each rule specifies: signal, threshold, evaluation window, severity, destination, runbook.

```json
{
  "alerts": [
    {
      "id": "uptime_down",
      "signal": "uptime_robot.https_check",
      "condition": "status != 200 OR keyword_missing",
      "window": "consecutive 2 checks (10 min)",
      "severity": "P0",
      "destination": ["pagerduty:{rotation}", "slack:#alerts"],
      "runbook": "1. Confirm by curl. 2. Check {host} status page. 3. If host is fine, check DNS. 4. If DNS fine, check most recent deploy → revert."
    },
    {
      "id": "ssl_expiring",
      "signal": "uptime_robot.ssl_days_left",
      "condition": "days < 14",
      "severity": "P1",
      "destination": ["slack:#alerts"]
    },
    {
      "id": "cvr_drop",
      "signal": "ga4.conversion_rate",
      "condition": "today_cvr < (last_28d_avg_cvr * 0.5)",
      "window": "after 200 sessions today",
      "severity": "P1",
      "destination": ["slack:#growth"],
      "runbook": "1. Check Search Console for traffic mix shift. 2. Check Sentry for new errors. 3. Test form submit manually."
    },
    {
      "id": "form_silent_failure",
      "signal": "gtm.form_submit_event_count",
      "condition": "form_submit > 0 AND generate_lead == 0",
      "window": "1 hour",
      "severity": "P0",
      "destination": ["pagerduty:{rotation}"],
      "runbook": "Form fires submit but endpoint doesn't receive — check endpoint URL env var, check CORS, check honeypot."
    },
    {
      "id": "lcp_regression",
      "signal": "psi.lcp_p75_mobile",
      "condition": "lcp > 2500",
      "window": "3 consecutive daily checks",
      "severity": "P2",
      "destination": ["slack:#engineering"]
    },
    {
      "id": "5xx_spike",
      "signal": "{host}.5xx_count",
      "condition": "count > 10 in 5min",
      "severity": "P0",
      "destination": ["pagerduty"]
    },
    {
      "id": "js_error_spike",
      "signal": "sentry.error_rate",
      "condition": "error_users_per_hour > baseline_p95",
      "severity": "P1",
      "destination": ["slack:#engineering"]
    },
    {
      "id": "traffic_anomaly",
      "signal": "ga4.sessions",
      "condition": "abs(today - 7d_avg) > 3 * stddev_7d",
      "severity": "P2",
      "destination": ["slack:#growth"],
      "runbook": "Bot wave OR new campaign OR viral mention OR analytics breakage — investigate before celebrating"
    }
  ]
}
```

WHY the "200 sessions today" guard on CVR drop: small-sample noise generates false alarms — a 50 session morning with 0 conversions could be a Monday quirk, not a regression. Adding minimum-sample guards turns CVR alerts from "fires daily" to "fires when real".

WHY the "form_submit > 0 AND generate_lead == 0" alert: this is the silent killer. The form HTML fires `submit` but the actual endpoint doesn't receive (CORS, wrong env var, honeypot mis-firing) — and conversion counts go to zero with no other signal. This alert catches it within an hour instead of a week.

### Step 7. Define the reporting cadence

Emit `dashboard-template.md` section + a reporting playbook section in `post-launch-monitoring.json`:

```json
{
  "reporting": {
    "daily": {
      "audience": "owner (silent — just the dashboard pulse view)",
      "duration": "2 min",
      "watching": ["uptime", "today CVR", "P0 alerts"]
    },
    "weekly": {
      "audience": "growth team",
      "format": "30-min standup + dashboard share",
      "agenda": [
        "Sessions and CVR vs target — green/yellow/red",
        "Top traffic source winners and losers",
        "Funnel drop-offs — biggest delta vs last week",
        "Top 3 errors by user count",
        "Test status: which experiments are live / decided / next",
        "Action items: 3 things we'll change this week"
      ]
    },
    "monthly": {
      "audience": "leadership",
      "format": "1-page memo + dashboard link",
      "agenda": [
        "KPI scorecard vs targets (sessions, CVR, CAC if known)",
        "What worked (top winning change)",
        "What didn't (top failed test)",
        "Lessons learned",
        "Next month: 3 bets with hypotheses + sample size"
      ]
    },
    "actionThresholds": {
      "cvrBelowTargetFor14Days": "trigger iteration-planner re-run",
      "lcpAbove2500For7Days": "trigger performance-optimizer re-run",
      "trafficDeclineForKwAbove30pct": "trigger seo-keyword-researcher + content-seo-writer"
    }
  }
}
```

WHY the action thresholds: monitoring without a "when do we DO something about it" rule produces dashboards that get watched and never acted on. Explicit thresholds tie monitoring back to which skill to invoke.

### Step 8. Write the outputs

Save:
- `lp-workspace/10-deploy/post-launch-monitoring.json` — configured tools, env vars, alert rules, reporting cadence
- `lp-workspace/10-deploy/dashboard-template.md` — Looker Studio structure + reporting playbook

Back up existing files with `.backup` if present.

Also emit (into the implementation directory):
- `.github/workflows/perf-check.yml` (if user opted into GH Actions monitoring)
- `scripts/check-psi.js`
- Sentry init files (if Sentry chosen)

### Step 9. Report back

```
公開後の監視を設定しました：
- lp-workspace/10-deploy/post-launch-monitoring.json
- lp-workspace/10-deploy/dashboard-template.md
- Uptime: {tool} （{N}件のmonitor）
- Performance: GitHub Actions日次PSIチェック + 閾値 LCP<2500/CLS<0.1/INP<200
- Errors: {Sentry/LogRocket} init コード生成済み
- Dashboard: Looker Studio テンプレート（{N}ページ構成）
- Alerts: {N}件のルール（P0: {N}, P1: {N}, P2: {N}）
- Cadence: 日次 / 週次 / 月次

次の手順:
1. UptimeRobot にアカウント登録 → JSON の monitor を作成
2. {Sentry} に DSN 発行 → 環境変数を {host} に設定
3. Slack/PagerDuty webhook URL を取得 → JSON の {destination} に置換
4. Looker Studio で dashboard-template.md の構成を再現
5. action thresholds に達したら iteration-planner / performance-optimizer / SEO スキルを起動
```

## Output

**Files written:**
- `lp-workspace/10-deploy/post-launch-monitoring.json` — tools, env vars, alert rules, reporting cadence
- `lp-workspace/10-deploy/dashboard-template.md` — Looker Studio template + reporting playbook
- `lp-workspace/04-implementation/{html|nextjs}/.github/workflows/perf-check.yml` (if perf monitoring chosen)
- `lp-workspace/04-implementation/{html|nextjs}/scripts/check-psi.js`
- `lp-workspace/04-implementation/{html|nextjs}/sentry.*.config.ts` OR inline `<script>` snippet (if Sentry chosen)

Back up existing files with `.backup` if present.

## Quality checks

Before declaring done:
- [ ] `post-launch-monitoring.json` lists at minimum: uptime, perf, error, conversion-funnel signals
- [ ] Each alert rule has: signal, condition, window, severity, destination, runbook
- [ ] At least one P0 alert covers "URL unreachable" AND one covers "form silent failure"
- [ ] CVR alert has a minimum-sample guard (no firing on tiny days)
- [ ] Uptime monitor uses keyword presence check (not pure status)
- [ ] Performance thresholds derived from `perf-report.json` if present, else CWV "good"
- [ ] Sentry config masks PII (text + media) by default
- [ ] Dashboard template covers daily / funnel / channel / tech-health pages
- [ ] Reporting cadence defines daily / weekly / monthly purpose + audience
- [ ] Action thresholds map to specific downstream skills (iteration-planner etc.)
- [ ] If overwriting prior config, `.backup` files exist

If any check fails, do NOT report success.

## References

- `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/workspace-schema.md` — backup and reporting rules
- `skills/lp-strategy-planner/SKILL.md` — upstream; defines KPIs
- `skills/conversion-tracking-setup/SKILL.md` — upstream; defines events
- `skills/analytics-installer/SKILL.md` — upstream; installs GA4/GTM/Clarity
- `skills/performance-optimizer/SKILL.md` — upstream; baseline Core Web Vitals
- `skills/deployment-helper/SKILL.md` — upstream; deploy target drives where logs come from
- `skills/iteration-planner/SKILL.md` — downstream; consumes monitoring data
- UptimeRobot API: https://uptimerobot.com/api
- PageSpeed Insights API: https://developers.google.com/speed/docs/insights/v5/get-started
- Sentry Browser SDK: https://docs.sentry.io/platforms/javascript/
- Looker Studio templates: https://lookerstudio.google.com/gallery
- Microsoft Clarity: https://clarity.microsoft.com/
- web.dev measure: https://web.dev/measure/
