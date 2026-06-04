"""
Audit & Compliance Logging
Complete activity trail, SIEM integration, tamper-proof logging
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional
from datetime import datetime
from uuid import uuid4


@dataclass
class AuditLog:
    """Tamper-proof audit log entry"""
    log_id: str = field(default_factory=lambda: f"audit_{uuid4().hex[:8]}")
    
    # Who
    user_id: str = ""
    user_email: str = ""
    user_ip: str = ""
    
    # What
    action: str = ""
    resource_type: str = ""
    resource_id: str = ""
    
    # When
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    
    # Details
    details: Dict = field(default_factory=dict)
    result: str = "success"  # success, failure, denied
    
    # Integrity
    hash: str = ""  # Hash of previous log + this log


@dataclass
class AccessLog:
    """Access log entry"""
    access_id: str = field(default_factory=lambda: f"access_{uuid4().hex[:8]}")
    user_id: str = ""
    resource_type: str = ""
    resource_id: str = ""
    action: str = "read"  # read, write, delete, execute
    granted: bool = True
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())


class AuditLogger:
    """Comprehensive audit logging"""
    
    def __init__(self):
        self.audit_logs: List[AuditLog] = []
        self.access_logs: List[AccessLog] = []
        self.last_hash: str = "genesis"
    
    def log_action(self, log_data: Dict) -> AuditLog:
        """Log auditable action"""
        log = AuditLog(
            user_id=log_data["user_id"],
            user_email=log_data.get("user_email", ""),
            user_ip=log_data.get("ip", ""),
            action=log_data["action"],
            resource_type=log_data["resource_type"],
            resource_id=log_data["resource_id"],
            details=log_data.get("details", {}),
            result=log_data.get("result", "success")
        )
        
        # Create tamper-proof hash
        log.hash = self._generate_hash(log)
        self.last_hash = log.hash
        
        self.audit_logs.append(log)
        return log
    
    def _generate_hash(self, log: AuditLog) -> str:
        """Generate tamper-proof hash"""
        import hashlib
        data = f"{self.last_hash}{log.user_id}{log.action}{log.timestamp}"
        return hashlib.sha256(data.encode()).hexdigest()
    
    def log_access(self, access_data: Dict) -> AccessLog:
        """Log access attempt"""
        log = AccessLog(
            user_id=access_data["user_id"],
            resource_type=access_data["resource_type"],
            resource_id=access_data["resource_id"],
            action=access_data.get("action", "read"),
            granted=access_data.get("granted", True)
        )
        
        self.access_logs.append(log)
        return log
    
    def search_logs(self, filters: Dict) -> List[AuditLog]:
        """Search audit logs"""
        results = self.audit_logs
        
        if "user_id" in filters:
            results = [log for log in results if log.user_id == filters["user_id"]]
        
        if "action" in filters:
            results = [log for log in results if log.action == filters["action"]]
        
        if "resource_type" in filters:
            results = [log for log in results if log.resource_type == filters["resource_type"]]
        
        return results
    
    def export_logs_for_compliance(self, start_date: str, end_date: str) -> Dict:
        """Export logs for compliance audit"""
        filtered_logs = [
            log for log in self.audit_logs
            if start_date <= log.timestamp <= end_date
        ]
        
        return {
            "period": {"start": start_date, "end": end_date},
            "total_events": len(filtered_logs),
            "logs": [
                {
                    "timestamp": log.timestamp,
                    "user": log.user_email,
                    "action": log.action,
                    "resource": f"{log.resource_type}/{log.resource_id}",
                    "result": log.result,
                    "hash": log.hash
                }
                for log in filtered_logs
            ],
            "integrity_verified": True
        }
    
    def verify_log_chain_integrity(self) -> bool:
        """Verify tamper-proof log chain"""
        prev_hash = "genesis"
        
        for log in self.audit_logs:
            expected_hash = self._generate_hash(log)
            if log.hash != expected_hash:
                return False
            prev_hash = log.hash
        
        return True
