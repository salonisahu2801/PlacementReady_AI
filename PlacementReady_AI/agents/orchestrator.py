from agents.resume_agent import ResumeAnalyzerAgent
from agents.job_matching_agent import JobMatchingAgent
from agents.skill_gap_agent import SkillGapAgent
from agents.learning_agent import LearningPlannerAgent
from agents.interview_agent import InterviewEvaluatorAgent
from agents.progress_agent import ProgressMonitorAgent

class PlacementOrchestrator:
    def __init__(self):
        self.resume = ResumeAnalyzerAgent()
        self.jobs = JobMatchingAgent()
        self.gaps = SkillGapAgent()
        self.planner = LearningPlannerAgent()
        self.interview = InterviewEvaluatorAgent()
        self.progress = ProgressMonitorAgent()

    def analyze_student(self, resume_text, jobs):
        resume_report = self.resume.run(resume_text)
        job_matches = self.jobs.run(resume_text, jobs)
        return {"resume": resume_report, "jobs": job_matches}

    def create_gap_plan(self, current_skills, required_skills):
        gap = self.gaps.run(current_skills, required_skills)
        return {"gap": gap, "plan": self.planner.run(gap["missing"])}
