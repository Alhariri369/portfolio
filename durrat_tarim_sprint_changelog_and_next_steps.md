# Durrat Tarim — Fix Sprint Changelog & Next Steps

> Written for easy mobile reading on GitHub while away from the laptop.
> Date: 2026-12-21

---

## Executive Summary & Audit Scores

Before this sprint, a full read-only audit of `durrat_tarim_django`, `portfolio`, and sibling repos under `E:\Git_files\` concluded:

- **Verdict:** Run a focused 1–2 day fix + packaging sprint, then **stop feature expansion** (skip Milestone 6 analytics dashboard and Milestone 7 English storefront unless the business owner explicitly requests them).
- **Pre-sprint Live Storefront (`durrattarim.com`):** `6.8 / 10` (launch-blocking bugs found).
- **Engineering Signal:** `8.3 / 10` (flagship-grade Django 6 code, custom integrations, 335+ tests, RLS automation).
- **Pre-sprint Portfolio Listing:** `5.5 / 10` (unfeatured, generic *"Retail Operations Web App"* copy, missing links, only 3 skills, stale README).

---

## 1. Completed Changes — `durrat_tarim_django`

**Local commits:** `7de3fa1` (previously pushed to `origin/dev/integration`) and `e8059d6` on branch `dev/integration` (**NOT pushed yet** — awaiting your confirmation & env check).
**Diff summary (`7de3fa1`):** `29 files changed, 340 insertions(+), 3773 deletions(-)`.
**Diff summary (`e8059d6`):** `21 files changed, 1515 insertions(+), 23 deletions(-)`.
`dev/integration` is now **1 commit ahead** of `origin/dev/integration` (`e8059d6`).

### Launch-Blocking Fixes
- **Yemeni & Saudi mobile validation (`support/forms.py`, `support/tests.py`)**
  - Replaced Saudi-only `^05\d{8}$` validator with `^(?:(?:\+|00)?967|0)?7[01378]\d{7}$|^(?:(?:\+|00)?966|0)5\d{8}$`.
  - Added `ContactForm.clean_phone()` to strip spaces/hyphens before validating.
  - Updated placeholder and Arabic error message to cover Yemeni (`77XXXXXXX` / `+967...`) and Saudi (`05XXXXXXXX`) numbers.
- **Dynamic WhatsApp number (`catalog/whatsapp.py`, `catalog/test_utils.py`)**
  - Added `get_whatsapp_number()` to read `StoreSettings.whatsapp_number` (stripping whitespace/`+`) with fallback to `WHATSAPP_NUMBER` (`967783278181`).
  - Updated `whatsapp_url()` to use the dynamic number.
- **Auth security, Arabic localization & UX (`accounts/views.py`, `catalog/views.py`, `templates/partials/header.html`, `templates/login.html`, `accounts/tests.py`)**
  - Enforced **POST-only logout** (`@require_POST`) and replaced desktop + mobile logout `<a>` links with CSRF-protected `<form method="post">` buttons.
  - Localized all English auth errors/messages to Arabic.
  - Removed email enumeration on `register`: duplicate emails now redirect to `account_email_verification_sent` with the same neutral Arabic message as new signups.
  - Added `_client_ip(request)` reading the first IP from `HTTP_X_FORWARDED_FOR` (falling back to `REMOTE_ADDR`) for login lockout and verification resend cooldowns.
  - Unified email verification checks in `accounts/views.py` and `catalog/views.py` to require `verified=True, primary=True` (matching `support/views.py`).
  - Added password reset link (`{% url 'account_reset_password' %}`) to `templates/login.html`.
- **Durable storage guard (`catalog/image_storage.py`, `catalog/test_storage.py`)**
  - `_require_durable_storage()` now requires **both** `IMAGEKIT_PRIVATE_KEY` **and** `IMAGEKIT_URL_ENDPOINT` before allowing `/tmp` `MEDIA_ROOT` in production.
- **Console logging (`durrat_tarim/settings.py`)**
  - Added `LOGGING` dict with stdout `StreamHandler`, `root` at `INFO`, and `django.request` at `WARNING`.
- **Empty-state SEO CTA (`templates/catalog/partials/product_grid.html`)**
  - Changed empty catalog link from `noindex` `product-search` to canonical `product-list`.
- **Docker volume (`compose.yaml`)**
  - Mounted `uploads_data:/app/uploads` on the `web` service and declared `uploads_data` under `volumes:`.

### Cleanup, Dependencies & CI
- **Removed stale/dead files:**
  - `static/js/slider.js.gz` & `static/js/slider.js.br` (WhiteNoise was serving stale precompressed Aug 2026 JS over newer `slider.js`).
  - `static/js/theme.js.gz` & `static/js/theme.js.br`.
  - `static/js/main.js`, `static/css/test_output.css`, `pnpm-lock.yaml`, `supabase/functions/todos/index.ts` (and empty `supabase/` directory).
- **Cleaned unused dependencies:**
  - Removed `django-storages[s3]` from `pyproject.toml` and ran `uv lock` (removed 7 transitive packages: `boto3`, `botocore`, `django-storages`, `jmespath`, `python-dateutil`, `s3transfer`, `six`).
  - Synced `requirements.txt` with `pyproject.toml` runtime dependencies.
  - Removed unused `@supabase/server` from `package.json`.
- **CI release gate (`.github/workflows/ci.yml`)**
  - Added `uv run python manage.py check --deploy` step (`DJANGO_DEBUG=False`) inside `test-and-lint`.
- **Tailwind CSS rebuilt:**
  - `npm run build` compiled `static/css/output.css` cleanly (`tailwindcss v4.3.3`, `494ms`).
- **README rewritten (`README.md`)**
  - Updated for Django `6.0.6`, Python `3.13+`, `uv`, `ruff`, Tailwind CSS v4.3.3, Supabase Postgres + `harden_postgres_rls`, ImageKit, Resend, WhatsApp concierge flow, recursive CTE categories, Docker Compose profiles, GitHub Actions CI + `migrate-prod`, Mermaid architecture diagram, tradeoffs, and note on retained `StoreSettings.dark_color_*` / `static/js/theme.js`.

### Verification Results (`durrat_tarim_django`)
- `uv run ruff check .` -> **All checks passed!**
- `uv run python manage.py makemigrations --check --dry-run` -> **No changes detected**
- `uv run python manage.py check` -> **0 issues**
- `DJANGO_DEBUG=False uv run python manage.py check --deploy` -> **0 issues**
- `uv run python manage.py test -v 1` -> **348 / 348 passed** (337 pre-dashboard + 11 new dashboard/ErrorLog tests; final `dashboard` suite **19 / 19 OK in `46.374s`** after fixing `Replace(..., output_field=TextField())`)

### Built-In Observability, Release Log & `/dashboard/logs/` (`e8059d6`)
- **`ErrorLog` model, migration & admin (`dashboard/models.py`, `dashboard/migrations/0001_initial.py`, `dashboard/admin.py`)**
  - UUID PK (`short_code` = first 8 uppercase hex chars), `status_code`, `exception_type`, `message`, `traceback`, `method`, `path`, scrubbed `query_params`, nullable `user` FK + `user_email_snapshot`, `ip_address`, `user_agent`, `resolved`, composite indexes.
  - Read-only Django Admin (`has_add_permission = False`) with `mark_resolved` / `mark_unresolved` bulk actions.
- **Fail-safe 5xx logging (`dashboard/error_logging.py`, `dashboard/middleware.py`, `durrat_tarim/views.py`, `durrat_tarim/urls.py`, `templates/500.html`)**
  - `scrub_query_params()` / `scrub_text()` redact sensitive keys and `Bearer`/key=value secrets before storage.
  - Logs `error_id` + details to `stdout` **first** so correlation IDs survive PostgreSQL outages; wraps `ErrorLog.objects.create()` in `try/except` and deduplicates per request.
  - `ErrorLoggingMiddleware` captures unhandled 5xx exceptions (ignores `Http404`, `PermissionDenied`, `SuspiciousOperation`).
  - `handler500 = "durrat_tarim.views.error_500"` renders standalone `500.html` without calling DB-touching context processors, displays copyable UUID, and sets `X-Error-ID` header.
- **Upgraded `/dashboard/` & dedicated `/dashboard/logs/` (`dashboard/changelog.py`, `dashboard/views.py`, `dashboard/urls.py`, `templates/dashboard/index.html`, `templates/dashboard/logs.html`)**
  - Curated Arabic `RELEASE_LOG` (v1.0–v1.4) + runtime `build_info` badge (Django version, environment, `VERCEL_GIT_COMMIT_SHA[:7]`).
  - Dashboard cards for unresolved 5xx error badge, latest 5 errors, and latest 8 staff `LogEntry` actions.
  - Dedicated staff-only `/dashboard/logs/` with `errors` tab (UUID prefix/full search via hyphen-stripped `Replace(Cast(...), output_field=TextField())`, error type, user email, status, date range, pagination, expandable tracebacks, POST-only resolve toggle with open-redirect guard) and `activity` tab (`LogEntry` filters for action, model, user, text, date range).
- **Maintenance command (`dashboard/management/commands/prune_error_logs.py`)**
  - Supports `--days` (default `30`, min `1`), `--resolved-only`, and `--dry-run`.
- **Docs & CSS**
  - Updated `README.md` and rebuilt `static/css/output.css` (`tailwindcss v4.3.3`, `1s`).

---

## 2. Completed Changes — `portfolio`

- Updated `app/seed.py`:
  - Added `CI/CD` skill under `DevOps`.
  - Upgraded `durrat-tarim-retail-app` to **`featured: True`**.
  - Retitled to ***"Durrat Tarim — Arabic-First E-Commerce Catalog & Concierge Platform"*** (with matching idiomatic Arabic title/summary/description).
  - Set `live_url` (`https://durrattarim.com`) and `repo_url` (`https://github.com/Alhariri369/durrat-tarim-django`).
  - Expanded linked skills from 3 to 9: `Python`, `Django`, `PostgreSQL`, `Supabase`, `Tailwind CSS`, `Docker`, `Git`, `GitHub`, `CI/CD`.
  - Updated the `Durrat Tarim` experience entry to match shipped production scope and 337 automated tests.
- Added this document (`durrat_tarim_sprint_changelog_and_next_steps.md`) and pushed both files to `origin/main` (without touching unrelated local working tree files).

---

## 3. Next Steps When Back at the Laptop

### Priority 1 — Verify Vercel Env Vars (Preview & Production)
Confirm these keys are set and non-empty in Vercel project `durrat_tarim`:
- `DJANGO_SECRET_KEY`
- `USE_REMOTE_DB=True`
- `POSTGRES_HOST`, `POSTGRES_DB`, `POSTGRES_PORT`, `POSTGRES_PASSWORD`
- `POSTGRES_USER` (Supabase pooler format: `postgres.<project-ref>` — for prod: `postgres.hbgsgxkpduavzcqlrtax`)
- `IMAGEKIT_PRIVATE_KEY` **and** `IMAGEKIT_URL_ENDPOINT` (both now strictly required for prod uploads)
- `RESEND_API_KEY`
- `GOOGLE_CLIENT_ID` and `GOOGLE_CLIENT_SECRET` (if Google sign-in is enabled)

### Priority 2 — Push `durrat_tarim_django` & Release to Production
Once env vars are confirmed, run:

```powershell
# 1. Push dev/integration (includes e8059d6 dashboard logs & migration)
git -C e:\Git_files\durrat_tarim_django push origin dev/integration

# 2. Test preview deployment at https://dev.durrattarim.com
#    Check: home, categories, product grid, contact form with Yemeni phone,
#    POST logout button, password reset link, Arabic auth error messages,
#    /dashboard/ release log + build SHA badge, and /dashboard/logs/ tabs & filters.

# 3. Merge into main and push (triggers CI Release Gate + migrate-prod -> creates error_logs + runs harden_postgres_rls)
git -C e:\Git_files\durrat_tarim_django checkout main
git -C e:\Git_files\durrat_tarim_django merge --no-ff dev/integration
git -C e:\Git_files\durrat_tarim_django push origin main

# 4. Run live smoke test against production
uv --directory e:\Git_files\durrat_tarim_django run python scripts/smoke_test.py --base-url https://durrattarim.com
```

### Priority 3 — Re-seed Live Portfolio DB
```bash
docker compose exec app python -m app.seed
```

### Priority 4 — Add Screenshots to Portfolio (`https://hariri-dev.com/admin`)
Upload 3–5 annotated screenshots (with English + Arabic `alt` text for global reviewers) under **ProjectImage** for `durrat-tarim-retail-app`:
1. RTL Storefront home & hero banner
2. Category hierarchy & Amazon-style compact product grid
3. Product detail page with SAR/YER pricing & WhatsApp concierge CTA
4. Django Admin dashboard (`StoreSettings`, category tree, ticket queue)
5. Architecture diagram (from `durrat_tarim_django/README.md`)

### Priority 5 — Update CVs & Cover Letter (`personal-files/`)
Update the PDFs in `E:\Git_files\portfolio\personal-files\` to use:
- New title: *Durrat Tarim — Arabic-First E-Commerce Catalog & Concierge Platform*
- Live URL: `https://durrattarim.com`
- Key metrics: Django 6.0, Supabase PostgreSQL + RLS hardening, recursive CTE, ImageKit + Resend custom backends, 337 automated tests, GitHub Actions CI/CD.

### Optional Post-Launch Hardening (Only If Needed)
- Provision Upstash Redis and set `REDIS_URL` in Vercel for cross-instance shared rate limiting and settings cache invalidation.
- Narrow `.vercel.app` wildcard in `ALLOWED_HOSTS` / `CSRF_TRUSTED_ORIGINS` if preview host scoping is desired.
- Remove the old unused `durrat-tarim-dev` Vercel project and re-link local `.vercel` to `durrat_tarim`.
- Check GitHub branch `durrat_tarim_django` CI steps if you also want Tailwind freshness, `collectstatic`, or `pip-audit` checks added later.
