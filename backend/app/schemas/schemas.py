"""Pydantic schemas — request/response models. Strictly separated from ORM models."""
from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime


# ─── Auth ─────────────────────────────────────────────────────────
class UserCreate(BaseModel):
    email: str = Field(..., min_length=3)
    name: str = Field(..., min_length=1)
    password: str = Field(..., min_length=6)

class UserLogin(BaseModel):
    email: str
    password: str

class UserResponse(BaseModel):
    id: int
    email: str
    name: str
    avatar_url: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True}

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


# ─── Transcript ───────────────────────────────────────────────────
class TranscriptSegment(BaseModel):
    id: int
    speaker: str
    text: str
    start_time: float
    end_time: float
    confidence: float = 0.95
    sentiment: Optional[str] = None
    sentiment_score: Optional[float] = None

    model_config = {"from_attributes": True}


# ─── Action Items ─────────────────────────────────────────────────
class ActionItemResponse(BaseModel):
    id: int
    task: str
    owner: Optional[str] = None
    deadline: Optional[str] = None
    status: str = "pending"
    priority: str = "medium"

    model_config = {"from_attributes": True}

class ActionItemUpdate(BaseModel):
    status: Optional[str] = None
    priority: Optional[str] = None


# ─── Decisions ────────────────────────────────────────────────────
class DecisionResponse(BaseModel):
    id: int
    content: str
    made_by: Optional[str] = None
    context: Optional[str] = None
    category: Optional[str] = None

    model_config = {"from_attributes": True}


# ─── Topics ───────────────────────────────────────────────────────
class TopicResponse(BaseModel):
    id: int
    name: str
    duration_percentage: Optional[float] = None
    summary: Optional[str] = None

    model_config = {"from_attributes": True}


# ─── Risks ────────────────────────────────────────────────────────
class RiskResponse(BaseModel):
    id: int
    content: str
    severity: str = "medium"
    mitigation: Optional[str] = None
    status: str = "open"

    model_config = {"from_attributes": True}


# ─── Meeting ──────────────────────────────────────────────────────
class MeetingCreate(BaseModel):
    title: str = Field(..., min_length=1)
    description: Optional[str] = None
    date: Optional[datetime] = None
    duration_minutes: int = 0

class MeetingListResponse(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    date: datetime
    duration_minutes: int
    status: str
    summary_short: Optional[str] = None
    productivity_score: Optional[float] = None
    sentiment_overall: Optional[str] = None
    participant_count: int = 0
    action_item_count: int = 0
    decision_count: int = 0
    created_at: datetime

    model_config = {"from_attributes": True}

class MeetingDetailResponse(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    date: datetime
    duration_minutes: int
    status: str
    summary_short: Optional[str] = None
    summary_detailed: Optional[str] = None
    productivity_score: Optional[float] = None
    sentiment_overall: Optional[str] = None
    participant_count: int = 0
    processing_time_ms: Optional[int] = None
    created_at: datetime
    transcripts: List[TranscriptSegment] = []
    action_items: List[ActionItemResponse] = []
    decisions: List[DecisionResponse] = []
    topics: List[TopicResponse] = []
    risks: List[RiskResponse] = []

    model_config = {"from_attributes": True}


# ─── Search ───────────────────────────────────────────────────────
class SearchQuery(BaseModel):
    query: str = Field(..., min_length=1)
    limit: int = Field(default=10, ge=1, le=50)

class SearchResult(BaseModel):
    meeting_id: int
    meeting_title: str
    meeting_date: datetime
    chunk_text: str
    relevance_score: float
    speaker: Optional[str] = None

class SearchResponse(BaseModel):
    query: str
    results: List[SearchResult]
    total_results: int
    search_time_ms: float


# ─── Analytics ────────────────────────────────────────────────────
class AnalyticsResponse(BaseModel):
    total_meetings: int
    total_action_items: int
    total_decisions: int
    completed_action_items: int
    avg_processing_time_ms: float
    avg_productivity_score: float
    meetings_this_week: int
    meetings_this_month: int
    top_topics: List[dict]
    sentiment_distribution: dict
    recent_activity: List[dict]


# ─── Integrations ─────────────────────────────────────────────────
class SlackPostRequest(BaseModel):
    meeting_id: int
    channel: str = "#general"

class CalendarEventRequest(BaseModel):
    meeting_id: int
    action_item_id: int

class IntegrationResponse(BaseModel):
    success: bool
    message: str
    integration: str
