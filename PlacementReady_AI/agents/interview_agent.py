import re

QUESTIONS = {
    "Python Developer": [
        "Explain the difference between a list and a tuple in Python.",
        "What is exception handling and why is it useful?",
        "How would you design a simple REST API?"
    ],
    "Data Analyst": [
        "What is the difference between WHERE and HAVING in SQL?",
        "How would you handle missing values in a dataset?",
        "Explain mean, median and standard deviation."
    ],
    "Machine Learning Intern": [
        "What is overfitting and how can you reduce it?",
        "Explain the difference between classification and regression.",
        "Why do we split data into training and testing sets?"
    ],
    "Frontend Developer": [
        "What is the difference between id and class in CSS?",
        "Explain event bubbling in JavaScript.",
        "How do you make a web page responsive?"
    ]
}

class InterviewEvaluatorAgent:
    name = "Interview Evaluator"

    def questions(self, role):
        return QUESTIONS.get(role, QUESTIONS["Python Developer"])

    def evaluate(self, question, answer):
        words = re.findall(r"\w+", answer.lower())
        if len(words) < 8:
            return {"score": 20, "feedback": "Your answer is too short. Explain the concept, add a relevant example, and mention where it is used."}
        useful = {"because", "example", "such", "using", "helps", "difference", "means", "for", "while", "when"}
        depth = len(set(words) & useful)
        score = min(95, 35 + min(len(words), 70) // 3 + depth * 3)
        feedback = "Good attempt. Improve it by structuring your answer as definition, explanation, example and practical use."
        if score >= 75:
            feedback = "Strong structured response. Add a concrete technical example and mention any limitations to make it more interview-ready."
        return {"score": score, "feedback": feedback}
