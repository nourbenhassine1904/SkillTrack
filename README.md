#  SkillTrack — Django Skills Evaluation Platform

SkillTrack is a Django platform for tracking and evaluating skills through real evidence submissions (files, links, projects).
It supports multiple roles (Student / Evaluator / Admin), dashboards, reviews with rubrics, and real-time notifications.

##  Key Features
- Role-based access (Student / Evaluator / Admin)
- Evidence submission (file upload + links) with skills mapping
- Review workflow: score, feedback, approve/reject
- Dashboards (KPIs + charts)
- Real-time notifications (Django Channels / WebSockets)
- Seed/demo data support (management command)

##  Tech Stack
- Django (MVT, ORM, auth, permissions)
- SQLite (dev)
- Django Channels + WebSockets
- Chart.js dashboards
- HTML templates + static assets

##  Run locally
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
