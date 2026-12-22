# Job-Readiness Plan & Durrat Tarim Closure

> Single source of truth for what is done and what to execute next (mobile-friendly on GitHub).
> Updated: 2026-12-22

---

## Current Status

- **`durrat_tarim_django` is DONE, merged to `main`, live at `https://durrattarim.com`, and closed.** Do not add features or spend more dev cycles on it.
- **Core Rule:** Build **0 new projects** until Steps 1–4 are complete and **50–80 targeted applications** are sent.
- **Why applications stalled before:** Packaging and visibility gaps (your #1 CV project is private on GitHub, top repos have blank descriptions, CVs omit live/portfolio/LinkedIn links and key ATS terms), not lack of engineering ability.

---

## The Plan (5 Steps, In Order)

### Step 1 — Audit & Publish `idea-management-system-backend` (Day 1)
Your #1 CV backend project is currently **private** on GitHub, so recruiters and engineers cannot inspect it.

- [ ] Inspect `E:\Git_files\idea-management-system-backend` for secrets, API keys, and tracked local/binary files (`papers.db`, `vector_index.faiss`, `.env`, `.err`).
- [ ] Untrack any sensitive or generated files and add them to `.gitignore` (scrub git history only if real secrets were ever committed).
- [ ] Check basic endpoint/auth safety and write a concise, recruiter-friendly `README.md` (stack, architecture, local setup, key backend highlights).
- [ ] Switch `Alhariri369/idea-management-system-backend` from **Private** to **Public** on GitHub.

### Step 2 — Clean Up GitHub Profile (Day 1, ~20 min)
Make your GitHub profile signal a focused backend engineer within 5 seconds.

- [ ] Add crisp 1-line descriptions and live homepage URLs to:
  - `durrat-tarim-django` (`https://durrattarim.com`)
  - `idea-management-system-backend`
  - `portfolio` (`https://hariri-dev.com`)
- [ ] Pin those exact 3 repositories at the top of your GitHub profile.
- [ ] Privatize or archive the 12+ noisy homework/tutorial repos (`cv_homework`, `auto_clicker`, `Number_gue...`, duplicate `bottom_nav`, etc.).

### Step 3 — Refresh Live Portfolio at `hariri-dev.com` (Day 1–2, ~30 min)
The updated `app/seed.py` (featured bilingual Durrat Tarim showcase + 9 skills + links) is already pushed to `origin/main`. Sync the live server and add visuals.

- [ ] On the production server, re-seed the DB:
  ```bash
  docker compose exec app python -m app.seed
  ```
- [ ] Open `https://hariri-dev.com/admin` and upload 3–5 screenshots under **ProjectImage** for `durrat-tarim-retail-app` (English + Arabic `alt` text):
  1. RTL storefront home & hero banner
  2. Category hierarchy & compact product grid
  3. Product detail page (SAR/YER pricing + WhatsApp concierge CTA)
  4. Staff `/dashboard/` release log & `/dashboard/logs/` 5xx observability panel
  5. Django Admin (`StoreSettings`, category tree, ticket queue)
- [ ] Verify `https://hariri-dev.com` displays Durrat Tarim as **Featured** with live URL, GitHub URL, and all 9 skills.

### Step 4 — Rewrite CV, Intern Resume & Cover Letter (Day 2)
Update all 3 career documents in `E:\Git_files\portfolio\personal-files\` (`Software Engineer CV.pdf`, `Software Engineering Intern Resume.pdf`, `Software Engineer Cover Letter.pdf`).

- [ ] Add clickable header links to every document: `https://hariri-dev.com`, `https://durrattarim.com`, GitHub, and LinkedIn.
- [ ] Replace the vague 2-line Durrat Tarim entry with concrete shipped metrics:
  - **Title:** *Durrat Tarim — Arabic-First E-Commerce Catalog & Concierge Platform*
  - **Proof points:** Django 6.0, Supabase PostgreSQL with automated RLS hardening, recursive CTE category tree, custom ImageKit & Resend backends, fail-safe 5xx UUID `ErrorLog` + staff `/dashboard/logs/`, GitHub Actions CI + automated production migrations, **348 automated tests**.
- [ ] Add missing ATS keywords explicitly: `SQL`, `REST APIs`, `CI/CD`, `GitHub Actions`, `pytest`, `PostgreSQL`, `Docker`.
- [ ] Export clean, single-column ATS-friendly PDFs and test every hyperlink.

### Step 5 — Send 50–80 Targeted Remote / MENA Backend Applications (Weeks 1–3)
Focus on landing interviews and income ASAP with the upgraded package.

- [ ] Send 5–10 targeted applications per day across LinkedIn, Indeed, Wuzzuf, Wellfound, and direct company career pages.
- [ ] Target Python / Django / FastAPI / Junior Backend / Backend Intern-to-Full-Time remote and MENA roles.
- [ ] Track applications (company, role, URL, date, status) and follow up once after 5–7 days.

---

## Optional Step 6 — Only *After* Applications Are Rolling

Do **not** start this before Steps 1–4 are shipped and Step 5 is underway.

If you want one additional showcase while interviewing, build an **API-only** backend service (minimal/no UI — either standalone or evolved from `scholarship-finder`) focused purely on the remaining backend JD gap:
- Async job queues & background workers (`Redis` + `Celery` or `ARQ`)
- Signed webhooks + idempotency keys
- PostgreSQL row-level locking (`SELECT FOR UPDATE`)
- Retry backoff & dead-letter queue (DLQ)

---

## Completed Archive (Already Shipped)

### `durrat_tarim_django` — Shipped & Permanently Closed (`main` through `ea23610`)
- **Launch-blocking fixes & auth hardening (`7de3fa1`):** Yemeni + Saudi phone validation (`support/forms.py`), dynamic WhatsApp number from `StoreSettings` (`catalog/whatsapp.py`), POST-only CSRF logout, localized Arabic auth messages, anti-enumeration registration flow, `HTTP_X_FORWARDED_FOR` lockout IP detection, password reset link, strict ImageKit durable storage guard, stdout console logging, canonical empty-state CTA, Docker uploads volume, removed stale `.gz`/`.br` assets & unused deps (`django-storages[s3]`, `@supabase/server`), added `check --deploy` to CI.
- **Built-in 5xx observability & staff logs (`e8059d6`, `425abd7`):** Fail-safe `ErrorLog` model with correlation UUID + secret scrubbing, `ErrorLoggingMiddleware`, DB-independent `templates/500.html` + `X-Error-ID`, curated Arabic `RELEASE_LOG` + build SHA badge on `/dashboard/`, staff `/dashboard/logs/` (`errors` + `LogEntry` `activity` tabs), `prune_error_logs` management command, Linux CI temp `MEDIA_ROOT` fix.
- **Final repo cleanup & simplified README (`ea23610`):** Purged 816 unneeded generated/stale tracked files (`staticfiles/`, `static/admin/`, `static/account/`, old docs, `.claude/`), reduced tracked files from **975 to 159**, rewrote `README.md` down to **61 lines**, deleted local untracked junk (`milestone*.md`, `plans/`, `full_plan.md`, `db.sqlite3.bak`).
- **Final verification:** `ruff check .`, `makemigrations --check --dry-run`, `manage.py check`, `DJANGO_DEBUG=False manage.py check --deploy`, `collectstatic --dry-run`, and **348 / 348 automated tests** all passed.

### `portfolio` — Seed Upgraded (`b76b46f`, `dadd5b9` on `origin/main`)
- Added `CI/CD` skill, promoted `durrat-tarim-retail-app` to `featured: True` with bilingual copy, live/repo URLs, 9 linked skills, and updated Durrat Tarim experience entry (`pytest`: 25 passed, 1 skipped).
