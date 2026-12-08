# PlacementReady AI

A Flask-based, modular placement-preparation platform with six coordinated agents.

## Features
- Student registration and login; admin overview
- PDF resume parsing and skill extraction
- TF-IDF job-description matching
- Skill-gap analysis and generated learning roadmap
- Role-based mock interview questions and heuristic feedback
- Progress indicator and agent activity log

## Requirements
- Windows 10/11
- Python 3.10–3.12 recommended
- VS Code

## Setup (PowerShell)
```powershell
cd PlacementReady_AI
py -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python app.py
```
If PowerShell blocks activation, run this in the same terminal:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```
Or skip activation and use `venv\Scripts\python.exe -m pip install -r requirements.txt`, then `venv\Scripts\python.exe app.py`.

Open http://127.0.0.1:5000

## Default admin (change before real use)
- Email: admin@placementready.ai
- Password: Admin@12345

## Test the student workflow
1. Register a student account.
2. Sign in and upload a text-based PDF resume.
3. Open Job Matching and inspect the role similarity scores.
4. Generate a roadmap for a target role.
5. Mark roadmap tasks complete.
6. Open Mock Interview, submit an answer and inspect feedback.
7. Return to the dashboard and review progress.

## Notes and limitations
- Resume score is a transparent heuristic based on extracted skills and common sections, not an industry-certified score.
- Job match is TF-IDF text similarity, not a hiring probability.
- Interview feedback is a simple heuristic in this MVP; it does not understand technical correctness at human level.
- The readiness indicator is a preparation metric, not a placement prediction.
- Admin dashboard displays aggregate skill and department statistics plus basic recent registration details.
- Use HTTPS, a strong SECRET_KEY, CSRF protection, secure deployment settings, consent, retention rules and a production database before real institutional deployment.
- Optional future upgrade: connect a local language model or an API for semantic interview evaluation. Keep API keys in environment variables; never commit them.
