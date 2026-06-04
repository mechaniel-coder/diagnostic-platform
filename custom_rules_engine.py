"""
Custom Rules Engine
Allows clients to define their own alert conditions and automated responses
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import List, Dict, Optional, Any, Callable
from datetime import datetime, timedelta
from uuid import uuid4
import json

class MetricType(Enum):
    """Supported metrics for custom rules"""
    CPU = "cpu"
    MEMORY = "memory"
    DISK = "disk"
    NETWORK_LATENCY = "network_latency"
    PACKET_LOSS = "packet_loss"
    TEMPERATURE = "temperature"
    DISK_IO = "disk_io"
    SECURITY_SCAN = "security_scan"
    LICENSE_EXPIRY = "license_expiry"
    SERVICE_STATUS = "service_status"
    PROCESS_COUNT = "process_count"
    UPTIME = "uptime"

class Operator(Enum):
    """Comparison operators"""
    GREATER_THAN = ">"
    LESS_THAN = "<"
    EQUALS = "="
    NOT_EQUALS = "!="
    GREATER_EQUAL = ">="
    LESS_EQUAL = "<="
    CONTAINS = "contains"
    NOT_CONTAINS = "not_contains"
    IN_RANGE = "in_range"

@dataclass
class Condition:
    """Single condition in a rule"""
    metric: MetricType
    operator: Operator
    value: float
    duration_seconds: Optional[int] = None
    
    def evaluate(self, current_value: float, historical_values: List[float] = None) -> bool:
        """Check if condition is met"""
        if self.duration_seconds is None:
            return self._check_operator(current_value)
        
        if not historical_values or len(historical_values) == 0:
            return False
        
        for value in historical_values:
            if not self._check_operator(value):
                return False
        return True
    
    def _check_operator(self, value: float) -> bool:
        """Evaluate operator"""
        if self.operator == Operator.GREATER_THAN:
            return value > self.value
        elif self.operator == Operator.LESS_THAN:
            return value < self.value
        elif self.operator == Operator.EQUALS:
            return value == self.value
        elif self.operator == Operator.NOT_EQUALS:
            return value != self.value
        elif self.operator == Operator.GREATER_EQUAL:
            return value >= self.value
        elif self.operator == Operator.LESS_EQUAL:
            return value <= self.value
        return False

@dataclass
class CustomRule:
    """User-defined alert rule"""
    rule_id: str = field(default_factory=lambda: f"rule_{uuid4().hex[:8]}")
    client_id: str = ""
    name: str = ""
    description: str = ""
    enabled: bool = True
    conditions: List[Condition] = field(default_factory=list)
    alert_name: str = ""
    alert_severity: str = "warning"
    notify_methods: List[str] = field(default_factory=lambda: ["email"])
    notify_recipients: List[str] = field(default_factory=list)
    auto_remediation: List[str] = field(default_factory=list)
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    last_triggered: Optional[str] = None
    trigger_count: int = 0
    
    def matches(self, metrics: Dict[str, float], historical: Dict[str, List[float]] = None) -> bool:
        """Check if all conditions are met"""
        historical = historical or {}
        for condition in self.conditions:
            current = metrics.get(condition.metric.value, 0)
            history = historical.get(condition.metric.value, [])
            if not condition.evaluate(current, history):
                return False
        return True

class CustomRuleManager:
    """Manage and evaluate custom rules"""
    
    def __init__(self):
        self.rules: Dict[str, CustomRule] = {}
        self.rule_results: List[Dict] = []
    
    def create_rule(self, client_id: str, rule_data: Dict) -> CustomRule:
        """Create new custom rule"""
        # Mapping from operator symbols to enum names
        operator_map = {
            ">": "GREATER_THAN",
            "<": "LESS_THAN",
            "=": "EQUALS",
            "!=": "NOT_EQUALS",
            ">=": "GREATER_EQUAL",
            "<=": "LESS_EQUAL",
            "contains": "CONTAINS",
            "not_contains": "NOT_CONTAINS",
            "in_range": "IN_RANGE"
        }
        
        conditions = []
        for cond_data in rule_data.get("conditions", []):
            op_str = cond_data["operator"]
            op_name = operator_map.get(op_str, op_str.upper())
            condition = Condition(
                metric=MetricType[cond_data["metric"].upper()],
                operator=Operator[op_name],
                value=float(cond_data["value"]),
                duration_seconds=cond_data.get("duration_seconds")
            )
            conditions.append(condition)
        
        rule = CustomRule(
            client_id=client_id,
            name=rule_data["name"],
            description=rule_data.get("description", ""),
            conditions=conditions,
            alert_name=rule_data.get("alert_name", rule_data["name"]),
            alert_severity=rule_data.get("severity", "warning"),
            notify_methods=rule_data.get("notify_methods", ["email"]),
            notify_recipients=rule_data.get("recipients", []),
            auto_remediation=rule_data.get("auto_remediation", [])
        )
        
        self.rules[rule.rule_id] = rule
        return rule
    
    def get_rules(self, client_id: str) -> List[CustomRule]:
        """Get all enabled rules for client"""
        return [r for r in self.rules.values() if r.client_id == client_id and r.enabled]
    
    def disable_rule(self, rule_id: str):
        """Disable rule"""
        if rule_id in self.rules:
            self.rules[rule_id].enabled = False
    
    def delete_rule(self, rule_id: str):
        """Delete rule"""
        if rule_id in self.rules:
            del self.rules[rule_id]
    
    def update_rule(self, rule_id: str, rule_data: Dict) -> Optional[CustomRule]:
        """Update existing rule"""
        if rule_id not in self.rules:
            return None
        
        rule = self.rules[rule_id]
        rule.name = rule_data.get("name", rule.name)
        rule.description = rule_data.get("description", rule.description)
        rule.alert_severity = rule_data.get("severity", rule.alert_severity)
        rule.notify_recipients = rule_data.get("recipients", rule.notify_recipients)
        rule.notify_methods = rule_data.get("notify_methods", rule.notify_methods)
        rule.auto_remediation = rule_data.get("auto_remediation", rule.auto_remediation)
        
        return rule
    
    def evaluate_all(self, client_id: str, metrics: Dict, historical: Dict = None) -> List[Dict]:
        """Evaluate all active rules for client"""
        triggered_rules = []
        for rule in self.get_rules(client_id):
            if rule.matches(metrics, historical):
                result = {
                    "rule_id": rule.rule_id,
                    "rule_name": rule.name,
                    "alert_name": rule.alert_name,
                    "severity": rule.alert_severity,
                    "notify_methods": rule.notify_methods,
                    "recipients": rule.notify_recipients,
                    "auto_remediation": rule.auto_remediation,
                    "timestamp": datetime.now().isoformat()
                }
                triggered_rules.append(result)
                rule.last_triggered = datetime.now().isoformat()
                rule.trigger_count += 1
                self.rule_results.append(result)
        
        return triggered_rules
    
    def get_rule_statistics(self, client_id: str) -> Dict:
        """Get rule usage statistics"""
        client_rules = self.get_rules(client_id)
        total_triggers = sum(r.trigger_count for r in client_rules)
        
        return {
            "total_rules": len(client_rules),
            "enabled_rules": sum(1 for r in client_rules if r.enabled),
            "total_triggers": total_triggers,
            "average_triggers_per_rule": total_triggers / len(client_rules) if client_rules else 0,
            "most_triggered": max(client_rules, key=lambda r: r.trigger_count).name if client_rules else None
        }
