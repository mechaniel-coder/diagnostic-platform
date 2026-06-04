"""
Dashboard Metrics Module
Provide real-time metrics and quick summaries for technician dashboard
"""

from typing import Dict, Optional, List, Any
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone, timedelta
from enum import Enum


class AlertLevel(Enum):
    """Alert severity levels"""
    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"


@dataclass
class SystemStatus:
    """Quick status overview for a single system"""
    client_id: str
    system_name: str
    online: bool
    last_seen: str
    health_score: float
    health_status: str  # excellent, good, fair, poor
    cpu_usage: float
    memory_usage: float
    disk_usage: float
    active_issues: int
    pending_actions: int


@dataclass
class Alert:
    """Dashboard alert for technician attention"""
    alert_id: str
    timestamp: str
    level: AlertLevel
    title: str
    description: str
    affected_client_id: str
    affected_systems: List[str] = field(default_factory=list)
    recommended_action: str = ""
    dismissed: bool = False


@dataclass
class DashboardMetrics:
    """Overall dashboard metrics"""
    total_monitored_systems: int
    online_systems: int
    offline_systems: int
    systems_with_issues: int
    average_health_score: float
    critical_alerts: int
    warning_alerts: int
    last_update: str
    active_schedules: int
    pending_batch_operations: int


class DashboardManager:
    """Manage dashboard metrics and alerts"""

    def __init__(self):
        self.system_statuses: Dict[str, SystemStatus] = {}
        self.alerts: Dict[str, Alert] = {}
        self.alert_history: List[Alert] = []

    def update_system_status(
        self,
        client_id: str,
        system_name: str,
        online: bool,
        health_score: float,
        cpu_usage: float,
        memory_usage: float,
        disk_usage: float,
        active_issues: int = 0,
        pending_actions: int = 0
    ) -> SystemStatus:
        """Update status for a single system"""
        
        status_key = f"{client_id}_{system_name}"
        
        status = SystemStatus(
            client_id=client_id,
            system_name=system_name,
            online=online,
            last_seen=datetime.now(timezone.utc).isoformat(),
            health_score=health_score,
            health_status=self._score_to_status(health_score),
            cpu_usage=cpu_usage,
            memory_usage=memory_usage,
            disk_usage=disk_usage,
            active_issues=active_issues,
            pending_actions=pending_actions
        )
        
        self.system_statuses[status_key] = status
        
        # Check if alerts should be generated
        self._check_and_create_alerts(status)
        
        return status

    def get_dashboard_overview(self, license_key: str) -> DashboardMetrics:
        """Get overall dashboard metrics"""
        
        statuses = list(self.system_statuses.values())
        
        online_count = sum(1 for s in statuses if s.online)
        offline_count = sum(1 for s in statuses if not s.online)
        issues_count = sum(1 for s in statuses if s.active_issues > 0)
        
        health_scores = [s.health_score for s in statuses if s.health_score > 0]
        avg_health = sum(health_scores) / len(health_scores) if health_scores else 0
        
        # Count current alerts
        active_alerts = [a for a in self.alerts.values() if not a.dismissed]
        critical_alerts = sum(1 for a in active_alerts if a.level == AlertLevel.CRITICAL)
        warning_alerts = sum(1 for a in active_alerts if a.level == AlertLevel.WARNING)
        
        return DashboardMetrics(
            total_monitored_systems=len(statuses),
            online_systems=online_count,
            offline_systems=offline_count,
            systems_with_issues=issues_count,
            average_health_score=avg_health,
            critical_alerts=critical_alerts,
            warning_alerts=warning_alerts,
            last_update=datetime.now(timezone.utc).isoformat(),
            active_schedules=0,  # Would query from schedule manager
            pending_batch_operations=0  # Would query from batch operations manager
        )

    def create_alert(
        self,
        level: AlertLevel,
        title: str,
        description: str,
        affected_client_id: str,
        affected_systems: Optional[List[str]] = None,
        recommended_action: str = ""
    ) -> Alert:
        """Create a new dashboard alert"""
        
        import uuid
        alert_id = f"alert_{uuid.uuid4().hex[:12]}"
        
        alert = Alert(
            alert_id=alert_id,
            timestamp=datetime.now(timezone.utc).isoformat(),
            level=level,
            title=title,
            description=description,
            affected_client_id=affected_client_id,
            affected_systems=affected_systems or [],
            recommended_action=recommended_action,
            dismissed=False
        )
        
        self.alerts[alert_id] = alert
        self.alert_history.append(alert)
        
        return alert

    def dismiss_alert(self, alert_id: str) -> bool:
        """Dismiss/acknowledge an alert"""
        
        if alert_id not in self.alerts:
            return False
        
        self.alerts[alert_id].dismissed = True
        return True

    def get_active_alerts(self, level_filter: Optional[AlertLevel] = None) -> List[Alert]:
        """Get active (non-dismissed) alerts"""
        
        active = [a for a in self.alerts.values() if not a.dismissed]
        
        if level_filter:
            active = [a for a in active if a.level == level_filter]
        
        return sorted(active, key=lambda x: x.timestamp, reverse=True)

    def get_system_quick_stats(self, client_id: str) -> Dict[str, Any]:
        """Get quick stats for systems from a specific client"""
        
        systems = [
            s for s in self.system_statuses.values()
            if s.client_id == client_id
        ]
        
        if not systems:
            return {"error": "No systems found"}
        
        online = sum(1 for s in systems if s.online)
        with_issues = sum(1 for s in systems if s.active_issues > 0)
        
        health_scores = [s.health_score for s in systems if s.health_score > 0]
        avg_health = sum(health_scores) / len(health_scores) if health_scores else 0
        
        avg_cpu = sum(s.cpu_usage for s in systems) / len(systems) if systems else 0
        avg_memory = sum(s.memory_usage for s in systems) / len(systems) if systems else 0
        max_disk = max(s.disk_usage for s in systems) if systems else 0
        
        return {
            "total_systems": len(systems),
            "online": online,
            "offline": len(systems) - online,
            "systems_with_issues": with_issues,
            "average_health_score": avg_health,
            "average_cpu_usage": avg_cpu,
            "average_memory_usage": avg_memory,
            "max_disk_usage": max_disk
        }

    def get_trending_issues(self, hours: int = 24) -> List[Dict]:
        """Get trending issues from past N hours"""
        
        cutoff_time = datetime.now(timezone.utc) - timedelta(hours=hours)
        
        recent_alerts = [
            a for a in self.alert_history
            if datetime.fromisoformat(a.timestamp) > cutoff_time
        ]
        
        # Group by title to find trends
        issues = {}
        for alert in recent_alerts:
            if alert.title not in issues:
                issues[alert.title] = {
                    "count": 0,
                    "level": alert.level.value,
                    "affected_systems": set(),
                    "description": alert.description
                }
            issues[alert.title]["count"] += 1
            issues[alert.title]["affected_systems"].update(alert.affected_systems)
        
        # Convert to list and sort by count
        trending = [
            {
                "issue": title,
                "count": data["count"],
                "level": data["level"],
                "affected_systems": list(data["affected_systems"]),
                "description": data["description"]
            }
            for title, data in issues.items()
        ]
        
        return sorted(trending, key=lambda x: x["count"], reverse=True)

    def get_health_distribution(self) -> Dict[str, int]:
        """Get distribution of system health statuses"""
        
        distribution = {
            "excellent": 0,
            "good": 0,
            "fair": 0,
            "poor": 0
        }
        
        for status in self.system_statuses.values():
            distribution[status.health_status] += 1
        
        return distribution

    def _check_and_create_alerts(self, status: SystemStatus):
        """Automatically create alerts based on system status"""
        
        # Check for critical issues
        if status.health_score < 50:
            self.create_alert(
                level=AlertLevel.CRITICAL,
                title=f"Critical Health: {status.system_name}",
                description=f"System health score dropped to {status.health_score:.0f}%",
                affected_client_id=status.client_id,
                affected_systems=[status.system_name],
                recommended_action="Run diagnostics and repair immediately"
            )
        
        # Check for offline systems
        if not status.online:
            self.create_alert(
                level=AlertLevel.WARNING,
                title=f"System Offline: {status.system_name}",
                description=f"{status.system_name} is not responding",
                affected_client_id=status.client_id,
                affected_systems=[status.system_name],
                recommended_action="Check network connectivity"
            )
        
        # Check for high resource usage
        if status.cpu_usage > 90:
            self.create_alert(
                level=AlertLevel.WARNING,
                title=f"High CPU Usage: {status.system_name}",
                description=f"CPU usage is {status.cpu_usage:.0f}%",
                affected_client_id=status.client_id,
                affected_systems=[status.system_name],
                recommended_action="Check running processes and optimize"
            )
        
        if status.memory_usage > 90:
            self.create_alert(
                level=AlertLevel.WARNING,
                title=f"High Memory Usage: {status.system_name}",
                description=f"Memory usage is {status.memory_usage:.0f}%",
                affected_client_id=status.client_id,
                affected_systems=[status.system_name],
                recommended_action="Free up memory or add RAM"
            )

    def _score_to_status(self, score: float) -> str:
        """Convert score to status text"""
        
        if score >= 90:
            return "excellent"
        elif score >= 75:
            return "good"
        elif score >= 60:
            return "fair"
        else:
            return "poor"

    def export_dashboard_data(self) -> Dict[str, Any]:
        """Export all dashboard data for backup or external use"""
        
        overview = self.get_dashboard_overview("")
        
        # Convert objects to dicts
        systems_data = [asdict(s) for s in self.system_statuses.values()]
        
        alerts_data = [
            {
                "alert_id": a.alert_id,
                "timestamp": a.timestamp,
                "level": a.level.value,
                "title": a.title,
                "description": a.description,
                "dismissed": a.dismissed
            }
            for a in self.alerts.values()
        ]
        
        return {
            "exported_at": datetime.now(timezone.utc).isoformat(),
            "overview": asdict(overview),
            "systems": systems_data,
            "alerts": alerts_data,
            "health_distribution": self.get_health_distribution()
        }
