# Workspace Schema

すべてのlp-makerスキルが共有する `lp-workspace/` フォルダの構造定義。各スキルはこのスキーマに従って入出力を行うことで、フェーズ間のクリーンな引き継ぎを実現する。

## Top-level layout

```
lp-workspace/
├── 00-brief.json                # 全Skillが参照する単一の真実 (Single Source of Truth)
├── 01-analysis/
│   ├── competitors.json
│   ├── reference-clone.json
│   ├── personas.json
│   └── value-prop.json
├── 02-strategy/
│   ├── strategy.json
│   ├── ia.json
│   ├── conversion-flow.json
│   ├── copy.json
│   └── objections.json
├── 03-design/
│   ├── design-tokens.json
│   ├── wireframe.svg
│   ├── mockup.html
│   ├── image-spec.json
│   └── interactions.json
├── 04-implementation/
│   ├── html/                    # lp-coder-html output
│   ├── nextjs/                  # lp-coder-nextjs output (optional)
│   └── images/                  # generated/optimized images
├── 05-optimization/
│   ├── perf-report.json
│   ├── lighthouse.json
│   └── asset-report.json
├── 06-seo/
│   ├── keywords.json
│   ├── on-page.json
│   ├── schema.jsonld
│   └── tech-seo.json
├── 07-llmo/
│   ├── llmo-report.json
│   ├── faq-aeo.json
│   ├── llms.txt
│   └── citations.json
├── 08-cro/
│   ├── analytics-tags.html
│   ├── cv-events.json
│   └── ab-test-plan.json
├── 09-qa/
│   ├── qa-report.json
│   ├── browser-compat.json
│   ├── legal-check.json
│   └── a11y-report.json
└── 10-deploy/
    ├── deploy-guide.md
    ├── cms-config.json
    └── post-launch-checklist.md
```

## Phase output contracts

各フェーズが書き出すJSONの形式は `references/schemas/` のスキーマに従う：

| File | Schema |
|---|---|
| `00-brief.json` | `brief.schema.json` |
| `01-analysis/personas.json` | `persona.schema.json` |
| `01-analysis/value-prop.json` | `value-prop.schema.json` |
| `02-strategy/strategy.json` | `strategy.schema.json` |
| `02-strategy/ia.json` | `ia.schema.json` |
| `02-strategy/copy.json` | `copy.schema.json` |
| `03-design/design-tokens.json` | `design-tokens.schema.json` |
| `06-seo/keywords.json` | `keywords.schema.json` |

## Reading rules for skills

各スキルは：
1. 必須前提ファイルが存在するか確認。なければユーザーに知らせ、前段のスキルを案内する。
2. 自分の出力先ディレクトリがなければ作る。
3. 既存ファイルを上書きする場合は、`.backup` を付けて旧版を保持。
4. 完了時に「どのファイルを書いたか」をユーザーに報告。
