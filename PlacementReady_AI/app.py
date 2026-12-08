import os
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.utils import secure_filename
from config import Config
from database import get_db, init_db
from utils.pdf_reader import extract_pdf_text
from utils.skills import extract_skills
from agents.orchestrator import PlacementOrchestrator
from agents.interview_agent import InterviewEvaluatorAgent

app = Flask(__name__)
app.config.from_object(Config)
os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
init_db()
orchestrator = PlacementOrchestrator()
interview_agent = InterviewEvaluatorAgent()
ALLOWED = {"pdf"}

def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get("user_id"):
            flash("Please log in first.", "warning")
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapper

def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if session.get("role") != "admin":
            flash("Admin access required.", "danger")
            return redirect(url_for("dashboard"))
        return fn(*args, **kwargs)
    return wrapper

def log_agent(agent, action):
    conn = get_db()
    conn.execute("INSERT INTO agent_logs(user_id,agent,action) VALUES(?,?,?)",
                 (session.get("user_id"), agent, action))
    conn.commit()
    conn.close()

def latest_resume(user_id):
    conn = get_db()
    row = conn.execute("SELECT * FROM resumes WHERE user_id=? ORDER BY id DESC LIMIT 1", (user_id,)).fetchone()
    conn.close()
    return row

@app.route("/")
def index():
    if session.get("user_id"):
        return redirect(url_for("dashboard"))
    return render_template("index.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        department = request.form.get("department", "").strip()
        if not name or not email or len(password) < 8:
            flash("Enter all details. Password must contain at least 8 characters.", "danger")
            return render_template("register.html")
        conn = get_db()
        try:
            conn.execute("INSERT INTO users(name,email,password_hash,department) VALUES(?,?,?,?)",
                         (name, email, generate_password_hash(password), department))
            conn.commit()
            flash("Account created. Please log in.", "success")
            return redirect(url_for("login"))
        except Exception:
            flash("This email may already be registered.", "danger")
        finally:
            conn.close()
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        conn = get_db()
        user = conn.execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()
        conn.close()
        if user and check_password_hash(user["password_hash"], password):
            session.clear()
            session["user_id"] = user["id"]
            session["name"] = user["name"]
            session["role"] = user["role"]
            return redirect(url_for("admin_dashboard" if user["role"] == "admin" else "dashboard"))
        flash("Invalid email or password.", "danger")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))

@app.route("/dashboard")
@login_required
def dashboard():
    if session.get("role") == "admin":
        return redirect(url_for("admin_dashboard"))
    user_id = session["user_id"]
    resume = latest_resume(user_id)
    conn = get_db()
    total = conn.execute("SELECT COUNT(*) n FROM roadmaps WHERE user_id=?", (user_id,)).fetchone()["n"]
    done = conn.execute("SELECT COUNT(*) n FROM roadmaps WHERE user_id=? AND completed=1", (user_id,)).fetchone()["n"]
    scores = [r["score"] for r in conn.execute("SELECT score FROM interviews WHERE user_id=?", (user_id,)).fetchall()]
    logs = conn.execute("SELECT * FROM agent_logs WHERE user_id=? ORDER BY id DESC LIMIT 5", (user_id,)).fetchall()
    tasks = conn.execute("SELECT * FROM roadmaps WHERE user_id=? ORDER BY completed,id LIMIT 5", (user_id,)).fetchall()
    conn.close()
    progress = orchestrator.progress.run(done, total, scores, resume["score"] if resume else 0)
    return render_template("dashboard.html", resume=resume, progress=progress, logs=logs, tasks=tasks, done=done, total=total)

@app.route("/resume", methods=["GET", "POST"])
@login_required
def resume():
    report = None
    if request.method == "POST":
        file = request.files.get("resume")
        if not file or not file.filename or "." not in file.filename or file.filename.rsplit(".", 1)[1].lower() not in ALLOWED:
            flash("Please choose a PDF resume.", "danger")
            return render_template("resume.html", report=report)
        filename = secure_filename(file.filename)
        stored = f"{session['user_id']}_{filename}"
        path = os.path.join(app.config["UPLOAD_FOLDER"], stored)
        file.save(path)
        try:
            text = extract_pdf_text(path)
            result = orchestrator.resume.run(text)
            conn = get_db()
            conn.execute("INSERT INTO resumes(user_id,filename,extracted_text,skills,score) VALUES(?,?,?,?,?)",
                         (session["user_id"], stored, text, ", ".join(result["skills"]), result["score"]))
            conn.commit()
            conn.close()
            report = result
            log_agent("Resume Analyzer", "Parsed resume and extracted skills")
            flash("Resume analyzed successfully.", "success")
        except Exception as exc:
            if os.path.exists(path): os.remove(path)
            flash(f"Could not read this PDF: {exc}", "danger")
    return render_template("resume.html", report=report)

@app.route("/jobs")
@login_required
def jobs():
    conn = get_db()
    job_rows = conn.execute("SELECT * FROM jobs").fetchall()
    conn.close()
    resume = latest_resume(session["user_id"])
    matches = orchestrator.jobs.run(resume["extracted_text"], job_rows) if resume else []
    if resume:
        log_agent("Job Matching", "Compared resume with available job roles")
    return render_template("jobs.html", jobs=matches, has_resume=bool(resume))

@app.route("/roadmap", methods=["GET", "POST"])
@login_required
def roadmap():
    conn = get_db()
    if request.method == "POST":
        task_id = request.form.get("task_id", type=int)
        if task_id:
            conn.execute("UPDATE roadmaps SET completed=CASE completed WHEN 1 THEN 0 ELSE 1 END WHERE id=? AND user_id=?",
                         (task_id, session["user_id"]))
            conn.commit()
    tasks = conn.execute("SELECT * FROM roadmaps WHERE user_id=? ORDER BY completed,id", (session["user_id"],)).fetchall()
    conn.close()
    return render_template("roadmap.html", tasks=tasks)

@app.route("/roadmap/generate", methods=["POST"])
@login_required
def generate_roadmap():
    resume = latest_resume(session["user_id"])
    role = request.form.get("role", "Python Developer")
    conn = get_db()
    job = conn.execute("SELECT * FROM jobs WHERE title=?", (role,)).fetchone()
    if not job:
        job = conn.execute("SELECT * FROM jobs ORDER BY id LIMIT 1").fetchone()
    current = resume["skills"].split(",") if resume else []
    required = job["skills"].split(",")
    result = orchestrator.create_gap_plan(current, required)
    conn.execute("DELETE FROM roadmaps WHERE user_id=?", (session["user_id"],))
    conn.executemany("INSERT INTO roadmaps(user_id,task,category) VALUES(?,?,?)",
                     [(session["user_id"], item["task"], item["category"]) for item in result["plan"]])
    conn.commit()
    conn.close()
    log_agent("Skill Gap + Learning Planner", f"Generated roadmap for {role}")
    flash(f"Roadmap generated. Skill coverage: {result['gap']['coverage']}%.", "success")
    return redirect(url_for("roadmap"))

@app.route("/interview", methods=["GET", "POST"])
@login_required
def interview():
    role = request.values.get("role", "Python Developer")
    questions = interview_agent.questions(role)
    result = None
    if request.method == "POST":
        question = request.form.get("question", "")
        answer = request.form.get("answer", "").strip()
        if answer:
            result = interview_agent.evaluate(question, answer)
            conn = get_db()
            conn.execute("INSERT INTO interviews(user_id,question,answer,score,feedback) VALUES(?,?,?,?,?)",
                         (session["user_id"], question, answer, result["score"], result["feedback"]))
            conn.commit()
            conn.close()
            log_agent("Interview Evaluator", "Evaluated a written mock-interview answer")
    return render_template("interview.html", role=role, questions=questions, result=result)

@app.route("/admin")
@login_required
@admin_required
def admin_dashboard():
    conn = get_db()
    students = conn.execute("SELECT COUNT(*) n FROM users WHERE role='student'").fetchone()["n"]
    resumes = conn.execute("SELECT COUNT(*) n FROM resumes").fetchone()["n"]
    interviews = conn.execute("SELECT COUNT(*) n FROM interviews").fetchone()["n"]
    skill_rows = conn.execute("SELECT skills FROM resumes").fetchall()
    departments = conn.execute("SELECT department,COUNT(*) total FROM users WHERE role='student' GROUP BY department ORDER BY total DESC").fetchall()
    recent = conn.execute("SELECT name,email,department,created_at FROM users WHERE role='student' ORDER BY id DESC LIMIT 10").fetchall()
    conn.close()
    skill_counts = {}
    for row in skill_rows:
        for skill in row["skills"].split(","):
            skill = skill.strip()
            if skill: skill_counts[skill] = skill_counts.get(skill, 0) + 1
    top_skills = sorted(skill_counts.items(), key=lambda x: x[1], reverse=True)[:8]
    return render_template("admin.html", students=students, resumes=resumes, interviews=interviews,
                           departments=departments, recent=recent, top_skills=top_skills)

@app.errorhandler(413)
def too_large(_):
    flash("File is too large. Maximum upload size is 5 MB.", "danger")
    return redirect(url_for("resume"))

if __name__ == "__main__":
    app.run(debug=True)
