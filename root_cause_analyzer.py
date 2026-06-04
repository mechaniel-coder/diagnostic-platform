"""
AI-Powered Root Cause Analysis
Identifies root causes of system issues by correlating multiple symptoms
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Tuple
from datetime import datetime, timedelta
import json

@dataclass
class RootCause:
    """Identified root cause"""
    cause: str
    confidence: float  # 0-1
    affected_components: List[str]
    remediation_steps: List[str]
    prevention_tips: List[str]
    estimated_fix_time: str
    severity: str  # critical, high, medium

@dataclass
class RootCauseAnalysis:
    """Complete root cause analysis result"""
    analysis_id: str
    primary_cause: str
    confidence: float
    related_causes: List[str]
    affected_systems: List[str]
    remediation_steps: List[str]
    prevention_tips: List[str]
    estimated_fix_time: str
    confidence_factors: Dict[str, float]
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())

class RootCauseAnalyzer:
    """Analyze diagnostics to identify root causes"""
    
    # Knowledge base of common patterns
    CAUSE_PATTERNS = {
        # Pattern: High CPU + High Memory + Crashes
        "malware_infection": {
            "symptoms": ["high_cpu", "high_memory", "crashes", "slow_system"],
            "confidence_base": 0.85,
            "cause": "Malware infection detected",
            "remediation": [
                "1. Download Malwarebytes on clean system",
                "2. Boot affected system into Safe Mode with Networking",
                "3. Install and run Malwarebytes full scan",
                "4. Run Windows Defender full scan",
                "5. Run additional scan with Autoruns to check startup",
                "6. Restart system"
            ]
        },
        
        # Pattern: Full Disk + Page File + Slow Boot
        "disk_exhaustion": {
            "symptoms": ["disk_full", "page_file_high", "slow_boot", "app_crashes"],
            "confidence_base": 0.90,
            "cause": "Disk exhaustion - insufficient free space",
            "remediation": [
                "1. Open Settings → System → Storage",
                "2. Click 'Temporary Files'",
                "3. Select Windows Update cache, Temp files, Recycle bin",
                "4. Click 'Delete Files'",
                "5. Run Disk Cleanup (Cleanmgr.exe)",
                "6. Consider deleting old, unused files/programs",
                "7. Restart system"
            ]
        },
        
        # Pattern: High Memory + Trending Up + No Crashes
        "memory_leak": {
            "symptoms": ["high_memory", "memory_trending_up", "no_crashes", "stable_cpu"],
            "confidence_base": 0.75,
            "cause": "Application memory leak identified",
            "remediation": [
                "1. Open Task Manager (Ctrl+Shift+Esc)",
                "2. Sort by Memory usage",
                "3. Identify process using most memory",
                "4. Right-click → Open file location to verify legitimacy",
                "5. For known apps: Update, reinstall, or uninstall",
                "6. For system processes: Update drivers or Windows",
                "7. Monitor for 24 hours to confirm resolution"
            ]
        },
        
        # Pattern: Network Issues + One System
        "network_config_issue": {
            "symptoms": ["high_latency", "packet_loss", "dns_slow"],
            "confidence_base": 0.80,
            "cause": "Network configuration issue on this system",
            "remediation": [
                "1. Run 'ipconfig /all' to review network settings",
                "2. Try 'ipconfig /release' followed by 'ipconfig /renew'",
                "3. Run 'ipconfig /flushdns'",
                "4. Check router configuration and restart router",
                "5. Update network drivers",
                "6. Test with wired connection if possible",
                "7. Contact ISP if issues persist"
            ]
        },
        
        # Pattern: Security Warnings + Disabled Antivirus
        "security_compromise": {
            "symptoms": ["av_disabled", "security_warnings", "suspicious_processes"],
            "confidence_base": 0.85,
            "cause": "Security compromised - antivirus disabled",
            "remediation": [
                "1. Restart system in Safe Mode with Networking",
                "2. Re-enable Windows Defender",
                "3. Run full antivirus scan",
                "4. Check Windows Update for security patches",
                "5. Review startup programs (msconfig) for suspicious entries",
                "6. Remove suspicious browser extensions",
                "7. Consider full system restore if issues persist"
            ]
        },
        
        # Pattern: High CPU + Specific Process
        "runaway_process": {
            "symptoms": ["high_cpu", "single_process_high", "elevated_privileges"],
            "confidence_base": 0.88,
            "cause": "Runaway process consuming CPU",
            "remediation": [
                "1. Open Task Manager (Ctrl+Shift+Esc)",
                "2. Find process using high CPU",
                "3. Right-click → End Task",
                "4. If process restarts: DELAY STEP (investigate)",
                "5. For known apps: Reinstall or update",
                "6. If system process: Update Windows/drivers",
                "7. Monitor CPU for return to normal"
            ]
        },
        
        # Pattern: Startup Issues + Recent Changes
        "startup_configuration": {
            "symptoms": ["slow_boot", "startup_services_high", "services_disabled"],
            "confidence_base": 0.72,
            "cause": "Startup configuration issue - too many services",
            "remediation": [
                "1. Open System Configuration (msconfig.exe)",
                "2. Go to Services tab",
                "3. Check 'Hide all Microsoft services'",
                "4. Disable non-essential services (one at a time)",
                "5. Reboot after each change to isolate issue",
                "6. Check boot time improvement",
                "7. Document which services were disabled"
            ]
        },
        
        # Pattern: Driver Issues + Hardware Errors
        "driver_issue": {
            "symptoms": ["driver_errors", "hardware_failure_detected", "system_crashes"],
            "confidence_base": 0.82,
            "cause": "Outdated or corrupt driver",
            "remediation": [
                "1. Open Device Manager (devmgmt.msc)",
                "2. Look for yellow ! or red X marks",
                "3. Right-click affected device → Update driver",
                "4. Choose 'Search automatically for updated driver software'",
                "5. If not found: Visit manufacturer website for driver",
                "6. Restart system after each driver update",
                "7. Verify hardware no longer shows errors"
            ]
        }
    }
    
    def analyze(self, 
                client_id: str,
                diagnostics: Dict,
                historical_data: Dict = None) -> Optional[RootCauseAnalysis]:
        """Perform root cause analysis"""
        
        # Step 1: Extract symptoms from diagnostics
        symptoms = self._extract_symptoms(diagnostics)
        
        if not symptoms:
            return None
        
        # Step 2: Match against known patterns
        matched_patterns = self._match_patterns(symptoms)
        
        if not matched_patterns:
            return None
        
        # Step 3: Get top pattern match
        primary_pattern = matched_patterns[0]
        pattern_data = self.CAUSE_PATTERNS[primary_pattern["name"]]
        
        # Step 4: Calculate confidence based on factors
        confidence = self._calculate_confidence(primary_pattern, diagnostics)
        
        # Step 5: Generate analysis result
        analysis = RootCauseAnalysis(
            analysis_id=f"rca_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            primary_cause=pattern_data["cause"],
            confidence=confidence,
            related_causes=[p["name"] for p in matched_patterns[1:3]],
            affected_systems=symptoms,
            remediation_steps=pattern_data["remediation"],
            prevention_tips=self._generate_prevention_tips(pattern_data["cause"]),
            estimated_fix_time=self._estimate_fix_time(primary_pattern["name"]),
            confidence_factors={
                "symptom_match": primary_pattern["match_score"],
                "consistency": self._check_consistency(diagnostics),
                "historical_precedent": self._check_historical_precedent(diagnostics)
            }
        )
        
        return analysis
    
    def _extract_symptoms(self, diagnostics: Dict) -> List[str]:
        """Extract symptoms from diagnostic results"""
        symptoms = []
        
        # CPU Analysis
        cpu = diagnostics.get("cpu", {})
        if cpu.get("usage", 0) > 80:
            symptoms.append("high_cpu")
        if cpu.get("trend") == "increasing":
            symptoms.append("cpu_trending_up")
        
        # Memory Analysis
        memory = diagnostics.get("memory", {})
        if memory.get("usage", 0) > 85:
            symptoms.append("high_memory")
        if memory.get("trend") == "increasing":
            symptoms.append("memory_trending_up")
        if memory.get("page_file_usage", 0) > 50:
            symptoms.append("page_file_high")
        
        # Disk Analysis
        disk = diagnostics.get("disk", {})
        if disk.get("usage", 0) > 95:
            symptoms.append("disk_full")
        
        # Boot Time
        if diagnostics.get("boot_time_ms", 0) > 120000:  # > 2 minutes
            symptoms.append("slow_boot")
        
        # Crashes/Errors
        if diagnostics.get("system_crashes", 0) > 0:
            symptoms.append("crashes")
        
        # Security
        security = diagnostics.get("security", {})
        if not security.get("firewall_enabled"):
            symptoms.append("security_warnings")
        if not security.get("antivirus_enabled"):
            symptoms.append("av_disabled")
        
        # Services
        if diagnostics.get("high_service_load"):
            symptoms.append("services_high")
            symptoms.append("startup_services_high")
        
        # Network
        network = diagnostics.get("network", {})
        if network.get("latency_ms", 0) > 100:
            symptoms.append("high_latency")
        if network.get("packet_loss", 0) > 1:
            symptoms.append("packet_loss")
        
        return symptoms
    
    def _match_patterns(self, symptoms: List[str]) -> List[Dict]:
        """Match symptoms against known patterns"""
        matches = []
        
        for pattern_name, pattern_data in self.CAUSE_PATTERNS.items():
            pattern_symptoms = pattern_data["symptoms"]
            
            # Calculate how many symptoms match
            matching = sum(1 for s in pattern_symptoms if s in symptoms)
            match_score = matching / len(pattern_symptoms) if pattern_symptoms else 0
            
            if match_score > 0.5:  # At least 50% match
                matches.append({
                    "name": pattern_name,
                    "match_score": match_score,
                    "confidence": pattern_data["confidence_base"] * match_score
                })
        
        # Sort by confidence
        matches.sort(key=lambda x: x["confidence"], reverse=True)
        return matches
    
    def _calculate_confidence(self, pattern: Dict, diagnostics: Dict) -> float:
        """Calculate overall confidence"""
        base_confidence = pattern["confidence"]
        
        # Boosters
        if diagnostics.get("multiple_error_logs"):
            base_confidence += 0.05
        
        if diagnostics.get("consistent_failures"):
            base_confidence += 0.10
        
        # Limiters
        if diagnostics.get("conflicting_symptoms"):
            base_confidence -= 0.10
        
        return min(0.99, max(0.3, base_confidence))
    
    def _check_consistency(self, diagnostics: Dict) -> float:
        """Check how consistent symptoms are"""
        return 0.8  # Simplified for now
    
    def _check_historical_precedent(self, diagnostics: Dict) -> float:
        """Check if issue matches historical patterns"""
        return 0.7  # Simplified for now
    
    def _generate_prevention_tips(self, cause: str) -> List[str]:
        """Generate prevention recommendations"""
        tips = {
            "Malware infection detected": [
                "Keep antivirus software updated",
                "Avoid clicking suspicious links",
                "Use strong, unique passwords",
                "Enable Windows Defender real-time protection"
            ],
            "Disk exhaustion - insufficient free space": [
                "Maintain at least 15% free disk space",
                "Regular cleanup of temporary files",
                "Archive old files to external storage",
                "Monitor disk usage monthly"
            ],
            "Application memory leak identified": [
                "Keep all applications updated",
                "Monitor memory usage regularly",
                "Restart long-running processes weekly",
                "Update device drivers regularly"
            ]
        }
        
        return tips.get(cause, ["Monitor system health regularly", "Keep all software updated"])
    
    def _estimate_fix_time(self, pattern_name: str) -> str:
        """Estimate time to fix based on pattern"""
        estimates = {
            "malware_infection": "1-2 hours",
            "disk_exhaustion": "15-30 minutes",
            "memory_leak": "30 minutes - 1 hour",
            "network_config_issue": "15-30 minutes",
            "security_compromise": "45 minutes - 1 hour",
            "runaway_process": "5-10 minutes",
            "startup_configuration": "30-45 minutes",
            "driver_issue": "15-30 minutes"
        }
        
        return estimates.get(pattern_name, "30-60 minutes")
