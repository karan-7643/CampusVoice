STUDENT FEEDBACK COLLECTION SYSTEM
==================================

TECHNOLOGY
- Frontend: HTML, CSS
- Backend: Python Flask
- Database: SQLite

FEATURES
1. Student login
2. Feedback form with teacher, subject, rating and comments
3. Student can view their submitted feedback
4. Admin dashboard with all feedback
5. Teacher-wise response count and average rating
6. Duplicate feedback prevention for the same student, teacher and subject

REQUIREMENTS
- Python 3.10 or newer
- VS Code (recommended)

WINDOWS SETUP (PowerShell)
1. Extract this ZIP.
2. Open the extracted folder in VS Code.
3. Open Terminal in VS Code.
4. Run:
   py -m venv venv
   .\venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   python app.py
5. Open browser:
   http://127.0.0.1:5000

DEMO LOGIN
Student:
  username: student1
  password: student123

Admin:
  username: admin
  password: admin123

IMPORTANT
- Demo credentials are for classroom demonstration only.
- Change app.secret_key and create real accounts before any public deployment.
- This one-day mini-project is a working academic prototype, not a production-ready
  institutional system. Add CSRF protection, password reset, audit logs, backups,
  and stronger privacy controls before real college use.

TEAM WORK DIVISION
Karan:
- Flask backend and routes
- SQLite database
- Admin dashboard and integration/testing

Sanjana:
- HTML templates and CSS design
- Login and feedback form UI
- User flow testing and screenshots/documentation

PRESENTATION FLOW
1. Problem statement
2. Objective
3. Technologies used
4. System modules
5. Live demo: student login -> submit feedback -> admin login -> view report
6. Future scope
