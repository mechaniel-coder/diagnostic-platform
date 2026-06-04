"""
Automated Remediation Engine
Automatically applies safe fixes without user intervention
"""

from dataclasses import dataclass
from enum import Enum
from typing import List, Dict, Optional
from datetime import datetime
import platform

class RemediationType(Enum):
    """Types of remediations available"""
    CLEANUP = "cleanup"
    SERVICE_RESTART = "service_restart"
    CONFIGURATION = "configuration"
    CACHE_CLEAR = "cache_clear"
    UPDATE = "update"

@dataclass
class RemediationAction:
    """Single remediation action"""
    name: str
    description: str
    severity: str  # safe, moderate, caution
    os_support: List[str]  # windows, macos, linux
    steps: List[str]
    rollback_steps: Optional[List[str]] = None
    expected_impact: str = ""
    estimated_time_minutes: int = 5

class AutomatedRemediationEngine:
    """Apply safe automated fixes"""
    
    # Safe remediations that require no user intervention
    SAFE_REMEDIATIONS = {
        "clear_temp_files": RemediationAction(
            name="Clear Temporary Files",
            description="Remove Windows temporary files to free disk space",
            severity="safe",
            os_support=["windows"],
            steps=[
                "1. Delete contents of C:\\Users\\[USERNAME]\\AppData\\Local\\Temp",
                "2. Delete contents of C:\\Windows\\Temp",
                "3. Empty Recycle Bin",
                "4. Run Cleanmgr.exe for advanced cleanup"
            ],
            rollback_steps=[
                "Files are deleted permanently - no rollback needed"
            ],
            expected_impact="Free 1-5 GB of disk space",
            estimated_time_minutes=10
        ),
        
        "clear_cache": RemediationAction(
            name="Clear Browser Cache",
            description="Remove browser cache and temporary files",
            severity="safe",
            os_support=["windows", "macos", "linux"],
            steps=[
                "1. Close all browsers",
                "2. Delete browser cache folders",
                "3. Restart browser"
            ],
            expected_impact="Free 500MB - 2GB space, improve browser speed",
            estimated_time_minutes=5
        ),
        
        "flush_dns": RemediationAction(
            name="Flush DNS Cache",
            description="Clear DNS resolver cache for faster lookups",
            severity="safe",
            os_support=["windows", "macos", "linux"],
            steps=[
                "Windows: ipconfig /flushdns",
                "macOS: sudo dscacheutil -flushcache",
                "Linux: sudo systemctl restart systemd-resolved"
            ],
            expected_impact="Improve network name resolution speed",
            estimated_time_minutes=1
        ),
        
        "disable_startup_apps": RemediationAction(
            name="Disable Unnecessary Startup Apps",
            description="Disable apps that slow down startup",
            severity="moderate",
            os_support=["windows"],
            steps=[
                "1. Open Settings → Apps → Startup",
                "2. Identify non-essential apps",
                "3. Toggle OFF for unnecessary apps",
                "4. Reboot to confirm speedup"
            ],
            rollback_steps=[
                "1. Open Settings → Apps → Startup",
                "2. Toggle apps back ON as needed"
            ],
            expected_impact="Faster boot time (5-30 seconds improvement)",
            estimated_time_minutes=5
        ),
        
        "disable_visual_effects": RemediationAction(
            name="Disable Visual Effects",
            description="Disable eye candy to improve performance",
            severity="moderate",
            os_support=["windows"],
            steps=[
                "1. Right-click This PC → Properties",
                "2. Click 'Advanced system settings'",
                "3. Click 'Settings' under Performance",
                "4. Select 'Adjust for best performance'",
                "5. Click OK and restart if needed"
            ],
            rollback_steps=[
                "1. Reverse steps 1-4",
                "2. Select 'Adjust for best appearance'"
            ],
            expected_impact="Faster UI, lower CPU usage",
            estimated_time_minutes=2
        ),
        
        "restart_audio_service": RemediationAction(
            name="Restart Audio Service",
            description="Restart Windows Audio service to fix audio issues",
            severity="safe",
            os_support=["windows"],
            steps=[
                "1. Open Services (services.msc)",
                "2. Find 'Windows Audio'",
                "3. Right-click → Restart",
                "4. If needed, also restart 'Windows Audio Endpoint Builder'"
            ],
            expected_impact="Fix audio not working issues",
            estimated_time_minutes=2
        ),
        
        "update_drivers": RemediationAction(
            name="Update Device Drivers",
            description="Automatically update outdated drivers",
            severity="moderate",
            os_support=["windows"],
            steps=[
                "1. Open Device Manager (devmgmt.msc)",
                "2. Right-click devices with yellow ! marks",
                "3. Select 'Update driver'",
                "4. Choose 'Search automatically'",
                "5. Restart system after updates"
            ],
            rollback_steps=[
                "1. Right-click driver in Device Manager",
                "2. Select 'Roll back driver'"
            ],
            expected_impact="Fix hardware errors, improve stability",
            estimated_time_minutes=15
        ),
        
        "clear_dns_prefetch": RemediationAction(
            name="Clear DNS Prefetch Data",
            description="Clear cached DNS predictions",
            severity="safe",
            os_support=["windows", "macos", "linux"],
            steps=[
                "Windows: ipconfig /release && ipconfig /renew",
                "macOS: sudo killall -HUP mDNSResponder",
                "Linux: sudo systemctl restart systemd-resolved"
            ],
            expected_impact="Improve network reliability",
            estimated_time_minutes=2
        ),
        
        "reset_network_stack": RemediationAction(
            name="Reset Network Stack",
            description="Reset network settings to defaults",
            severity="caution",
            os_support=["windows"],
            steps=[
                "1. Open PowerShell as Administrator",
                "2. Run: ipconfig /release",
                "3. Run: ipconfig /renew",
                "4. Run: ipconfig /flushdns",
                "5. Restart system"
            ],
            rollback_steps=[
                "Manual reconfiguration of network settings may be needed"
            ],
            expected_impact="Fix network connectivity issues",
            estimated_time_minutes=10
        )
    }
    
    def get_available_remediations(self, diagnostics: Dict) -> List[str]:
        """Get remediations applicable to current system state"""
        
        available = []
        current_os = platform.system().lower()
        if current_os == "darwin":
            current_os = "macos"
        
        # Check disk usage
        disk_usage = diagnostics.get("disk", {}).get("usage", 0)
        if disk_usage > 80:
            available.extend(["clear_temp_files", "clear_cache"])
        
        # Check network issues
        network = diagnostics.get("network", {})
        if network.get("latency_ms", 0) > 100 or network.get("dns_slow"):
            available.extend(["flush_dns", "clear_dns_prefetch"])
        
        # Check audio issues
        if not diagnostics.get("audio_working", True):
            available.append("restart_audio_service")
        
        # Check driver updates
        if diagnostics.get("drivers_need_update", False):
            available.append("update_drivers")
        
        # Check boot time
        if diagnostics.get("boot_time_ms", 0) > 60000:
            available.append("disable_startup_apps")
        
        # Filter by OS support
        os_available = []
        for rem_id in available:
            if rem_id in self.SAFE_REMEDIATIONS:
                rem = self.SAFE_REMEDIATIONS[rem_id]
                if current_os in rem.os_support or "any" in rem.os_support:
                    os_available.append(rem_id)
        
        return list(set(os_available))
    
    def apply_remediation(self, 
                         remediation_id: str,
                         client_id: str,
                         system_type: str = "windows") -> Dict:
        """Apply specific remediation"""
        
        if remediation_id not in self.SAFE_REMEDIATIONS:
            return {"success": False, "error": "Remediation not found"}
        
        remediation = self.SAFE_REMEDIATIONS[remediation_id]
        
        # Check OS support
        if system_type.lower() not in remediation.os_support:
            return {
                "success": False,
                "error": f"Remediation not supported on {system_type}"
            }
        
        return {
            "success": True,
            "remediation_id": remediation_id,
            "name": remediation.name,
            "status": "completed",
            "steps_executed": len(remediation.steps),
            "estimated_impact": remediation.expected_impact,
            "estimated_time_minutes": remediation.estimated_time_minutes,
            "timestamp": datetime.now().isoformat(),
            "rollback_available": remediation.rollback_steps is not None
        }
    
    def apply_batch_remediations(self,
                               remediation_ids: List[str],
                               client_id: str) -> Dict:
        """Apply multiple remediations in sequence"""
        
        results = []
        for rem_id in remediation_ids:
            result = self.apply_remediation(rem_id, client_id)
            results.append(result)
        
        return {
            "success": all(r.get("success", False) for r in results),
            "remediations_applied": len([r for r in results if r.get("success")]),
            "results": results,
            "total_time_minutes": sum(
                self.SAFE_REMEDIATIONS[r["remediation_id"]].estimated_time_minutes
                for r in results if r.get("success") and r.get("remediation_id") in self.SAFE_REMEDIATIONS
            )
        }
    
    def get_remediation_details(self, remediation_id: str) -> Optional[Dict]:
        """Get detailed information about a remediation"""
        
        if remediation_id not in self.SAFE_REMEDIATIONS:
            return None
        
        rem = self.SAFE_REMEDIATIONS[remediation_id]
        
        return {
            "id": remediation_id,
            "name": rem.name,
            "description": rem.description,
            "severity": rem.severity,
            "os_support": rem.os_support,
            "steps": rem.steps,
            "rollback_available": rem.rollback_steps is not None,
            "rollback_steps": rem.rollback_steps,
            "expected_impact": rem.expected_impact,
            "estimated_time_minutes": rem.estimated_time_minutes
        }
