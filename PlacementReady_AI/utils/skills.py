SKILL_BANK = [
    "python", "java", "c++", "c", "sql", "mysql", "sqlite", "html", "css",
    "javascript", "bootstrap", "flask", "django", "rest api", "git", "github",
    "machine learning", "deep learning", "nlp", "pandas", "numpy", "scikit-learn",
    "tensorflow", "pytorch", "statistics", "excel", "power bi", "data analysis",
    "data visualization", "communication", " problem solving", "oops",
    "data structures", "algorithms", "linux", "cloud computing"
]

def extract_skills(text):
    source = text.lower()
    found = []
    for skill in SKILL_BANK:
        clean = skill.strip()
        if clean and clean in source and clean not in found:
            found.append(clean.title() if clean not in ("c++", "c", "sql", "nlp", "oops") else clean.upper())
    return found

def normalize_skills(skills):
    return {s.strip().lower() for s in skills if s.strip()}
