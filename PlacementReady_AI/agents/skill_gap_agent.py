from utils.skills import normalize_skills

class SkillGapAgent:
    name = "Skill Gap"

    def run(self, current_skills, required_skills):
        current = normalize_skills(current_skills)
        required = normalize_skills(required_skills)
        return {
            "matched": sorted(current & required),
            "missing": sorted(required - current),
            "coverage": round(100 * len(current & required) / max(1, len(required)))
        }
