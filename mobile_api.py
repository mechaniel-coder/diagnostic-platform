"""
Mobile Technician App Backend
Field technician access to diagnostics with offline support and push notifications
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any
from datetime import datetime, timedelta
from uuid import uuid4
import json


@dataclass
class MobileTechnician:
    """Mobile app user (field technician)"""
    tech_id: str = field(default_factory=lambda: f"tech_{uuid4().hex[:8]}")
    name: str = ""
    email: str = ""
    phone: str = ""
    role: str = "technician"  # technician, senior_tech, manager
    device_tokens: List[str] = field(default_factory=list)  # For push notifications
    assigned_clients: List[str] = field(default_factory=list)
    certifications: List[str] = field(default_factory=list)
    location: Optional[Dict] = None  # {lat, lng, last_update}
    active: bool = True
    offline_cache_enabled: bool = True
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class QuickHealthCheck:
    """Quick on-site health check result"""
    check_id: str = field(default_factory=lambda: f"qhc_{uuid4().hex[:8]}")
    system_id: str = ""
    technician_id: str = ""
    check_type: str = "quick"  # quick, detailed, emergency
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    
    # Quick metrics
    cpu_ok: bool = True
    memory_ok: bool = True
    disk_ok: bool = True
    network_ok: bool = True
    overall_status: str = "healthy"  # healthy, warning, critical
    
    # Details
    notes: str = ""
    issues_found: List[str] = field(default_factory=list)
    photos: List[str] = field(default_factory=list)  # Photo URLs
    location: Optional[Dict] = None
    duration_seconds: int = 0


@dataclass
class PushNotification:
    """Push notification for mobile app"""
    notification_id: str = field(default_factory=lambda: f"notif_{uuid4().hex[:8]}")
    recipient_ids: List[str] = field(default_factory=list)  # Technician IDs
    priority: str = "normal"  # low, normal, high, critical
    title: str = ""
    message: str = ""
    alert_type: str = "info"  # info, warning, critical, task
    data: Dict = field(default_factory=dict)  # Additional payload
    action_url: Optional[str] = None  # Deep link
    sent_at: str = field(default_factory=lambda: datetime.now().isoformat())
    delivered: List[str] = field(default_factory=list)  # Tech IDs who received it
    read: List[str] = field(default_factory=list)  # Tech IDs who read it


@dataclass
class SystemQRCode:
    """QR code for system identification"""
    qr_id: str = field(default_factory=lambda: f"qr_{uuid4().hex[:8]}")
    system_id: str = ""
    client_id: str = ""
    qr_data: str = ""  # Encoded data string
    generated_at: str = field(default_factory=lambda: datetime.now().isoformat())
    last_scanned: Optional[str] = None
    scan_count: int = 0


@dataclass
class OfflineData:
    """Offline data package for technician"""
    package_id: str = field(default_factory=lambda: f"offline_{uuid4().hex[:8]}")
    technician_id: str = ""
    client_ids: List[str] = field(default_factory=list)
    
    # Cached data
    systems: List[Dict] = field(default_factory=list)
    diagnostics: List[Dict] = field(default_factory=list)
    runbooks: List[Dict] = field(default_factory=list)
    contact_info: List[Dict] = field(default_factory=list)
    
    generated_at: str = field(default_factory=lambda: datetime.now().isoformat())
    expires_at: str = ""
    size_mb: float = 0.0


class MobileAPIManager:
    """Manage mobile app functionality"""
    
    def __init__(self):
        self.technicians: Dict[str, MobileTechnician] = {}
        self.health_checks: Dict[str, QuickHealthCheck] = {}
        self.notifications: Dict[str, PushNotification] = {}
        self.qr_codes: Dict[str, SystemQRCode] = {}
        self.offline_packages: Dict[str, OfflineData] = {}
    
    def register_technician(self, tech_data: Dict) -> MobileTechnician:
        """Register mobile technician"""
        tech = MobileTechnician(
            name=tech_data["name"],
            email=tech_data["email"],
            phone=tech_data.get("phone", ""),
            role=tech_data.get("role", "technician"),
            assigned_clients=tech_data.get("clients", []),
            certifications=tech_data.get("certifications", [])
        )
        
        self.technicians[tech.tech_id] = tech
        return tech
    
    def register_device_token(self, tech_id: str, device_token: str) -> bool:
        """Register device for push notifications"""
        if tech_id not in self.technicians:
            return False
        
        tech = self.technicians[tech_id]
        if device_token not in tech.device_tokens:
            tech.device_tokens.append(device_token)
        
        return True
    
    def perform_quick_check(self, tech_id: str, system_id: str, 
                           check_data: Dict) -> QuickHealthCheck:
        """Record quick health check"""
        check = QuickHealthCheck(
            system_id=system_id,
            technician_id=tech_id,
            check_type=check_data.get("type", "quick"),
            cpu_ok=check_data.get("cpu_ok", True),
            memory_ok=check_data.get("memory_ok", True),
            disk_ok=check_data.get("disk_ok", True),
            network_ok=check_data.get("network_ok", True),
            notes=check_data.get("notes", ""),
            issues_found=check_data.get("issues", []),
            photos=check_data.get("photos", []),
            location=check_data.get("location"),
            duration_seconds=check_data.get("duration", 0)
        )
        
        # Determine overall status
        if not all([check.cpu_ok, check.memory_ok, check.disk_ok, check.network_ok]):
            check.overall_status = "warning" if len(check.issues_found) < 3 else "critical"
        
        self.health_checks[check.check_id] = check
        return check
    
    def get_technician_tasks(self, tech_id: str) -> List[Dict]:
        """Get pending tasks for technician"""
        if tech_id not in self.technicians:
            return []
        
        tech = self.technicians[tech_id]
        
        # In production, query from task/ticket system
        tasks = [
            {
                "task_id": "task_001",
                "client_name": "Acme Corp",
                "system_name": "Server-01",
                "priority": "high",
                "type": "scheduled_maintenance",
                "description": "Monthly server maintenance",
                "due_date": (datetime.now() + timedelta(hours=4)).isoformat(),
                "estimated_duration": 120,
                "location": {"lat": 40.7128, "lng": -74.0060}
            }
        ]
        
        return tasks
    
    def send_push_notification(self, recipient_ids: List[str], 
                               notification_data: Dict) -> PushNotification:
        """Send push notification to technicians"""
        notification = PushNotification(
            recipient_ids=recipient_ids,
            priority=notification_data.get("priority", "normal"),
            title=notification_data["title"],
            message=notification_data["message"],
            alert_type=notification_data.get("type", "info"),
            data=notification_data.get("data", {}),
            action_url=notification_data.get("action_url")
        )
        
        self.notifications[notification.notification_id] = notification
        
        # In production, send via FCM/APNS
        for tech_id in recipient_ids:
            if tech_id in self.technicians:
                tech = self.technicians[tech_id]
                # Send to each device token
                notification.delivered.extend([tech_id])
        
        return notification
    
    def send_critical_alert(self, system_id: str, alert_message: str) -> PushNotification:
        """Send critical alert to all available technicians"""
        # Find technicians who can handle this system
        available_techs = [
            tech.tech_id for tech in self.technicians.values()
            if tech.active
        ]
        
        return self.send_push_notification(
            available_techs,
            {
                "priority": "critical",
                "title": "🚨 Critical Alert",
                "message": alert_message,
                "type": "critical",
                "data": {"system_id": system_id},
                "action_url": f"/mobile/system/{system_id}"
            }
        )
    
    def generate_system_qr_code(self, system_id: str, client_id: str) -> SystemQRCode:
        """Generate QR code for system"""
        # Encode system data
        qr_data = json.dumps({
            "system_id": system_id,
            "client_id": client_id,
            "type": "diagnostic_system",
            "generated": datetime.now().isoformat()
        })
        
        qr_code = SystemQRCode(
            system_id=system_id,
            client_id=client_id,
            qr_data=qr_data
        )
        
        self.qr_codes[qr_code.qr_id] = qr_code
        return qr_code
    
    def scan_qr_code(self, qr_data: str, tech_id: str) -> Optional[Dict]:
        """Process QR code scan"""
        try:
            data = json.loads(qr_data)
            system_id = data.get("system_id")
            
            # Find and update QR code
            for qr in self.qr_codes.values():
                if qr.qr_data == qr_data:
                    qr.last_scanned = datetime.now().isoformat()
                    qr.scan_count += 1
                    break
            
            # Return system info
            return {
                "system_id": system_id,
                "client_id": data.get("client_id"),
                "system_info": {
                    "name": f"System {system_id}",
                    "status": "online",
                    "health": 85.0
                }
            }
        except Exception as e:
            return None
    
    def create_offline_package(self, tech_id: str) -> OfflineData:
        """Create offline data package for technician"""
        if tech_id not in self.technicians:
            raise ValueError("Technician not found")
        
        tech = self.technicians[tech_id]
        
        # Gather data for assigned clients
        systems_data = []
        diagnostics_data = []
        
        for client_id in tech.assigned_clients:
            # In production, query actual data
            systems_data.append({
                "system_id": f"sys_{client_id}_001",
                "name": f"Client {client_id} System",
                "status": "online"
            })
        
        package = OfflineData(
            technician_id=tech_id,
            client_ids=tech.assigned_clients,
            systems=systems_data,
            diagnostics=diagnostics_data,
            expires_at=(datetime.now() + timedelta(days=7)).isoformat(),
            size_mb=5.2
        )
        
        self.offline_packages[package.package_id] = package
        return package
    
    def sync_offline_data(self, tech_id: str, offline_checks: List[Dict]) -> Dict:
        """Sync offline data when technician comes online"""
        synced_count = 0
        failed = []
        
        for check_data in offline_checks:
            try:
                self.perform_quick_check(
                    tech_id,
                    check_data["system_id"],
                    check_data
                )
                synced_count += 1
            except Exception as e:
                failed.append({"check": check_data, "error": str(e)})
        
        return {
            "synced": synced_count,
            "failed": len(failed),
            "errors": failed
        }
    
    def get_technician_performance(self, tech_id: str) -> Dict:
        """Get technician performance metrics"""
        if tech_id not in self.technicians:
            return {}
        
        checks = [c for c in self.health_checks.values() if c.technician_id == tech_id]
        
        return {
            "total_checks": len(checks),
            "checks_today": len([c for c in checks if c.timestamp.startswith(datetime.now().strftime("%Y-%m-%d"))]),
            "avg_check_duration": sum(c.duration_seconds for c in checks) / len(checks) if checks else 0,
            "issues_found": sum(len(c.issues_found) for c in checks),
            "systems_healthy": len([c for c in checks if c.overall_status == "healthy"]),
            "response_time_avg": 15.5  # Minutes
        }
    
    def update_technician_location(self, tech_id: str, latitude: float, longitude: float) -> bool:
        """Update technician location"""
        if tech_id not in self.technicians:
            return False
        
        self.technicians[tech_id].location = {
            "lat": latitude,
            "lng": longitude,
            "last_update": datetime.now().isoformat()
        }
        return True
    
    def find_nearest_technician(self, latitude: float, longitude: float) -> Optional[MobileTechnician]:
        """Find nearest available technician"""
        # Simple implementation - in production use geospatial queries
        available = [
            tech for tech in self.technicians.values()
            if tech.active and tech.location
        ]
        
        if not available:
            return None
        
        # Return first available (simplified)
        return available[0]
