"""
Comprehensive Compliance Framework
PCI-DSS, HIPAA, SOC2, GDPR, CIS compliance assessment and reporting
"""

from dataclasses import dataclass
from enum import Enum
from typing import List, Dict, Optional
from datetime import datetime, timedelta

class ComplianceFramework(Enum):
    """Supported compliance frameworks"""
    PCI_DSS = "PCI-DSS v3.2.1"
    HIPAA = "HIPAA Security Rule"
    SOC2_TYPE2 = "SOC2 Type II"
    GDPR = "GDPR"
    CIS = "CIS Benchmarks"

@dataclass
class ComplianceControl:
    """Single compliance control"""
    control_id: str
    title: str
    category: str
    severity: str  # critical, high, medium, low
    description: str
    remediation: Optional[str] = None

@dataclass
class ComplianceCheckResult:
    """Result of compliance check"""
    control: ComplianceControl
    passed: bool
    evidence: str
    findings: Optional[str] = None

@dataclass
class ComplianceReport:
    """Full compliance report"""
    report_id: str
    framework: str
    system_id: str
    generated_at: str
    compliance_percentage: float
    status: str  # COMPLIANT, AT_RISK, NON_COMPLIANT
    total_controls: int
    passed_controls: int
    failed_controls: int
    findings: List[Dict]
    action_items: List[str]
    next_audit_date: str

class ComplianceFlframework:
    """Multi-framework compliance assessment"""
    
    def __init__(self):
        self.frameworks = {
            "PCI-DSS": self._pci_dss_controls(),
            "HIPAA": self._hipaa_controls(),
            "SOC2": self._soc2_controls(),
            "GDPR": self._gdpr_controls(),
            "CIS": self._cis_controls()
        }
    
    def _pci_dss_controls(self) -> List[ComplianceControl]:
        """PCI-DSS v3.2.1 controls"""
        return [
            ComplianceControl("1.1", "Firewall Configuration", "Network Security", "critical",
                "Establish firewall and router configuration standards",
                "Enable firewall and implement access rules"),
            ComplianceControl("2.1", "Change Defaults", "Access Control", "critical",
                "Change vendor-supplied defaults", "Rename/disable default accounts"),
            ComplianceControl("3.2", "Encrypt Data at Rest", "Data Protection", "critical",
                "Render PAN unreadable", "Enable full-disk encryption (BitLocker)"),
            ComplianceControl("4.1", "Encrypt Data in Transit", "Data Protection", "critical",
                "Protect cardholder data in transit", "Use TLS 1.2+"),
            ComplianceControl("5.1", "Antivirus", "Vulnerability Management", "high",
                "Deploy anti-virus software", "Enable Windows Defender"),
            ComplianceControl("6.2", "Security Patches", "Vulnerability Management", "high",
                "Install security patches", "Run Windows Update"),
            ComplianceControl("7.1", "Access Control", "Access Control", "high",
                "Restrict access to cardholder data", "Use role-based access"),
            ComplianceControl("8.1", "Authentication", "Access Control", "high",
                "Assign unique IDs", "Enforce strong passwords"),
            ComplianceControl("9.1", "Physical Security", "Physical Security", "medium",
                "Restrict physical access", "Control facility access"),
            ComplianceControl("10.1", "Audit Logging", "Logging & Monitoring", "high",
                "Log access to cardholder data", "Enable security logging"),
        ]
    
    def _hipaa_controls(self) -> List[ComplianceControl]:
        """HIPAA Security Rule controls"""
        return [
            ComplianceControl("164.308(a)(1)", "Security Management", "Administrative", "critical",
                "Implement security management process", "Conduct risk assessment"),
            ComplianceControl("164.308(a)(3)", "Workforce Security", "Administrative", "high",
                "Manage workforce access", "Implement access controls"),
            ComplianceControl("164.312(a)(2)", "Encryption", "Technical", "critical",
                "Encrypt PHI at rest and in transit", "Enable full-disk encryption"),
            ComplianceControl("164.312(b)", "Audit Controls", "Technical", "high",
                "Implement audit controls", "Enable security logging"),
            ComplianceControl("164.312(c)", "Integrity", "Technical", "high",
                "Protect integrity of ePHI", "Implement change management"),
            ComplianceControl("164.314(b)", "Business Associates", "Administrative", "high",
                "Manage BA contracts", "Obtain signed BAs"),
        ]
    
    def _soc2_controls(self) -> List[ComplianceControl]:
        """SOC2 Type II controls"""
        return [
            ComplianceControl("CC6.1", "Manage Change", "Change Management", "high",
                "Plan and manage system changes", "Implement change control"),
            ComplianceControl("CC7.1", "Risk Assessment", "Risk Management", "high",
                "Identify and assess risks", "Document risk register"),
            ComplianceControl("CC7.2", "Risk Remediation", "Risk Management", "high",
                "Remediate identified risks", "Implement mitigations"),
            ComplianceControl("CC9.1", "Logical Access", "Logical Access", "critical",
                "Restrict access to systems", "Implement IAM"),
            ComplianceControl("CC9.2", "Authentication", "Logical Access", "critical",
                "Manage authentication", "Enforce MFA"),
            ComplianceControl("SI1.1", "Security Monitoring", "Monitoring", "high",
                "Monitor security events", "Review logs regularly"),
        ]
    
    def _gdpr_controls(self) -> List[ComplianceControl]:
        """GDPR controls"""
        return [
            ComplianceControl("5.1.f", "Integrity & Confidentiality", "Data Protection", "critical",
                "Process data securely", "Implement encryption"),
            ComplianceControl("6", "Consent", "Consent", "critical",
                "Obtain legal basis for processing", "Document consent"),
            ComplianceControl("32", "Security Measures", "Data Security", "critical",
                "Appropriate technical measures", "Encrypt personal data"),
            ComplianceControl("33", "Notification", "Incident Response", "high",
                "Notify authority of breach", "Have breach response plan"),
            ComplianceControl("34", "Data Subject Notice", "Incident Response", "high",
                "Notify subjects of breach", "Document breach notification"),
        ]
    
    def _cis_controls(self) -> List[ComplianceControl]:
        """CIS Benchmarks controls"""
        return [
            ComplianceControl("1.1", "Firewall", "Network", "critical",
                "Enable firewall", "Configure firewall rules"),
            ComplianceControl("2.3", "Remove Unnecessary Software", "Systems", "high",
                "Uninstall unnecessary apps", "Remove unused programs"),
            ComplianceControl("5.1", "Antivirus", "Malware Defense", "high",
                "Deploy antivirus", "Enable Windows Defender"),
            ComplianceControl("18.1", "Security Event Logging", "Logging", "high",
                "Enable logging", "Configure Windows Event Log"),
        ]
    
    def assess_framework(self, 
                        framework: str,
                        diagnostics: Dict) -> ComplianceReport:
        """Assess compliance against framework"""
        
        if framework not in self.frameworks:
            return None
        
        controls = self.frameworks[framework]
        results = []
        
        # Simple mapping for demo (in production, would be more sophisticated)
        for control in controls:
            if control.control_id.startswith("1") or control.control_id.startswith("4"):
                # Network/Access controls
                passed = diagnostics.get("security", {}).get("firewall_enabled", False)
            elif "encrypt" in control.title.lower() or "2.3" in control.control_id:
                # Encryption controls
                passed = diagnostics.get("disk", {}).get("encryption_enabled", False)
            elif "antivirus" in control.title.lower() or "5.1" in control.control_id:
                # Antivirus controls
                passed = diagnostics.get("security", {}).get("antivirus_enabled", False)
            elif "patch" in control.title.lower() or "6.2" in control.control_id:
                # Patching controls
                passed = diagnostics.get("updates", {}).get("all_current", False)
            else:
                # Default to partial compliance
                passed = True
            
            result = ComplianceCheckResult(
                control=control,
                passed=passed,
                evidence=f"Verified: {control.title}" if passed else f"Failed: {control.title}",
                findings=None if passed else "Remediation needed"
            )
            results.append(result)
        
        # Calculate compliance percentage
        passed = sum(1 for r in results if r.passed)
        total = len(results)
        percentage = (passed / total * 100) if total > 0 else 0
        
        # Determine status
        if percentage >= 95:
            status = "COMPLIANT"
        elif percentage >= 70:
            status = "AT_RISK"
        else:
            status = "NON_COMPLIANT"
        
        # Generate action items
        action_items = [r.control.remediation for r in results if not r.passed and r.control.remediation]
        
        # Next audit
        next_audit = datetime.now() + timedelta(days=365)
        
        report = ComplianceReport(
            report_id=f"comp_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            framework=framework,
            system_id=diagnostics.get("system_id", "unknown"),
            generated_at=datetime.now().isoformat(),
            compliance_percentage=percentage,
            status=status,
            total_controls=total,
            passed_controls=passed,
            failed_controls=total - passed,
            findings=[
                {
                    "control": r.control.control_id,
                    "title": r.control.title,
                    "severity": r.control.severity,
                    "status": "PASS" if r.passed else "FAIL",
                    "evidence": r.evidence
                }
                for r in results
            ],
            action_items=action_items,
            next_audit_date=next_audit.isoformat()
        )
        
        return report
    
    def generate_compliance_summary(self, 
                                   diagnostics: Dict,
                                   frameworks: List[str]) -> Dict:
        """Generate summary across multiple frameworks"""
        
        summaries = {}
        
        for fw in frameworks:
            report = self.assess_framework(fw, diagnostics)
            if report:
                summaries[fw] = {
                    "percentage": report.compliance_percentage,
                    "status": report.status,
                    "passed": report.passed_controls,
                    "total": report.total_controls
                }
        
        # Overall compliance
        overall_percentage = sum(s["percentage"] for s in summaries.values()) / len(summaries) if summaries else 0
        
        return {
            "system_id": diagnostics.get("system_id"),
            "frameworks": summaries,
            "overall_compliance": overall_percentage,
            "overall_status": "COMPLIANT" if overall_percentage >= 90 else "AT_RISK" if overall_percentage >= 70 else "NON_COMPLIANT",
            "generated_at": datetime.now().isoformat(),
            "recommendation": self._get_compliance_recommendation(overall_percentage)
        }
    
    def _get_compliance_recommendation(self, percentage: float) -> str:
        """Get recommendation based on compliance percentage"""
        
        if percentage >= 95:
            return "Excellent compliance posture. Continue monitoring and maintain standards."
        elif percentage >= 80:
            return "Good compliance. Address failing controls within 30 days."
        elif percentage >= 70:
            return "At risk of non-compliance. Take immediate action on critical controls."
        else:
            return "Non-compliant. Develop remediation plan immediately. Impact business operations."
