---
name: deployment-helper
description: >
  This skill should be used when the user wants to publish a finished landing page to the live internet — generating host-specific deploy guides, config files (`vercel.json`, `_redirects`, `_headers`), a DNS+SSL+domain setup walkthrough, an env-var checklist for forms (Formspree, Basin, etc.), an optional GitHub Actions CI workflow, and a post-deploy verification checklist. Triggers include "デプロイ", "公開", "本番反映", "deploy", "Vercel", "Cloudflare Pages", "GitHub Pages", "さくらインターネット", "Xserver", "FTP", "ホスティング", "本番環境", "独自ドメイン", "DNS", "SSL", "HTTPS化", "CI/CD", "GitHub Actions", "go live", "publish the LP", or when the orchestrator (`lp-maker`) reaches Tier 10 Step 1. Make sure to use this skill whenever the LP passes QA and the user is ready to publish, since shipping an unreachable or misconfigured LP is a category-A failure mode this skill prevents.
---

# deployment-helper

This skill turns a passed-QA landing page into a live, secure, fast, and verifiable production URL. It is the bridge between "the code builds locally" and "the URL is in our launch email tomorrow morning". The work is not just `git push` — it is choosing the right host for the audience and stack, generating the host-specific config files most people forget (security headers, redirects, edge cache rules, SPA fallbacks), wiring the custom domain (DNS records + SSL), surfacing the form-endpoint env vars (because Formspree/Basin keys are the #1 thing teams ship without), and writing the verification checklist that catches "the staging URL was indexed by Google" / "the form silently failed" / "the SSL is mixed-content" before the launch email goes out.

## When to use this skill

Run this skill when:
- `lp-workspace/00-brief.json` exists (need `project.deliveryFormat` and `goal.audience.country`)
- `lp-workspace/04-implementation/html/` OR `04-implementation/nextjs/` exists with built artifacts
- QA tier 9 (`lp-qa-checker`, `legal-compliance-checker`, `accessibility-tester`) reports pass
- The orchestrator reaches Tier 10 Step 1
- The user says "デプロイして", "公開する", "本番反映", "where should I host this", "Vercelに上げて", "さくらにアップしたい"

Do NOT use this skill when:
- The implementation directory is empty — halt and route to `lp-coder-html` or `lp-coder-nextjs`
- QA has not yet run — strongly recommend running `lp-qa-checker` first to avoid post-deploy embarrassment
- The user only wants a preview URL — that's `vercel --prod=false` advice, not a full deploy plan
- The user wants form-endpoint setup ONLY — route to `form-builder`

## Inputs

Required:
1. `lp-workspace/00-brief.json` — `project.deliveryFormat` (static-html | nextjs | hybrid), `project.domain` if user has decided one, `goal.audience.country` (drives edge POP and host recommendation), `business.name` (for org references in DNS guide). WHY: a "Japan-only LP" deployed to a US-region host pays 200ms penalty on every request — host choice is geography-dependent, and this skill must pick the right one.
2. `lp-workspace/04-implementation/html/` OR `nextjs/` — the actual build output. WHY: deploy commands and config files differ by stack; verifying the output tree exists prevents "deploy succeeded but the page is 404" surprises.

Optional (read if present):
3. `lp-workspace/08-cro/cv-events.json` — form/CV event config. WHY: surfaces which form endpoints (Formspree, Basin, Getform, HubSpot, custom API) need env vars on the host.
4. `lp-workspace/06-seo/tech-seo.json` — canonical URL, sitemap location, robots rules. WHY: deploy config must respect these (e.g., `_redirects` must not break the canonical, `_headers` must not block GoogleBot).
5. `lp-workspace/09-qa/qa-report.json` — pass status. WHY: refuse to deploy if QA failed; warn if not present.
6. `lp-workspace/02-strategy/strategy.json` — `kpis` (for the post-deploy verification checklist threshold sanity checks).

If required inputs are missing, halt with a pointer to the upstream skill.

## Process

### Step 1. Identify the stack and the audience geography

Read `brief.project.deliveryFormat` and `brief.goal.audience.country`. Branch:

- `deliveryFormat == "static-html"` → static host options
- `deliveryFormat == "nextjs"` → Next.js host options (SSR-capable)
- `deliveryFormat == "hybrid"` → ask which output to deploy first (usually `nextjs`)

For the host shortlist, use the audience country:
- Japan-primary (`JP`) → Cloudflare Pages, Vercel, さくらインターネット, Xserver, Lolipop, ConoHa Wing
- US/EU-primary → Vercel, Cloudflare Pages, AWS S3+CloudFront, Render
- Global → Cloudflare Pages (best global POP density), Vercel

WHY geography drives the recommendation: Cloudflare has a Tokyo POP (single-digit ms latency to JP users from major ISPs). Vercel's nearest production POP for JP is Tokyo since 2023 but Edge Functions routing can still bounce through Singapore depending on plan — 30–50ms added on cold paths. For JP-targeting LPs where every 100ms of LCP costs ~7% CVR (Akamai), this choice matters concretely.

### Step 2. Ask the user — host preference, domain, repo strategy

If `brief.project.targetHosting` is set, use it. Otherwise present a short menu and ask:

```
デプロイ先の候補：
1. Cloudflare Pages — 無料枠が広い／東京POPで日本ユーザー向けに最速。Gitプッシュ連携。
2. Vercel — Next.js なら最も摩擦が少ない。プレビューURLが自動生成。
3. GitHub Pages — リポジトリ直下に公開、無料。商用も可だがフォームは別途必要。
4. さくらインターネット / Xserver / ロリポップ — FTPで日本のレンタルサーバーに上げる場合
5. AWS S3 + CloudFront — エンタープライズ／既存AWS環境がある場合

おすすめは {推薦} です（{理由：geography + stack + 既存インフラ}）。
ドメインは {brief.project.domain || '未指定'} で良いですか？
リポジトリは既にありますか？（あれば GitHub URL を、なければローカルからのデプロイで進めます）
```

WHY surface the rationale, not just the menu: "Vercel" without context becomes a habit; "Cloudflare Pages because your audience is in Japan and you don't need SSR" becomes a decision.

### Step 3. Generate host-specific config files

Write the appropriate config(s) into the implementation directory (`04-implementation/html/` or `04-implementation/nextjs/`). Back up any existing same-named file with `.backup`.

**For Vercel** — `vercel.json`:

```json
{
  "$schema": "https://openapi.vercel.sh/vercel.json",
  "buildCommand": "npm run build",
  "outputDirectory": ".",
  "cleanUrls": true,
  "trailingSlash": false,
  "headers": [
    {
      "source": "/(.*)",
      "headers": [
        { "key": "X-Content-Type-Options", "value": "nosniff" },
        { "key": "X-Frame-Options", "value": "SAMEORIGIN" },
        { "key": "Referrer-Policy", "value": "strict-origin-when-cross-origin" },
        { "key": "Permissions-Policy", "value": "camera=(), microphone=(), geolocation=()" },
        { "key": "Strict-Transport-Security", "value": "max-age=63072000; includeSubDomains; preload" }
      ]
    },
    {
      "source": "/assets/(.*)",
      "headers": [{ "key": "Cache-Control", "value": "public, max-age=31536000, immutable" }]
    },
    {
      "source": "/(.*)\\.(html)",
      "headers": [{ "key": "Cache-Control", "value": "public, max-age=0, must-revalidate" }]
    }
  ],
  "redirects": [
    { "source": "/index.html", "destination": "/", "permanent": true }
  ]
}
```

WHY each header: `HSTS` forces HTTPS for repeat visitors (preload-eligible if domain is on the HSTS preload list); `X-Content-Type-Options: nosniff` prevents MIME sniffing attacks; `Referrer-Policy: strict-origin-when-cross-origin` keeps referrers helpful for analytics while preventing PII leakage; immutable hashed assets cache for a year so repeat visits skip the network; HTML cached for 0 so content updates are instant.

Also emit `_headers` and `_redirects` files at the publish root for users who prefer Cloudflare Pages-style config or want to deploy the same tree to multiple hosts.

**For Cloudflare Pages** — `_headers` + `_redirects` + `wrangler.toml` if user opts for Workers.

`_headers`:
```
/*
  X-Content-Type-Options: nosniff
  X-Frame-Options: SAMEORIGIN
  Referrer-Policy: strict-origin-when-cross-origin
  Strict-Transport-Security: max-age=63072000; includeSubDomains; preload
  Permissions-Policy: camera=(), microphone=(), geolocation=()

/assets/*
  Cache-Control: public, max-age=31536000, immutable
```

**For GitHub Pages** — emit a `.github/workflows/deploy.yml` that builds on push to `main` and publishes to the `gh-pages` branch. Note in the guide that GitHub Pages enforces `https://USER.github.io/REPO/` URLs by default; custom domain needs `CNAME` file at publish root.

**For AWS S3 + CloudFront** — emit a Terraform stub or a `deploy.sh` using AWS CLI:

```bash
#!/usr/bin/env bash
set -euo pipefail
BUCKET="${BUCKET:?set BUCKET}"
DIST="${DIST:?set CloudFront DIST id}"

aws s3 sync . "s3://$BUCKET" \
  --delete \
  --cache-control "public, max-age=31536000, immutable" \
  --exclude "*.html" --exclude "*.xml" --exclude "*.txt"

aws s3 sync . "s3://$BUCKET" \
  --delete \
  --cache-control "public, max-age=0, must-revalidate" \
  --include "*.html" --include "*.xml" --include "*.txt"

aws cloudfront create-invalidation --distribution-id "$DIST" --paths "/*"
```

WHY two `sync` passes: assets need long immutable cache; HTML/sitemap/robots need short cache. A single sync command can't differentiate, so we run it twice with different `--cache-control` and `--include`/`--exclude` patterns. The CloudFront invalidation is required because edge nodes won't otherwise see the new HTML for up to 24 hours.

**For Japanese rental hosts (さくら / Xserver / ロリポップ / ConoHa Wing)** — emit a deploy script using `lftp` (more reliable than `ftp` for batch upload, supports parallel transfers, mirror mode):

```bash
#!/usr/bin/env bash
# requires: brew install lftp  (or apt install lftp)
HOST="${HOST:?ftp host}"
USER="${USER:?ftp user}"
PASS="${PASS:?ftp password}"
REMOTE_DIR="${REMOTE_DIR:-/home/USER/www}"

lftp -u "$USER","$PASS" "$HOST" <<EOF
set ssl:verify-certificate yes
set ftp:ssl-protect-data true
mirror --reverse --delete --verbose --parallel=4 \
  --exclude-glob .git/ --exclude-glob node_modules/ --exclude-glob package*.json \
  ./ "$REMOTE_DIR"
bye
EOF
```

WHY `lftp` + FTPS not plain FTP: every major Japanese host supports FTPS (explicit TLS over port 21) and passwords-over-plaintext-FTP is a credential leak waiting to happen. `lftp` mirror mode is idempotent (skips unchanged files by mtime/size) which makes redeploys fast.

Also generate a `.htaccess` if user is on Apache (most Japanese rental hosts are Apache):

```apache
# Force HTTPS
RewriteEngine On
RewriteCond %{HTTPS} !=on
RewriteRule ^ https://%{HTTP_HOST}%{REQUEST_URI} [L,R=301]

# Security headers
<IfModule mod_headers.c>
  Header always set X-Content-Type-Options "nosniff"
  Header always set X-Frame-Options "SAMEORIGIN"
  Header always set Referrer-Policy "strict-origin-when-cross-origin"
  Header always set Strict-Transport-Security "max-age=63072000; includeSubDomains"
</IfModule>

# Compress
<IfModule mod_deflate.c>
  AddOutputFilterByType DEFLATE text/html text/css application/javascript image/svg+xml
</IfModule>

# Cache assets
<IfModule mod_expires.c>
  ExpiresActive On
  ExpiresByType image/jpg "access plus 1 year"
  ExpiresByType image/jpeg "access plus 1 year"
  ExpiresByType image/webp "access plus 1 year"
  ExpiresByType image/avif "access plus 1 year"
  ExpiresByType image/svg+xml "access plus 1 year"
  ExpiresByType text/css "access plus 1 month"
  ExpiresByType application/javascript "access plus 1 month"
  ExpiresByType text/html "access plus 0 seconds"
</IfModule>
```

WHY `.htaccess` matters on rental hosts: most Japanese rental hosts don't give shell access, so `.htaccess` is the only way to enforce HTTPS, security headers, gzip, and cache TTLs. Without it the LP ships with 0 security headers and no asset caching — Lighthouse score drops 15+ points immediately.

### Step 4. DNS + SSL + custom domain guide

Determine the domain from `brief.project.domain` or ask. Then write a host-specific DNS section into `deploy-guide.md`. The structure is always the same:

1. **Where the domain is registered** (お名前.com / ムームー / Cloudflare Registrar / Route 53 / GoDaddy)
2. **What records to add** (A vs CNAME vs ALIAS vs ANAME)
3. **How long propagation takes** (TTL × ~2)
4. **How SSL is provisioned** (automatic on Vercel/CF; Let's Encrypt on managed Japanese hosts; manual cert on AWS via ACM)
5. **www vs apex** (apex needs ALIAS/ANAME or flattening — naked A record locks you out of CDN flexibility)

Example for Cloudflare Pages with apex domain on Cloudflare Registrar:

```
1. Pagesプロジェクトの "Custom domains" で example.com を追加。
2. CloudflareがDNS Authoritativeなら、自動でCNAMEフラット化されて即座に解決。
3. SSL: Universal SSL（Let's Encrypt + Cloudflare CA）が自動発行。発行まで通常2分以内。
4. www.example.com も追加したい場合: 同手順で別途登録、CNAMEを example.com に向ける。
5. HSTS Preload: SSL/TLS → Edge Certificates → HTTPS Strict Transport → max-age=31536000 + Preload を有効化。最低6ヶ月運用後に hstspreload.org に申請。
```

Example for Vercel with apex on お名前.com:

```
1. Vercelプロジェクト → Settings → Domains で example.com を追加。
2. お名前.com の DNS 設定画面で：
   - A    @       76.76.21.21       TTL: 3600
   - CNAME www    cname.vercel-dns.com TTL: 3600
3. 反映: TTL分（通常1時間以内、最大48時間）。`dig +short example.com` で確認。
4. Vercel側でSSL証明書が自動発行（Let's Encrypt）。最初の検証に数分。
```

WHY always document the apex vs www stance: a stunning number of launches go live with only www working (or only apex working). Either both resolve to the same canonical, or one 301-redirects to the other — and the canonical choice must match the `06-seo/tech-seo.json` canonical URL.

### Step 5. Form endpoint environment variables

Read `08-cro/cv-events.json` if present. For each form endpoint listed, generate the env-var-setup section in the guide:

| Provider | Env var name | Where it lives | How to test |
|---|---|---|---|
| **Formspree** | `FORMSPREE_ENDPOINT` | `https://formspree.io/f/XXXXXXXX` | submit a test entry, check Formspree dashboard |
| **Basin** | `BASIN_ENDPOINT` | `https://usebasin.com/f/XXXXX` | dashboard shows entry within 5s |
| **Getform** | `GETFORM_ENDPOINT` | `https://getform.io/f/XXXXX` | inbox tab |
| **HubSpot Forms** | `HUBSPOT_PORTAL_ID`, `HUBSPOT_FORM_GUID` | HubSpot account | submission appears in HubSpot Contacts |
| **Custom API** | `API_ENDPOINT`, `API_KEY` | internal | curl from terminal first |

For each host, document where to add env vars (Vercel: Settings → Environment Variables; Cloudflare Pages: Settings → Environment variables; Apache/static: bake at build time via `.env` + a build script, or inline at deploy).

WHY this is a separate step: shipping the LP with the dev/staging form endpoint is the most common post-deploy regret. The launch happens, 200 leads come in, they all go to a sandbox inbox no one is watching.

### Step 6. CI/CD setup (optional, recommended)

If the user wants Git-driven deploys, emit `.github/workflows/deploy.yml`:

```yaml
name: Deploy
on:
  push:
    branches: [main]
  workflow_dispatch:

permissions:
  contents: read
  deployments: write

jobs:
  build-and-deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: '20'
          cache: 'npm'
      - run: npm ci
      - run: npm run build
      - name: Deploy to Vercel
        run: npx vercel --prod --token=${{ secrets.VERCEL_TOKEN }} --yes
        env:
          VERCEL_ORG_ID: ${{ secrets.VERCEL_ORG_ID }}
          VERCEL_PROJECT_ID: ${{ secrets.VERCEL_PROJECT_ID }}
```

WHY CI even for a 1-page LP: branch-based preview deploys make stakeholder review safer (they review staging, not prod), and rollback becomes one revert + push. For a 1-page LP this is overkill if the team is solo; for a team it's the floor.

For Cloudflare Pages, swap the deploy step for `cloudflare/wrangler-action`. For S3+CF, AWS CLI sync + invalidation as in Step 3.

### Step 7. Post-deploy verification checklist

Write a comprehensive verification checklist into `deploy-guide.md` — the user MUST run through this before announcing launch:

```
公開後チェックリスト：
- [ ] https://{domain} が 200 で返る
- [ ] http://{domain} が 301 で https へリダイレクト（curl -I で確認）
- [ ] www と apex 両方が解決し、片方が canonical へ 301（SEO重複の防止）
- [ ] SSL証明書: ブラウザの鍵マーク／`curl -vI` で `Verify return code: 0 (ok)`
- [ ] セキュリティヘッダー: securityheaders.com で A 以上
- [ ] Lighthouse モバイル: Performance 85+, Accessibility 95+, Best Practices 100, SEO 100
- [ ] OGP: opengraph.xyz で og:image が正しく表示
- [ ] フォーム: 実際に送信、エンドポイント先で受信確認、サンクスページ遷移確認
- [ ] アナリティクスタグ: GA4 Realtime に自分の訪問が記録される
- [ ] CVイベント: テスト送信で `generate_lead` などが Realtime / DebugView に出る
- [ ] robots.txt と sitemap.xml が正しい URL で配信
- [ ] 検索結果汚染防止: 旧staging URL は robots.txt で Disallow か basic auth
- [ ] Search Console: プロパティ追加、sitemap 送信
- [ ] 404ページが意図通り（特に Next.js なら _not-found）
- [ ] 主要ブラウザ（Chrome / Safari / Edge / Firefox 各最新）で開いてレイアウト確認
- [ ] iOS Safari / Android Chrome 実機で開いてタップ可能領域確認
- [ ] サードパーティスクリプト: GTMコンテナがpublishされているか
- [ ] 法務: 特商法表記・プライバシーポリシー・お問い合わせの導線
```

WHY this exact list: every item is something a real LP launch has fumbled. Skipping the "send a test form entry through prod" step has produced the "we got 0 leads on launch day → endpoint was localhost" outage on more than one project.

### Step 8. Write `deploy-guide.md`

Compose the full guide at `lp-workspace/10-deploy/deploy-guide.md`. Structure:

```markdown
# {project name} デプロイガイド

## 1. 概要
- スタック: {static-html | nextjs}
- 配信先: {host}
- ドメイン: {domain}
- 想定リージョン: {JP / global}

## 2. 事前準備
- 必要なアカウント / トークン
- ローカルでのビルド検証コマンド

## 3. 初回デプロイ手順
（host固有の手順 — Step 3 で生成した config を参照）

## 4. ドメイン・DNS・SSL
（Step 4 の内容）

## 5. 環境変数（フォームエンドポイント等）
（Step 5 の表 + 設定方法）

## 6. CI/CD
（Step 6 の YAML or "今は手動デプロイで運用"）

## 7. 公開後検証チェックリスト
（Step 7 の checklist）

## 8. ロールバック手順
- Vercel/CF: ダッシュボードの Deployments タブで前デプロイメントを Promote
- S3+CF: 前バージョンの tarball を再アップロード + invalidation
- レンタルサーバー: `.backup` ディレクトリから rsync 戻し

## 9. 緊急時連絡先
- ホスティング先サポート URL
- DNS レジストラサポート URL
- フォームエンドポイント先サポート URL
```

WHY include rollback before launch: planning rollback after a bad deploy is too late. The runbook must exist before it's needed.

### Step 9. Report back

```
デプロイ準備が整いました：
- lp-workspace/10-deploy/deploy-guide.md
- 04-implementation/{html|nextjs}/{vercel.json | _headers | _redirects | .htaccess | deploy.sh | .github/workflows/deploy.yml}

推奨ホスト: {host}（理由: {geography / stack / cost}）
ドメイン: {domain} — DNSレコード {N}件を追加してください
必要な環境変数: {N}件（{provider}）
CI/CD: {GitHub Actions / 手動}

次のステップ:
1. deploy-guide.md の「初回デプロイ手順」を実施
2. DNS 反映を待つ（{TTL}）
3. 「公開後検証チェックリスト」を全項目クリア
4. post-launch-monitor で監視を設定
5. cms-integration（コンテンツを後から編集可能にする場合）
```

## Output

**Files written:**
- `lp-workspace/10-deploy/deploy-guide.md` — comprehensive deploy guide for THIS project
- `lp-workspace/04-implementation/{html|nextjs}/vercel.json` (if Vercel)
- `lp-workspace/04-implementation/{html|nextjs}/_headers` + `_redirects` (if Cloudflare Pages or portable)
- `lp-workspace/04-implementation/{html|nextjs}/.htaccess` (if Apache/rental host)
- `lp-workspace/04-implementation/{html|nextjs}/deploy.sh` (if S3+CF or FTPS)
- `lp-workspace/04-implementation/{html|nextjs}/.github/workflows/deploy.yml` (if CI requested)

Back up any pre-existing same-named file with `.backup`.

## Quality checks

Before declaring done:
- [ ] `deploy-guide.md` contains: 概要 / 事前準備 / 初回デプロイ / DNS / 環境変数 / CI/CD / 公開後チェック / ロールバック
- [ ] Host recommendation explicitly justified by audience geography + stack
- [ ] Security headers config emits at minimum: HSTS, X-Content-Type-Options, X-Frame-Options, Referrer-Policy, Permissions-Policy
- [ ] Cache rules differentiate hashed assets (1 year immutable) from HTML (must-revalidate)
- [ ] DNS section documents BOTH www and apex behavior, not just one
- [ ] SSL section explains where the cert comes from (auto vs manual)
- [ ] Env vars section lists every form endpoint from `cv-events.json` (or notes none found)
- [ ] Post-deploy checklist includes form smoke test and analytics realtime verification
- [ ] Rollback procedure documented per host
- [ ] If `.htaccess` emitted, force-HTTPS rule is present
- [ ] If CI YAML emitted, secrets are referenced (never hardcoded)
- [ ] If overwriting prior config, `.backup` files exist

If any check fails, do NOT report success.

## References

- `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/workspace-schema.md` — backup and reporting rules
- `skills/lp-coder-html/SKILL.md` — upstream; produces `04-implementation/html/`
- `skills/lp-coder-nextjs/SKILL.md` — upstream; produces `04-implementation/nextjs/`
- `skills/form-builder/SKILL.md` — upstream; defines form endpoints surfaced as env vars
- `skills/conversion-tracking-setup/SKILL.md` — upstream; `cv-events.json` lists endpoints
- `skills/legal-compliance-checker/SKILL.md` — upstream; must pass before deploy
- `skills/lp-qa-checker/SKILL.md` — upstream; must pass before deploy
- `skills/cms-integration/SKILL.md` — sibling; usually runs AFTER deploy
- `skills/post-launch-monitor/SKILL.md` — downstream; sets up monitoring on the live URL
- Vercel headers reference: https://vercel.com/docs/projects/project-configuration
- Cloudflare Pages headers/redirects: https://developers.cloudflare.com/pages/configuration/headers/
- Security headers grader: https://securityheaders.com
- HSTS Preload submission: https://hstspreload.org
