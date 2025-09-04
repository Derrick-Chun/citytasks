# CityTasks — Municipal Service Requests Tracker (Capstone)

CityTasks is a lightweight 311-style web application where residents submit city service requests (e.g., potholes, broken streetlights, graffiti). Staff triage and update requests, and an SLA engine classifies each ticket as **OK**, **At-Risk**, **Breached**, or **Met** (resolved within SLA). The front end is a small, mobile-responsive UI powered by vanilla JavaScript and `fetch`; the back end is Django with a relational data model and JSON endpoints.

## Distinctiveness and Complexity

**Distinctiveness.** CityTasks is neither an e-commerce site nor a social network. It focuses on **time-bounded service workflows** with due-dates (SLAs), operational health, and staff/assignee permissions. The domain, data model, and UX are fundamentally different from Projects 2 and 4. Instead of carts, orders, followers, or likes, the core entities are **Categories with SLA policies**, **Requests**, and **Status Updates**. Each request has a computed SLA due time and a **derived health state** (ok, at_risk, breached, met). An admin dashboard and a JSON summary API drive top-level counters for OK / At-Risk / Breached / Resolved (Met), which is a pattern not seen in prior course projects.

**Complexity.** The project implements a **server-side SLA engine** that computes `sla_due` per request and exposes a **derived property** `sla_state` based on current time, request status, and the category’s `sla_hours`. The front end does **filtering + pagination** via JSON (`/api/requests/`) and persists filters in `localStorage`. It also posts **status updates** (with permission checks) to a dedicated endpoint, updating a **timeline** in the detail view without page reloads. In addition, a **summary endpoint** aggregates counts per SLA state so the counters row stays in sync with server logic.

**Why this meets the course goals.** The app uses **Django models and views** on the back end and **JavaScript** on the front end. It is mobile-responsive with a simple CSS layout and scales down cleanly to small screens. The design intentionally separates **presentation (templates)** from **interaction (JS)** and **business logic (Django)**. The result is a coherent, production-style pattern where the browser is a thin client and the server is authoritative for state, permissions, and time-based calculations.

**Non-trivial design choices.**  
- The SLA computation and `sla_state` derivation are **centralized on the model**, avoiding duplication in templates/JS.  
- The **permissions rule** (only staff or explicit assignees may update a request) is **enforced server-side** and covered by tests.  
- The **summary counters** are driven by a **dedicated aggregation endpoint** so the list and the counters never diverge.  
- Logout is implemented as **POST** (Django 5 convention) with CSRF protection.

## Data Model

- **Category**: `name` (e.g., Pothole), `sla_hours` (int).  
- **Request**: `title`, `description`, `priority` (LOW/MED/HIGH), `status` (NEW/IN_PROGRESS/RESOLVED), `created_by`, `assignees` (M2M), timestamps, and **computed** `sla_due` + **derived** `sla_state` (`ok`, `at_risk`, `breached`, `met`).  
- **StatusUpdate**: FK to Request, `status`, `note`, `changed_by`, timestamp. Drives the **timeline** on the detail page.

## Features

- Create requests with title, description, category, priority.  
- SLA due calculation and request **health badge**.  
- Counters row: **OK / At-Risk / Breached / Resolved (Met)** via `/api/requests/summary/`.  
- List view with filters (status/priority/category) + pagination. Filters persist in `localStorage`.  
- Detail view with **timeline** and **add status update** form (AJAX).  
- **Permissions**: only staff or assignees can post updates; others get HTTP 403.  
- Admin: manage categories (and therefore SLA policy), requests, and users.  
- **Responsive** CSS: collapses nicely on mobile.

## File-by-File Tour (files I created/modified)

- `city/models.py` — Models: **Category**, **Request**, **StatusUpdate**; SLA helpers (`sla_due`, `sla_state`).  
- `city/views.py` — Template views: home (list), new request, detail, dashboard shell.  
- `city/api.py` — JSON endpoints:  
  - `GET /api/requests/` (filters + pagination)  
  - `GET /api/requests/<id>/`  
  - `POST /api/requests/` (create)  
  - `POST /api/requests/<id>/updates/` (add status update; **permission-checked**)  
  - `GET /api/requests/summary/` (OK/At-Risk/Breached/Met counts)  
- `city/api_urls.py` — URL patterns for the API above.  
- `city/urls.py` — App routes for pages (home, new, detail, dashboard).  
- `city/admin.py` — Admin registrations and list displays.  
- `city/static/city/app.js` — Front-end logic: fetch list/summary, apply filters, post updates, update UI.  
- `city/static/city/styles.css` — Responsive layout, counters row, badges, forms.  
- `city/templates/city/base.html` — Base layout, nav, **POST logout** with CSRF.  
- `city/templates/city/home.html` — List + filters + counters; hydrated by `app.js`.  
- `city/templates/city/request_new.html` — Create form.  
- `city/templates/city/request_detail.html` — Request details, health badge, **timeline**, update form.  
- `city/templates/city/dashboard.html` — Placeholder wrapper (uses summary API).  
- `templates/registration/login.html`, `logged_out.html` — Auth templates.  
- `city/tests/test_summary_and_perms.py` — Tests for summary counts + permission rule (assignee/staff).  
- `citytasks/settings.py`, `citytasks/urls.py` — Project config (installed app, auth URLs, static, routes).  
- `requirements.txt` — Dependencies (Django 5.x).

## How to Run

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

python manage.py migrate
python manage.py createsuperuser
python manage.py runserver

