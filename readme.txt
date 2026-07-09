WAY2PROTEIN
===========

A Python fullstack web application built with Django, HTML, CSS, JavaScript,
and Django template (Jinja-style) rendering.

Tech Stack
----------
- Backend: Python 3, Django
- Frontend: HTML, CSS, JavaScript
- Templates: Django template engine (Jinja-like syntax)
- Static files: Django staticfiles + WhiteNoise

Prerequisites
-------------
- Python 3.10+
- Conda environment: fun_projects
- Python path: /Users/abinbenny/miniconda3/envs/fun_projects/bin/python

Setup
-----
1. Activate the conda environment:
   conda activate fun_projects

2. Install dependencies:
   pip install -r requirements.txt

3. Apply database migrations:
   python manage.py migrate

4. Create a superuser (optional, for admin):
   python manage.py createsuperuser

5. Run the development server:
   python manage.py runserver

6. Open in browser:
   http://127.0.0.1:8000/

Project Structure
-----------------
way2protein/          Django project settings and root URLs
core/                 Main application (views, templates, static files)
templates/            Base and page templates
static/               CSS, JavaScript, and images
manage.py             Django management script
requirements.txt      Python dependencies
readme.txt            This file

Development Notes
-----------------
- Templates live under core/templates/ and use Django's {% %} and {{ }} syntax.
- Static assets are in core/static/ and loaded with {% load static %}.
- Environment variables can be loaded from a .env file via python-dotenv.



