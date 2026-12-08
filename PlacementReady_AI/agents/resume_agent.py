from utils.skills import extract_skills

class ResumeAnalyzerAgent:
    name = "Resume Analyzer"

    def run(self, text):
        skills = extract_skills(text)
        words = len(text.split())
        sections = ["education", "project", "experience", "skill"]
        section_count = sum(1 for section in sections if section in text.lower())
        score = min(100, 25 + min(len(skills) * 5, 40) + section_count * 7 + (10 if words > 150 else 0))
        suggestions = []
        if "education" not in text.lower(): suggestions.append("Add a clearly labelled Education section.")
        if "project" not in text.lower(): suggestions.append("Add 2–3 projects with your contribution and outcomes.")
        if "experience" not in text.lower() and "internship" not in text.lower(): suggestions.append("Add internship, volunteering or practical experience if available.")
        if len(skills) < 5: suggestions.append("Mention relevant technical skills clearly in a Skills section.")
        if not suggestions: suggestions.append("Keep achievements measurable and tailor the resume to each job description.")
        return {"skills": skills, "score": score, "suggestions": suggestions, "word_count": words}
