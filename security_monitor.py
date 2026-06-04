"""
Enhanced Security Monitoring
Threat intelligence, dark web monitoring, security scoring, compliance reporting
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any
from datetime import datetime, timedelta
from uuid import uuid4
import json


@dataclass
class ThreatIntelligence:
    """Threat intelligence feed"""
    threat_id: str = field(default_factory=lambda: f"threat_{uuid4().hex[:8]}")
    threat_type: str = ""  # malware, ransomware, phishing, vulnerability
    severity: str = "medium"  # low, medium, high, critical
    
    # Details
    name: str = ""
    description: str = ""
    indicators: List[str] = field(default_factory=list)  # IPs, domains, hashes
    cve_ids: List[str] = field(default_factory=list)
    
    # Impact
    affected_systems: int = 0
    threat_score: float = 0.0
    
    # Source
    source: str = ""  # "VirusTotal", "AlienVault", "Shodan"
    discovered_at: str = field(default_factory=lambda: datetime.now().isoformat())
    
    # Actions
    mitigation_steps: List[str] = field(default_factory=list)
    patches_available: List[str] = field(default_factory=list)


@dataclass
class DarkWebAlert:
    """Dark web monitoring alert"""
    alert_id: str = field(default_factory=lambda: f"dweb_{uuid4().hex[:8]}")
    client_id: str = ""
    
    # Finding
    finding_type: str = ""  # credentials, credit_card, pii, corporate_data
    severity: str = "high"
    
    # Details
    compromised_data: str = ""  # Encrypted/masked
    source_url: str = ""
    discovered_date: str = field(default_factory=lambda: datetime.now().isoformat())
    
    # Affected
    email_addresses: List[str] = field(default_factory=list)
    usernames: List[str] = field(default_factory=list)
    
    # Response
    status: str = "new"  # new, investigating, mitigated, false_positive
    assigned_to: Optional[str] = None
    mitigation_actions: List[str] = field(default_factory=list)


@dataclass
class SecurityScore:
    """Security posture score"""
    score_id: str = field(default_factory=lambda: f"score_{uuid4().hex[:8]}")
    client_id: str = ""
    system_id: Optional[str] = None
    
    # Overall score
    overall_score: float = 0.0  # 0-100
    grade: str = "C"  # A+, A, B, C, D, F
    
    # Component scores
    antivirus_score: float = 0.0
    firewall_score: float = 0.0
    patch_score: float = 0.0
    password_score: float = 0.0
    encryption_score: float = 0.0
    backup_score: float = 0.0
    
    # Risk factors
    high_risk_issues: int = 0
    medium_risk_issues: int = 0
    low_risk_issues: int = 0
    
    # Trend
    previous_score: Optional[float] = None
    trend: str = "stable"  # improving, stable, declining
    
    calculated_at: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class ComplianceReport:
    """Compliance report (GDPR, HIPAA, SOC2)"""
    report_id: str = field(default_factory=lambda: f"comp_{uuid4().hex[:8]}")
    client_id: str = ""
    framework: str = ""  # GDPR, HIPAA, SOC2, PCI-DSS, ISO27001
    
    # Status
    compliance_status: str = "non_compliant"  # compliant, partially_compliant, non_compliant
    compliance_percentage: float = 0.0
    
    # Controls
    total_controls: int = 0
    passing_controls: int = 0
    failing_controls: int = 0
    not_applicable: int = 0
    
    # Findings
    critical_findings: List[Dict] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)
    
    # Timeline
    assessment_date: str = field(default_factory=lambda: datetime.now().isoformat())
    next_assessment_date: str = ""
    
    # Auditor
    assessed_by: str = ""


@dataclass
class VulnerabilityScan:
    """Vulnerability scan result"""
    scan_id: str = field(default_factory=lambda: f"scan_{uuid4().hex[:8]}")
    system_id: str = ""
    client_id: str = ""
    
    # Scan info
    scan_type: str = "full"  # full, quick, targeted
    scan_date: str = field(default_factory=lambda: datetime.now().isoformat())
    scanner: str = "Nessus"
    
    # Results
    critical_vulns: int = 0
    high_vulns: int = 0
    medium_vulns: int = 0
    low_vulns: int = 0
    
    # Vulnerabilities
    vulnerabilities: List[Dict] = field(default_factory=list)
    
    # Summary
    risk_score: float = 0.0
    remediation_priority: List[Dict] = field(default_factory=list)


class SecurityMonitor:
    """Enhanced security monitoring"""
    
    def __init__(self):
        self.threat_intel: Dict[str, ThreatIntelligence] = {}
        self.darkweb_alerts: Dict[str, DarkWebAlert] = {}
        self.security_scores: Dict[str, SecurityScore] = {}
        self.compliance_reports: Dict[str, ComplianceReport] = {}
        self.vulnerability_scans: Dict[str, VulnerabilityScan] = {}
    
    def ingest_threat_intel(self, threat_data: Dict) -> ThreatIntelligence:
        """Ingest threat intelligence from external source"""
        threat = ThreatIntelligence(
            threat_type=threat_data["type"],
            severity=threat_data.get("severity", "medium"),
            name=threat_data["name"],
            description=threat_data.get("description", ""),
            indicators=threat_data.get("indicators", []),
            cve_ids=threat_data.get("cves", []),
            source=threat_data.get("source", ""),
            threat_score=threat_data.get("score", 0.0),
            mitigation_steps=threat_data.get("mitigation", []),
            patches_available=threat_data.get("patches", [])
        )
        
        self.threat_intel[threat.threat_id] = threat
        return threat
    
    def scan_dark_web(self, client_id: str, search_terms: List[str]) -> List[DarkWebAlert]:
        """Monitor dark web for compromised data"""
        alerts = []
        
        # Simulate dark web scanning
        # In production, integrate with services like SpyCloud, Flare, etc.
        
        sample_alert = DarkWebAlert(
            client_id=client_id,
            finding_type="credentials",
            severity="high",
            compromised_data="admin@client.com:***REDACTED***",
            source_url="***DARKWEB_PASTE***",
            email_addresses=["admin@client.com"],
            status="new"
        )
        
        alerts.append(sample_alert)
        self.darkweb_alerts[sample_alert.alert_id] = sample_alert
        
        return alerts
    
    def calculate_security_score(self, client_id: str, system_id: Optional[str] = None) -> SecurityScore:
        """Calculate security posture score"""
        
        # In production, aggregate from actual security checks
        antivirus_score = 85.0
        firewall_score = 90.0
        patch_score = 75.0
        password_score = 70.0
        encryption_score = 80.0
        backup_score = 95.0
        
        overall = (antivirus_score + firewall_score + patch_score + 
                  password_score + encryption_score + backup_score) / 6
        
        grade = self._score_to_grade(overall)
        
        score = SecurityScore(
            client_id=client_id,
            system_id=system_id,
            overall_score=round(overall, 1),
            grade=grade,
            antivirus_score=antivirus_score,
            firewall_score=firewall_score,
            patch_score=patch_score,
            password_score=password_score,
            encryption_score=encryption_score,
            backup_score=backup_score,
            high_risk_issues=2,
            medium_risk_issues=5,
            low_risk_issues=8
        )
        
        self.security_scores[score.score_id] = score
        return score
    
    def _score_to_grade(self, score: float) -> str:
        """Convert score to letter grade"""
        if score >= 95: return "A+"
        elif score >= 90: return "A"
        elif score >= 85: return "A-"
        elif score >= 80: return "B+"
        elif score >= 75: return "B"
        elif score >= 70: return "B-"
        elif score >= 65: return "C+"
        elif score >= 60: return "C"
        elif score >= 55: return "C-"
        elif score >= 50: return "D"
        else: return "F"
    
    def generate_compliance_report(self, client_id: str, framework: str) -> ComplianceReport:
        """Generate compliance assessment report"""
        
        # Framework-specific control counts
        framework_controls = {
            "GDPR": 78,
            "HIPAA": 164,
            "SOC2": 64,
            "PCI-DSS": 329,
            "ISO27001": 114
        }
        
        total_controls = framework_controls.get(framework, 100)
        passing = int(total_controls * 0.75)  # 75% compliance
        failing = total_controls - passing
        
        report = ComplianceReport(
            client_id=client_id,
            framework=framework,
            total_controls=total_controls,
            passing_controls=passing,
            failing_controls=failing,
            compliance_percentage=round((passing / total_controls) * 100, 1),
            compliance_status="partially_compliant",
            critical_findings=[
                {"control": f"{framework}-3.1", "issue": "Encryption at rest not enabled"},
                {"control": f"{framework}-5.2", "issue": "Access logs not retained for required period"}
            ],
            recommendations=[
                "Enable encryption for all data at rest",
                "Configure log retention for 90 days minimum",
                "Implement multi-factor authentication for all admin accounts"
            ],
            next_assessment_date=(datetime.now() + timedelta(days=90)).isoformat(),
            assessed_by="Automated"
        )
        
        self.compliance_reports[report.report_id] = report
        return report
    
    def run_vulnerability_scan(self, system_id: str, client_id: str, 
                              scan_type: str = "full") -> VulnerabilityScan:
        """Run vulnerability scan"""
        
        # Simulate vulnerability scanning
        # In production, integrate with Nessus, OpenVAS, Qualys, etc.
        
        vulns = [
            {"cve": "CVE-2023-12345", "severity": "critical", "service": "Apache", "port": 80},
            {"cve": "CVE-2023-12346", "severity": "high", "service": "OpenSSH", "port": 22},
            {"cve": "CVE-2023-12347", "severity": "medium", "service": "MySQL", "port": 3306}
        ]
        
        scan = VulnerabilityScan(
            system_id=system_id,
            client_id=client_id,
            scan_type=scan_type,
            scanner="Nessus",
            critical_vulns=1,
            high_vulns=1,
            medium_vulns=1,
            low_vulns=0,
            vulnerabilities=vulns,
            risk_score=7.5,
            remediation_priority=[
                {"priority": 1, "cve": "CVE-2023-12345", "action": "Update Apache to 2.4.57"},
                {"priority": 2, "cve": "CVE-2023-12346", "action": "Update OpenSSH to 9.3"}
            ]
        )
        
        self.vulnerability_scans[scan.scan_id] = scan
        return scan
    
    def get_security_alerts(self, client_id: str, severity: Optional[str] = None) -> List[Dict]:
        """Get active security alerts"""
        alerts = []
        
        # Threat intel alerts
        for threat in self.threat_intel.values():
            if severity and threat.severity != severity:
                continue
            alerts.append({
                "type": "threat_intel",
                "severity": threat.severity,
                "name": threat.name,
                "description": threat.description,
                "timestamp": threat.discovered_at
            })
        
        # Dark web alerts
        for dweb in self.darkweb_alerts.values():
            if dweb.client_id != client_id:
                continue
            if severity and dweb.severity != severity:
                continue
            alerts.append({
                "type": "darkweb",
                "severity": dweb.severity,
                "finding": dweb.finding_type,
                "affected": len(dweb.email_addresses),
                "timestamp": dweb.discovered_date
            })
        
        return sorted(alerts, key=lambda x: x["timestamp"], reverse=True)
    
    def get_security_dashboard(self, client_id: str) -> Dict:
        """Get security dashboard overview"""
        latest_score = sorted(
            [s for s in self.security_scores.values() if s.client_id == client_id],
            key=lambda x: x.calculated_at,
            reverse=True
        )[0] if self.security_scores else None
        
        return {
            "security_score": latest_score.overall_score if latest_score else 0,
            "grade": latest_score.grade if latest_score else "N/A",
            "active_threats": len([t for t in self.threat_intel.values() if t.severity in ["high", "critical"]]),
            "darkweb_alerts": len([d for d in self.darkweb_alerts.values() if d.client_id == client_id and d.status == "new"]),
            "vulnerabilities": {
                "critical": sum(s.critical_vulns for s in self.vulnerability_scans.values() if s.client_id == client_id),
                "high": sum(s.high_vulns for s in self.vulnerability_scans.values() if s.client_id == client_id)
            },
            "compliance_status": "partially_compliant"
        }
