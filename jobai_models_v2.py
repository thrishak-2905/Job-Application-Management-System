from pydantic import BaseModel, Field
from typing import Literal
from datetime import date


# Allowed application statuses
ApplicationStatus = Literal[
    "Applied",
    "Shortlisted",
    "Interview",
    "Selected",
    "Rejected"
]


# Model for creating a new job application
class JobApplicationCreate(BaseModel):

    applicant_name: str = Field(
        min_length=2,
        max_length=100
    )

    company: str = Field(
        min_length=2,
        max_length=100
    )

    job_role: str = Field(
        min_length=2,
        max_length=100
    )

    email: str = Field(
        pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
    )

    skills: list[str] = Field(
        default_factory=list
    )

    required_skills: list[str] = Field(
        default_factory=list
    )

    status: ApplicationStatus = "Applied"

    deadline: date | None = None


# Model for updating an existing application
class JobApplicationUpdate(BaseModel):

    applicant_name: str | None = Field(
        default=None,
        min_length=2,
        max_length=100
    )

    company: str | None = Field(
        default=None,
        min_length=2,
        max_length=100
    )

    job_role: str | None = Field(
        default=None,
        min_length=2,
        max_length=100
    )

    email: str | None = Field(
        default=None,
        pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
    )

    skills: list[str] | None = None

    required_skills: list[str] | None = None

    status: ApplicationStatus | None = None

    deadline: date | None = None


# Simple testing function
if __name__ == "__main__":

    sample_application = JobApplicationCreate(
        applicant_name="Thrisha",
        company="Infosys",
        job_role="Python Developer",
        email="student@example.com",
        skills=["Python", "SQL", "FastAPI"],
        required_skills=["Python", "SQL", "MongoDB"],
        status="Applied"
    )

    print("Application details:")
    print(sample_application.model_dump())

    print("\nData validation successful!")