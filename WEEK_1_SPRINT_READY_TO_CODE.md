# WEEK 1 IMPLEMENTATION SPRINT - Start Today
**Custom Rules + Compliance Foundations - Ready-to-Code**

---

## ✅ PRIORITY 1: CUSTOM RULES ENGINE (Days 1-4)

### What You're Building
Users can define rules like:
- "Alert me when CPU > 80% for 5 minutes"
- "Alert me when Network latency > 50ms"
- "Alert me when any security scan fails"

### Architecture

#### Step 1: Data Model (Create this file)
**File**: `backend/app/core/custom_rules_engine.py`

```python
from dataclasses import dataclass, field
from enum import Enum
from typing import List, Dict, Optional, Any
from datetime import datetime
from uuid import uuid4

class MetricType(Enum):
    """Supported metrics for custom rules"""
    CPU = "cpu"
    MEMORY = "memory"
    DISK = "disk"
    NETWORK_LATENCY = "network_latency"
    NETWORK_PACKET_LOSS = "packet_loss"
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

@dataclass
class Condition:
    """Single condition in a rule (metric operator value)"""
    metric: MetricType
    operator: Operator
    value: float
    duration_seconds: Optional[int] = None  # For "5 minutes" duration
    
    def evaluate(self, current_value: float, historical_values: List[float] = None) -> bool:
        """Check if condition is met"""
        
        # Simple condition: just check current value
        if self.duration_seconds is None:
            return self._check_operator(current_value)
        
        # Duration condition: check if held true for X seconds
        if not historical_values or len(historical_values) == 0:
            return False
        
        # Check if ALL recent values meet the condition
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
    
    # Rule logic (all conditions must be true = AND logic)
    conditions: List[Condition] = field(default_factory=list)
    
    # Actions to take when rule triggers
    alert_name: str = ""  # "High CPU Alert"
    alert_severity: str = "warning"  # "info", "warning", "critical"
    notify_methods: List[str] = field(default_factory=lambda: ["email"])  # ["email", "slack", "teams"]
    notify_recipients: List[str] = field(default_factory=list)
    
    # Metadata
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    last_triggered: Optional[str] = None
    trigger_count: int = 0
    
    def matches(self, metrics: Dict[str, float], historical: Dict[str, List[float]] = None) -> bool:
        """Check if all conditions are met"""
        historical = historical or {}
        
        for condition in self.conditions:
            current_value = metrics.get(condition.metric.value, 0)
            history = historical.get(condition.metric.value, [])
            
            if not condition.evaluate(current_value, history):
                return False
        
        return True

class CustomRuleManager:
    """Manage and evaluate custom rules"""
    
    def __init__(self):
        self.rules: Dict[str, CustomRule] = {}
        self.rule_results: Dict[str, List[Dict]] = {}  # Audit trail
    
    def create_rule(self, client_id: str, rule_data: Dict) -> CustomRule:
        """Create new custom rule"""
        
        conditions = []
        for cond_data in rule_data.get("conditions", []):
            condition = Condition(
                metric=MetricType[cond_data["metric"].upper()],
                operator=Operator[cond_data["operator"].upper()],
                value=cond_data["value"],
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
            notify_recipients=rule_data.get("recipients", [])
        )
        
        self.rules[rule.rule_id] = rule
        return rule
    
    def get_rules(self, client_id: str) -> List[CustomRule]:
        """Get all rules for client"""
        return [r for r in self.rules.values() if r.client_id == client_id and r.enabled]
    
    def disable_rule(self, rule_id: str):
        """Disable rule"""
        if rule_id in self.rules:
            self.rules[rule_id].enabled = False
    
    def delete_rule(self, rule_id: str):
        """Delete rule"""
        if rule_id in self.rules:
            del self.rules[rule_id]
    
    def evaluate_all(self, client_id: str, metrics: Dict, historical: Dict = None) -> List[Dict]:
        """Evaluate all active rules for client"""
        
        triggered_rules = []
        
        for rule in self.get_rules(client_id):
            if rule.matches(metrics, historical):
                triggered_rules.append({
                    "rule_id": rule.rule_id,
                    "rule_name": rule.name,
                    "alert_name": rule.alert_name,
                    "severity": rule.alert_severity,
                    "notify_methods": rule.notify_methods,
                    "recipients": rule.notify_recipients,
                    "timestamp": datetime.now().isoformat()
                })
                
                # Update rule metadata
                rule.last_triggered = datetime.now().isoformat()
                rule.trigger_count += 1
        
        return triggered_rules
```

#### Step 2: API Endpoints
**Add to**: `backend/app/api/routes/features.py`

```python
from ...core.custom_rules_engine import CustomRuleManager

_rule_manager = CustomRuleManager()

# ============================================================================
# CUSTOM RULES ENDPOINTS
# ============================================================================

class CreateRuleRequest(BaseModel):
    """Request to create custom rule"""
    name: str
    description: Optional[str] = ""
    conditions: List[Dict]  # [{"metric": "cpu", "operator": ">", "value": 85, "duration_seconds": 300}]
    alert_severity: str = "warning"  # info, warning, critical
    notify_methods: List[str] = ["email"]  # email, slack, teams
    notify_recipients: List[str]

@router.post("/rules/custom/create")
async def create_custom_rule(license_key: str = Query(...), 
                             client_id: str = Query(...),
                             request: CreateRuleRequest):
    """Create custom alert rule"""
    
    rule = _rule_manager.create_rule(client_id, request.dict())
    
    return {
        "success": True,
        "rule_id": rule.rule_id,
        "name": rule.name,
        "created_at": rule.created_at
    }

@router.get("/rules/custom/{client_id}")
async def list_custom_rules(client_id: str):
    """List all custom rules for client"""
    
    rules = _rule_manager.get_rules(client_id)
    
    return {
        "success": True,
        "count": len(rules),
        "rules": [
            {
                "rule_id": r.rule_id,
                "name": r.name,
                "description": r.description,
                "enabled": r.enabled,
                "conditions": [
                    {
                        "metric": c.metric.value,
                        "operator": c.operator.value,
                        "value": c.value,
                        "duration": c.duration_seconds
                    }
                    for c in r.conditions
                ],
                "severity": r.alert_severity,
                "last_triggered": r.last_triggered,
                "trigger_count": r.trigger_count
            }
            for r in rules
        ]
    }

@router.delete("/rules/custom/{rule_id}")
async def delete_rule(rule_id: str):
    """Delete custom rule"""
    _rule_manager.delete_rule(rule_id)
    return {"success": True}

@router.post("/rules/custom/evaluate")
async def evaluate_rules(license_key: str = Query(...),
                        client_id: str = Query(...),
                        metrics: Dict = None,
                        historical_metrics: Dict = None):
    """Evaluate all rules for client against current metrics"""
    
    triggered = _rule_manager.evaluate_all(client_id, metrics, historical_metrics)
    
    return {
        "success": True,
        "triggered_count": len(triggered),
        "triggered_rules": triggered
    }
```

---

## ✅ PRIORITY 2: COMPLIANCE DASHBOARDS (Days 3-5)

### What You're Building
Users see compliance status for PCI-DSS, HIPAA, etc.

```
╔════════════════════════════════════════════════════╗
║  PCI-DSS v3.2.1 COMPLIANCE STATUS                  ║
║  Status: 87% COMPLIANT (39 of 45 controls)         ║
╠════════════════════════════════════════════════════╣
║  ✅ PASS (32)    ⚠️  WARNING (5)   ❌ FAIL (8)    ║
╠════════════════════════════════════════════════════╣
║  Category 1: Network Security              18/21   ║
║  Category 2: Cardholder Data Protection    14/15   ║
║  Category 3: Vulnerability Management      7/9     ║
║  Category 4: Access Control                0/0     ║
╚════════════════════════════════════════════════════╝
```

### Architecture

**File**: `backend/app/core/compliance_framework.py`

```python
from dataclasses import dataclass
from enum import Enum
from typing import List, Dict, Optional
from datetime import datetime

class ComplianceLevel(Enum):
    """Compliance severity levels"""
    COMPLIANT = "compliant"
    WARNING = "warning"
    NON_COMPLIANT = "non_compliant"

@dataclass
class ComplianceControl:
    """Single compliance control requirement"""
    control_id: str  # "1.1", "2.2.1", etc.
    title: str  # "Install and maintain firewall configuration"
    category: str  # "Network Security", "Data Protection", etc.
    description: str
    severity: str  # "critical", "high", "medium"

@dataclass
class ComplianceCheckResult:
    """Result of evaluating one control"""
    control: ComplianceControl
    passed: bool
    evidence: str  # What we found
    remediation: Optional[str] = None  # How to fix it

class ComplianceFramework:
    """PCI-DSS v3.2.1 controls and checks"""
    
    # PCI-DSS Controls (subset)
    CONTROLS = {
        "1.1": ComplianceControl(
            control_id="1.1",
            title="Firewall Configuration Standards",
            category="Network Security",
            description="Establish firewall and router configuration standards",
            severity="critical"
        ),
        "2.1": ComplianceControl(
            control_id="2.1",
            title="Change Vendor-Supplied Defaults",
            category="Access Control",
            description="Change vendor-supplied defaults and remove unnecessary accounts",
            severity="critical"
        ),
        "3.2": ComplianceControl(
            control_id="3.2",
            title="Encrypt Cardholder Data at Rest",
            category="Data Protection",
            description="Data at rest must be encrypted",
            severity="critical"
        ),
        "5.1": ComplianceControl(
            control_id="5.1",
            title="Deploy Anti-Virus Software",
            category="Vulnerability Management",
            description="Ensure anti-virus software is installed and maintained",
            severity="high"
        ),
        "6.2": ComplianceControl(
            control_id="6.2",
            title="Install Security Updates",
            category="Vulnerability Management",
            description="Ensure all software has latest security patches",
            severity="high"
        ),
    }
    
    def evaluate(self, diagnostics: Dict) -> List[ComplianceCheckResult]:
        """Run all PCI-DSS checks"""
        
        results = []
        
        # Control 1.1: Firewall enabled
        firewall = diagnostics.get("security", {}).get("firewall_enabled", False)
        results.append(ComplianceCheckResult(
            control=self.CONTROLS["1.1"],
            passed=firewall,
            evidence=f"Firewall Status: {'ENABLED' if firewall else 'DISABLED'}",
            remediation="Enable Windows Defender Firewall" if not firewall else None
        ))
        
        # Control 2.1: No default accounts
        default_accts = diagnostics.get("security", {}).get("default_accounts", [])
        results.append(ComplianceCheckResult(
            control=self.CONTROLS["2.1"],
            passed=len(default_accts) == 0,
            evidence=f"Default accounts: {len(default_accts)} found",
            remediation="Disable or rename default accounts" if default_accts else None
        ))
        
        # Control 3.2: Encryption
        encryption = diagnostics.get("disk", {}).get("encryption_enabled", False)
        results.append(ComplianceCheckResult(
            control=self.CONTROLS["3.2"],
            passed=encryption,
            evidence=f"Full Disk Encryption: {'ENABLED' if encryption else 'DISABLED'}",
            remediation="Enable BitLocker" if not encryption else None
        ))
        
        # Control 5.1: Antivirus
        av = diagnostics.get("security", {}).get("antivirus_status", "").lower()
        av_active = av in ["active", "running"]
        results.append(ComplianceCheckResult(
            control=self.CONTROLS["5.1"],
            passed=av_active,
            evidence=f"Antivirus Status: {av}",
            remediation="Enable Windows Defender or install antivirus" if not av_active else None
        ))
        
        # Control 6.2: Security patches
        patches_pending = diagnostics.get("updates", {}).get("pending_critical_patches", 0)
        results.append(ComplianceCheckResult(
            control=self.CONTROLS["6.2"],
            passed=patches_pending == 0,
            evidence=f"Critical patches pending: {patches_pending}",
            remediation="Install all critical security patches" if patches_pending > 0 else None
        ))
        
        return results

class ComplianceReporter:
    """Generate compliance reports"""
    
    def generate_report(self, 
                       client_id: str,
                       framework: str,  # "PCI-DSS", "HIPAA", "SOC2"
                       results: List[ComplianceCheckResult]) -> Dict:
        """Generate compliance assessment report"""
        
        passed = sum(1 for r in results if r.passed)
        total = len(results)
        percentage = int((passed / total * 100) if total > 0 else 0)
        
        # Determine overall status
        if percentage >= 95:
            status = ComplianceLevel.COMPLIANT.value
        elif percentage >= 80:
            status = ComplianceLevel.WARNING.value
        else:
            status = ComplianceLevel.NON_COMPLIANT.value
        
        return {
            "report_id": f"comp_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            "client_id": client_id,
            "framework": framework,
            "generated_at": datetime.now().isoformat(),
            "compliance_percentage": percentage,
            "compliance_status": status,
            "summary": {
                "total_controls": total,
                "passed": passed,
                "failed": total - passed,
                "warnings": sum(1 for r in results if not r.passed and r.control.severity == "medium")
            },
            "findings": [
                {
                    "control_id": r.control.control_id,
                    "title": r.control.title,
                    "category": r.control.category,
                    "severity": r.control.severity,
                    "status": "PASS" if r.passed else "FAIL",
                    "evidence": r.evidence,
                    "remediation": r.remediation if r.remediation else "No action needed"
                }
                for r in results
            ],
            "next_audit_due": datetime.now().replace(year=datetime.now().year + 1).isoformat()
        }
```

#### API Endpoints
**Add to**: `backend/app/api/routes/features.py`

```python
from ...core.compliance_framework import ComplianceFramework, ComplianceReporter

@router.post("/compliance/assess")
async def assess_compliance(
    license_key: str = Query(...),
    client_id: str = Query(...),
    framework: str = Query("PCI-DSS"),  # PCI-DSS, HIPAA, SOC2
    diagnostics: Dict = None
):
    """Assess system compliance against framework"""
    
    framework_obj = ComplianceFramework()
    results = framework_obj.evaluate(diagnostics)
    
    reporter = ComplianceReporter()
    report = reporter.generate_report(client_id, framework, results)
    
    return {
        "success": True,
        "compliance_percentage": report["compliance_percentage"],
        "status": report["compliance_status"],
        "failed_controls": report["summary"]["failed"],
        "report": report
    }

@router.get("/compliance/requirements/{framework}")
async def get_framework_requirements(framework: str = "PCI-DSS"):
    """Get all requirements for framework"""
    
    fw = ComplianceFramework()
    
    return {
        "success": True,
        "framework": framework,
        "total_controls": len(fw.CONTROLS),
        "controls": [
            {
                "id": c.control_id,
                "title": c.title,
                "category": c.category,
                "severity": c.severity
            }
            for c in fw.CONTROLS.values()
        ]
    }
```

---

## 🚀 IMPLEMENTATION CHECKLIST

### Day 1: Setup
- [ ] Create `custom_rules_engine.py` (copy code above)
- [ ] Create `compliance_framework.py` (copy code above)
- [ ] Add imports to `features.py`
- [ ] Test model creation in Python shell

### Day 2-3: API Endpoints
- [ ] Add all 5 rule endpoints to `features.py`
- [ ] Add compliance endpoints
- [ ] Test with curl/Postman
- [ ] Document API in README

### Day 4: Testing
- [ ] Create `backend/tests/test_custom_rules.py`
- [ ] Create `backend/tests/test_compliance.py`
- [ ] Write 20+ test cases per module
- [ ] Run pytest

### Day 5: Integration
- [ ] Add dashboard visualization placeholder
- [ ] Add custom rules UI endpoints
- [ ] Document user workflows
- [ ] Prepare launch documentation

---

## 📝 EXAMPLE TEST FILE
**File**: `backend/tests/test_custom_rules.py`

```python
import sys
sys.path.append('backend')

from app.core.custom_rules_engine import CustomRuleManager, MetricType, Operator, Condition

def test_create_rule():
    """Test creating custom rule"""
    manager = CustomRuleManager()
    
    rule_data = {
        "name": "High CPU Alert",
        "description": "Alert when CPU exceeds 85%",
        "conditions": [
            {
                "metric": "cpu",
                "operator": ">",
                "value": 85,
                "duration_seconds": 300  # 5 minutes
            }
        ],
        "severity": "warning",
        "recipients": ["admin@company.com"]
    }
    
    rule = manager.create_rule("client_123", rule_data)
    
    assert rule.name == "High CPU Alert"
    assert len(rule.conditions) == 1
    assert rule.conditions[0].value == 85

def test_rule_matches():
    """Test rule evaluation"""
    manager = CustomRuleManager()
    
    rule_data = {
        "name": "High CPU",
        "conditions": [{"metric": "cpu", "operator": ">", "value": 80}],
        "recipients": []
    }
    
    rule = manager.create_rule("client_123", rule_data)
    
    # Should trigger
    assert rule.matches({"cpu": 85}) == True
    
    # Should not trigger
    assert rule.matches({"cpu": 75}) == False

def test_evaluate_all_rules():
    """Test evaluating multiple rules"""
    manager = CustomRuleManager()
    
    # Create 3 rules
    rule1_data = {"name": "High CPU", "conditions": [{"metric": "cpu", "operator": ">", "value": 80}], "recipients": []}
    rule2_data = {"name": "Low Memory", "conditions": [{"metric": "memory", "operator": "<", "value": 20}], "recipients": []}
    rule3_data = {"name": "High Disk", "conditions": [{"metric": "disk", "operator": ">", "value": 90}], "recipients": []}
    
    manager.create_rule("client_123", rule1_data)
    manager.create_rule("client_123", rule2_data)
    manager.create_rule("client_123", rule3_data)
    
    # Metrics where rule1 and rule3 should trigger
    metrics = {"cpu": 85, "memory": 50, "disk": 95}
    
    triggered = manager.evaluate_all("client_123", metrics)
    
    assert len(triggered) == 2
    assert any(r["rule_name"] == "High CPU" for r in triggered)
    assert any(r["rule_name"] == "High Disk" for r in triggered)
```

---

## 🎯 NEXT STEPS

### This Week
1. ✅ Implement Custom Rules Engine
2. ✅ Implement Compliance Dashboards
3. ✅ Write comprehensive tests
4. ✅ Document APIs

### Next Week
1. Build frontend UI for rule builder
2. Handle alert notifications (email integration)
3. Test with real customers
4. Launch "Advanced Customization" tier

### Following Week  
1. Expand compliance frameworks (HIPAA, SOC2)
2. Prepare "Compliance Suite" announcement
3. Begin Root Cause Analysis development

---

## 💡 QUICK WINS ALONG THE WAY

After implementing custom rules:
- **Immediately valuable**: Users can now create alerts for things they care about
- **Revenue**: Charge $30-50/month for this feature
- **Effort**: Minimal (data model + REST API)

After implementing compliance:
- **Market expansion**: Can now target healthcare, finance, government
- **Revenue**: Charge $200-500/month for compliance
- **Marketing**: "Compliance-ready" positioning
- **Effort**: Mostly configuration, minimal code

---

Good luck! Ship these this week and you'll have two new revenue streams ready to go. 🚀

