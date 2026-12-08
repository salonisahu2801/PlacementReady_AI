class ProgressMonitorAgent:
    name = "Progress Monitor"

    def run(self, completed, total, interview_scores, resume_score):
        task_rate = round(100 * completed / max(1, total))
        interview_avg = round(sum(interview_scores) / len(interview_scores)) if interview_scores else 0
        # Transparent preparation indicator, not a hiring prediction.
        readiness = round(0.30 * resume_score + 0.30 * task_rate + 0.40 * interview_avg)
        return {
            "task_completion": task_rate,
            "interview_average": interview_avg,
            "readiness": readiness
        }
