"""
EchoBrief — Integration Routes
Slack + Google Calendar integration endpoints.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.database import get_db
from app.models.user import User
from app.models.meeting import Meeting
from app.models.action_item import ActionItem
from app.schemas.schemas import SlackPostRequest, CalendarEventRequest, IntegrationResponse
from app.services.integration_service import slack_integration, calendar_integration
from app.api.deps import get_current_user

router = APIRouter(prefix="/integrations", tags=["Integrations"])


@router.post("/slack/post-summary", response_model=IntegrationResponse)
async def post_to_slack(
    request: SlackPostRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Post meeting summary to a Slack channel."""
    result = await db.execute(
        select(Meeting).where(
            Meeting.id == request.meeting_id,
            Meeting.user_id == current_user.id,
        )
    )
    meeting = result.scalar_one_or_none()
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")

    action_items_data = [
        {"task": ai.task, "owner": ai.owner}
        for ai in (meeting.action_items or [])
    ]
    decisions_data = [
        {"content": d.content}
        for d in (meeting.decisions or [])
    ]

    response = await slack_integration.post_meeting_summary(
        channel=request.channel,
        meeting_title=meeting.title,
        summary=meeting.summary_short or "No summary available",
        action_items=action_items_data,
        decisions=decisions_data,
    )
    return IntegrationResponse(**response)


@router.post("/calendar/create-event", response_model=IntegrationResponse)
async def create_calendar_event(
    request: CalendarEventRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create a Google Calendar follow-up event from an action item."""
    result = await db.execute(
        select(ActionItem).where(
            ActionItem.id == request.action_item_id,
            ActionItem.meeting_id == request.meeting_id,
        )
    )
    action_item = result.scalar_one_or_none()
    if not action_item:
        raise HTTPException(status_code=404, detail="Action item not found")

    meeting_result = await db.execute(
        select(Meeting).where(Meeting.id == request.meeting_id)
    )
    meeting = meeting_result.scalar_one_or_none()

    response = await calendar_integration.create_follow_up_event(
        action_item={"task": action_item.task, "owner": action_item.owner, "deadline": action_item.deadline},
        meeting_title=meeting.title if meeting else "Unknown Meeting",
    )
    return IntegrationResponse(**response)
