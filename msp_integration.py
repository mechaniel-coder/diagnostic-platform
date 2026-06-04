"""
MSP Integration Engine
Integrates with external tools: ConnectWise, Datto, Slack, Teams, Zendesk, etc.
"""

from dataclasses import dataclass
from enum import Enum
from typing import List, Dict, Optional
from datetime import datetime
import json

class IntegrationType(Enum):
    """Types of MSP integrations"""
    CONNECTWISE = "connectwise"
    DATTO = "datto"
    SLACK = "slack"
    TEAMS = "teams"
    ZENDESK = "zendesk"
    PAGERDUTY = "pagerduty"
    SERVICENOW = "servicenow"
    EMAIL = "email"
    WEBHOOK = "webhook"

@dataclass
class Integration:
    """Integration configuration"""
    integration_id: str
    integration_type: IntegrationType
    name: str
    enabled: bool
    config: Dict  # API keys, URLs, etc.
    webhook_url: Optional[str] = None
    last_sync: Optional[str] = None
    sync_status: str = "pending"  # pending, success, error

class MSPIntegrationEngine:
    """Manage integrations with external MSP tools"""
    
    def __init__(self):
        self.integrations: Dict[str, Integration] = {}
        self.sync_history: List[Dict] = []
    
    def register_integration(self, 
                            integration_type: str,
                            config: Dict) -> Integration:
        """Register new integration"""
        
        integration = Integration(
            integration_id=f"int_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            integration_type=IntegrationType[integration_type.upper()],
            name=config.get("name", integration_type),
            enabled=True,
            config=config
        )
        
        # Validate connection
        if not self._test_connection(integration):
            return {"success": False, "error": "Connection test failed"}
        
        self.integrations[integration.integration_id] = integration
        return integration
    
    def _test_connection(self, integration: Integration) -> bool:
        """Test if integration connection works"""
        
        # In production, would actually attempt connection
        # For now, mock success
        return True
    
    def send_to_slack(self, 
                     webhook_url: str,
                     message: Dict) -> bool:
        """Send alert/notification to Slack"""
        
        payload = {
            "text": message.get("title", "Alert"),
            "attachments": [
                {
                    "color": self._severity_to_color(message.get("severity", "info")),
                    "title": message.get("title"),
                    "text": message.get("description"),
                    "fields": [
                        {"title": "Severity", "value": message.get("severity"), "short": True},
                        {"title": "System", "value": message.get("system_id"), "short": True},
                        {"title": "Time", "value": datetime.now().isoformat(), "short": False}
                    ]
                }
            ]
        }
        
        # In production, would use requests library
        # return requests.post(webhook_url, json=payload).ok
        return True
    
    def send_to_teams(self,
                     webhook_url: str,
                     message: Dict) -> bool:
        """Send alert to Microsoft Teams"""
        
        payload = {
            "@type": "MessageCard",
            "@context": "https://schema.org/extensions",
            "summary": message.get("title"),
            "themeColor": self._severity_to_color(message.get("severity", "info")),
            "sections": [
                {
                    "activityTitle": message.get("title"),
                    "activitySubtitle": message.get("system_id"),
                    "text": message.get("description"),
                    "facts": [
                        {"name": "Severity", "value": message.get("severity")},
                        {"name": "Time", "value": datetime.now().isoformat()},
                        {"name": "System", "value": message.get("system_id")}
                    ]
                }
            ]
        }
        
        # In production: requests.post(webhook_url, json=payload)
        return True
    
    def create_connectwise_ticket(self,
                                 api_key: str,
                                 api_url: str,
                                 ticket_data: Dict) -> Optional[str]:
        """Create ticket in ConnectWise PSA"""
        
        ticket = {
            "title": ticket_data.get("title"),
            "summary": ticket_data.get("description"),
            "priority": self._severity_to_cw_priority(ticket_data.get("severity")),
            "company": {"id": ticket_data.get("company_id")},
            "contact": {"id": ticket_data.get("contact_id")},
            "source": "system:diagnostic",
            "board": {"id": 1},
            "status": {"id": 1}  # Open
        }
        
        # In production: 
        # headers = {"Authorization": f"Bearer {api_key}"}
        # response = requests.post(f"{api_url}/tickets", json=ticket, headers=headers)
        # return response.json().get("id")
        
        return f"CW-{datetime.now().strftime('%Y%m%d%H%M%S')}"
    
    def sync_issue_to_zendesk(self,
                             api_key: str,
                             api_url: str,
                             issue_data: Dict) -> Optional[str]:
        """Create ticket in Zendesk"""
        
        ticket = {
            "ticket": {
                "subject": issue_data.get("title"),
                "description": issue_data.get("description"),
                "priority": self._severity_to_zendesk_priority(issue_data.get("severity")),
                "tags": ["diagnostic", issue_data.get("category", "general")],
                "custom_fields": {
                    "system_id": issue_data.get("system_id"),
                    "root_cause": issue_data.get("root_cause")
                }
            }
        }
        
        # In production:
        # headers = {"Authorization": f"Bearer {api_key}"}
        # response = requests.post(f"{api_url}/tickets.json", json=ticket, headers=headers)
        # return response.json().get("ticket", {}).get("id")
        
        return f"ZD-{datetime.now().strftime('%Y%m%d%H%M%S')}"
    
    def send_pagerduty_alert(self,
                            api_key: str,
                            alert_data: Dict) -> bool:
        """Send alert to PagerDuty"""
        
        event = {
            "routing_key": api_key,
            "event_action": "trigger",
            "payload": {
                "summary": alert_data.get("title"),
                "severity": self._severity_to_pd_severity(alert_data.get("severity")),
                "source": alert_data.get("system_id"),
                "custom_details": {
                    "description": alert_data.get("description"),
                    "root_cause": alert_data.get("root_cause")
                }
            }
        }
        
        # In production: requests.post("https://events.pagerduty.com/v2/enqueue", json=event)
        return True
    
    def create_servicenow_incident(self,
                                 api_url: str,
                                 username: str,
                                 password: str,
                                 incident_data: Dict) -> Optional[str]:
        """Create incident in ServiceNow"""
        
        incident = {
            "short_description": incident_data.get("title"),
            "description": incident_data.get("description"),
            "priority": self._severity_to_snow_priority(incident_data.get("severity")),
            "assignment_group": incident_data.get("group"),
            "cmdb_ci": incident_data.get("system_id"),
            "u_diagnostic_source": "automated"
        }
        
        # In production:
        # response = requests.post(
        #     f"{api_url}/api/now/table/incident",
        #     json=incident,
        #     auth=(username, password)
        # )
        # return response.json().get("result", {}).get("number")
        
        return f"INC{datetime.now().strftime('%Y%m%d%H%M%S')}"
    
    def send_email_alert(self,
                        recipients: List[str],
                        subject: str,
                        body: str,
                        html_body: Optional[str] = None) -> bool:
        """Send alert via email"""
        
        email = {
            "to": recipients,
            "subject": subject,
            "body": body,
            "html": html_body,
            "sent_at": datetime.now().isoformat()
        }
        
        # In production: use SMTP or email service
        return True
    
    def broadcast_webhook(self,
                         webhook_url: str,
                         event_data: Dict) -> bool:
        """Send event to custom webhook"""
        
        payload = {
            "event_type": event_data.get("type"),
            "timestamp": datetime.now().isoformat(),
            "data": event_data
        }
        
        # In production: requests.post(webhook_url, json=payload)
        return True
    
    def broadcast_to_all_integrations(self,
                                     event_data: Dict) -> Dict:
        """Broadcast event to all enabled integrations"""
        
        results = {}
        
        for int_id, integration in self.integrations.items():
            if not integration.enabled:
                continue
            
            try:
                if integration.integration_type == IntegrationType.SLACK:
                    results[int_id] = self.send_to_slack(
                        integration.webhook_url,
                        event_data
                    )
                elif integration.integration_type == IntegrationType.TEAMS:
                    results[int_id] = self.send_to_teams(
                        integration.webhook_url,
                        event_data
                    )
                elif integration.integration_type == IntegrationType.EMAIL:
                    results[int_id] = self.send_email_alert(
                        integration.config.get("recipients", []),
                        event_data.get("title"),
                        event_data.get("description")
                    )
                elif integration.integration_type == IntegrationType.WEBHOOK:
                    results[int_id] = self.broadcast_webhook(
                        integration.webhook_url,
                        event_data
                    )
            except Exception as e:
                results[int_id] = False
                print(f"Error broadcasting to {int_id}: {str(e)}")
        
        return results
    
    def _severity_to_color(self, severity: str) -> str:
        """Convert severity to color code"""
        colors = {
            "critical": "FF0000",
            "high": "FF9900",
            "medium": "FFFF00",
            "low": "00CC00",
            "info": "0099FF"
        }
        return colors.get(severity.lower(), "CCCCCC")
    
    def _severity_to_cw_priority(self, severity: str) -> int:
        """Convert to ConnectWise priority"""
        priorities = {
            "critical": 1,
            "high": 2,
            "medium": 3,
            "low": 4
        }
        return priorities.get(severity.lower(), 3)
    
    def _severity_to_zendesk_priority(self, severity: str) -> str:
        """Convert to Zendesk priority"""
        priorities = {
            "critical": "urgent",
            "high": "high",
            "medium": "normal",
            "low": "low"
        }
        return priorities.get(severity.lower(), "normal")
    
    def _severity_to_pd_severity(self, severity: str) -> str:
        """Convert to PagerDuty severity"""
        priorities = {
            "critical": "critical",
            "high": "error",
            "medium": "warning",
            "low": "info"
        }
        return priorities.get(severity.lower(), "info")
    
    def _severity_to_snow_priority(self, severity: str) -> int:
        """Convert to ServiceNow priority"""
        priorities = {
            "critical": 1,
            "high": 2,
            "medium": 3,
            "low": 4
        }
        return priorities.get(severity.lower(), 3)
