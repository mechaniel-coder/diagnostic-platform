"""
Cybersecurity Module for Multi-OS Diagnostic Platform
Provides advanced security scanning, vulnerability assessment, and threat detection
"""

from typing import Dict, List, Optional, Any
from enum import Enum
from .multi_os_diagnostics import get_diagnostic_engine

class SecurityLevel(Enum):
    """Security assessment levels"""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"

class SecurityScore:
    """Calculate security scores based on diagnostic results"""
    
    SEVERITY_WEIGHTS = {
        'critical': 10,
        'high': 7,
        'medium': 4,
        'low': 2,
        'info': 1
    }
    
    @staticmethod
    def calculate_security_score(results: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate comprehensive security score"""
        total_score = 100
        issues_by_severity = {'critical': 0, 'high': 0, 'medium': 0, 'low': 0}
        
        # Count issues by severity
        for category_results in results.get('categories', {}).values():
            for rule_result in category_results:
                if not rule_result.get('passed', False):
                    severity = rule_result.get('severity', 'medium')
                    issues_by_severity[severity] = issues_by_severity.get(severity, 0) + 1
        
        # Deduct points based on severity
        for severity, count in issues_by_severity.items():
            deduction = count * SecurityScore.SEVERITY_WEIGHTS.get(severity, 1)
            total_score -= deduction
        
        # Ensure score doesn't go below 0
        total_score = max(0, total_score)
        
        # Determine security level
        if total_score >= 90:
            level = SecurityLevel.INFO.value
            recommendation = "Excellent security posture"
        elif total_score >= 75:
            level = SecurityLevel.LOW.value
            recommendation = "Good security with minor improvements needed"
        elif total_score >= 50:
            level = SecurityLevel.MEDIUM.value
            recommendation = "Moderate security concerns - address high severity issues"
        elif total_score >= 25:
            level = SecurityLevel.HIGH.value
            recommendation = "Significant security vulnerabilities detected"
        else:
            level = SecurityLevel.CRITICAL.value
            recommendation = "CRITICAL: Immediate security action required"
        
        return {
            'security_score': total_score,
            'security_level': level,
            'recommendation': recommendation,
            'issues_by_severity': issues_by_severity,
            'total_issues': sum(issues_by_severity.values())
        }

class CybersecurityEngine:
    """Advanced cybersecurity diagnostic engine"""
    
    def __init__(self):
        self.diag_engine = get_diagnostic_engine()
        self.security_categories = [
            'cybersecurity_firewall_advanced',
            'cybersecurity_encryption_security',
            'cybersecurity_malware_protection',
            'cybersecurity_authentication_security',
            'cybersecurity_vulnerability_scan',
            'cybersecurity_network_security',
            'cybersecurity_system_integrity',
            'cybersecurity_privilege_escalation',
            'cybersecurity_firewall_security',
            'cybersecurity_selinux_security',
            'cybersecurity_vulnerability_detection',
            'cybersecurity_intrusion_detection',
            'cybersecurity_malware_scanning',
            'cybersecurity_access_control',
            'cybersecurity_file_integrity',
            'cybersecurity_ssl_tls_security',
            'cybersecurity_windows_defender',
            'cybersecurity_active_directory_security',
            'cybersecurity_audit_logging',
            'cybersecurity_privilege_management',
            'cybersecurity_mobile'
        ]
    
    def run_full_security_scan(self, platform: str = None) -> Dict[str, Any]:
        """Run comprehensive security scan across all security categories"""
        if platform is None:
            platform_info = self.diag_engine.detect_platform_and_version()[0]
            # Convert PlatformInfo to folder name string
            platform = platform_info.os_type.value
        
        # Run diagnostics for all security categories
        all_results = {
            'platform': platform,
            'scan_type': 'comprehensive_security',
            'categories': {},
            'summary': {
                'total_checks': 0,
                'passed': 0,
                'failed': 0,
                'critical_issues': 0,
                'high_issues': 0,
                'medium_issues': 0,
                'low_issues': 0
            }
        }
        
        # Get all rules for the platform
        all_rules = self.diag_engine.get_applicable_rules(platform)
        
        # Filter only security rules
        security_rules = [r for r in all_rules if r.category.startswith('cybersecurity_')]
        
        for rule in security_rules:
            result = self.diag_engine.execute_rule(rule, platform)
            
            # Organize by category
            category = rule.category
            if category not in all_results['categories']:
                all_results['categories'][category] = []
            
            all_results['categories'][category].append(result)
            
            # Update summary
            all_results['summary']['total_checks'] += 1
            if result.get('passed', False):
                all_results['summary']['passed'] += 1
            else:
                all_results['summary']['failed'] += 1
                
                # Count by severity
                severity = result.get('severity', 'medium')
                if severity == 'critical':
                    all_results['summary']['critical_issues'] += 1
                elif severity == 'high':
                    all_results['summary']['high_issues'] += 1
                elif severity == 'medium':
                    all_results['summary']['medium_issues'] += 1
                elif severity == 'low':
                    all_results['summary']['low_issues'] += 1
        
        # Calculate security score
        security_assessment = SecurityScore.calculate_security_score(all_results)
        all_results['security_assessment'] = security_assessment
        
        return all_results
    
    def run_vulnerability_scan(self, platform: str = None) -> Dict[str, Any]:
        """Run targeted vulnerability scan"""
        vuln_categories = [
            'cybersecurity_vulnerability_scan',
            'cybersecurity_vulnerability_detection',
            'cybersecurity_vulnerability_assessment'
        ]
        
        results = self.run_category_scan(platform, vuln_categories)
        results['scan_type'] = 'vulnerability_assessment'
        return results
    
    def run_malware_scan(self, platform: str = None) -> Dict[str, Any]:
        """Run malware and intrusion detection scan"""
        malware_categories = [
            'cybersecurity_malware_protection',
            'cybersecurity_malware_scanning',
            'cybersecurity_intrusion_detection'
        ]
        
        results = self.run_category_scan(platform, malware_categories)
        results['scan_type'] = 'malware_detection'
        return results
    
    def run_encryption_audit(self, platform: str = None) -> Dict[str, Any]:
        """Run encryption and data protection audit"""
        encryption_categories = [
            'cybersecurity_encryption_security',
            'cybersecurity_ssl_tls_security'
        ]
        
        results = self.run_category_scan(platform, encryption_categories)
        results['scan_type'] = 'encryption_audit'
        return results
    
    def run_access_control_audit(self, platform: str = None) -> Dict[str, Any]:
        """Run access control and privilege audit"""
        access_categories = [
            'cybersecurity_access_control',
            'cybersecurity_authentication_security',
            'cybersecurity_privilege_escalation',
            'cybersecurity_privilege_management'
        ]
        
        results = self.run_category_scan(platform, access_categories)
        results['scan_type'] = 'access_control_audit'
        return results
    
    def run_network_security_scan(self, platform: str = None) -> Dict[str, Any]:
        """Run network security assessment"""
        network_categories = [
            'cybersecurity_network_security',
            'cybersecurity_firewall_advanced',
            'cybersecurity_firewall_security'
        ]
        
        results = self.run_category_scan(platform, network_categories)
        results['scan_type'] = 'network_security'
        return results
    
    def run_category_scan(self, platform: str = None, categories: List[str] = None) -> Dict[str, Any]:
        """Run scan for specific security categories"""
        if platform is None:
            platform_info = self.diag_engine.detect_platform_and_version()[0]
            # Convert PlatformInfo to folder name string
            platform = platform_info.os_type.value
        
        results = {
            'platform': platform,
            'categories': {},
            'summary': {
                'total_checks': 0,
                'passed': 0,
                'failed': 0
            }
        }
        
        all_rules = self.diag_engine.get_applicable_rules(platform)
        
        for rule in all_rules:
            if categories and rule.category not in categories:
                continue
            
            if not rule.category.startswith('cybersecurity_'):
                continue
            
            result = self.diag_engine.execute_rule(rule, platform)
            
            category = rule.category
            if category not in results['categories']:
                results['categories'][category] = []
            
            results['categories'][category].append(result)
            
            results['summary']['total_checks'] += 1
            if result.get('passed', False):
                results['summary']['passed'] += 1
            else:
                results['summary']['failed'] += 1
        
        # Calculate security score
        security_assessment = SecurityScore.calculate_security_score(results)
        results['security_assessment'] = security_assessment
        
        return results
    
    def get_security_recommendations(self, scan_results: Dict[str, Any]) -> List[Dict[str, str]]:
        """Generate actionable security recommendations"""
        recommendations = []
        
        for category, results in scan_results.get('categories', {}).items():
            for result in results:
                if not result.get('passed', False):
                    recommendation = {
                        'rule_id': result.get('rule_id'),
                        'title': result.get('title'),
                        'severity': result.get('severity'),
                        'category': category.replace('cybersecurity_', ''),
                        'recommendation': self._get_recommendation_text(result)
                    }
                    recommendations.append(recommendation)
        
        # Sort by severity
        severity_order = {'critical': 0, 'high': 1, 'medium': 2, 'low': 3}
        recommendations.sort(key=lambda x: severity_order.get(x['severity'], 99))
        
        return recommendations
    
    def _get_recommendation_text(self, result: Dict[str, Any]) -> str:
        """Generate specific recommendation based on failed check"""
        title = result.get('title', '').lower()
        
        if 'firewall' in title:
            return "Enable and configure firewall protection to block unauthorized access"
        elif 'encryption' in title or 'filevault' in title:
            return "Enable full disk encryption to protect data at rest"
        elif 'malware' in title or 'antivirus' in title:
            return "Install and update antivirus/anti-malware protection"
        elif 'password' in title:
            return "Enforce strong password policies and multi-factor authentication"
        elif 'update' in title or 'patch' in title:
            return "Apply security updates and patches immediately"
        elif 'ssl' in title or 'tls' in title:
            return "Update SSL/TLS certificates and disable weak ciphers"
        elif 'port' in title:
            return "Close unnecessary open ports and services"
        elif 'sudo' in title or 'privilege' in title:
            return "Review and restrict administrative privileges"
        else:
            return "Address this security issue according to best practices"

# Singleton instance
_security_engine = None

def get_security_engine() -> CybersecurityEngine:
    """Get or create the security engine singleton"""
    global _security_engine
    if _security_engine is None:
        _security_engine = CybersecurityEngine()
    return _security_engine
