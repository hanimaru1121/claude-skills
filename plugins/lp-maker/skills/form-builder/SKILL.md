---
name: form-builder
description: >
  This skill should be used when the user wants every form on the LP — lead capture, contact, pricing inquiry, newsletter — properly built with semantic HTML, real-time client-side validation with helpful per-field messages, accessibility (labels, `aria-describedby`, `aria-invalid`, focus management), error and success states, spam protection (honeypot + reCAPTCHA v3 stub), and a submission handler pointing at a configurable endpoint placeholder. Triggers include "フォーム作って", "form を実装", "lead capture form", "問い合わせフォーム", "入力検証", "form validation", "form実装", "build form", "spam protection", "honeypot", "reCAPTCHA", or when the orchestrator (`lp-maker`) reaches Tier 4 after `lp-coder-*`. Make sure to use this skill whenever the LP has any form, because a broken or hostile form silently kills conversion regardless of how strong the rest of the page is.
---

# form-builder

This skill turns the form sections in IA into real, accessible, validated, spam-protected, submission-ready forms. The implementation skills shipped a basic baseline; this skill hardens it. The goal: a form a real visitor can complete on a phone with a thumb in 20 seconds, that returns helpful errors the moment a field is wrong (not on submit), that doesn't accept obviously-bad data, that announces errors to screen readers, that filters bot submissions, and that POSTs to an endpoint the user can swap to their real backend later. Forms ship broken in roughly 30% of LPs — either no client-side validation (browser-default error bubbles look amateur and don't tell screen-reader users what's wrong), no spam protection (the form fills with bot junk within hours of launch), no accessibility (screen-reader users can't even tell which field has the error), or no submit handler (clicking Submit reloads the page and loses the data). This skill prevents all four failures.

## When to use this skill

Run this skill when:
- `lp-workspace/02-strategy/ia.json` has at least one section of type `form`, `lead-capture`, `cta-with-form`, `contact`, `newsletter`, or `pricing` (with email-for-pricing)
- Implementation exists at `lp-workspace/04-implementation/html/` or `nextjs/`
- The orchestrator reaches Tier 4 after `lp-coder-*`
- The user says "フォーム作って" / "build the lead form" / "validate the form" / "add reCAPTCHA"

Do NOT use this skill when:
- IA has no form sections — nothing to do
- Implementation files don't exist — route to `lp-coder-*`
- The user wants only the UI fields without validation/submission (rare; usually a mistake)

## Inputs

Required:
1. `lp-workspace/02-strategy/ia.json` — to locate which sections need forms.
2. `lp-workspace/00-brief.json` — pulls `conversion.formFields[]` (which fields to collect: name, email, company, phone, message, custom), `conversion.successBehavior` (redirect URL vs inline thank-you), and `conversion.endpoint` (placeholder for the user's backend). WHY: collecting MORE fields than necessary reduces conversion by ~5–10% per extra field; this skill enforces what the brief says, not what feels comprehensive.
3. `lp-workspace/04-implementation/html/` OR `nextjs/` — files to edit.

Optional:
4. `lp-workspace/02-strategy/copy.json` — for form headlines, button labels, success messages, and error messages in the project language.
5. `lp-workspace/03-design/design-tokens.json` — for error color, success color (already used in CSS but referenced for any custom states).
6. `lp-workspace/02-strategy/conversion-flow.json` — `copyDirection` and microcopy hints.

If required inputs are missing, halt:

```
フォーム実装には以下が必要です：
- lp-workspace/02-strategy/ia.json [✓ or 不足 → lp-information-architect]
- lp-workspace/00-brief.json (conversion.formFields[]) [✓ or 不足 → lp-brief-intake]
- lp-workspace/04-implementation/html/ or nextjs/ [✓ or 不足 → lp-coder-*]
```

## Process

### Step 1. Validate upstream and identify every form section

Read IA. For each section of type `form` / `lead-capture` / `cta-with-form` / `contact` / `newsletter` / `pricing-with-form`, identify:
- The section ID (becomes the form ID)
- The field list (from `brief.conversion.formFields[]` or per-section overrides)
- The success behavior (redirect URL or inline thank-you)
- The endpoint placeholder

WHY per-section: a single LP often has both a hero email capture (1 field, frictionless) AND a contact form at the bottom (4–5 fields, qualified leads). They're different conversions and need different treatments.

### Step 2. Decide fields per form using the LESS-IS-MORE rule

For each form, the FINAL field set is the minimum needed to:
1. Trigger the conversion event downstream (the brief's `conversion.targetCV`)
2. Let sales/marketing follow up appropriately
3. Comply with any regulatory requirement (e.g. Japanese 特定電子メール法 for marketing email requires consent checkbox)

Default fields by form type:
- **Newsletter / hero email** — email only. Optional: first name. NEVER more.
- **Lead capture (top-of-funnel)** — name + email + (company OR phone, pick one based on B2B vs B2C).
- **Contact / inquiry** — name + email + company + message. Optionally phone.
- **Demo request / pricing inquiry (B2B)** — name + work email + company + role/title + (team size OR message). 5 fields max.

WHY this discipline: every additional field cuts conversion. The empirical research (HubSpot, Unbounce, Marketo studies) consistently shows ~5% drop per extra field. The brief's `formFields[]` should be respected, but if the user added a 7-field contact form, flag it for review.

### Step 3. Generate semantic, accessible markup

For each form, emit HTML (or JSX) like:

```html
<form id="form-{section-id}" novalidate data-endpoint="{brief.conversion.endpoint || '/api/lead'}" data-success="{brief.conversion.successBehavior || 'inline'}" data-success-redirect="{brief.conversion.successRedirect || ''}">
  <div class="field">
    <label for="form-{section-id}-name" class="block text-sm font-medium text-neutral-800">お名前 <span class="text-danger-600" aria-hidden="true">*</span><span class="sr-only">(必須)</span></label>
    <input
      id="form-{section-id}-name"
      name="name"
      type="text"
      required
      autocomplete="name"
      aria-invalid="false"
      aria-describedby="form-{section-id}-name-error"
      class="mt-1 w-full px-4 py-3 border border-neutral-300 rounded-lg text-base focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-transparent aria-[invalid=true]:border-danger-500"
    />
    <p id="form-{section-id}-name-error" class="hidden mt-1 text-sm text-danger-600" role="alert"></p>
  </div>

  <div class="field">
    <label for="form-{section-id}-email" class="block text-sm font-medium text-neutral-800">メールアドレス <span class="text-danger-600" aria-hidden="true">*</span><span class="sr-only">(必須)</span></label>
    <input
      id="form-{section-id}-email"
      name="email"
      type="email"
      required
      inputmode="email"
      autocomplete="email"
      aria-invalid="false"
      aria-describedby="form-{section-id}-email-error"
      class="mt-1 w-full px-4 py-3 border border-neutral-300 rounded-lg text-base focus:outline-none focus:ring-2 focus:ring-primary-500 aria-[invalid=true]:border-danger-500"
    />
    <p id="form-{section-id}-email-error" class="hidden mt-1 text-sm text-danger-600" role="alert"></p>
  </div>

  <!-- Honeypot — visually hidden but visible to bots -->
  <div aria-hidden="true" class="sr-only" style="position: absolute; left: -9999px;">
    <label for="form-{section-id}-website">Website</label>
    <input id="form-{section-id}-website" name="website" type="text" tabindex="-1" autocomplete="off" />
  </div>

  <!-- Consent (required in JP for marketing email) -->
  <div class="field">
    <label class="flex items-start gap-2 text-sm text-neutral-700">
      <input name="consent" type="checkbox" required class="mt-1" />
      <span><a href="/privacy" class="underline">プライバシーポリシー</a>に同意します</span>
    </label>
  </div>

  <button type="submit" class="w-full mt-4 px-6 py-3 min-h-[44px] bg-primary-600 hover:bg-primary-700 text-white font-semibold rounded-lg disabled:opacity-50 disabled:cursor-not-allowed">
    送信する
  </button>

  <p id="form-{section-id}-status" class="mt-4 text-sm" role="status" aria-live="polite"></p>
</form>
```

Rules:
- Every input has an associated `<label>` (visible, not just `placeholder` — placeholders disappear on focus and accessibility-fail).
- `required` AND `aria-invalid="false"` initially.
- Each error message has a stable `id`, is initially `hidden`, has `role="alert"`, and is linked from the input via `aria-describedby`.
- `autocomplete` attributes match the field type (`name`, `email`, `tel`, `organization`, etc.) — browsers and password managers use these to autofill.
- `inputmode` for email (`email`), phone (`tel`), numeric inputs (`numeric`).
- Tap targets: `min-h-[44px]` on inputs and the submit button.
- Submit button has clear text — never "Submit" alone; use action-revealing copy from `copy.json` or `conversion-flow.json`.
- A live region (`role="status" aria-live="polite"`) under the submit button so screen readers announce submission state.
- Honeypot field is OUTSIDE the visible flow (`sr-only` + `position: absolute; left: -9999px;`) and has `tabindex="-1"` so keyboard users can't accidentally land in it.
- Consent checkbox is required where the LP collects email for marketing.

WHY `novalidate`: the form opts out of the browser's default error bubbles so the skill's custom messages (which are localized, styled, and accessible) are the only ones shown.

### Step 4. Implement real-time client-side validation

Add to `scripts/main.js` (HTML) or a Client Component (Next.js):

```js
function validateField(input) {
  const value = input.value.trim();
  const name = input.name;
  let error = '';
  if (input.required && !value) {
    error = '入力してください';
  } else if (name === 'email' && value && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value)) {
    error = '正しいメールアドレスを入力してください';
  } else if (name === 'phone' && value && !/^[\d\-+()\s]{8,}$/.test(value)) {
    error = '正しい電話番号を入力してください';
  } else if (input.type === 'checkbox' && input.required && !input.checked) {
    error = 'チェックしてください';
  } else if (name === 'name' && value.length > 100) {
    error = 'お名前は100文字以内で入力してください';
  } else if (name === 'message' && value.length > 2000) {
    error = 'メッセージは2000文字以内で入力してください';
  }
  const errorEl = document.getElementById(input.getAttribute('aria-describedby'));
  if (error) {
    input.setAttribute('aria-invalid', 'true');
    if (errorEl) {
      errorEl.textContent = error;
      errorEl.classList.remove('hidden');
    }
    return false;
  } else {
    input.setAttribute('aria-invalid', 'false');
    if (errorEl) {
      errorEl.textContent = '';
      errorEl.classList.add('hidden');
    }
    return true;
  }
}

document.querySelectorAll('form[id^="form-"]').forEach((form) => {
  // Validate on blur, re-validate on input after first blur
  form.querySelectorAll('input, textarea, select').forEach((input) => {
    let touched = false;
    input.addEventListener('blur', () => { touched = true; validateField(input); });
    input.addEventListener('input', () => { if (touched) validateField(input); });
  });
  form.addEventListener('submit', onSubmit);
});
```

Rules:
- Validate on `blur` first; re-validate on `input` ONLY after first blur. WHY: validating before the user finishes typing feels hostile ("you got it wrong before you finished").
- Messages are specific and helpful: "正しいメールアドレスを入力してください" beats "Invalid". Tell the user what's expected.
- Validate length limits to prevent denial-of-service via huge payloads.
- Localize: Japanese projects use Japanese messages; English projects use English.

### Step 5. Implement the submit handler

```js
async function onSubmit(e) {
  e.preventDefault();
  const form = e.currentTarget;
  const statusEl = form.querySelector('[role="status"]');

  // Honeypot — silent rejection
  if (form.querySelector('input[name="website"]').value) {
    statusEl.textContent = '送信しました'; // pretend success to bots
    return;
  }

  // Validate every field
  let allValid = true;
  form.querySelectorAll('input, textarea, select').forEach((input) => {
    if (input.name !== 'website' && !validateField(input)) allValid = false;
  });
  if (!allValid) {
    statusEl.textContent = '';
    // Focus first invalid field
    form.querySelector('[aria-invalid="true"]')?.focus();
    return;
  }

  // Disable submit, show progress
  const submitBtn = form.querySelector('button[type="submit"]');
  submitBtn.disabled = true;
  const originalLabel = submitBtn.textContent;
  submitBtn.textContent = '送信中…';
  statusEl.textContent = '';

  // reCAPTCHA v3 stub (uncomment when site key is configured)
  // const token = await grecaptcha.execute('YOUR_SITE_KEY', { action: 'submit' });

  try {
    const fd = new FormData(form);
    // fd.append('recaptchaToken', token);
    const res = await fetch(form.dataset.endpoint, { method: 'POST', body: fd });
    if (!res.ok) throw new Error('Network error');

    if (form.dataset.success === 'redirect' && form.dataset.successRedirect) {
      window.location.href = form.dataset.successRedirect;
    } else {
      form.reset();
      statusEl.textContent = '送信ありがとうございました。担当よりご連絡いたします。';
      statusEl.className = 'mt-4 text-sm text-success-700';
    }
  } catch (err) {
    statusEl.textContent = '送信に失敗しました。時間をおいて再度お試しください。';
    statusEl.className = 'mt-4 text-sm text-danger-700';
  } finally {
    submitBtn.disabled = false;
    submitBtn.textContent = originalLabel;
  }
}
```

Rules:
- Always `preventDefault()` so the page doesn't reload.
- Disable submit button during request to prevent double-submit.
- Show progress to the live region so screen readers announce it.
- On success: redirect OR reset form + show inline thank-you (per brief).
- On failure: keep data in form, show a friendly retry message.
- Honeypot caught: fake success so bots don't probe variations.

### Step 6. reCAPTCHA v3 stub

Add `<script src="https://www.google.com/recaptcha/api.js?render=YOUR_SITE_KEY" defer></script>` to `<head>` and document the site-key swap in `forms-config.json`. WHY v3 not v2: v3 is invisible to users (no "click the bus" checkpoint) and scores submissions; v2 hurts conversion. Reality: the key is a placeholder — the user must register the site at https://www.google.com/recaptcha/admin and replace `YOUR_SITE_KEY`.

For Next.js, prefer a dedicated package (`react-google-recaptcha-v3`) and pass the key from `process.env.NEXT_PUBLIC_RECAPTCHA_SITE_KEY`.

### Step 7. Server-side stub

For HTML: document in `forms-config.json` that the endpoint (`/api/lead`) expects POST `multipart/form-data` with fields { name, email, ... } and should:
- Verify reCAPTCHA token server-side (call Google's verify endpoint with your secret key).
- Re-validate all fields (NEVER trust client validation).
- Reject if honeypot field is non-empty.
- Store the lead (DB, CRM, email).
- Return JSON `{ ok: true }` (200) or `{ ok: false, error: '...' }` (4xx).

For Next.js: write `app/api/lead/route.ts` as a working stub that logs and returns 200, with a TODO marker for the user to swap in their real handler. Keep it minimal — fully wiring the backend is out of scope.

### Step 8. Write `04-implementation/forms-config.json`

Document every form so the user (or their dev team) knows what to wire:

```json
{
  "forms": [
    {
      "id": "form-hero",
      "sectionId": "hero",
      "fields": [
        { "name": "email", "type": "email", "required": true, "label": "メールアドレス", "autocomplete": "email", "validation": "email-format" }
      ],
      "endpoint": "/api/lead",
      "method": "POST",
      "contentType": "multipart/form-data",
      "successBehavior": "inline",
      "successMessage": "ありがとうございました。詳細をお送りしました。",
      "honeypotField": "website",
      "recaptchaVersion": "v3",
      "recaptchaSiteKey": "YOUR_SITE_KEY (TODO: register site at https://www.google.com/recaptcha/admin and replace)",
      "serverExpectations": [
        "Verify recaptchaToken with Google secret key",
        "Reject if honeypot field 'website' is non-empty",
        "Re-validate fields server-side",
        "Persist lead",
        "Return { ok: true } on success"
      ]
    },
    {
      "id": "form-contact",
      "sectionId": "contact",
      "fields": [
        { "name": "name", "type": "text", "required": true, "label": "お名前", "autocomplete": "name", "validation": "non-empty, max 100" },
        { "name": "email", "type": "email", "required": true, "label": "メールアドレス", "autocomplete": "email", "validation": "email-format" },
        { "name": "company", "type": "text", "required": false, "label": "会社名", "autocomplete": "organization" },
        { "name": "message", "type": "textarea", "required": true, "label": "お問い合わせ内容", "validation": "non-empty, max 2000" },
        { "name": "consent", "type": "checkbox", "required": true, "label": "プライバシーポリシーに同意します" }
      ],
      "endpoint": "/api/contact",
      "method": "POST",
      "contentType": "multipart/form-data",
      "successBehavior": "redirect",
      "successRedirect": "/thank-you",
      "honeypotField": "website",
      "recaptchaVersion": "v3"
    }
  ]
}
```

### Step 9. Report back

```
フォーム実装が完了しました：
フォーム数: [N]
セクション: [list of section IDs]
バリデーション: blur時 + 修正中リアルタイム / 日本語エラーメッセージ
スパム対策: おとり欄（honeypot）+ reCAPTCHA v3 (キー要差替)
アクセシビリティ: label / aria-invalid / aria-describedby / live region 配置済み
送信先: {endpoint} (TODO: 実装側でハンドラ準備)

修正ファイル: lp-workspace/04-implementation/{html or nextjs}/
設定: lp-workspace/04-implementation/forms-config.json

次のステップ:
1. reCAPTCHA サイトキーを発行して YOUR_SITE_KEY を置換
2. /api/lead の本実装をバックエンドチームに渡す
3. a11y-auditor → cross-browser-tester で検証
```

## Output

**Files modified:** form sections in `lp-workspace/04-implementation/html/index.html` (and `scripts/main.js`) or Next.js form components and `app/api/*/route.ts`.

**File written:** `lp-workspace/04-implementation/forms-config.json` — per-form documentation.

## Quality checks

Before declaring done:
- [ ] Every form section in IA has a real form implemented
- [ ] Every input has a visible `<label>` (placeholders are NOT a label substitute)
- [ ] `required` AND `aria-invalid` start at `false`
- [ ] Each error message has `role="alert"` and is linked from the input via `aria-describedby`
- [ ] `autocomplete` and `inputmode` attributes are set correctly per field
- [ ] Validation runs on blur first, then on input after first blur
- [ ] Error messages are specific and helpful, in the project language
- [ ] Honeypot field exists and is visually hidden + `tabindex="-1"`
- [ ] reCAPTCHA v3 script tag included (key marked TODO if user hasn't supplied)
- [ ] Submit handler `preventDefault`s, disables button during request, shows status in `role="status"` live region
- [ ] Success behavior matches brief (`redirect` URL or inline message)
- [ ] Form does NOT reload the page on submit
- [ ] Tap targets (inputs, submit) ≥ 44px height
- [ ] `forms-config.json` documents every field, endpoint, expectation
- [ ] No `console.log` left in submit handler
- [ ] If overwriting prior config, `.backup` exists

If any check fails, do NOT report success — fix it.

## References

- `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/workspace-schema.md`
- `skills/lp-information-architect/SKILL.md` — upstream; form sections
- `skills/lp-brief-intake/SKILL.md` — upstream; `formFields[]`, `successBehavior`
- `skills/copywriting-generator/SKILL.md` — upstream; labels, button copy, success messages
- `skills/lp-coder-html/SKILL.md`, `skills/lp-coder-nextjs/SKILL.md` — upstream; baseline forms to upgrade
- `skills/a11y-auditor/SKILL.md` — sibling; verifies form accessibility
- `skills/legal-compliance-checker/SKILL.md` — downstream; verifies 特商法 / 個情法 disclosure links from form
- `skills/conversion-tracking-setup/SKILL.md` — downstream; fires CV event on successful submit
