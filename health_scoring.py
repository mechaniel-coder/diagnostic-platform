"""
System Health Scoring Module
Calculates overall system health percentage and component-level scores
"""

from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime, timezone
import json
from pathlib import Path


@dataclass
class ComponentScore:
    """Score for a single system component"""
    name: str  # "CPU", "Memory", "Disk", "Network", etc.
    score: float  # 0-100
    weight: float  # Importance weight (0-1)
    status: str  # "healthy", "warning", "critical"
    last_checked: str
    metrics: Dict[str, float]  # Component-specific metrics


@dataclass
class HealthReport:
    """Overall system health report"""
    session_id: str
    license_key: str
    timestamp: str
    overall_score: float  # 0-100
    health_status: str  # "excellent", "good", "fair", "poor"
    component_scores: List[ComponentScore]
    recommendation: str  # AI-generated recommendation
    trend: str  # "improving", "stable", "degrading"


class HealthScorer:
    """Calculate system health based on diagnostic results"""

    # Default weights for components (sum = 1.0)
    DEFAULT_WEIGHTS = {
        "cpu": 0.15,
        "memory": 0.20,
        "disk": 0.20,
        "network": 0.15,
        "security": 0.15,
        "system_stability": 0.10,
        "driver_health": 0.05,
    }

    def __init__(self, weights: Optional[Dict[str, float]] = None):
        self.weights = weights or self.DEFAULT_WEIGHTS
        
    def calculate_overall_health(
        self,
        diagnostic_results: Dict,
        historical_scores: Optional[List[float]] = None
    ) -> HealthReport:
        """
        Calculate overall system health from diagnostic results
        
        Args:
            diagnostic_results: Results from diagnostic engine
            historical_scores: Previous health scores for trend analysis
            
        Returns:
            HealthReport with overall score and component breakdown
        """
        components = self._extract_component_scores(diagnostic_results)
        
        # Calculate weighted average
        overall_score = self._calculate_weighted_average(components)
        
        # Determine health status
        health_status = self._score_to_status(overall_score)
        
        # Determine trend
        trend = self._calculate_trend(overall_score, historical_scores or [])
        
        # Generate recommendation
        recommendation = self._generate_recommendation(overall_score, components, trend)
        
        report = HealthReport(
            session_id=diagnostic_results.get("session_id", "unknown"),
            license_key=diagnostic_results.get("license_key", "unknown"),
            timestamp=datetime.now(timezone.utc).isoformat(),
            overall_score=overall_score,
            health_status=health_status,
            component_scores=components,
            recommendation=recommendation,
            trend=trend
        )
        
        return report

    def _extract_component_scores(self, diagnostic_results: Dict) -> List[ComponentScore]:
        """Extract and score individual system components"""
        components = []
        
        # CPU Score
        cpu_score = self._calculate_cpu_score(diagnostic_results.get("cpu", {}))
        components.append(cpu_score)
        
        # Memory Score
        memory_score = self._calculate_memory_score(diagnostic_results.get("memory", {}))
        components.append(memory_score)
        
        # Disk Score
        disk_score = self._calculate_disk_score(diagnostic_results.get("disk", {}))
        components.append(disk_score)
        
        # Network Score
        network_score = self._calculate_network_score(diagnostic_results.get("network", {}))
        components.append(network_score)
        
        # Security Score
        security_score = self._calculate_security_score(diagnostic_results.get("security", {}))
        components.append(security_score)
        
        # System Stability Score
        stability_score = self._calculate_stability_score(diagnostic_results.get("system", {}))
        components.append(stability_score)
        
        # Driver Health Score
        driver_score = self._calculate_driver_score(diagnostic_results.get("drivers", {}))
        components.append(driver_score)
        
        return components

    def _calculate_cpu_score(self, cpu_data: Dict) -> ComponentScore:
        """Score CPU health: temperature, usage, core count"""
        metrics = {}
        score = 100.0
        
        # Temperature check (0-100, >85°C is critical)
        temp = cpu_data.get("temperature", 50)
        metrics["temperature_c"] = temp
        if temp > 85:
            score -= 30
        elif temp > 75:
            score -= 15
        elif temp > 65:
            score -= 5
        
        # Usage average
        usage = cpu_data.get("usage_percent", 30)
        metrics["usage_percent"] = usage
        if usage > 95:
            score -= 20
        elif usage > 85:
            score -= 10
        
        status = "critical" if score < 50 else ("warning" if score < 75 else "healthy")
        
        return ComponentScore(
            name="CPU",
            score=max(0, score),
            weight=self.weights["cpu"],
            status=status,
            last_checked=datetime.now(timezone.utc).isoformat(),
            metrics=metrics
        )

    def _calculate_memory_score(self, memory_data: Dict) -> ComponentScore:
        """Score memory health: usage %, available RAM,errors"""
        metrics = {}
        score = 100.0
        
        # Memory usage
        usage_percent = memory_data.get("usage_percent", 50)
        metrics["usage_percent"] = usage_percent
        if usage_percent > 95:
            score -= 30
        elif usage_percent > 85:
            score -= 15
        elif usage_percent > 75:
            score -= 5
        
        # Available RAM (GB)
        available_gb = memory_data.get("available_gb", 4)
        metrics["available_gb"] = available_gb
        if available_gb < 1:
            score -= 20
        
        # Memory errors
        errors = memory_data.get("errors_detected", 0)
        metrics["errors"] = errors
        if errors > 0:
            score -= (min(errors, 3) * 10)
        
        status = "critical" if score < 50 else ("warning" if score < 75 else "healthy")
        
        return ComponentScore(
            name="Memory",
            score=max(0, score),
            weight=self.weights["memory"],
            status=status,
            last_checked=datetime.now(timezone.utc).isoformat(),
            metrics=metrics
        )

    def _calculate_disk_score(self, disk_data: Dict) -> ComponentScore:
        """Score disk health: usage %, S.M.A.R.T. status, errors"""
        metrics = {}
        score = 100.0
        
        # Disk usage
        usage_percent = disk_data.get("usage_percent", 50)
        metrics["usage_percent"] = usage_percent
        if usage_percent > 95:
            score -= 25
        elif usage_percent > 90:
            score -= 15
        elif usage_percent > 80:
            score -= 5
        
        # S.M.A.R.T. status
        smart_status = disk_data.get("smart_status", "healthy")
        metrics["smart_status"] = smart_status
        if smart_status == "critical":
            score -= 40
        elif smart_status == "warning":
            score -= 20
        
        # Bad sectors
        bad_sectors = disk_data.get("bad_sectors", 0)
        metrics["bad_sectors"] = bad_sectors
        if bad_sectors > 0:
            score -= (min(bad_sectors, 3) * 15)
        
        status = "critical" if score < 50 else ("warning" if score < 75 else "healthy")
        
        return ComponentScore(
            name="Disk",
            score=max(0, score),
            weight=self.weights["disk"],
            status=status,
            last_checked=datetime.now(timezone.utc).isoformat(),
            metrics=metrics
        )

    def _calculate_network_score(self, network_data: Dict) -> ComponentScore:
        """Score network health: connectivity, latency, packet loss"""
        metrics = {}
        score = 100.0
        
        # Connectivity
        connected = network_data.get("internet_connected", True)
        metrics["connected"] = connected
        if not connected:
            score -= 30
        
        # Latency (ms)
        latency = network_data.get("latency_ms", 50)
        metrics["latency_ms"] = latency
        if latency > 200:
            score -= 15
        elif latency > 100:
            score -= 5
        
        # Packet loss (%)
        packet_loss = network_data.get("packet_loss_percent", 0)
        metrics["packet_loss_percent"] = packet_loss
        if packet_loss > 10:
            score -= 20
        elif packet_loss > 5:
            score -= 10
        
        status = "critical" if score < 50 else ("warning" if score < 75 else "healthy")
        
        return ComponentScore(
            name="Network",
            score=max(0, score),
            weight=self.weights["network"],
            status=status,
            last_checked=datetime.now(timezone.utc).isoformat(),
            metrics=metrics
        )

    def _calculate_security_score(self, security_data: Dict) -> ComponentScore:
        """Score security: malware detection, firewall, updates"""
        metrics = {}
        score = 100.0
        
        # Malware detected
        malware_found = security_data.get("malware_detected", 0)
        metrics["malware_detected"] = malware_found
        if malware_found > 0:
            score -= (min(malware_found, 5) * 15)
        
        # Firewall status
        firewall_enabled = security_data.get("firewall_enabled", True)
        metrics["firewall_enabled"] = firewall_enabled
        if not firewall_enabled:
            score -= 20
        
        # Windows updates pending
        updates_available = security_data.get("updates_pending", 0)
        metrics["updates_pending"] = updates_available
        if updates_available > 10:
            score -= 15
        elif updates_available > 0:
            score -= 5
        
        status = "critical" if score < 50 else ("warning" if score < 75 else "healthy")
        
        return ComponentScore(
            name="Security",
            score=max(0, score),
            weight=self.weights["security"],
            status=status,
            last_checked=datetime.now(timezone.utc).isoformat(),
            metrics=metrics
        )

    def _calculate_stability_score(self, system_data: Dict) -> ComponentScore:
        """Score system stability: crashes, errors, uptime"""
        metrics = {}
        score = 100.0
        
        # Uptime (hours)
        uptime_hours = system_data.get("uptime_hours", 100)
        metrics["uptime_hours"] = uptime_hours
        # Uptime < 24 hours suggests recent crash
        if uptime_hours < 24:
            score -= 15
        
        # Recent crashes
        crash_count = system_data.get("crash_count_7d", 0)
        metrics["crashes_7d"] = crash_count
        if crash_count > 3:
            score -= 25
        elif crash_count > 0:
            score -= 10
        
        # Error log entries
        error_count = system_data.get("error_count_7d", 0)
        metrics["errors_7d"] = error_count
        if error_count > 100:
            score -= 15
        elif error_count > 50:
            score -= 8
        
        status = "critical" if score < 50 else ("warning" if score < 75 else "healthy")
        
        return ComponentScore(
            name="System Stability",
            score=max(0, score),
            weight=self.weights["system_stability"],
            status=status,
            last_checked=datetime.now(timezone.utc).isoformat(),
            metrics=metrics
        )

    def _calculate_driver_score(self, driver_data: Dict) -> ComponentScore:
        """Score driver health: outdated, missing, corrupted drivers"""
        metrics = {}
        score = 100.0
        
        # Outdated drivers
        outdated = driver_data.get("outdated_count", 0)
        metrics["outdated"] = outdated
        if outdated > 5:
            score -= 20
        elif outdated > 0:
            score -= 10
        
        # Missing critical drivers
        missing = driver_data.get("missing_count", 0)
        metrics["missing"] = missing
        if missing > 0:
            score -= 25
        
        # Corrupted drivers
        corrupted = driver_data.get("corrupted_count", 0)
        metrics["corrupted"] = corrupted
        if corrupted > 0:
            score -= 30
        
        status = "critical" if score < 50 else ("warning" if score < 75 else "healthy")
        
        return ComponentScore(
            name="Drivers",
            score=max(0, score),
            weight=self.weights["driver_health"],
            status=status,
            last_checked=datetime.now(timezone.utc).isoformat(),
            metrics=metrics
        )

    def _calculate_weighted_average(self, components: List[ComponentScore]) -> float:
        """Calculate weighted average of component scores"""
        total_score = sum(comp.score * comp.weight for comp in components)
        total_weight = sum(comp.weight for comp in components)
        return total_score / total_weight if total_weight > 0 else 0

    def _score_to_status(self, score: float) -> str:
        """Convert score to health status"""
        if score >= 90:
            return "excellent"
        elif score >= 75:
            return "good"
        elif score >= 60:
            return "fair"
        else:
            return "poor"

    def _calculate_trend(self, current_score: float, historical_scores: List[float]) -> str:
        """Determine if health is improving, stable, or degrading"""
        if not historical_scores or len(historical_scores) < 2:
            return "stable"
        
        # Compare recent average to older average
        recent_avg = sum(historical_scores[-3:]) / min(3, len(historical_scores[-3:]))
        older_avg = sum(historical_scores[:-3]) / min(len(historical_scores) - 3, len(historical_scores)) if len(historical_scores) > 3 else recent_avg
        
        diff = current_score - recent_avg
        if diff > 5:
            return "improving"
        elif diff < -5:
            return "degrading"
        else:
            return "stable"

    def _generate_recommendation(
        self,
        overall_score: float,
        components: List[ComponentScore],
        trend: str
    ) -> str:
        """Generate AI-like recommendation based on health"""
        critical_components = [c for c in components if c.status == "critical"]
        warning_components = [c for c in components if c.status == "warning"]
        
        if overall_score >= 90:
            return "System is in excellent condition. Continue regular maintenance schedule."
        elif overall_score >= 75:
            if warning_components:
                comp_names = ", ".join([c.name for c in warning_components])
                return f"System is healthy. Monitor {comp_names} for potential issues."
            return "System is in good condition. Maintain regular maintenance."
        elif overall_score >= 60:
            if critical_components or len(warning_components) > 2:
                return "System requires attention. Run recommended repairs and apply pending updates."
            return "System performance is declining. Schedule maintenance soon."
        else:
            comp_names = ", ".join([c.name for c in critical_components])
            return f"CRITICAL: {comp_names} require immediate attention. Run repairs immediately."
