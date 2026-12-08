import sqlite3
from werkzeug.security import generate_password_hash
from config import Config

def get_db():
    conn = sqlite3.connect(Config.DATABASE)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    conn = get_db()
    conn.executescript("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        role TEXT NOT NULL DEFAULT 'student',
        department TEXT DEFAULT '',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    CREATE TABLE IF NOT EXISTS resumes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        filename TEXT NOT NULL,
        extracted_text TEXT NOT NULL,
        skills TEXT NOT NULL,
        score INTEGER NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id)
    );
    CREATE TABLE IF NOT EXISTS jobs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        company TEXT NOT NULL,
        description TEXT NOT NULL,
        skills TEXT NOT NULL
    );
    CREATE TABLE IF NOT EXISTS roadmaps (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        task TEXT NOT NULL,
        category TEXT NOT NULL,
        completed INTEGER NOT NULL DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id)
    );
    CREATE TABLE IF NOT EXISTS interviews (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        question TEXT NOT NULL,
        answer TEXT NOT NULL,
        score INTEGER NOT NULL,
        feedback TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id)
    );
    CREATE TABLE IF NOT EXISTS agent_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        agent TEXT NOT NULL,
        action TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id)
    );
    """)
    count = conn.execute("SELECT COUNT(*) AS n FROM jobs").fetchone()["n"]
    if count == 0:
        samples = [
            ("Python Developer", "TechNova", "Build Python applications, REST APIs, database-backed services and automated tests.", "Python, Flask, SQL, REST API, Git"),
            ("Data Analyst", "DataSphere", "Analyze datasets, create dashboards, write SQL queries and communicate insights using Python.", "Python, SQL, Excel, Statistics, Power BI"),
            ("Machine Learning Intern", "AIMinds", "Prepare data, train machine learning models, evaluate results and explain model performance.", "Python, Machine Learning, Pandas, Scikit-learn, Statistics"),
            ("Frontend Developer", "PixelWorks", "Create responsive web interfaces using HTML, CSS, JavaScript and modern UI practices.", "HTML, CSS, JavaScript, Bootstrap, Git")
        ]
        conn.executemany("INSERT INTO jobs(title,company,description,skills) VALUES(?,?,?,?)", samples)
    admin = conn.execute("SELECT id FROM users WHERE email=?", ("admin@placementready.ai",)).fetchone()
    if not admin:
        conn.execute(
            "INSERT INTO users(name,email,password_hash,role,department) VALUES(?,?,?,?,?)",
            ("Placement Admin", "admin@placementready.ai",
             generate_password_hash("Admin@12345"), "admin", "Administration")
        )
    conn.commit()
    conn.close()
