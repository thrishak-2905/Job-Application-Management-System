from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from datetime import datetime, timezone
from uuid import uuid4
from bson import ObjectId

from jobai_database_v2 import (
    client,
    database,
    applications_collection
)

from jobai_models_v2 import (
    JobApplicationCreate,
    JobApplicationUpdate
)

from jobai_agent_v2 import run_agent


# -----------------------------------------
# 1. CREATE FASTAPI APPLICATION
# -----------------------------------------

app = FastAPI(
    title="JobAI Management System",
    description="Intelligent Job Application Management System with Agentic AI",
    version="2.0"
)
app.mount(
    "/static",
    StaticFiles(directory="static"),
    name="static"
)


def json_safe(value):
    if isinstance(value, ObjectId):
        return str(value)

    if isinstance(value, dict):
        return {
            str(key): json_safe(item)
            for key, item in value.items()
        }

    if isinstance(value, list):
        return [json_safe(item) for item in value]

    if isinstance(value, tuple):
        return [json_safe(item) for item in value]

    return value


# -----------------------------------------
# 2. DATABASE CONNECTION CHECK
# -----------------------------------------

@app.on_event("startup")
def startup_event():

    client.admin.command("ping")

    print("MongoDB connected successfully!")
    print("JobAI Management System started!")


# -----------------------------------------
# 3. HOME API
# -----------------------------------------

@app.get("/")
def home():

    return {
        "message": "Welcome to JobAI Management System",
        "version": "2.0",
        "features": [
            "Job Application Management",
            "Skill Matching",
            "Priority Queue",
            "Agentic AI Assistant"
        ]
    }


# -----------------------------------------
# 4. CREATE JOB APPLICATION
# -----------------------------------------

@app.post("/applications")
def create_application(application: JobApplicationCreate):

    application_data = application.model_dump(mode="json")

    application_data["application_id"] = str(uuid4())

    application_data["created_at"] = datetime.now(
        timezone.utc
    ).isoformat()

    application_data["updated_at"] = None

    result = applications_collection.insert_one(
        application_data
    )

    serialized_application = json_safe(application_data)

    return {
        "message": "Job application created successfully",
        "application_id": serialized_application["application_id"],
        "database_id": str(result.inserted_id),
        "application": serialized_application
    }


# -----------------------------------------
# 5. VIEW ALL APPLICATIONS
# -----------------------------------------

@app.get("/applications")
def get_applications(status: str | None = None):

    query = {}

    if status:
        query["status"] = status

    applications = list(
        applications_collection.find(
            query,
            {"_id": 0}
        ).sort("created_at", -1)
    )

    serialized_applications = json_safe(applications)

    return {
        "total_applications": len(serialized_applications),
        "applications": serialized_applications
    }


# -----------------------------------------
# 6. VIEW ONE APPLICATION
# -----------------------------------------

@app.get("/applications/{application_id}")
def get_application(application_id: str):

    application = applications_collection.find_one(
        {"application_id": application_id},
        {"_id": 0}
    )

    if application is None:

        raise HTTPException(
            status_code=404,
            detail="Application not found"
        )

    return json_safe(application)


# -----------------------------------------
# 7. UPDATE APPLICATION
# -----------------------------------------

@app.put("/applications/{application_id}")
def update_application(
    application_id: str,
    updated_data: JobApplicationUpdate
):

    update_values = updated_data.model_dump(
        exclude_unset=True,
        exclude_none=True,
        mode="json"
    )

    if not update_values:

        raise HTTPException(
            status_code=400,
            detail="Please provide at least one field to update"
        )

    update_values["updated_at"] = datetime.now(
        timezone.utc
    ).isoformat()

    result = applications_collection.update_one(
        {"application_id": application_id},
        {"$set": update_values}
    )

    if result.matched_count == 0:

        raise HTTPException(
            status_code=404,
            detail="Application not found"
        )

    updated_application = applications_collection.find_one(
        {"application_id": application_id},
        {"_id": 0}
    )

    return {
        "message": "Application updated successfully",
        "application": json_safe(updated_application)
    }


# -----------------------------------------
# 8. DELETE APPLICATION
# -----------------------------------------

@app.delete("/applications/{application_id}")
def delete_application(application_id: str):

    result = applications_collection.delete_one(
        {"application_id": application_id}
    )

    if result.deleted_count == 0:

        raise HTTPException(
            status_code=404,
            detail="Application not found"
        )

    return {
        "message": "Application deleted successfully",
        "application_id": application_id
    }


# -----------------------------------------
# 9. AI ANALYSIS
# -----------------------------------------

@app.get("/ai/analyze")
def analyze_applications():

    applications = list(
        applications_collection.find(
            {},
            {"_id": 0}
        )
    )

    analysis = run_agent(applications)

    return analysis


# -----------------------------------------
# 10. AI PRIORITY RANKING
# -----------------------------------------

@app.get("/ai/priorities")
def get_ai_priorities():

    applications = list(
        applications_collection.find(
            {},
            {"_id": 0}
        )
    )

    analysis = run_agent(applications)

    return {
        "message": "Application priority ranking generated",
        "priority_ranking": analysis["priority_ranking"]
    }


# -----------------------------------------
# 11. AGENTIC AI ASSISTANT
# -----------------------------------------

@app.post("/ai/assistant")
def ai_assistant():

    applications = list(
        applications_collection.find(
            {},
            {"_id": 0}
        )
    )

    result = run_agent(applications)

    return {
        "message": "AI assistant completed its analysis",
        "agentic_ai_result": result
    }


# -----------------------------------------
# 12. DATABASE HEALTH CHECK
# -----------------------------------------

@app.get("/database/health")
def database_health():

    try:

        client.admin.command("ping")

        return {
            "database": "MongoDB",
            "status": "Connected",
            "database_name": database.name
        }

    except Exception as error:

        raise HTTPException(
            status_code=503,
            detail=f"Database connection failed: {str(error)}"
        )