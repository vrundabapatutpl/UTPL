# Technology & Design Brief

**Tech stack recommendation · Unitech Texmech**

Free-tier only · Desktop-first · 3 users · MSME scale

---

## Contents

1. [Workload Analysis](#1-workload-analysis)
2. [Technology Decisions](#2-technology-decisions)
3. [Architecture Diagram](#3-architecture-diagram)
4. [Free Tier Capacity Analysis](#4-free-tier-capacity-analysis)
5. [Complete Stack Summary](#5-complete-stack-summary)
6. [Tradeoffs & Alternatives](#6-tradeoffs--alternatives)
7. [Design Brief](#7-design-brief)

---

## 1. Workload Analysis

### Primary value proposition

This is a **UI/interface application**. Its core value is a structured form-filling and document-generation workflow. Users interact with screens and forms, not with data pipelines. Secondary to that, it performs **GST calculations** (simple arithmetic, not heavy computation) and produces **formatted print output**. There is no real-time coordination, no background jobs, no message queues.

### Who uses it and how

**Internal staff only.** 3 users maximum, always authenticated, using a desktop browser. SEO is completely irrelevant. The app lives behind a login wall. No public-facing pages. No mobile requirement. This eliminates SSR for SEO, CDN-at-the-edge strategies, and PWA considerations entirely.

### Top 5 critical operations

- **Create / print document** — CRUD + lightweight computation (GST arithmetic). The dominant workflow, performed multiple times daily.
- **Customer / item lookup** — Read (search + autocomplete). Happens inside every document creation flow. Needs fast, simple querying — not full-text search.
- **GST auto-calculation** — Computation (simple arithmetic: multiply, split, sum). Can run entirely in the frontend without a server round-trip.
- **Print / PDF export** — Presentation. Browser print API or server-side PDF generation (e.g. using a headless renderer or a library like WeasyPrint / Puppeteer).
- **Summary report** — Read + aggregation. Admin-only, occasional use. A straightforward SQL GROUP BY or filtered SELECT query is sufficient.

### Data characteristics

**Clearly relational.** Customers have documents. Documents have line items. Line items reference the item master. Users create documents. Every relationship has defined foreign keys and cardinality. ACID transactions are required (document + line items must save atomically). Complex JOINs are needed for the summary report. This is a textbook PostgreSQL use case. NoSQL would add complexity with zero benefit here.

### Scale requirements

- **Total users:** 3 (1 admin + 2 staff). Concurrent users: 2 at most, realistically 1 at a time.
- **Requests per day:** Estimated 50–150 (each document creation = ~5–10 API calls: fetch customer, fetch items, save document, save line items, fetch for print). Very low volume.
- **Data volume:** Estimated 5–10 MB/year. A document with 5 line items = ~2KB of JSON. 500 documents/year = 1MB of data. Customer + item masters add another few MB. Well within any free tier.
- **Geographic distribution:** Single region (India). No CDN required.

---

## 2. Technology Decisions

### A · Language & Runtime

> **Chosen: Python (Django)**
>
> Batteries-included framework with ORM, auth, admin, migrations, and PDF generation all in one package. CRUD-heavy workload with relational data — Django ORM is ideal. No JavaScript framework complexity needed.

- **Primary operations are CRUD + forms** — Django was designed for exactly this. Models → views → templates is a clean, low-overhead pattern for document management.
- **GST calculations stay in Python** — Decimal arithmetic in Python is precise and auditable. Django model methods can encapsulate all tax logic cleanly.
- **PDF generation with WeasyPrint or ReportLab** — mature Python libraries, free, no external service needed. Critical for the print-three-copies requirement.
- **Team is not specified** — Python/Django has gentler onboarding than Node.js/TypeScript for an MSME developer. Simpler stack = easier maintenance.

Alternative considered: **Node.js + Express or Fastify** — not chosen because there is no compelling reason to add JavaScript to a server that serves HTML forms and runs tax arithmetic. Django does all of this with less code and more built-in tooling.

---

### B · Frontend Approach

> **Chosen: Django templates + HTMX**
>
> Internal tool behind login. No SEO required. UI is forms, tables, and print layouts. HTMX adds dynamic behaviour (live GST recalculation, customer autocomplete) without a separate JavaScript build step.

- **UI complexity is moderate, not high** — The interface is forms, dropdowns, tables, and a print view. This does not require React or Vue. Drag-and-drop, real-time collaboration, and complex client state are absent.
- **HTMX provides the only dynamic behaviour needed** — Live tax recalculation on quantity/price change, inline customer creation, and item autocomplete are all achievable with HTMX partial updates. No full page reloads, no React bundle.
- **Zero build tooling** — No Webpack, no Vite, no npm. Django serves HTML directly. This dramatically reduces operational complexity for an MSME.
- **Alpine.js for micro-interactions** — Lightweight (15KB) JavaScript sprinkles for dropdown state, toggle visibility, and form validation feedback. Pairs perfectly with HTMX.

Alternative considered: **React SPA (Next.js or Vite)** — not chosen because it would require maintaining a separate frontend project, a build pipeline, a REST or GraphQL API layer, and CORS configuration — all unnecessary complexity for 3 internal users on a desktop browser. The GST calculation logic would need to be duplicated in both Python and JavaScript.

---

### C · Backend Architecture

> **Chosen: Django monolith (single app)**
>
> 3 users, one region, simple CRUD. A monolith is the correct architecture. Microservices would introduce network latency, deployment complexity, and inter-service auth — all cost with zero benefit at this scale.

Alternative considered: **FastAPI + separate frontend** — not chosen because FastAPI excels at high-throughput APIs and async workloads. This app is neither. Adding FastAPI means adding a frontend framework, doubling the deployment surface, and losing Django's built-in admin, ORM migrations, and session management.

---

### D · Database

> **Chosen: PostgreSQL via Neon (free tier, 3 GB)**
>
> Relational data with ACID transactions required (document + line items). GSTIN validation, complex JOIN for summary report, and financial data precision all favour PostgreSQL over SQLite or NoSQL.

- **Neon free tier: 3 GB storage** — At the estimated 5–10 MB/year growth rate, the free tier lasts 300–600 years. No capacity concern whatsoever.
- **Neon vs Supabase** — Neon is chosen as a pure database provider. Supabase bundles Auth and Storage which are not needed (Django handles auth natively, no file storage required).
- **ACID transactions** — When saving a document and its line items, both must succeed or both must fail. PostgreSQL's transaction support handles this natively via Django's `atomic()` decorator.
- **Decimal precision** — PostgreSQL's `NUMERIC(12,2)` type stores currency values without floating-point drift. Critical for GST amounts that must sum correctly to the paisa.

Alternative considered: **SQLite** — not chosen because although 3 users is very low traffic, SQLite's write-lock model can cause contention when 2 staff members save documents simultaneously. PostgreSQL handles concurrent writes cleanly.

---

### E · Authentication

> **Chosen: Django built-in authentication**
>
> 3 users, email/password login only, no social login, no OTP. Django's auth system handles this in 50 lines of configuration. Zero additional services or SDKs required.

Alternative considered: **Supabase Auth or Firebase Auth** — not chosen because BaaS auth is designed for apps with hundreds of users where managing password resets, email verification, and social providers at scale is a real problem. For 3 internal users whose accounts are created by the Admin, Django's built-in auth is simpler, free, and has no external dependency.

---

### F · File Storage

> **Decision: Not required**
>
> No file uploads are specified in the framework. PDF/print output is generated on-demand and served as a response — it does not need to be stored. The Unitech logo is a static asset bundled with the app.

---

### G · Hosting

> **Chosen: Render (free tier) — single Django app deployment**
>
> Django monolith + PostgreSQL on Neon. Render's free tier provides 750 hours/month (enough for one always-on service), auto-deploy from Git, and environment variable management. Cold starts are irrelevant for an internal tool where the first user logs in and keeps the service warm.

- **Render free tier: 750 hours/month** — One service running 24/7 = 744 hours/month. Fits within the limit with 6 hours to spare. The service sleeps after 15 minutes of inactivity, but for an internal MSME tool used during business hours, this is acceptable (first request after idle = ~10 second cold start).
- **No separate frontend hosting needed** — Django serves HTML directly. One deployment, one process, one URL.
- **Auto-deploy from GitHub** — Every push to main triggers a redeploy. No CI/CD configuration needed.

Alternative considered: **Railway** — not chosen because Railway's free tier is a $5 trial credit that runs out. Render's 750-hour model is perpetually free.

Alternative considered: **Fly.io** — not chosen because it requires Docker configuration and CLI tooling, adding operational complexity that is unnecessary for a Django app at this scale.

---

### H · Integrations

| Integration | Provider | Free Tier | Setup Time | Notes |
|---|---|---|---|---|
| Email (password reset) | Django SMTP + Gmail App Password | Free (Gmail limits: 500/day) | Immediate | Only needed for password reset emails. 3 users = negligible volume. |
| PDF generation | WeasyPrint (Python library) | Fully free, open source | Immediate | Renders Django templates to PDF. Handles Indian currency formatting, multi-copy layout. |
| Currency display | Built-in Python Decimal + locale | Free | Immediate | Exchange rates entered manually per quotation. No external FX API needed. |

No WhatsApp, SMS, payment gateway, or third-party notification service is required. The framework explicitly confirmed no external notification integrations are needed at MVP.

---

## 3. Architecture Diagram

Single-process monolith. No microservices, no queues, no external API dependencies beyond the database host.

```
┌─────────────────────────────────────────────────────────┐
│          Desktop browser (Chrome / Edge)                │
│   Owner or Staff · Pimpri, India · ~3 users, max 2     │
└────────────────────────┬────────────────────────────────┘
                         │ HTTPS request
                         ▼
┌─────────────────────────────────────────────────────────┐
│   Django serves HTML · HTMX partial updates             │
│   Alpine.js micro-interactions                          │
└────────────────────────┬────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────┐
│      Django monolith · Render free tier                 │
│  Views · ORM · Auth · GST calculation                   │
│  WeasyPrint PDF · Audit logging                         │
└────────────────────────┬────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────┐
│      PostgreSQL · Neon free tier (3 GB)                 │
│  Users · Customers · Items · Documents                  │
│  LineItems · NumberSeries · AuditLog                    │
└────────────────────────┬────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────┐
│              Print output                               │
│  Browser print dialog · 3 copies (Original,            │
│  Transport, Duplicate) · PDF download                   │
└─────────────────────────────────────────────────────────┘
```

Static assets (CSS, HTMX, Alpine.js, logo) are served by Django via WhiteNoise — a Python middleware that serves static files efficiently without a separate CDN, appropriate for internal tool traffic volumes.

---

## 4. Free Tier Capacity Analysis

### Estimates from framework

- **Users:** 3 total, max 2 concurrent, realistically 1 at a time.
- **Daily requests:** ~80–150 (assume 15–30 documents/day × 5 API calls each + report views + logins).
- **Database size:** ~5–10 MB/year at full volume. Neon free tier = 3 GB.
- **Storage needed:** None (PDFs generated on-demand, not stored).

### Capacity vs Free Tier Limits

| Resource | Estimated Usage | Free Tier Limit | Status |
|---|---|---|---|
| Render hours | 744 hr/mo | 750 hr/mo | ⚠ Monitor carefully (99%) |
| Neon DB storage | ~10 MB/year | 3 GB | ✓ <1% |
| Neon connections | 3 users | 100 connections | ✓ Well under limit |
| Gmail SMTP (resets) | <10 emails/month | 500/day | ✓ Negligible |

### Fits free tier — Under all normal conditions

The only pressure point is Render's 750-hour monthly limit. One service running 24/7 consumes 744 hours. If Render counts any overhead, this could touch the ceiling. **Mitigation:** configure the Render service to sleep outside business hours (e.g. 8 PM–7 AM IST) using a cron-based wake ping, reducing active hours to ~660/month and creating 90 hours of headroom.

### Paid tier trigger — When to upgrade

Move to Render's **$7/month Starter plan** if: (1) the cold-start delay after inactivity becomes disruptive to the team, OR (2) a 4th user is added. At $7/month, the service runs without sleeping and includes 512 MB RAM (free tier is 512 MB too, so RAM is not the bottleneck). Database upgrade is not needed for years at this data volume.

---

## 5. Complete Stack Summary

### Frontend — Free

| Layer | Choice |
|---|---|
| Framework | Django templates |
| Interactivity | HTMX + Alpine.js |
| Styling | Tailwind CSS (CDN) |
| Rendering | Server-rendered HTML |
| Hosting | Served by Django (WhiteNoise) |

### Backend — Free

| Layer | Choice |
|---|---|
| Framework | Django 4.x (Python) |
| Language | Python 3.11+ |
| PDF output | WeasyPrint |
| Architecture | Monolith |
| Hosting | Render (free, 750 hr/mo) |

### Database — Free

| Layer | Choice |
|---|---|
| Engine | PostgreSQL 16 |
| Provider | Neon (serverless) |
| Free tier | 3 GB storage |
| ORM | Django ORM |
| Currency type | NUMERIC(12,2) |

### Auth & Tools — Free

| Layer | Choice |
|---|---|
| Auth | Django built-in |
| Login | Email/user ID + password |
| Email | Gmail SMTP (resets) |
| File storage | Not required |
| Static files | WhiteNoise |

---

## 6. Tradeoffs & Alternatives

### Considered but rejected

| Option | Reason rejected |
|---|---|
| Next.js + FastAPI | Popular full-stack pattern but massively over-engineered for 3 users. Requires two deployments, CORS configuration, a REST API layer, TypeScript build tooling, and duplicated GST logic in both Python and JavaScript. Zero net benefit over Django monolith. |
| Firebase (Firestore + Auth) | Document database is a poor fit for relational data with ACID requirements. Foreign keys, JOINs for the summary report, and NUMERIC precision for currency all require SQL. Firestore would require denormalisation and complex client-side aggregation. |
| Supabase BaaS | Supabase bundles Auth, Storage, Realtime, and Edge Functions. None of these are needed. Using Supabase as a full BaaS means paying overhead (in free tier complexity and config) for features that are irrelevant. Neon gives the same PostgreSQL with zero extras. |
| React SPA (Vite) | Adds a JavaScript build pipeline, a separate hosting deployment, and forces all business logic (GST calculation, document formatting) to either duplicate in JS or round-trip to the server. The UI is forms and tables — not interactive enough to justify the overhead. |
| SQLite on Render | Render's free tier uses ephemeral file systems — SQLite database would be wiped on every redeploy. Would require a persistent disk add-on (paid). PostgreSQL on Neon solves this cleanly. |
| Razorpay / payment gateway | No payment processing is required. The app produces invoices and challans — the payment is collected offline. No payment integration is needed at any phase. |

---
