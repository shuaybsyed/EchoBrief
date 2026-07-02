"""
EchoBrief — Analytics Routes
Dashboard metrics, processing stats, and system health.
"""
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.core.database import get_db
from app.models.user import User
from app.models.meeting import Meeting
from app.models.action_item import ActionItem
from app.models.decision import Decision
from app.models.topic import MeetingTopic
from app.schemas.schemas import AnalyticsResponse
from app.api.deps import get_current_user
from datetime import datetime, timedelta, timezone

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("", response_model=AnalyticsResponse)
async def get_analytics(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get comprehensive dashboard analytics."""
    now = datetime.now(timezone.utc)
    week_ago = now - timedelta(days=7)
    month_ago = now - timedelta(days=30)

    # Total meetings
    total_meetings_result = await db.execute(
        select(func.count(Meeting.id)).where(Meeting.user_id == current_user.id)
    )
    total_meetings = total_meetings_result.scalar() or 0

    # Total action items
    total_action_items_result = await db.execute(
        select(func.count(ActionItem.id))
        .join(Meeting, ActionItem.meeting_id == Meeting.id)
        .where(Meeting.user_id == current_user.id)
    )
    total_action_items = total_action_items_result.scalar() or 0

    # Completed action items
    completed_action_items_result = await db.execute(
        select(func.count(ActionItem.id))
        .join(Meeting, ActionItem.meeting_id == Meeting.id)
        .where(Meeting.user_id == current_user.id, ActionItem.status == "completed")
    )
    completed_action_items = completed_action_items_result.scalar() or 0

    # Total decisions
    total_decisions_result = await db.execute(
        select(func.count(Decision.id))
        .join(Meeting, Decision.meeting_id == Meeting.id)
        .where(Meeting.user_id == current_user.id)
    )
    total_decisions = total_decisions_result.scalar() or 0

    # Avg processing time
    avg_processing_result = await db.execute(
        select(func.avg(Meeting.processing_time_ms))
        .where(Meeting.user_id == current_user.id, Meeting.processing_time_ms.isnot(None))
    )
    avg_processing_time = avg_processing_result.scalar() or 0

    # Avg productivity score
    avg_productivity_result = await db.execute(
        select(func.avg(Meeting.productivity_score))
        .where(Meeting.user_id == current_user.id, Meeting.productivity_score.isnot(None))
    )
    avg_productivity_score = avg_productivity_result.scalar() or 0

    # Meetings this week
    meetings_week_result = await db.execute(
        select(func.count(Meeting.id))
        .where(Meeting.user_id == current_user.id, Meeting.date >= week_ago)
    )
    meetings_this_week = meetings_week_result.scalar() or 0

    # Meetings this month
    meetings_month_result = await db.execute(
        select(func.count(Meeting.id))
        .where(Meeting.user_id == current_user.id, Meeting.date >= month_ago)
    )
    meetings_this_month = meetings_month_result.scalar() or 0

    # Top topics
    topics_result = await db.execute(
        select(MeetingTopic.name, func.count(MeetingTopic.id).label("count"))
        .join(Meeting, MeetingTopic.meeting_id == Meeting.id)
        .where(Meeting.user_id == current_user.id)
        .group_by(MeetingTopic.name)
        .order_by(func.count(MeetingTopic.id).desc())
        .limit(5)
    )
    top_topics = [{"name": name, "count": count} for name, count in topics_result.all()]

    # Sentiment distribution
    sentiment_result = await db.execute(
        select(Meeting.sentiment_overall, func.count(Meeting.id))
        .where(Meeting.user_id == current_user.id, Meeting.sentiment_overall.isnot(None))
        .group_by(Meeting.sentiment_overall)
    )
    sentiment_distribution = {sent: count for sent, count in sentiment_result.all()}

    # Recent activity (last 5 meetings)
    recent_result = await db.execute(
        select(Meeting)
        .where(Meeting.user_id == current_user.id)
        .order_by(Meeting.date.desc())
        .limit(5)
    )
    recent_meetings = recent_result.scalars().all()
    recent_activity = [
        {
            "id": m.id,
            "title": m.title,
            "date": m.date.isoformat(),
            "status": m.status,
            "productivity_score": m.productivity_score,
        }
        for m in recent_meetings
    ]

    return AnalyticsResponse(
        total_meetings=total_meetings,
        total_action_items=total_action_items,
        total_decisions=total_decisions,
        completed_action_items=completed_action_items,
        avg_processing_time_ms=round(avg_processing_time, 1),
        avg_productivity_score=round(avg_productivity_score, 1),
        meetings_this_week=meetings_this_week,
        meetings_this_month=meetings_this_month,
        top_topics=top_topics,
        sentiment_distribution=sentiment_distribution,
        recent_activity=recent_activity,
    )
