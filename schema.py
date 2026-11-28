from typing import Literal, Optional
from pydantic import BaseModel, Field


class Extracted(BaseModel):
    job_title: Optional[str] = Field(
        default=None, description="Job title or role if stated in the job post."
    )
    company_name: Optional[str] = Field(
        default=None, description="Hiring company or organization name if stated."
    )
    location: Optional[str] = Field(
        default=None, description="City, region, or country if mentioned."
    )
    work_mode: Optional[Literal["remote", "hybrid", "onsite"]] = Field(
        default=None, description="Work arrangement if clearly stated."
    )
    employment_type: Optional[
        Literal["full-time", "part-time", "contract", "internship"]
    ] = Field(default=None, description="Employment type if stated.")
    salary_info: Optional[str] = Field(
        default=None, description="Salary, pay range, or stipend if mentioned."
    )
    required_skills: list[str] = Field(
        default_factory=list,
        description="Required skills, tools, or technologies mentioned in the post.",
    )
    min_experience_years: Optional[float] = Field(
        default=None, description="Minimum years of experience required if stated."
    )
    application_info: Optional[str] = Field(
        default=None, description="Email, URL, or how to apply if stated."
    )