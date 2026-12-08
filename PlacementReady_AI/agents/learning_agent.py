class LearningPlannerAgent:
    name = "Learning Planner"

    def run(self, missing_skills):
        tasks = []
        for skill in missing_skills[:8]:
            tasks.append({
                "task": f"Learn {skill.title()} fundamentals and write short notes",
                "category": skill.title()
            })
            tasks.append({
                "task": f"Complete one practical {skill.title()} exercise or mini-project",
                "category": skill.title()
            })
        if not tasks:
            tasks = [
                {"task": "Revise data structures and solve 3 coding problems", "category": "DSA"},
                {"task": "Practice one technical mock interview", "category": "Interview"}
            ]
        return tasks
