# CityTasks — Municipal Service Requests Tracker
CityTasks is a lightweight 311-style web app where residents submit service requests (potholes, streetlights, graffiti), staff triage and assign them, and an SLA engine classifies each ticket as **OK**, **At-Risk**, **Breached**, or **Met**. Backend: Django; frontend: vanilla JS with `fetch`. Mobile-responsive. No external files required.

## Distinctiveness & Complexity
Unlike the course’s social/e-commerce projects, CityTasks focuses on time-bound SLAs and role-gated updates:
- **SLA engine** on `Request` computes `sla_due` and derives `sla_state` (`ok`, `at_risk`, `breached`, `met`).
- **JSON + JS**: `/api/requests/` powers filtering + pagination; filters persist via `localStorage`.
- **Permissions**: only staff or assignees can update (server enforces 403).
- **Personal touch**: counters row driven by `/api/requests/summary/`.

## Files
- `city/models.py` — `Category`, `Request`, `StatusUpdate` + SLA helpers
- `city/views.py` — home/new/detail/dashboard
- `city/api.py`, `city/api_urls.py` — list/detail/create/update/summary APIs
- `city/templates/city/*.html` — templates
- `city/static/city/app.js`, `styles.css` — JS + CSS
- `city/admin.py` — admin config
- `city/test_summary_and_perms.py` — tests (summary + perms)
- `requirements.txt` — deps

## Run
python3 -m venv venv  
source venv/bin/activate  
pip install -r requirements.txt  
python manage.py migrate  
python manage.py createsuperuser  
python manage.py runserver

Then: `/accounts/login/` → `/admin/` add Categories (Pothole 72h, Streetlight 48h, Graffiti 120h) → `/requests/new/`. The list at `/` shows filters + **SLA counters**.

## Notes
No external CSV/files. Dev server only; production would use WSGI/ASGI + proper static hosting.
