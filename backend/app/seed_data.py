"""
EchoBrief — Seed Data Generator
Creates 15+ realistic meetings with full transcripts, action items, decisions, topics, and risks.
Covers: engineering standups, product reviews, sprint planning, design reviews, incident retros.
"""
import random
from datetime import datetime, timedelta, timezone
from app.core.security import get_password_hash

SPEAKERS = {
    "engineering": ["Sarah Chen", "Marcus Johnson", "Priya Patel", "Alex Kim", "Jordan Rivera"],
    "product": ["Emily Foster", "David Park", "Lisa Wang", "Ryan O'Brien", "Nina Gupta"],
    "design": ["Maya Thompson", "Carlos Ruiz", "Aisha Mohammed", "Ben Stewart", "Hannah Lee"],
    "leadership": ["James Mitchell", "Rachel Adams", "Michael Torres", "Amanda Clark", "Robert Singh"],
}

SENTIMENTS = ["positive", "neutral", "negative"]


def _generate_transcript_segments(speakers, topic_context, duration_minutes):
    """Generate realistic transcript segments with timestamps and sentiment."""
    segments = []
    current_time = 0.0
    segment_count = duration_minutes * 3  # ~3 segments per minute

    conversation_templates = {
        "standup": [
            ("Yesterday I finished the {feature} implementation and got it merged.", "positive"),
            ("I'm currently working on {task} — should be done by end of day.", "neutral"),
            ("I'm blocked on the API changes — waiting for the backend team to deploy.", "negative"),
            ("Good progress overall. The test coverage is up to 87% now.", "positive"),
            ("I need to sync with {name} about the database schema changes.", "neutral"),
            ("The CI pipeline is failing intermittently — investigating the flaky tests.", "negative"),
            ("Completed code review for the authentication module. Looks solid.", "positive"),
            ("Planning to start on the notification system today.", "neutral"),
            ("We might need to revisit the caching strategy — seeing some stale data issues.", "negative"),
            ("The deployment went smoothly last night. Zero downtime.", "positive"),
        ],
        "sprint_planning": [
            ("For this sprint, I'd suggest we prioritize the user dashboard redesign.", "neutral"),
            ("Based on velocity, we can take on about 34 story points this sprint.", "neutral"),
            ("I think the authentication refactor is critical — it's a security concern.", "negative"),
            ("Let's break down the payment integration into smaller tickets.", "neutral"),
            ("I can take the API rate limiting task. I've done similar work before.", "positive"),
            ("We should account for the upcoming holiday — reduced capacity next week.", "neutral"),
            ("The customer reported a regression in the search feature. We need to fix it ASAP.", "negative"),
            ("I'm confident we can deliver the MVP by end of sprint if we stay focused.", "positive"),
            ("Should we include tech debt reduction in this sprint? The build times are getting worse.", "neutral"),
            ("Let me pull up the backlog. We have 12 items ready for development.", "neutral"),
        ],
        "design_review": [
            ("The new navigation pattern tested well with users. 85% task completion rate.", "positive"),
            ("I have concerns about the color contrast ratio on the secondary buttons.", "negative"),
            ("We need to support dark mode from the start — retrofitting is painful.", "neutral"),
            ("The mobile layout needs more work. The tap targets are too small.", "negative"),
            ("I love the new iconography. It really modernizes the feel.", "positive"),
            ("Let's align with the design system. I see some inconsistencies in spacing.", "neutral"),
            ("Users mentioned they couldn't find the settings page easily.", "negative"),
            ("The loading skeleton screens look fantastic. Great attention to detail.", "positive"),
            ("We should add micro-interactions to the card hover states.", "neutral"),
            ("The accessibility audit passed. We're WCAG 2.1 AA compliant.", "positive"),
        ],
        "incident_retro": [
            ("The incident started at 2:47 AM when the database connection pool was exhausted.", "negative"),
            ("We detected the issue within 4 minutes thanks to the alerting system.", "neutral"),
            ("The root cause was a missing index on the users table causing full table scans.", "negative"),
            ("We need to add connection pool monitoring and auto-scaling.", "neutral"),
            ("The rollback procedure worked exactly as designed. Good job on the runbook.", "positive"),
            ("Total downtime was 23 minutes. Our SLA target is 99.9%.", "negative"),
            ("I suggest we add a pre-deployment checklist that includes load testing.", "neutral"),
            ("The communication during the incident was excellent. Clear and timely updates.", "positive"),
            ("We should schedule a follow-up to verify all remediation items are completed.", "neutral"),
            ("This was a preventable incident. We need better testing in staging.", "negative"),
        ],
        "product_review": [
            ("Customer satisfaction scores increased 12% this quarter.", "positive"),
            ("The new onboarding flow reduced time-to-value from 15 minutes to 4 minutes.", "positive"),
            ("We're seeing higher churn in the enterprise segment. Need to investigate.", "negative"),
            ("The feature usage data shows that only 20% of users are using the export function.", "neutral"),
            ("Competitor analysis shows we need to add collaboration features soon.", "neutral"),
            ("Revenue is tracking 8% above our Q3 forecast.", "positive"),
            ("The NPS survey results are in — we scored 67, up from 54 last quarter.", "positive"),
            ("We've received multiple requests for SSO integration from enterprise clients.", "neutral"),
            ("The mobile app retention rate is concerning — 30-day retention is at 22%.", "negative"),
            ("I recommend we sunset the legacy API by end of Q4.", "neutral"),
        ],
    }

    # Select appropriate templates
    templates = conversation_templates.get(topic_context, conversation_templates["standup"])
    feature_names = ["user authentication", "dashboard analytics", "notification system", "search indexing", "payment processing", "data export", "user profiles", "API gateway"]
    task_names = ["the refactor", "performance optimization", "unit tests", "integration testing", "documentation", "code review"]

    for i in range(segment_count):
        speaker = random.choice(speakers)
        template, sentiment = random.choice(templates)
        text = template.format(
            feature=random.choice(feature_names),
            task=random.choice(task_names),
            name=random.choice([s for s in speakers if s != speaker] or speakers),
        )

        segment_duration = random.uniform(5, 25)
        end_time = current_time + segment_duration

        sentiment_scores = {"positive": random.uniform(0.3, 0.9), "neutral": random.uniform(-0.2, 0.2), "negative": random.uniform(-0.9, -0.3)}

        segments.append({
            "speaker": speaker,
            "text": text,
            "start_time": round(current_time, 1),
            "end_time": round(end_time, 1),
            "confidence": round(random.uniform(0.88, 0.99), 2),
            "sentiment": sentiment,
            "sentiment_score": round(sentiment_scores[sentiment], 2),
        })
        current_time = end_time + random.uniform(0.5, 3.0)

    return segments


MEETINGS_DATA = [
    {
        "title": "Engineering Daily Standup — Sprint 24",
        "description": "Daily sync for the backend team covering sprint progress and blockers",
        "duration_minutes": 15,
        "speakers": SPEAKERS["engineering"],
        "context": "standup",
        "days_ago": 0,
    },
    {
        "title": "Sprint 24 Planning Session",
        "description": "Planning and estimation for Sprint 24 deliverables",
        "duration_minutes": 60,
        "speakers": SPEAKERS["engineering"][:4],
        "context": "sprint_planning",
        "days_ago": 7,
    },
    {
        "title": "Product Dashboard Design Review",
        "description": "Review of the new analytics dashboard UX/UI designs",
        "duration_minutes": 45,
        "speakers": SPEAKERS["design"][:3] + SPEAKERS["product"][:2],
        "context": "design_review",
        "days_ago": 2,
    },
    {
        "title": "Production Incident Retro — DB Outage",
        "description": "Post-mortem for the June 25th database connection pool exhaustion incident",
        "duration_minutes": 30,
        "speakers": SPEAKERS["engineering"][:3] + SPEAKERS["leadership"][:1],
        "context": "incident_retro",
        "days_ago": 5,
    },
    {
        "title": "Q3 Product Roadmap Review",
        "description": "Quarterly product review and roadmap alignment with leadership",
        "duration_minutes": 90,
        "speakers": SPEAKERS["product"][:3] + SPEAKERS["leadership"][:2],
        "context": "product_review",
        "days_ago": 14,
    },
    {
        "title": "Authentication Service Redesign",
        "description": "Technical deep-dive on OAuth2 and SSO implementation strategy",
        "duration_minutes": 45,
        "speakers": SPEAKERS["engineering"],
        "context": "design_review",
        "days_ago": 3,
    },
    {
        "title": "Engineering Daily Standup — Sprint 23",
        "description": "Daily sync covering sprint progress, blockers, and coordination",
        "duration_minutes": 15,
        "speakers": SPEAKERS["engineering"][:4],
        "context": "standup",
        "days_ago": 10,
    },
    {
        "title": "Mobile App UX Review",
        "description": "Review of mobile responsive designs and user testing results",
        "duration_minutes": 40,
        "speakers": SPEAKERS["design"][:4],
        "context": "design_review",
        "days_ago": 8,
    },
    {
        "title": "Sprint 23 Retrospective",
        "description": "Team retrospective: what went well, what didn't, and improvements",
        "duration_minutes": 45,
        "speakers": SPEAKERS["engineering"],
        "context": "sprint_planning",
        "days_ago": 9,
    },
    {
        "title": "API Gateway Architecture Discussion",
        "description": "Evaluating API gateway solutions and rate limiting strategies",
        "duration_minutes": 60,
        "speakers": SPEAKERS["engineering"][:3] + SPEAKERS["leadership"][:1],
        "context": "design_review",
        "days_ago": 12,
    },
    {
        "title": "Customer Success Weekly Sync",
        "description": "Weekly review of customer feedback, churn risks, and NPS trends",
        "duration_minutes": 30,
        "speakers": SPEAKERS["product"][:3],
        "context": "product_review",
        "days_ago": 1,
    },
    {
        "title": "Data Pipeline Incident Review",
        "description": "Post-mortem for the data pipeline failure affecting analytics",
        "duration_minutes": 25,
        "speakers": SPEAKERS["engineering"][:3],
        "context": "incident_retro",
        "days_ago": 15,
    },
    {
        "title": "Frontend Performance Sprint Planning",
        "description": "Planning performance optimization work for the web application",
        "duration_minutes": 50,
        "speakers": SPEAKERS["engineering"][:3] + SPEAKERS["design"][:1],
        "context": "sprint_planning",
        "days_ago": 6,
    },
    {
        "title": "Security Audit Findings Review",
        "description": "Review of penetration testing results and remediation planning",
        "duration_minutes": 45,
        "speakers": SPEAKERS["engineering"][:2] + SPEAKERS["leadership"][:2],
        "context": "incident_retro",
        "days_ago": 20,
    },
    {
        "title": "Billing System Architecture Review",
        "description": "Technical design review for the new subscription billing system",
        "duration_minutes": 55,
        "speakers": SPEAKERS["engineering"][:4] + SPEAKERS["product"][:1],
        "context": "design_review",
        "days_ago": 4,
    },
    {
        "title": "Team All-Hands — July Update",
        "description": "Monthly all-hands covering company updates, metrics, and celebrations",
        "duration_minutes": 60,
        "speakers": SPEAKERS["leadership"][:3] + SPEAKERS["engineering"][:1] + SPEAKERS["product"][:1],
        "context": "product_review",
        "days_ago": 11,
    },
]


def get_seed_user():
    """Return the demo user credentials."""
    return {
        "email": "demo@echobrief.ai",
        "name": "Alex Demo",
        "hashed_password": get_password_hash("demo123"),
        "avatar_url": None,
    }


def get_seed_meetings():
    """Generate all seed meeting data with transcripts."""
    now = datetime.now(timezone.utc)
    meetings = []

    for meeting_data in MEETINGS_DATA:
        meeting_date = now - timedelta(days=meeting_data["days_ago"], hours=random.randint(1, 12))
        segments = _generate_transcript_segments(
            meeting_data["speakers"],
            meeting_data["context"],
            meeting_data["duration_minutes"],
        )
        meetings.append({
            "title": meeting_data["title"],
            "description": meeting_data["description"],
            "date": meeting_date,
            "duration_minutes": meeting_data["duration_minutes"],
            "speakers": meeting_data["speakers"],
            "segments": segments,
            "context": meeting_data["context"],
        })

    return meetings
