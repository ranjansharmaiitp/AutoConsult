"""
Pydantic schemas for FastAPI request/response validation.
"""

from enum import Enum
from typing import Optional, List
from pydantic import BaseModel, Field


# ── Enums ────────────────────────────────────────────────────────────────────

class IndustryEnum(str, Enum):
    technology = "Technology"
    finance = "Finance & Banking"
    healthcare = "Healthcare"
    retail = "Retail & E-Commerce"
    manufacturing = "Manufacturing"
    consulting = "Consulting & Professional Services"
    energy = "Energy & Utilities"
    education = "Education"
    logistics = "Logistics & Supply Chain"
    real_estate = "Real Estate"
    other = "Other"


class CompanySizeEnum(str, Enum):
    startup = "Startup (1-50)"
    sme = "SME (51-500)"
    mid_market = "Mid-Market (501-5000)"
    enterprise = "Enterprise (5000+)"


class ChallengeTypeEnum(str, Enum):
    cost_reduction = "Cost Reduction"
    revenue_growth = "Revenue Growth"
    digital_transformation = "Digital Transformation"
    market_expansion = "Market Expansion"
    operational_efficiency = "Operational Efficiency"
    talent_management = "Talent Management"
    risk_management = "Risk Management"
    customer_experience = "Customer Experience"
    supply_chain = "Supply Chain Optimization"
    mergers_acquisitions = "Mergers & Acquisitions"


class BudgetRangeEnum(str, Enum):
    small = "< $50K"
    medium = "$50K - $200K"
    large = "$200K - $1M"
    xlarge = "$1M - $5M"
    enterprise = "$5M+"


class AnalysisStatus(str, Enum):
    queued = "queued"
    running = "running"
    completed = "completed"
    failed = "failed"


# ── Request Schemas ───────────────────────────────────────────────────────────

class AnalysisRequest(BaseModel):
    problem_statement: str = Field(
        ...,
        min_length=20,
        max_length=2000,
        description="Detailed description of the business problem to analyse",
        example="Our e-commerce company is experiencing a 35% cart abandonment rate, significantly above the 70% industry average. We need to identify root causes and implement solutions to recover at least $2M in lost annual revenue.",
    )
    industry: IndustryEnum = Field(..., example="Retail & E-Commerce")
    company_size: CompanySizeEnum = Field(..., example="SME (51-500)")
    challenge_type: ChallengeTypeEnum = Field(..., example="Revenue Growth")
    budget_range: BudgetRangeEnum = Field(..., example="$50K - $200K")
    timeline: str = Field(
        default="6 months",
        description="Expected timeline for implementation",
        example="6 months",
    )


# ── Response Schemas ──────────────────────────────────────────────────────────

class AgentStep(BaseModel):
    name: str
    status: str       # "pending" | "running" | "completed" | "failed"
    summary: Optional[str] = None


class AnalysisResponse(BaseModel):
    job_id: str
    status: AnalysisStatus
    message: str


class StatusResponse(BaseModel):
    job_id: str
    status: AnalysisStatus
    current_step: Optional[str] = None
    steps_completed: List[str] = []
    error: Optional[str] = None


class ReportResponse(BaseModel):
    job_id: str
    status: AnalysisStatus
    problem_statement: str
    research_data: Optional[str] = None
    frameworks_analysis: Optional[str] = None
    roi_analysis: Optional[str] = None
    final_report: Optional[str] = None
    error: Optional[str] = None
