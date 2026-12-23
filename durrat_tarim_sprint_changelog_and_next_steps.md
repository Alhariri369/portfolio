# Phone-Ready Job-Search Playbook & Next Steps

> Built to read and execute straight from your phone while at work — zero laptop needed for Tasks 1–5.
> Updated: 2026-12-23

---

## Current Status

- **`durrat-tarim-django` — DONE & CLOSED:** Merged to `main`, live at `https://durrattarim.com`, 348/348 tests passing, repo cleaned to 159 tracked files and 61-line README. Do not spend more dev time on it.
- **`graduation_ideas_analyzer` — DONE & PUSHED (`18a2e6c`):** Cleaned, untracked `.err`/`papers.db`/`vector_index.faiss`/`.vscode/`, added `.env.example`, fixed 5 small bugs (sync schema, dead stub, debug print, offline fail-fast, SQLAlchemy upsert refresh), rewrote README, **20/20 offline tests passing**, pushed to `https://github.com/Alhariri369/graduation_ideas_analyzer`. Older April 2026 PyTorch repo (`idea_management_system_backend`) stays private.
- **`portfolio/app/seed.py` — UPDATED & PUSHED:** Both `durrat-tarim-retail-app` and `graduation-projects-platform` are now featured with live/repo URLs and accurate skills.
- **GitHub Repo Cleanup — DONE:**
  - Updated descriptions, live URLs, and topics on `durrat-tarim-django`, `graduation_ideas_analyzer`, and `portfolio`.
  - Privatized **11 homework/beginner repos** (`flutter_homeworks`, `bottom_navbar_homework`, `bottom_navigation_bar_homework`, `textfield_homework`, `cv_homework`, `auto_clicker`, `Number_guessing_game`, `simple_game_js`, `To-Do-App`, `leon_template`, `prison-System`). Public repo count dropped from **24 to 13**.
  - **One small manual item left:** the CLI token lacked GitHub's `user` scope, so paste your Name/Bio/Website/Location manually on your phone in Task 1 below (takes 1 minute).
- **Core Rule:** Build **0 new projects** until Tasks 1–5 + the quick laptop wrap-up are done and **50–80 targeted applications** are sent.

---

## Phone-Only Checklist (Do While Idle at Work)

### Task 1 — Finish GitHub Profile & Pin Top 3 (3 min)

Open `https://github.com/settings/profile` and paste these exact values (the CLI token couldn't edit user profile fields without the `user` scope):

- **Name:** `Mohammed Alhariri`
- **Bio:**
  ```text
  Backend Developer | Python, FastAPI, Django, PostgreSQL, Docker | Building production APIs & data-driven systems
  ```
- **URL:** `https://hariri-dev.com`
- **Location:** `Yemen (Open to Remote / MENA)`

Then open `https://github.com/Alhariri369` -> **Customize your pins** -> pin **ONLY** these 3 repos:
- [ ] `durrat-tarim-django`
- [ ] `graduation_ideas_analyzer`
- [ ] `portfolio`

Optional 2-minute cleanup review — these 10 repos are still public; flip any you don't want recruiters seeing to **Private** (Repo -> Settings -> Danger Zone -> Change visibility):
- Non-fork side/practice repos: `shopify`, `django_quiz`, `MyPersonalJournal`, `GitHub-User-Activity`, `Movie_host`, `idea_management_system`, `retail_sales_analyses`, `url_shortener`
- Forks: `full-stack-fastapi-template`, `project-based-learning`

---

### Task 2 — Upgrade Your LinkedIn Profile (15–20 min, Copy-Paste Ready)

- [ ] **Headline** (copy-paste):
  ```text
  Backend Developer | Python, FastAPI, Django, PostgreSQL, Docker | Building Production APIs & Data-Driven Systems
  ```

- [ ] **About** (copy-paste):
  ```text
  Backend Developer and IT graduate focused on Python, FastAPI, Django, PostgreSQL, and Docker. I build, test, and ship APIs and database-driven web platforms end-to-end.

  Recent shipped work:
  • Durrat Tarim (durrattarim.com): Production Arabic-first RTL Django 6 e-commerce catalog & WhatsApp concierge storefront with Supabase PostgreSQL (RLS hardened), dual SAR/YER pricing, fail-safe 5xx UUID error logging, GitHub Actions CI/CD, and 348 automated tests.
  • Multilingual Research Idea Validator (github.com/Alhariri369/graduation_ideas_analyzer): Async FastAPI backend with INT8-quantized ONNX MiniLM embeddings fitting under 1 GB RAM, FAISS + SQLite + Supabase sync, Gemini fallback, and k6 load tests (300 concurrent reads / 10 writes).

  Portfolio: https://hariri-dev.com | GitHub: https://github.com/Alhariri369
  Open to remote & MENA Backend / Python / Django / FastAPI roles.
  ```

- [ ] **Featured Section** — add these 4 links:
  - `https://hariri-dev.com`
  - `https://durrattarim.com`
  - `https://github.com/Alhariri369/durrat-tarim-django`
  - `https://github.com/Alhariri369/graduation_ideas_analyzer`

- [ ] **Experience: Freelance Backend Developer — Durrat Tarim** (copy-paste):
  ```text
  - Built and deployed an Arabic-first RTL e-commerce catalog and WhatsApp concierge storefront (durrattarim.com) using Django 6.0, Supabase PostgreSQL, Tailwind CSS v4, ImageKit CDN, and Resend.
  - Engineered a recursive-CTE hierarchical category tree, Decimal SAR-to-YER dual-currency pricing, Arabic search normalization, Google OAuth/verified email auth with rate limiting, and fail-safe 5xx UUID error logging with a staff /dashboard/logs/ panel.
  - Automated PostgreSQL RLS hardening, GitHub Actions CI release gates (Ruff, deploy checks, 348 automated tests), and production migrations.
  ```

- [ ] **Experience: Backend Developer — Seiyun University** (copy-paste):
  ```text
  - Built the async FastAPI backend for a multilingual graduation-project proposal validator and archive using SQLAlchemy 2.0, Pydantic v2, Supabase, and SQLite caching.
  - Quantized multilingual MiniLM (ONNX) to INT8 with light-embed/onnxruntime to remove PyTorch bloat and fit Railway's 1 GB RAM limit, paired with FAISS cosine similarity search and Gemini keyword/embedding support.
  - Load-tested with k6 (300 concurrent validators and 300-read / 10-write mixed load) and added runtime timing/RSS metrics plus offline unit and API contract tests.
  ```

- [ ] **Top Skills** (add in this order so ATS/recruiter search hits them):
  `Python`, `FastAPI`, `Django`, `PostgreSQL`, `SQL`, `REST APIs`, `Docker`, `SQLAlchemy`, `CI/CD`, `GitHub Actions`, `pytest`, `Supabase`, `FAISS`

- [ ] **Open to Work (Recruiters only):**
  - Titles: `Backend Developer`, `Python Developer`, `Django Developer`, `FastAPI Developer`, `Junior Software Engineer`
  - Locations: Remote + Saudi Arabia, UAE, Qatar, Kuwait, Bahrain, Egypt, Jordan, Worldwide Remote

---

### Task 3 — Upload Durrat Tarim Screenshots to `hariri-dev.com/admin` (10 min)

- [ ] Open `https://durrattarim.com` on your phone (desktop view if possible for cleaner aspect ratio) and save 3–4 screenshots:
  1. Storefront home & hero banner
  2. Category hierarchy & compact product grid
  3. Product detail page (SAR/YER pricing + WhatsApp CTA)
  4. Staff `/dashboard/` release log or `/dashboard/logs/` error panel (if logged in)
- [ ] Open `https://hariri-dev.com/admin` -> **Project Images** -> upload each under `durrat-tarim-retail-app` with these captions/alt texts:
  1. EN: `RTL Arabic storefront homepage and hero banner` | AR: `الصفحة الرئيسية لمتجر درة تريم بواجهة عربية RTL`
  2. EN: `Hierarchical categories and compact product grid` | AR: `شجرة التصنيفات الهرمية وشبكة المنتجات`
  3. EN: `Product detail page with SAR/YER pricing and WhatsApp checkout CTA` | AR: `صفحة تفاصيل المنتج مع التسعير المزدوج والطلب عبر واتساب`
  4. EN: `Staff observability dashboard with release log and 5xx error UUID tracking` | AR: `لوحة مراقبة الأخطاء وسجل الإصدارات للإدارة`

---

### Task 4 — Set Up Job Alerts & Bookmark 15–20 Roles (15 min)

- [ ] Save daily alerts on **LinkedIn**, **Indeed**, **Wuzzuf**, **Wellfound**, **RemoteOK**, and **Himalayas** using these searches:
  - `Python (FastAPI OR Django) Backend Remote`
  - `Junior Backend Developer Python`
  - `Django PostgreSQL Remote`
  - `FastAPI Python Remote`
- [ ] Create a phone Note or Google Sheet with columns:
  `Company | Role | Link | Date Applied | Follow-up (+6 days) | Status`
- [ ] Bookmark 15–20 strong openings so you can fire off applications the moment your updated PDFs are exported.

---

### Task 5 — Review Upgraded CV & Cover Letter Copy (10 min Reading)

Keep this ready to paste into your CV editor when you're back at the laptop.

- [ ] **CV Header:**
  ```text
  Mohammed Alhariri | Backend Developer
  moh.alhariri369@gmail.com | +967 782 824 717
  hariri-dev.com | github.com/Alhariri369 | linkedin.com/in/<your-handle>
  ```

- [ ] **ATS Skills Block:**
  ```text
  Languages: Python, SQL
  Frameworks: FastAPI, Django, SQLAlchemy, Pydantic
  Databases & Search: PostgreSQL, Supabase (RLS), SQLite, Redis, FAISS
  ML & Integrations: ONNX Runtime (INT8), Gemini API, ImageKit, Resend
  DevOps & Testing: Docker, Git, GitHub Actions (CI/CD), pytest, k6, REST APIs
  ```

- [ ] **Durrat Tarim (3 CV Bullets):**
  ```text
  Durrat Tarim — Arabic-First E-Commerce Catalog & Concierge Platform (durrattarim.com)
  - Shipped a production RTL Django 6.0 storefront backed by Supabase PostgreSQL with automated RLS hardening, ImageKit CDN, and Resend email delivery.
  - Designed a recursive-CTE category tree, Decimal SAR-to-YER pricing, Arabic search normalization, Google OAuth/verified accounts, and fail-safe 5xx UUID error logging with a staff /dashboard/logs/ panel.
  - Built GitHub Actions CI/CD pipelines (Ruff, deploy checks, automated prod migrations) backed by 348 automated tests.
  ```

- [ ] **Graduation Projects Platform (3 CV Bullets):**
  ```text
  Multilingual Research Idea Validator — github.com/Alhariri369/graduation_ideas_analyzer
  - Engineered an async FastAPI + SQLAlchemy 2.0 backend syncing upstream Supabase records into local SQLite and FAISS (IndexIDMap2 + cosine search) for cross-lingual duplicate detection.
  - Quantized multilingual MiniLM (ONNX) to INT8 via light-embed/onnxruntime to remove PyTorch bloat and fit within Railway's 1 GB RAM limit, with optional Gemini cloud embeddings and auto-keyword generation.
  - Load-tested with k6 for 300 concurrent validators and 300-read / 10-write mixed traffic; added live /api/v1/metrics/ RSS/timing telemetry and offline pytest contract tests.
  ```

- [ ] **Reusable Short Cover Letter / LinkedIn DM (~95 words):**
  ```text
  Hi [Name],

  I'm Mohammed, a Backend Developer focused on Python, FastAPI, Django, and PostgreSQL. I noticed [Company] is hiring a [Role] and wanted to share two shipped projects relevant to your stack:

  - Durrat Tarim (https://durrattarim.com): Production Django 6 + Supabase PostgreSQL store with automated RLS, CI/CD, fail-safe 5xx UUID logging, and 348 tests.
  - Multilingual Idea Validator (https://github.com/Alhariri369/graduation_ideas_analyzer): Async FastAPI + FAISS + INT8 ONNX service load-tested for 300 concurrent reads.

  Portfolio & CV: https://hariri-dev.com

  Happy to share a quick walkthrough or complete a technical task. Thanks for your time!

  Best,
  Mohammed Alhariri
  ```

---

## When Back at the Laptop (~30–45 min Wrap-Up)

- [ ] **Re-seed live `hariri-dev.com`** (pulls in BOTH upgraded Durrat Tarim showcase AND `graduation_ideas_analyzer` `repo_url`):
  ```bash
  docker compose exec app python -m app.seed
  ```
- [ ] **Verify `https://hariri-dev.com`** shows both projects featured with live/GitHub links, skills, and uploaded screenshots.
- [ ] **Export 3 updated single-column ATS PDFs** in `E:\Git_files\portfolio\personal-files\` (`Software Engineer CV.pdf`, `Software Engineering Intern Resume.pdf`, `Software Engineer Cover Letter.pdf`) and tap every hyperlink to confirm it opens.
- [ ] **Send 5–10 targeted applications/day** from your Task 4 bookmarks (goal: **50–80 applications** over 2–3 weeks).
- [ ] **Follow up once** after 5–7 days on each role.
- [ ] **Optional (ONLY after applications are rolling):** Add your own JWT auth to `graduation_ideas_analyzer`, or build 1 API-only backend project (or evolve `scholarship-finder`) focused on Redis + Celery/ARQ workers, webhooks, idempotency keys, `SELECT FOR UPDATE` locking, and retry/DLQ.

---

## Completed Archive

- **`durrat-tarim-django` (`main` through `ea23610`):** Launch-blocking fixes (`7de3fa1`), built-in 5xx `ErrorLog` + `/dashboard/logs/` + release log + `prune_error_logs` (`e8059d6`, `425abd7`), purged 816 unneeded tracked files & simplified README to 61 lines (`ea23610`). Live at `https://durrattarim.com`. **348 / 348 tests passed.**
- **`graduation_ideas_analyzer` (`main` at `18a2e6c`):** Untracked `.err`, `papers.db`, `vector_index.faiss`, `.vscode/settings.json`; cleaned `.gitignore`; added `.env.example`; fixed `SyncStatusResponse` schema (`list[int]`), removed dead stub & debug `print`, added `HF_HUB_OFFLINE`/`TRANSFORMERS_OFFLINE` fail-fast check, fixed stale SQLAlchemy identity-map return in `upsert_by_external_id`; rewrote README; fixed all unit & API contract tests (**20 passed, 0 failed** offline). Auth intentionally left untouched for Mohammed to write himself. Pushed to `Alhariri369/graduation_ideas_analyzer`.
- **GitHub Cleanup (`Alhariri369`):** Updated descriptions, live homepages, and topics on `durrat-tarim-django`, `graduation_ideas_analyzer`, and `portfolio`; privatized 11 homework/beginner repos (public repos: **24 -> 13**).
- **`portfolio` (`origin/main`):** Upgraded `app/seed.py` for both featured projects (`durrat-tarim-retail-app` + `graduation-projects-platform` `repo_url`); verified `pytest` (**25 passed, 1 skipped**).
