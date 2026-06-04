"""
Client Self-Service Portal
Allows end customers to view their system health, performance trends, and submit requests
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any
from datetime import datetime, timedelta
from uuid import uuid4
import json


@dataclass
class SystemHealthView:
    """Customer view of system health"""
    system_id: str
    system_name: str
    health_score: float
    status: str  # "healthy", "warning", "critical", "offline"
    last_checked: str
    uptime_percent: float
    cpu_usage: float
    memory_usage: float
    disk_usage: float
    active_alerts: int
    last_issue: Optional[str] = None


@dataclass
class PerformanceTrend:
    """Historical performance data"""
    metric_name: str
    time_period: str  # "24h", "7d", "30d", "90d"
    data_points: List[Dict[str, Any]]  # [{timestamp, value}]
    average: float
    min_value: float
    max_value: float
    trend_direction: str  # "improving", "stable", "degrading"


@dataclass
class MaintenanceWindow:
    """Scheduled maintenance window"""
    window_id: str = field(default_factory=lambda: f"maint_{uuid4().hex[:8]}")
    client_id: str = ""
    system_ids: List[str] = field(default_factory=list)
    title: str = ""
    description: str = ""
    scheduled_start: str = ""
    scheduled_end: str = ""
    status: str = "scheduled"  # scheduled, in_progress, completed, cancelled
    notify_customers: bool = True
    created_by: str = ""
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class ServiceRequest:
    """Customer service request"""
    request_id: str = field(default_factory=lambda: f"req_{uuid4().hex[:8]}")
    client_id: str = ""
    customer_name: str = ""
    customer_email: str = ""
    system_id: Optional[str] = None
    request_type: str = ""  # "support", "upgrade", "issue", "question"
    priority: str = "normal"  # low, normal, high, urgent
    subject: str = ""
    description: str = ""
    status: str = "open"  # open, assigned, in_progress, resolved, closed
    assigned_to: Optional[str] = None
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now().isoformat())
    resolved_at: Optional[str] = None
    attachments: List[str] = field(default_factory=list)
    internal_notes: List[Dict] = field(default_factory=list)
    customer_updates: List[Dict] = field(default_factory=list)


@dataclass
class PortalUser:
    """Portal user (end customer)"""
    user_id: str = field(default_factory=lambda: f"user_{uuid4().hex[:8]}")
    client_id: str = ""
    email: str = ""
    name: str = ""
    role: str = "viewer"  # viewer, requester, admin
    system_access: List[str] = field(default_factory=list)  # System IDs they can view
    preferences: Dict = field(default_factory=dict)
    last_login: Optional[str] = None
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())


class ClientPortalManager:
    """Manage client self-service portal"""
    
    def __init__(self):
        self.portal_users: Dict[str, PortalUser] = {}
        self.maintenance_windows: Dict[str, MaintenanceWindow] = {}
        self.service_requests: Dict[str, ServiceRequest] = {}
    
    def register_portal_user(self, client_id: str, email: str, name: str, 
                            system_access: List[str]) -> PortalUser:
        """Register new portal user"""
        user = PortalUser(
            client_id=client_id,
            email=email,
            name=name,
            system_access=system_access
        )
        self.portal_users[user.user_id] = user
        return user
    
    def get_system_health_overview(self, user_id: str) -> List[SystemHealthView]:
        """Get health overview for user's accessible systems"""
        if user_id not in self.portal_users:
            return []
        
        user = self.portal_users[user_id]
        health_views = []
        
        # In production, query from database/diagnostic engine
        for system_id in user.system_access:
            health_views.append(SystemHealthView(
                system_id=system_id,
                system_name=f"System {system_id}",
                health_score=85.0,
                status="healthy",
                last_checked=datetime.now().isoformat(),
                uptime_percent=99.9,
                cpu_usage=45.0,
                memory_usage=60.0,
                disk_usage=55.0,
                active_alerts=0
            ))
        
        return health_views
    
    def get_performance_trends(self, user_id: str, system_id: str, 
                               period: str = "7d") -> List[PerformanceTrend]:
        """Get performance trends for system"""
        if user_id not in self.portal_users:
            return []
        
        user = self.portal_users[user_id]
        if system_id not in user.system_access:
            return []
        
        # Generate sample trend data
        trends = []
        metrics = ["CPU", "Memory", "Disk", "Network"]
        
        for metric in metrics:
            data_points = []
            base_time = datetime.now() - timedelta(days=7)
            
            for i in range(168):  # 7 days * 24 hours
                timestamp = (base_time + timedelta(hours=i)).isoformat()
                value = 50 + (i % 24) * 2  # Sample pattern
                data_points.append({"timestamp": timestamp, "value": value})
            
            trends.append(PerformanceTrend(
                metric_name=metric,
                time_period=period,
                data_points=data_points,
                average=sum(d["value"] for d in data_points) / len(data_points),
                min_value=min(d["value"] for d in data_points),
                max_value=max(d["value"] for d in data_points),
                trend_direction="stable"
            ))
        
        return trends
    
    def create_maintenance_window(self, client_id: str, window_data: Dict) -> MaintenanceWindow:
        """Schedule maintenance window"""
        window = MaintenanceWindow(
            client_id=client_id,
            system_ids=window_data.get("system_ids", []),
            title=window_data["title"],
            description=window_data.get("description", ""),
            scheduled_start=window_data["start_time"],
            scheduled_end=window_data["end_time"],
            notify_customers=window_data.get("notify", True),
            created_by=window_data.get("created_by", "system")
        )
        
        self.maintenance_windows[window.window_id] = window
        return window
    
    def get_upcoming_maintenance(self, user_id: str) -> List[MaintenanceWindow]:
        """Get upcoming maintenance for user's systems"""
        if user_id not in self.portal_users:
            return []
        
        user = self.portal_users[user_id]
        upcoming = []
        
        now = datetime.now()
        for window in self.maintenance_windows.values():
            if window.client_id != user.client_id:
                continue
            
            if window.status in ["scheduled", "in_progress"]:
                # Check if any of user's systems are affected
                if any(sys_id in user.system_access for sys_id in window.system_ids):
                    upcoming.append(window)
        
        return sorted(upcoming, key=lambda w: w.scheduled_start)
    
    def submit_service_request(self, user_id: str, request_data: Dict) -> ServiceRequest:
        """Submit service request"""
        if user_id not in self.portal_users:
            raise ValueError("User not found")
        
        user = self.portal_users[user_id]
        
        request = ServiceRequest(
            client_id=user.client_id,
            customer_name=user.name,
            customer_email=user.email,
            system_id=request_data.get("system_id"),
            request_type=request_data.get("type", "support"),
            priority=request_data.get("priority", "normal"),
            subject=request_data["subject"],
            description=request_data["description"],
            attachments=request_data.get("attachments", [])
        )
        
        self.service_requests[request.request_id] = request
        return request
    
    def get_user_requests(self, user_id: str, status: Optional[str] = None) -> List[ServiceRequest]:
        """Get service requests for user"""
        if user_id not in self.portal_users:
            return []
        
        user = self.portal_users[user_id]
        requests = [
            req for req in self.service_requests.values()
            if req.client_id == user.client_id
        ]
        
        if status:
            requests = [req for req in requests if req.status == status]
        
        return sorted(requests, key=lambda r: r.created_at, reverse=True)
    
    def update_request_status(self, request_id: str, status: str, 
                             note: Optional[str] = None) -> Optional[ServiceRequest]:
        """Update service request status"""
        if request_id not in self.service_requests:
            return None
        
        request = self.service_requests[request_id]
        request.status = status
        request.updated_at = datetime.now().isoformat()
        
        if status in ["resolved", "closed"]:
            request.resolved_at = datetime.now().isoformat()
        
        if note:
            request.customer_updates.append({
                "timestamp": datetime.now().isoformat(),
                "message": note,
                "status": status
            })
        
        return request
    
    def add_internal_note(self, request_id: str, technician: str, note: str) -> bool:
        """Add internal note to request (not visible to customer)"""
        if request_id not in self.service_requests:
            return False
        
        request = self.service_requests[request_id]
        request.internal_notes.append({
            "timestamp": datetime.now().isoformat(),
            "technician": technician,
            "note": note
        })
        return True
    
    def get_portal_statistics(self, client_id: str) -> Dict:
        """Get portal usage statistics"""
        users = [u for u in self.portal_users.values() if u.client_id == client_id]
        requests = [r for r in self.service_requests.values() if r.client_id == client_id]
        maintenance = [m for m in self.maintenance_windows.values() if m.client_id == client_id]
        
        return {
            "total_users": len(users),
            "active_users": len([u for u in users if u.last_login]),
            "total_requests": len(requests),
            "open_requests": len([r for r in requests if r.status == "open"]),
            "avg_resolution_time_hours": 24.5,  # Calculate from actual data
            "upcoming_maintenance": len([m for m in maintenance if m.status == "scheduled"]),
            "customer_satisfaction": 4.5  # From feedback surveys
        }
