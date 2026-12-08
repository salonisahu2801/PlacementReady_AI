try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
except Exception:
    TfidfVectorizer = None
    cosine_similarity = None

class JobMatchingAgent:
    name = "Job Matching"

    def run(self, resume_text, jobs):
        results = []
        for job in jobs:
            if TfidfVectorizer:
                matrix = TfidfVectorizer(stop_words="english").fit_transform([resume_text, job["description"] + " " + job["skills"]])
                score = round(float(cosine_similarity(matrix[0:1], matrix[1:2])[0][0]) * 100)
            else:
                a = set(resume_text.lower().split())
                b = set((job["description"] + " " + job["skills"]).lower().split())
                score = round(100 * len(a & b) / max(1, len(a | b)))
            results.append({**dict(job), "match": score})
        return sorted(results, key=lambda x: x["match"], reverse=True)
