"""
SLA Tracker and Alerting
Tracks and alerts on Service Level Agreement compliance
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional
from datetime import datetime, timedelta

@dataclass
class SLAPolicy:
    """Service Level Agreement policy"""
    policy_id: str
    name: str
    description: str
    
    # Uptime SLA
    uptime_target_percent: float  # 99.5, 99.9, etc.
    uptime_measurement_window: str  # daily, monthly, yearly
    
    # Response SLA
    response_time_target_minutes: Optional[int] = None
    response_time_measurement: str = "p95"  # p50, p95, p99
    
    # Resolution SLA
    resolution_time_target_hours: Optional[int] = None
    resolution_priority: str = "high"  # critical, high, medium, low
    
    # Alerts
    alert_when_at_risk_percent: float = 95.0  # Alert if at 95% of target
    enabled: bool = True

@dataclass
class SLAStatus:
    """Current SLA compliance status"""
    policy_id: str
    system_id: str
    
    # Uptime metrics
    uptime_percent: float
    uptime_status: str  # compliant, at_risk, violated
    downtime_minutes: int
    downtime_events: List[str] = field(default_factory=list)
    
    # Response metrics
    response_time_avg_ms: Optional[float] = None
    response_time_status: Optional[str] = None
    
    # Resolution metrics
    resolution_time_avg_hours: Optional[float] = None
    resolution_time_status: Optional[str] = None
    
    # Overall
    overall_status: str = "compliant"  # compliant, at_risk, violated
    last_updated: str = field(default_factory=lambda: datetime.now().isoformat())

class SLATracker:
    """Track and manage SLA compliance"""
    
    def __init__(self):
        self.policies: Dict[str, SLAPolicy] = {}
        self.status_history: Dict[str, List[SLAStatus]] = {}  # By system_id
        self.downtime_events: List[Dict] = []
    
    def create_policy(self, policy_data: Dict) -> SLAPolicy:
        """Create new SLA policy"""
        
        policy = SLAPolicy(
            policy_id=f"sla_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            name=policy_data["name"],
            description=policy_data.get("description", ""),
            uptime_target_percent=policy_data.get("uptime_percent", 99.5),
            uptime_measurement_window=policy_data.get("window", "monthly"),
            response_time_target_minutes=policy_data.get("response_minutes"),
            resolution_time_target_hours=policy_data.get("resolution_hours"),
            alert_when_at_risk_percent=policy_data.get("alert_percent", 95.0)
        )
        
        self.policies[policy.policy_id] = policy
        return policy
    
    def record_downtime_event(self, 
                             system_id: str,
                             start_time: str,
                             end_time: str,
                             duration_minutes: int,
                             severity: str = "high",
                             root_cause: str = ""):
        """Record a downtime event"""
        
        event = {
            "system_id": system_id,
            "start_time": start_time,
            "end_time": end_time,
            "duration_minutes": duration_minutes,
            "severity": severity,
            "root_cause": root_cause,
            "recorded_at": datetime.now().isoformat()
        }
        
        self.downtime_events.append(event)
    
    def calculate_sla_status(self,
                            system_id: str,
                            policy: SLAPolicy,
                            current_uptime_percent: float,
                            response_times_ms: Optional[List[float]] = None,
                            resolution_times_hours: Optional[List[float]] = None) -> SLAStatus:
        """Calculate current SLA compliance status"""
        
        # Calculate uptime status
        uptime_violation = current_uptime_percent < policy.uptime_target_percent
        uptime_at_risk = current_uptime_percent < (policy.uptime_target_percent * (policy.alert_when_at_risk_percent / 100))
        
        uptime_status = "violated" if uptime_violation else "at_risk" if uptime_at_risk else "compliant"
        
        downtime_minutes = int((100 - current_uptime_percent) * 525.6)  # Minutes in month
        
        # Calculate response time status
        response_status = "compliant"
        response_avg = None
        if response_times_ms and policy.response_time_target_minutes:
            response_avg = sum(response_times_ms) / len(response_times_ms)
            target_ms = policy.response_time_target_minutes * 60 * 1000
            response_status = "violated" if response_avg > target_ms else "compliant"
        
        # Calculate resolution time status
        resolution_status = "compliant"
        resolution_avg = None
        if resolution_times_hours and policy.resolution_time_target_hours:
            resolution_avg = sum(resolution_times_hours) / len(resolution_times_hours)
            resolution_status = "violated" if resolution_avg > policy.resolution_time_target_hours else "compliant"
        
        # Overall status
        overall = "violated" if any([
            uptime_status == "violated",
            response_status == "violated",
            resolution_status == "violated"
        ]) else "at_risk" if any([
            uptime_status == "at_risk",
            response_status == "at_risk",
            resolution_status == "at_risk"
        ]) else "compliant"
        
        status = SLAStatus(
            policy_id=policy.policy_id,
            system_id=system_id,
            uptime_percent=current_uptime_percent,
            uptime_status=uptime_status,
            downtime_minutes=downtime_minutes,
            response_time_avg_ms=response_avg,
            response_time_status=response_status,
            resolution_time_avg_hours=resolution_avg,
            resolution_time_status=resolution_status,
            overall_status=overall
        )
        
        # Track history
        if system_id not in self.status_history:
            self.status_history[system_id] = []
        
        self.status_history[system_id].append(status)
        
        return status
    
    def get_sla_report(self, 
                      system_id: str,
                      policy_id: str,
                      period_days: int = 30) -> Dict:
        """Generate SLA compliance report"""
        
        if policy_id not in self.policies:
            return {"error": "Policy not found"}
        
        policy = self.policies[policy_id]
        
        # Get relevant downtime events
        cutoff_date = datetime.now() - timedelta(days=period_days)
        relevant_events = [
            e for e in self.downtime_events
            if e["system_id"] == system_id and 
            datetime.fromisoformat(e["recorded_at"]) > cutoff_date
        ]
        
        # Calculate metrics
        total_downtime = sum(e["duration_minutes"] for e in relevant_events)
        total_minutes = period_days * 24 * 60
        uptime_percent = ((total_minutes - total_downtime) / total_minutes * 100) if total_minutes > 0 else 100
        
        return {
            "system_id": system_id,
            "policy_name": policy.name,
            "period_days": period_days,
            "uptime_target": policy.uptime_target_percent,
            "uptime_actual": uptime_percent,
            "sla_status": "COMPLIANT" if uptime_percent >= policy.uptime_target_percent else "VIOLATED",
            "downtime_events": len(relevant_events),
            "total_downtime_minutes": total_downtime,
            "downtime_per_event_avg": total_downtime / len(relevant_events) if relevant_events else 0,
            "events": relevant_events
        }
    
    def get_upcoming_sla_risk(self, 
                            system_id: str,
                            policy_id: str) -> Optional[Dict]:
        """Check if SLA will be violated if additional downtime occurs"""
        
        if policy_id not in self.policies:
            return None
        
        policy = self.policies[policy_id]
        
        # Get recent status
        if system_id not in self.status_history or not self.status_history[system_id]:
            return None
        
        latest_status = self.status_history[system_id][-1]
        
        if latest_status.uptime_status != "at_risk":
            return None
        
        # Calculate how much more downtime before violation
        allowed_downtime = 60 * 24 * 30 * (100 - policy.uptime_target_percent) / 100
        remaining_budget = allowed_downtime - latest_status.downtime_minutes
        
        return {
            "system_id": system_id,
            "risk_level": "HIGH" if remaining_budget < 10 else "MEDIUM",
            "remaining_downtime_budget_minutes": max(0, remaining_budget),
            "recommendation": f"Avoid any additional downtime - only {remaining_budget:.0f} minutes remaining before SLA violation"
        }
