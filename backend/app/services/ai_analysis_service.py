"""
EchoBrief — AI Analysis Service
Core engine for extracting structured intelligence from meeting transcripts.
Includes: prompt engineering, structured JSON enforcement, retry logic, fallback mechanism.
Supports real OpenAI API or mock responses.
"""
import json
import random
import logging
from typing import Dict, Any, List, Optional
from app.core.config import settings
from app.services.prompts import (
    SUMMARY_SHORT_PROMPT, SUMMARY_DETAILED_PROMPT,
    ACTION_ITEMS_PROMPT, DECISIONS_PROMPT,
    RISKS_PROMPT, TOPICS_PROMPT
)

logger = logging.getLogger(__name__)

MAX_RETRIES = 3


class AIAnalysisService:
    """
    Production-ready AI analysis service.
    Uses LLMs to extract structured insights from meeting transcripts.
    Falls back to mock data when USE_MOCK_AI=True or when API calls fail.
    """

    def __init__(self):
        self.use_mock = settings.USE_MOCK_AI
        self.client = None
        if not self.use_mock and settings.OPENAI_API_KEY:
            try:
                import openai
                self.client = openai.OpenAI(api_key=settings.OPENAI_API_KEY)
            except ImportError:
                logger.warning("OpenAI package not installed, falling back to mock")
                self.use_mock = True

    async def analyze_meeting(self, title: str, transcript_text: str, speakers: List[str]) -> Dict[str, Any]:
        """
        Full meeting analysis pipeline.
        Returns structured JSON with summary, action_items, decisions, topics, risks.
        """
        result = {
            "summary_short": await self._generate_summary_short(title, transcript_text),
            "summary_detailed": await self._generate_summary_detailed(title, transcript_text),
            "action_items": await self._extract_action_items(transcript_text, speakers),
            "decisions": await self._extract_decisions(transcript_text, speakers),
            "topics": await self._extract_topics(transcript_text),
            "risks": await self._extract_risks(transcript_text),
            "productivity_score": self._calculate_productivity_score(
                await self._extract_action_items(transcript_text, speakers),
                await self._extract_decisions(transcript_text, speakers),
                speakers, transcript_text
            ),
            "sentiment_overall": self._calculate_overall_sentiment(transcript_text),
        }
        return result

    async def _generate_summary_short(self, title: str, transcript: str) -> str:
        if self.use_mock:
            return self._mock_summary_short(title)
        return await self._call_llm(SUMMARY_SHORT_PROMPT.render(title=title, transcript=transcript))

    async def _generate_summary_detailed(self, title: str, transcript: str) -> str:
        if self.use_mock:
            return self._mock_summary_detailed(title)
        return await self._call_llm(SUMMARY_DETAILED_PROMPT.render(title=title, transcript=transcript))

    async def _extract_action_items(self, transcript: str, speakers: List[str]) -> List[Dict]:
        if self.use_mock:
            return self._mock_action_items(speakers)
        return await self._call_llm_json(ACTION_ITEMS_PROMPT.render(transcript=transcript))

    async def _extract_decisions(self, transcript: str, speakers: List[str]) -> List[Dict]:
        if self.use_mock:
            return self._mock_decisions(speakers)
        return await self._call_llm_json(DECISIONS_PROMPT.render(transcript=transcript))

    async def _extract_topics(self, transcript: str) -> List[Dict]:
        if self.use_mock:
            return self._mock_topics()
        return await self._call_llm_json(TOPICS_PROMPT.render(transcript=transcript))

    async def _extract_risks(self, transcript: str) -> List[Dict]:
        if self.use_mock:
            return self._mock_risks()
        return await self._call_llm_json(RISKS_PROMPT.render(transcript=transcript))

    async def _call_llm(self, prompt: str) -> str:
        """Call LLM with retry logic."""
        for attempt in range(MAX_RETRIES):
            try:
                response = self.client.chat.completions.create(
                    model=settings.LLM_MODEL,
                    messages=[{"role": "user", "content": prompt}],
                    temperature=0.3,
                    max_tokens=2000,
                )
                return response.choices[0].message.content.strip()
            except Exception as e:
                logger.warning(f"LLM call attempt {attempt + 1} failed: {e}")
                if attempt == MAX_RETRIES - 1:
                    logger.error("All LLM retries exhausted, returning fallback")
                    return "Summary unavailable — AI processing failed."
        return "Summary unavailable."

    async def _call_llm_json(self, prompt: str) -> List[Dict]:
        """Call LLM expecting JSON output with validation and retry."""
        for attempt in range(MAX_RETRIES):
            try:
                response = self.client.chat.completions.create(
                    model=settings.LLM_MODEL,
                    messages=[{"role": "user", "content": prompt}],
                    temperature=0.2,
                    max_tokens=3000,
                    response_format={"type": "json_object"},
                )
                content = response.choices[0].message.content.strip()
                parsed = json.loads(content)
                if isinstance(parsed, list):
                    return parsed
                if isinstance(parsed, dict) and any(isinstance(v, list) for v in parsed.values()):
                    for v in parsed.values():
                        if isinstance(v, list):
                            return v
                return [parsed] if parsed else []
            except (json.JSONDecodeError, Exception) as e:
                logger.warning(f"LLM JSON call attempt {attempt + 1} failed: {e}")
                if attempt == MAX_RETRIES - 1:
                    return []
        return []

    def _calculate_productivity_score(self, action_items, decisions, speakers, transcript) -> float:
        """
        AI Meeting Productivity Score (0-100).
        Composite score based on: decisions made, action item clarity,
        speaking balance, and meeting focus.
        """
        score = 50.0  # Base score

        # Decision density: more decisions = more productive
        decision_bonus = min(len(decisions) * 8, 20)
        score += decision_bonus

        # Action item clarity: items with owners and deadlines score higher
        if action_items:
            clarity = sum(
                1 for item in action_items
                if item.get("owner") and item.get("deadline")
            ) / len(action_items)
            score += clarity * 15

        # Speaker balance: more balanced = more productive
        if len(speakers) > 1:
            score += 10

        # Penalty for very short or very long transcripts (unfocused)
        word_count = len(transcript.split())
        if 200 < word_count < 5000:
            score += 5

        return round(min(max(score, 10), 98), 1)

    def _calculate_overall_sentiment(self, transcript: str) -> str:
        """Simple keyword-based sentiment as fallback."""
        positive_words = ["great", "excellent", "good", "agree", "success", "happy", "resolved", "achieved", "progress", "improve"]
        negative_words = ["problem", "issue", "concern", "risk", "blocker", "delay", "fail", "worry", "difficult", "behind"]
        text_lower = transcript.lower()
        pos_count = sum(text_lower.count(w) for w in positive_words)
        neg_count = sum(text_lower.count(w) for w in negative_words)
        if pos_count > neg_count * 1.5:
            return "positive"
        elif neg_count > pos_count * 1.5:
            return "negative"
        return "neutral"

    # ─── Mock Data Generators ─────────────────────────────────────
    def _mock_summary_short(self, title: str) -> str:
        summaries = {
            "standup": f"Daily standup covering sprint progress, blockers, and team coordination. Key focus on delivery timelines and cross-team dependencies.",
            "sprint": f"Sprint planning session establishing priorities for the upcoming iteration. Team committed to feature delivery targets with clear ownership assignments.",
            "design": f"Design review examining proposed UX changes and technical architecture decisions. Feedback gathered on accessibility and performance implications.",
            "retro": f"Sprint retrospective identifying process improvements and celebrating wins. Team agreed on concrete actions to improve velocity and communication.",
            "incident": f"Incident review analyzing root cause and timeline of the production issue. Post-mortem actions defined to prevent recurrence.",
            "product": f"Product review evaluating feature progress and customer feedback integration. Roadmap adjustments discussed based on market signals.",
        }
        for key, summary in summaries.items():
            if key in title.lower():
                return summary
        return f"Team meeting covering strategic discussions, technical decisions, and action item assignments for {title}."

    def _mock_summary_detailed(self, title: str) -> str:
        return f"""The team convened for "{title}" to address several critical items on the agenda. The meeting opened with a review of current progress against established milestones, with team members providing individual status updates.

Key discussions centered around technical architecture decisions, resource allocation, and timeline adjustments. Several team members raised important concerns about dependencies and potential bottlenecks that could impact delivery. The group engaged in productive debate about trade-offs between different approaches.

Notable outcomes include concrete decisions on technology choices and process improvements, along with clearly assigned action items with specific owners and deadlines. The team demonstrated strong alignment on priorities and a shared understanding of the path forward.

The meeting concluded with a recap of all action items and a commitment to follow up on open questions before the next session. Overall, the meeting was productive and well-focused, with good participation across all attendees."""

    def _mock_action_items(self, speakers: List[str]) -> List[Dict]:
        tasks = [
            ("Update the API documentation with new endpoints", "high", "End of week"),
            ("Review and merge pending pull requests", "medium", "Tomorrow"),
            ("Set up monitoring alerts for the new service", "high", "Friday"),
            ("Draft the technical design document for Phase 2", "medium", "Next Monday"),
            ("Schedule follow-up meeting with the security team", "low", "This week"),
            ("Run load tests on the staging environment", "high", "Before release"),
            ("Update the deployment runbook with new procedures", "medium", "Next sprint"),
        ]
        num_items = random.randint(3, min(5, len(tasks)))
        selected = random.sample(tasks, num_items)
        return [
            {
                "task": task,
                "owner": random.choice(speakers) if speakers else "Unassigned",
                "deadline": deadline,
                "priority": priority,
            }
            for task, priority, deadline in selected
        ]

    def _mock_decisions(self, speakers: List[str]) -> List[Dict]:
        decisions = [
            ("Adopt TypeScript for all new frontend components", "technical", "Improves type safety and developer experience"),
            ("Move to bi-weekly release cycles starting next month", "process", "Allows better QA coverage and reduces hotfixes"),
            ("Use PostgreSQL as the primary database for the new service", "technical", "Best fit for our relational data model and scaling needs"),
            ("Hire two additional backend engineers for Q3", "business", "Needed to support the growing feature roadmap"),
            ("Implement feature flags for all new user-facing changes", "process", "Enables safer rollouts and A/B testing"),
        ]
        num_decisions = random.randint(2, min(4, len(decisions)))
        selected = random.sample(decisions, num_decisions)
        return [
            {
                "content": content,
                "category": category,
                "context": context,
                "made_by": random.choice(speakers) if speakers else "Team",
            }
            for content, category, context in selected
        ]

    def _mock_topics(self) -> List[Dict]:
        topics = [
            ("Sprint Progress Review", 25, "Team reviewed progress against sprint goals"),
            ("Technical Architecture", 20, "Discussed system design and infrastructure"),
            ("Resource Planning", 15, "Addressed team capacity and hiring needs"),
            ("Customer Feedback", 15, "Reviewed recent user feedback and feature requests"),
            ("Risk Assessment", 10, "Identified and discussed project risks"),
            ("Process Improvements", 10, "Proposed changes to team workflows"),
            ("Open Discussion", 5, "Addressed miscellaneous items and questions"),
        ]
        num_topics = random.randint(3, 5)
        selected = random.sample(topics, num_topics)
        total_pct = sum(t[1] for t in selected)
        return [
            {
                "name": name,
                "duration_percentage": round(pct / total_pct * 100, 1),
                "summary": summary,
            }
            for name, pct, summary in selected
        ]

    def _mock_risks(self) -> List[Dict]:
        risks = [
            ("Third-party API rate limits may impact performance during peak hours", "high", "Implement caching layer and request throttling"),
            ("Key team member going on leave next month could slow delivery", "medium", "Cross-train another developer on the critical path"),
            ("Security audit findings may require significant refactoring", "high", "Prioritize critical findings, schedule fix sprints"),
            ("Database migration could cause brief service interruption", "medium", "Plan migration during maintenance window with rollback strategy"),
            ("Dependency on external team for API changes", "low", "Establish weekly sync meetings and shared timeline"),
        ]
        num_risks = random.randint(1, 3)
        selected = random.sample(risks, num_risks)
        return [
            {
                "content": content,
                "severity": severity,
                "mitigation": mitigation,
            }
            for content, severity, mitigation in selected
        ]


# Singleton instance
ai_service = AIAnalysisService()
