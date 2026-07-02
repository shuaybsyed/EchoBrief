"""
EchoBrief — FastAPI Application Entry Point
Configures CORS, mounts routers, initializes DB, seeds data, and builds FAISS index on startup.
"""
import logging
import time
import random
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select

from app.core.config import settings
from app.core.database import init_db, async_session
from app.models import User, Meeting, Transcript, ActionItem, Decision, MeetingTopic, Risk, Embedding
from app.api.routes import auth, meetings, search, analytics, integrations
from app.seed_data import get_seed_user, get_seed_meetings
from app.services.ai_analysis_service import ai_service
from app.services.search_service import search_service

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def seed_database():
    """Seed the database with demo data if empty."""
    async with async_session() as session:
        # Check if data already exists
        result = await session.execute(select(User).limit(1))
        if result.scalar_one_or_none():
            logger.info("Database already seeded, skipping.")
            # Still rebuild search index from existing data
            await rebuild_search_index(session)
            return

        logger.info("Seeding database with demo data...")
        start_time = time.time()

        # Create demo user
        user_data = get_seed_user()
        user = User(**user_data)
        session.add(user)
        await session.flush()
        await session.refresh(user)
        logger.info(f"Created demo user: {user.email}")

        # Create meetings
        meetings_data = get_seed_meetings()
        for meeting_data in meetings_data:
            # Run AI analysis
            transcript_text = "\n".join(
                f"[{seg['speaker']}]: {seg['text']}" for seg in meeting_data["segments"]
            )
            analysis = await ai_service.analyze_meeting(
                title=meeting_data["title"],
                transcript_text=transcript_text,
                speakers=meeting_data["speakers"],
            )

            processing_time = random.randint(800, 3500)

            meeting = Meeting(
                title=meeting_data["title"],
                description=meeting_data["description"],
                date=meeting_data["date"],
                duration_minutes=meeting_data["duration_minutes"],
                status="completed",
                user_id=user.id,
                summary_short=analysis["summary_short"],
                summary_detailed=analysis["summary_detailed"],
                productivity_score=analysis["productivity_score"],
                sentiment_overall=analysis["sentiment_overall"],
                participant_count=len(meeting_data["speakers"]),
                processing_time_ms=processing_time,
            )
            session.add(meeting)
            await session.flush()
            await session.refresh(meeting)

            # Add transcripts
            search_chunks = []
            for seg in meeting_data["segments"]:
                transcript = Transcript(
                    meeting_id=meeting.id,
                    speaker=seg["speaker"],
                    text=seg["text"],
                    start_time=seg["start_time"],
                    end_time=seg["end_time"],
                    confidence=seg["confidence"],
                    sentiment=seg["sentiment"],
                    sentiment_score=seg["sentiment_score"],
                )
                session.add(transcript)
                search_chunks.append({
                    "text": f"{seg['speaker']}: {seg['text']}",
                    "speaker": seg["speaker"],
                })

            # Add action items
            for item_data in analysis["action_items"]:
                item = ActionItem(
                    meeting_id=meeting.id,
                    task=item_data["task"],
                    owner=item_data.get("owner", "Unassigned"),
                    deadline=item_data.get("deadline"),
                    status=random.choice(["pending", "pending", "in_progress", "completed"]),
                    priority=item_data.get("priority", "medium"),
                )
                session.add(item)

            # Add decisions
            for dec_data in analysis["decisions"]:
                decision = Decision(
                    meeting_id=meeting.id,
                    content=dec_data["content"],
                    made_by=dec_data.get("made_by"),
                    context=dec_data.get("context"),
                    category=dec_data.get("category"),
                )
                session.add(decision)

            # Add topics
            for topic_data in analysis["topics"]:
                topic = MeetingTopic(
                    meeting_id=meeting.id,
                    name=topic_data["name"],
                    duration_percentage=topic_data.get("duration_percentage"),
                    summary=topic_data.get("summary"),
                )
                session.add(topic)

            # Add risks
            for risk_data in analysis["risks"]:
                risk = Risk(
                    meeting_id=meeting.id,
                    content=risk_data["content"],
                    severity=risk_data.get("severity", "medium"),
                    mitigation=risk_data.get("mitigation"),
                )
                session.add(risk)

            # Index for search
            search_service.add_meeting_chunks(
                meeting_id=meeting.id,
                meeting_title=meeting.title,
                meeting_date=meeting.date.isoformat(),
                chunks=search_chunks,
            )

            logger.info(f"  Seeded meeting: {meeting.title}")

        await session.commit()
        elapsed = time.time() - start_time
        logger.info(f"Database seeding completed in {elapsed:.1f}s — {len(meetings_data)} meetings created")


async def rebuild_search_index(session):
    """Rebuild FAISS index from existing database records."""
    logger.info("Rebuilding search index...")
    result = await session.execute(
        select(Meeting).order_by(Meeting.date.desc())
    )
    meetings_list = result.scalars().all()

    for meeting in meetings_list:
        chunks = [
            {"text": f"{t.speaker}: {t.text}", "speaker": t.speaker}
            for t in (meeting.transcripts or [])
        ]
        if chunks:
            search_service.add_meeting_chunks(
                meeting_id=meeting.id,
                meeting_title=meeting.title,
                meeting_date=meeting.date.isoformat(),
                chunks=chunks,
            )

    stats = search_service.get_index_stats()
    logger.info(f"Search index rebuilt: {stats['total_chunks']} chunks indexed")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan — startup and shutdown events."""
    logger.info("🚀 EchoBrief starting up...")

    # Initialize database
    await init_db()
    logger.info("Database initialized")

    # Initialize search service
    search_service.initialize()

    # Seed data
    await seed_database()

    logger.info("✅ EchoBrief is ready!")
    yield
    logger.info("👋 EchoBrief shutting down...")


# ─── Create Application ──────────────────────────────────────────
app = FastAPI(
    title="EchoBrief API",
    description="AI Meeting Intelligence Platform — Transform meetings into structured, searchable organizational intelligence.",
    version=settings.APP_VERSION,
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount routers
app.include_router(auth.router, prefix=settings.API_PREFIX)
app.include_router(meetings.router, prefix=settings.API_PREFIX)
app.include_router(search.router, prefix=settings.API_PREFIX)
app.include_router(analytics.router, prefix=settings.API_PREFIX)
app.include_router(integrations.router, prefix=settings.API_PREFIX)


@app.get("/")
async def root():
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running",
        "docs": "/docs",
    }


@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "search_index": search_service.get_index_stats(),
    }
