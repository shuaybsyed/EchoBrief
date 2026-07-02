"""
EchoBrief — Meeting Routes
CRUD operations for meetings, audio upload, and processing.
"""
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import List
from app.core.database import get_db
from app.models.user import User
from app.models.meeting import Meeting
from app.models.transcript import Transcript
from app.models.action_item import ActionItem
from app.models.decision import Decision
from app.models.topic import MeetingTopic
from app.models.risk import Risk
from app.schemas.schemas import (
    MeetingCreate, MeetingListResponse, MeetingDetailResponse,
    ActionItemUpdate, ActionItemResponse,
)
from app.api.deps import get_current_user

router = APIRouter(prefix="/meetings", tags=["Meetings"])


@router.get("", response_model=List[MeetingListResponse])
async def list_meetings(
    skip: int = 0,
    limit: int = 50,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List all meetings for the current user."""
    result = await db.execute(
        select(Meeting)
        .where(Meeting.user_id == current_user.id)
        .order_by(Meeting.date.desc())
        .offset(skip)
        .limit(limit)
    )
    meetings = result.scalars().all()

    response = []
    for meeting in meetings:
        response.append(MeetingListResponse(
            id=meeting.id,
            title=meeting.title,
            description=meeting.description,
            date=meeting.date,
            duration_minutes=meeting.duration_minutes,
            status=meeting.status,
            summary_short=meeting.summary_short,
            productivity_score=meeting.productivity_score,
            sentiment_overall=meeting.sentiment_overall,
            participant_count=meeting.participant_count,
            action_item_count=len(meeting.action_items) if meeting.action_items else 0,
            decision_count=len(meeting.decisions) if meeting.decisions else 0,
            created_at=meeting.created_at,
        ))
    return response


@router.get("/{meeting_id}", response_model=MeetingDetailResponse)
async def get_meeting(
    meeting_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get full meeting details including transcript, action items, decisions, etc."""
    result = await db.execute(
        select(Meeting).where(
            Meeting.id == meeting_id,
            Meeting.user_id == current_user.id,
        )
    )
    meeting = result.scalar_one_or_none()
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")

    return MeetingDetailResponse.model_validate(meeting)


@router.post("", response_model=MeetingDetailResponse, status_code=status.HTTP_201_CREATED)
async def create_meeting(
    meeting_data: MeetingCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create a new meeting entry."""
    from datetime import datetime, timezone
    meeting = Meeting(
        title=meeting_data.title,
        description=meeting_data.description,
        date=meeting_data.date or datetime.now(timezone.utc),
        duration_minutes=meeting_data.duration_minutes,
        status="completed",
        user_id=current_user.id,
    )
    db.add(meeting)
    await db.flush()
    await db.refresh(meeting)
    return MeetingDetailResponse.model_validate(meeting)


@router.delete("/{meeting_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_meeting(
    meeting_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Delete a meeting and all associated data."""
    result = await db.execute(
        select(Meeting).where(
            Meeting.id == meeting_id,
            Meeting.user_id == current_user.id,
        )
    )
    meeting = result.scalar_one_or_none()
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")
    await db.delete(meeting)


@router.patch("/{meeting_id}/action-items/{item_id}", response_model=ActionItemResponse)
async def update_action_item(
    meeting_id: int,
    item_id: int,
    update: ActionItemUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Update an action item's status or priority."""
    result = await db.execute(
        select(ActionItem).where(
            ActionItem.id == item_id,
            ActionItem.meeting_id == meeting_id,
        )
    )
    item = result.scalar_one_or_none()
    if not item:
        raise HTTPException(status_code=404, detail="Action item not found")

    if update.status:
        item.status = update.status
    if update.priority:
        item.priority = update.priority

    await db.flush()
    await db.refresh(item)
    return ActionItemResponse.model_validate(item)
