import heapq
from datetime import date, datetime


# ---------------------------------
# 1. SKILL MATCHING ALGORITHM
# ---------------------------------

def calculate_skill_match(candidate_skills, required_skills):

    candidate_set = {
        skill.strip().lower()
        for skill in candidate_skills
        if skill.strip()
    }

    required_set = {
        skill.strip().lower()
        for skill in required_skills
        if skill.strip()
    }

    if not required_set:
        return {
            "match_percentage": 0,
            "matching_skills": [],
            "missing_skills": [],
            "message": "No required skills provided"
        }

    matching = candidate_set.intersection(required_set)
    missing = required_set.difference(candidate_set)

    percentage = (len(matching) / len(required_set)) * 100

    return {
        "match_percentage": round(percentage, 2),
        "matching_skills": sorted(matching),
        "missing_skills": sorted(missing)
    }


# ---------------------------------
# 2. DEADLINE URGENCY CALCULATOR
# ---------------------------------

def calculate_urgency(deadline):

    if not deadline:
        return 0

    try:
        if isinstance(deadline, datetime):
            deadline_date = deadline.date()
        elif isinstance(deadline, date):
            deadline_date = deadline
        else:
            deadline_date = date.fromisoformat(str(deadline)[:10])

        days_left = (deadline_date - date.today()).days

        if days_left < 0:
            return 40
        elif days_left <= 7:
            return 30
        elif days_left <= 30:
            return 15
        else:
            return 0

    except (ValueError, TypeError):
        return 0


# ---------------------------------
# 3. PRIORITY QUEUE
# ---------------------------------

def prioritize_applications(applications):

    priority_queue = []

    status_points = {
        "Applied": 10,
        "Shortlisted": 20,
        "Interview": 25,
        "Selected": 0,
        "Rejected": 0
    }

    for application in applications:

        status = application.get("status", "Applied")

        if status in ["Selected", "Rejected"]:
            continue

        skills = calculate_skill_match(
            application.get("skills", []),
            application.get("required_skills", [])
        )

        urgency = calculate_urgency(
            application.get("deadline")
        )

        priority_score = (
            skills["match_percentage"]
            + urgency
            + status_points.get(status, 0)
        )

        application_id = str(application.get("application_id", "unknown"))

        result = {
            "application_id": application_id,
            "company": application.get("company", "Unknown"),
            "job_role": application.get("job_role", "Unknown"),
            "status": status,
            "skill_match": skills["match_percentage"],
            "priority_score": priority_score,
            "missing_skills": skills["missing_skills"]
        }

        # Negative score makes the highest priority come first
        heapq.heappush(
            priority_queue,
            (-priority_score, application_id, result)
        )

    ranked_applications = []

    while priority_queue:
        item = heapq.heappop(priority_queue)
        ranked_applications.append(item[2])

    return ranked_applications


# ---------------------------------
# 4. AGENTIC AI WORKFLOW
# ---------------------------------

def run_agent(applications):

    # GOAL
    goal = "Help the candidate manage job applications"

    # PLAN
    plan = [
        "Analyse candidate skills",
        "Calculate skill matching percentage",
        "Check application deadlines",
        "Prioritise active applications",
        "Generate recommendations"
    ]

    # ACT
    ranked_applications = prioritize_applications(
        applications
    )

    recommendations = []

    for application in ranked_applications:

        if application["missing_skills"]:

            action = (
                "Improve these skills: "
                + ", ".join(application["missing_skills"])
            )

        elif application["status"] == "Interview":

            action = "Prepare for the upcoming interview"

        elif application["status"] == "Shortlisted":

            action = "Prepare for the next selection round"

        else:

            action = "Follow up with the company and prepare for the next stage"

        recommendations.append({
            "company": application["company"],
            "job_role": application["job_role"],
            "skill_match": application["skill_match"],
            "priority_score": application["priority_score"],
            "recommended_action": action
        })

    # OBSERVE
    return {
        "agent": "AI Job Application Assistant",
        "goal": goal,
        "plan": plan,
        "applications_analysed": len(applications),
        "priority_ranking": ranked_applications,
        "recommendations": recommendations,
        "observation": (
            "Analysis completed successfully"
            if applications
            else "No applications available for analysis"
        )
    }


# ---------------------------------
# 5. TESTING THE AI ASSISTANT
# ---------------------------------

if __name__ == "__main__":

    sample_applications = [

        {
            "_id": "APP101",
            "company": "Infosys",
            "job_role": "Python Developer",
            "skills": ["Python", "SQL", "FastAPI"],
            "required_skills": ["Python", "SQL", "MongoDB"],
            "status": "Applied"
        },

        {
            "_id": "APP102",
            "company": "TCS",
            "job_role": "Software Engineer",
            "skills": ["Python", "Java", "SQL"],
            "required_skills": ["Python", "Java", "SQL"],
            "status": "Interview"
        }
    ]

    result = run_agent(sample_applications)

    print("\n===== AI JOB APPLICATION ASSISTANT =====")

    print("\nGoal:")
    print(result["goal"])

    print("\nApplications analysed:")
    print(result["applications_analysed"])

    print("\nPriority Ranking:")

    for application in result["priority_ranking"]:
        print(application)

    print("\nAI Recommendations:")

    for recommendation in result["recommendations"]:
        print(recommendation)

    print("\nObservation:")
    print(result["observation"])