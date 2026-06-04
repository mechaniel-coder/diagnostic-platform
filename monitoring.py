"""
Monitoring & Observability
Metrics, logging, health checks, alerting
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional
from datetime import datetime
from collections import defaultdict


@dataclass
class Metric:
    """Application metric"""
    name: str = ""
    value: float = 0.0
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    tags: Dict[str, str] = field(default_factory=dict)


@dataclass
class HealthCheck:
    """Service health status"""
    service_name: str = ""
    status: str = "healthy"  # healthy, degraded, unhealthy
    last_check: str = field(default_factory=lambda: datetime.now().isoformat())
    checks: Dict[str, str] = field(default_factory=dict)
    message: Optional[str] = None


@dataclass
class LogEntry:
    """Structured log entry"""
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    level: str = "info"  # debug, info, warning, error, critical
    logger: str = ""
    message: str = ""
    context: Dict = field(default_factory=dict)
    error: Optional[str] = None


class MetricsCollector:
    """Collect and track application metrics"""
    
    def __init__(self):
        self.metrics: List[Metric] = []
        self.metric_counters: Dict[str, int] = defaultdict(int)
        self.metric_gauges: Dict[str, float] = defaultdict(float)
    
    def increment_counter(self, name: str, value: int = 1, tags: Dict = None):
        """Increment a counter metric"""
        key = f"{name}:{tags}" if tags else name
        self.metric_counters[key] += value
        
        metric = Metric(
            name=name,
            value=float(self.metric_counters[key]),
            tags=tags or {}
        )
        self.metrics.append(metric)
    
    def set_gauge(self, name: str, value: float, tags: Dict = None):
        """Set a gauge metric"""
        key = f"{name}:{tags}" if tags else name
        self.metric_gauges[key] = value
        
        metric = Metric(
            name=name,
            value=value,
            tags=tags or {}
        )
        self.metrics.append(metric)
    
    def record_latency(self, operation: str, latency_ms: float):
        """Record operation latency"""
        self.metrics.append(Metric(
            name=f"{operation}_latency_ms",
            value=latency_ms,
            tags={"operation": operation}
        ))
    
    def record_error(self, operation: str, error_type: str):
        """Record error occurrence"""
        self.increment_counter(
            "errors_total",
            tags={"operation": operation, "error_type": error_type}
        )
    
    def get_metrics_summary(self) -> Dict:
        """Get metrics summary"""
        return {
            "total_metrics": len(self.metrics),
            "total_errors": sum(
                v for k, v in self.metric_counters.items()
                if "error" in k
            ),
            "counters": dict(self.metric_counters),
            "gauges": dict(self.metric_gauges)
        }


class HealthMonitor:
    """Monitor service health"""
    
    def __init__(self):
        self.health_checks: Dict[str, HealthCheck] = {}
    
    def register_check(self, service_name: str) -> HealthCheck:
        """Register health check for service"""
        check = HealthCheck(service_name=service_name)
        self.health_checks[service_name] = check
        return check
    
    def update_health(self, service_name: str, status: str, message: str = ""):
        """Update service health status"""
        if service_name not in self.health_checks:
            self.register_check(service_name)
        
        check = self.health_checks[service_name]
        check.status = status
        check.last_check = datetime.now().isoformat()
        check.message = message
    
    def check_dependency(self, dependency_name: str, is_healthy: bool):
        """Check external dependency"""
        status = "healthy" if is_healthy else "unhealthy"
        self.update_health(f"dependency_{dependency_name}", status)
    
    def get_overall_health(self) -> Dict:
        """Get overall system health"""
        health_statuses = [check.status for check in self.health_checks.values()]
        
        # Determine overall status
        if any(s == "unhealthy" for s in health_statuses):
            overall_status = "unhealthy"
        elif any(s == "degraded" for s in health_statuses):
            overall_status = "degraded"
        else:
            overall_status = "healthy"
        
        return {
            "status": overall_status,
            "timestamp": datetime.now().isoformat(),
            "services": {
                name: {
                    "status": check.status,
                    "last_check": check.last_check,
                    "message": check.message
                }
                for name, check in self.health_checks.items()
            },
            "checks_count": len(self.health_checks)
        }


class StructuredLogger:
    """Structured logging"""
    
    def __init__(self):
        self.logs: List[LogEntry] = []
    
    def log(self, level: str, logger: str, message: str, context: Dict = None, error: str = None):
        """Log structured message"""
        entry = LogEntry(
            level=level,
            logger=logger,
            message=message,
            context=context or {},
            error=error
        )
        self.logs.append(entry)
    
    def debug(self, logger: str, message: str, context: Dict = None):
        """Debug log"""
        self.log("debug", logger, message, context)
    
    def info(self, logger: str, message: str, context: Dict = None):
        """Info log"""
        self.log("info", logger, message, context)
    
    def warning(self, logger: str, message: str, context: Dict = None):
        """Warning log"""
        self.log("warning", logger, message, context)
    
    def error(self, logger: str, message: str, context: Dict = None, error: str = None):
        """Error log"""
        self.log("error", logger, message, context, error)
    
    def critical(self, logger: str, message: str, context: Dict = None, error: str = None):
        """Critical log"""
        self.log("critical", logger, message, context, error)
    
    def get_logs(self, level: str = None, logger: str = None) -> List[LogEntry]:
        """Get logs with optional filtering"""
        logs = self.logs
        
        if level:
            logs = [log for log in logs if log.level == level]
        
        if logger:
            logs = [log for log in logs if log.logger == logger]
        
        return logs


class Alerting:
    """Alert generation and management"""
    
    def __init__(self):
        self.alerts: List[Dict] = []
        self.alert_rules: Dict[str, Dict] = {}
    
    def create_alert_rule(self, rule_name: str, condition: str, severity: str, notification_channels: List[str]):
        """Create alert rule"""
        rule = {
            "name": rule_name,
            "condition": condition,
            "severity": severity,
            "channels": notification_channels,
            "created_at": datetime.now().isoformat()
        }
        self.alert_rules[rule_name] = rule
        return rule
    
    def evaluate_metric(self, metric_name: str, value: float, threshold: float):
        """Evaluate metric against threshold"""
        if value > threshold:
            alert = {
                "metric": metric_name,
                "value": value,
                "threshold": threshold,
                "timestamp": datetime.now().isoformat(),
                "severity": "warning"
            }
            self.alerts.append(alert)
            return alert
        return None
    
    def get_active_alerts(self) -> List[Dict]:
        """Get active alerts"""
        # Filter alerts from last hour
        one_hour_ago = datetime.fromisoformat(
            (datetime.now() - __import__('datetime').timedelta(hours=1)).isoformat()
        )
        return [
            alert for alert in self.alerts
            if datetime.fromisoformat(alert["timestamp"]) > one_hour_ago
        ]
    
    def acknowledge_alert(self, alert_index: int):
        """Acknowledge alert"""
        if 0 <= alert_index < len(self.alerts):
            self.alerts[alert_index]["acknowledged"] = True


class PerformanceMonitor:
    """Monitor application performance"""
    
    def __init__(self):
        self.endpoint_metrics: Dict[str, Dict] = defaultdict(lambda: {
            "requests": 0,
            "errors": 0,
            "total_latency_ms": 0,
            "min_latency_ms": float('inf'),
            "max_latency_ms": 0
        })
    
    def record_request(self, endpoint: str, latency_ms: float, success: bool):
        """Record API request"""
        metrics = self.endpoint_metrics[endpoint]
        metrics["requests"] += 1
        
        if not success:
            metrics["errors"] += 1
        
        metrics["total_latency_ms"] += latency_ms
        metrics["min_latency_ms"] = min(metrics["min_latency_ms"], latency_ms)
        metrics["max_latency_ms"] = max(metrics["max_latency_ms"], latency_ms)
    
    def get_endpoint_stats(self, endpoint: str) -> Dict:
        """Get stats for endpoint"""
        metrics = self.endpoint_metrics.get(endpoint, {})
        
        if not metrics["requests"]:
            return {"error": "No requests recorded"}
        
        return {
            "endpoint": endpoint,
            "requests": metrics["requests"],
            "errors": metrics["errors"],
            "error_rate": metrics["errors"] / metrics["requests"],
            "avg_latency_ms": metrics["total_latency_ms"] / metrics["requests"],
            "min_latency_ms": metrics["min_latency_ms"],
            "max_latency_ms": metrics["max_latency_ms"]
        }
    
    def get_all_stats(self) -> Dict:
        """Get all endpoint stats"""
        return {
            endpoint: self.get_endpoint_stats(endpoint)
            for endpoint in self.endpoint_metrics.keys()
        }
