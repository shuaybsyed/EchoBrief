"""
EchoBrief — Integration Service
Mock Slack + Google Calendar integrations with production-ready interfaces.
"""
import logging
from typing import Dict, Any, Optional
from datetime import datetime
from app.core.config import settings

logger = logging.getLogger(__name__)


class SlackIntegration:
    """
    Slack integration for posting meeting summaries to channels.
    Architecturally ready for real Slack API — currently mocked.
    """

    def __init__(self):
        self.use_mock = settings.USE_MOCK_INTEGRATIONS
        self.webhook_url = settings.SLACK_WEBHOOK_URL

    async def post_meeting_summary(self, channel: str, meeting_title: str,
                                    summary: str, action_items: list,
                                    decisions: list) -> Dict[str, Any]:
        if not self.use_mock and self.webhook_url:
            return await self._real_post(channel, meeting_title, summary, action_items, decisions)
        return self._mock_post(channel, meeting_title)

    async def _real_post(self, channel: str, meeting_title: str,
                          summary: str, action_items: list,
                          decisions: list) -> Dict[str, Any]:
        """Real Slack API call via webhook."""
        import httpx
        blocks = [
            {"type": "header", "text": {"type": "plain_text", "text": f"📋 {meeting_title}"}},
            {"type": "section", "text": {"type": "mrkdwn", "text": f"*Summary:*\n{summary}"}},
            {"type": "divider"},
        ]
        if action_items:
            items_text = "\n".join(f"• {item.get('task', '')} → _{item.get('owner', 'Unassigned')}_" for item in action_items[:5])
            blocks.append({"type": "section", "text": {"type": "mrkdwn", "text": f"*Action Items:*\n{items_text}"}})

        payload = {"channel": channel, "blocks": blocks}
        async with httpx.AsyncClient() as client:
            response = await client.post(self.webhook_url, json=payload)
            return {"success": response.status_code == 200, "message": "Posted to Slack"}

    def _mock_post(self, channel: str, meeting_title: str) -> Dict[str, Any]:
        logger.info(f"[MOCK] Slack: Posted summary of '{meeting_title}' to {channel}")
        return {
            "success": True,
            "message": f"Meeting summary for '{meeting_title}' posted to {channel}",
            "integration": "slack",
            "mock": True,
        }


class GoogleCalendarIntegration:
    """
    Google Calendar integration for creating follow-up events from action items.
    Architecturally ready for real Google Calendar API — currently mocked.
    """

    def __init__(self):
        self.use_mock = settings.USE_MOCK_INTEGRATIONS

    async def create_follow_up_event(self, action_item: Dict,
                                      meeting_title: str) -> Dict[str, Any]:
        if not self.use_mock:
            return await self._real_create_event(action_item, meeting_title)
        return self._mock_create_event(action_item, meeting_title)

    async def _real_create_event(self, action_item: Dict,
                                  meeting_title: str) -> Dict[str, Any]:
        """Real Google Calendar API call — requires OAuth2 credentials."""
        # Would use google-api-python-client here
        raise NotImplementedError("Real Google Calendar integration requires OAuth2 setup")

    def _mock_create_event(self, action_item: Dict,
                            meeting_title: str) -> Dict[str, Any]:
        logger.info(f"[MOCK] Calendar: Created event for '{action_item.get('task', '')}'")
        return {
            "success": True,
            "message": f"Follow-up event created: {action_item.get('task', 'Task')}",
            "integration": "google_calendar",
            "event": {
                "title": f"Follow-up: {action_item.get('task', 'Task')[:50]}",
                "description": f"From meeting: {meeting_title}\nOwner: {action_item.get('owner', 'Unassigned')}",
                "deadline": action_item.get("deadline", "This week"),
            },
            "mock": True,
        }


# Singleton instances
slack_integration = SlackIntegration()
calendar_integration = GoogleCalendarIntegration()
