"""
Communication Hub
SMS, Slack/Teams, webhooks, email digests, escalation workflows
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional
from datetime import datetime
from uuid import uuid4


@dataclass
class Notification:
    """Unified notification"""
    notification_id: str = field(default_factory=lambda: f"notif_{uuid4().hex[:8]}")
    
    # Content
    title: str = ""
    message: str = ""
    priority: str = "normal"
    
    # Delivery
    channels: List[str] = field(default_factory=list)  # sms, email, slack, teams
    recipients: List[str] = field(default_factory=list)
    
    # Status
    sent_at: str = field(default_factory=lambda: datetime.now().isoformat())
    delivery_status: Dict[str, str] = field(default_factory=dict)


@dataclass
class EscalationRule:
    """Alert escalation rule"""
    rule_id: str = field(default_factory=lambda: f"esc_{uuid4().hex[:8]}")
    name: str = ""
    
    # Trigger
    alert_type: str = ""
    severity: str = ""
    
    # Escalation path
    level_1_recipients: List[str] = field(default_factory=list)
    level_2_recipients: List[str] = field(default_factory=list)
    level_3_recipients: List[str] = field(default_factory=list)
    
    # Timing
    level_1_delay_minutes: int = 0
    level_2_delay_minutes: int = 15
    level_3_delay_minutes: int = 30


class CommunicationHub:
    """Manage all communications"""
    
    def __init__(self):
        self.notifications: Dict[str, Notification] = {}
        self.escalation_rules: Dict[str, EscalationRule] = {}
    
    def send_notification(self, notification_data: Dict) -> Notification:
        """Send multi-channel notification"""
        notification = Notification(
            title=notification_data["title"],
            message=notification_data["message"],
            priority=notification_data.get("priority", "normal"),
            channels=notification_data.get("channels", ["email"]),
            recipients=notification_data["recipients"]
        )
        
        # Send via each channel
        for channel in notification.channels:
            status = self._send_via_channel(channel, notification)
            notification.delivery_status[channel] = status
        
        self.notifications[notification.notification_id] = notification
        return notification
    
    def _send_via_channel(self, channel: str, notification: Notification) -> str:
        """Send via specific channel"""
        if channel == "sms":
            return "sent"  # Twilio integration
        elif channel == "slack":
            return "sent"  # Slack webhook
        elif channel == "teams":
            return "sent"  # Teams webhook
        elif channel == "email":
            return "sent"  # SMTP
        return "failed"
    
    def create_escalation_rule(self, rule_data: Dict) -> EscalationRule:
        """Create escalation workflow"""
        rule = EscalationRule(
            name=rule_data["name"],
            alert_type=rule_data["alert_type"],
            severity=rule_data.get("severity", "high"),
            level_1_recipients=rule_data.get("level_1", []),
            level_2_recipients=rule_data.get("level_2", []),
            level_3_recipients=rule_data.get("level_3", [])
        )
        
        self.escalation_rules[rule.rule_id] = rule
        return rule
    
    def trigger_escalation(self, alert_data: Dict) -> List[Notification]:
        """Trigger escalation workflow"""
        notifications = []
        
        # Find matching rule
        for rule in self.escalation_rules.values():
            if rule.alert_type == alert_data.get("type") and rule.severity == alert_data.get("severity"):
                # Send level 1
                notif = self.send_notification({
                    "title": alert_data["title"],
                    "message": alert_data["message"],
                    "priority": "high",
                    "channels": ["email", "sms"],
                    "recipients": rule.level_1_recipients
                })
                notifications.append(notif)
        
        return notifications
