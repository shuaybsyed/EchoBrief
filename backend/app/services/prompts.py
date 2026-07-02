"""
EchoBrief — Prompt Templates System
Reusable, validated prompt templates for LLM-based meeting analysis.
"""
from typing import Dict, Any


class PromptTemplate:
    """Base prompt template with variable substitution and validation."""

    def __init__(self, template: str, required_vars: list[str] = None):
        self.template = template
        self.required_vars = required_vars or []

    def render(self, **kwargs) -> str:
        missing = [v for v in self.required_vars if v not in kwargs]
        if missing:
            raise ValueError(f"Missing required template variables: {missing}")
        return self.template.format(**kwargs)


# ─── Summary Prompts ──────────────────────────────────────────────

SUMMARY_SHORT_PROMPT = PromptTemplate(
    template="""You are an AI meeting analyst. Generate a concise 2-3 sentence summary of this meeting.

Meeting Title: {title}
Transcript:
{transcript}

Output ONLY the summary text, no labels or prefixes.""",
    required_vars=["title", "transcript"]
)

SUMMARY_DETAILED_PROMPT = PromptTemplate(
    template="""You are an AI meeting analyst. Generate a detailed summary of this meeting covering:
- Main topics discussed
- Key outcomes and conclusions
- Notable discussions and debates
- Overall meeting effectiveness

Meeting Title: {title}
Transcript:
{transcript}

Output a well-structured 2-4 paragraph summary.""",
    required_vars=["title", "transcript"]
)


# ─── Action Items Prompt ──────────────────────────────────────────

ACTION_ITEMS_PROMPT = PromptTemplate(
    template="""Extract all action items from this meeting transcript. For each action item identify:
- The specific task to be done
- Who is responsible (owner)
- Any mentioned deadline
- Priority level (low/medium/high/critical)

Meeting Transcript:
{transcript}

Output as JSON array:
[{{"task": "...", "owner": "...", "deadline": "...", "priority": "..."}}]

If no action items found, output: []""",
    required_vars=["transcript"]
)


# ─── Decisions Prompt ─────────────────────────────────────────────

DECISIONS_PROMPT = PromptTemplate(
    template="""Extract all decisions made during this meeting. For each decision identify:
- The decision content
- Who made or proposed the decision
- The context or reasoning
- Category (technical/business/process)

Meeting Transcript:
{transcript}

Output as JSON array:
[{{"content": "...", "made_by": "...", "context": "...", "category": "..."}}]

If no decisions found, output: []""",
    required_vars=["transcript"]
)


# ─── Risks Prompt ─────────────────────────────────────────────────

RISKS_PROMPT = PromptTemplate(
    template="""Identify all risks, blockers, and concerns raised during this meeting. For each risk identify:
- The risk or blocker description
- Severity (low/medium/high/critical)
- Any proposed mitigation

Meeting Transcript:
{transcript}

Output as JSON array:
[{{"content": "...", "severity": "...", "mitigation": "..."}}]

If no risks found, output: []""",
    required_vars=["transcript"]
)


# ─── Topics Prompt ────────────────────────────────────────────────

TOPICS_PROMPT = PromptTemplate(
    template="""Identify the main topics discussed in this meeting. For each topic provide:
- Topic name
- Approximate percentage of meeting time spent
- Brief summary

Meeting Transcript:
{transcript}

Output as JSON array:
[{{"name": "...", "duration_percentage": 0.0, "summary": "..."}}]""",
    required_vars=["transcript"]
)


# ─── Sentiment Prompt ─────────────────────────────────────────────

SENTIMENT_PROMPT = PromptTemplate(
    template="""Analyze the sentiment of this text segment from a meeting:

Speaker: {speaker}
Text: "{text}"

Classify as: positive, neutral, or negative.
Also provide a score from -1.0 (very negative) to 1.0 (very positive).

Output as JSON: {{"sentiment": "...", "score": 0.0}}""",
    required_vars=["speaker", "text"]
)
