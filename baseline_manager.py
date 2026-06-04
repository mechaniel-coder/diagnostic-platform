"""
Performance Baseline Module
Capture and compare system performance metrics over time
"""

from typing import Dict, Optional, List, Tuple
from dataclasses import dataclass, field
from datetime import datetime, timezone, timedelta
import json
from pathlib import Path
import statistics


@dataclass
class PerformanceMetrics:
    """Single snapshot of performance metrics"""
    timestamp: str
    cpu_usage: float
    memory_usage: float
    disk_usage: float
    disk_read_mb_s: float
    disk_write_mb_s: float
    network_in_mb_s: float
    network_out_mb_s: float
    system_uptime_hours: int
    process_count: int


@dataclass
class Baseline:
    """Performance baseline for comparison"""
    baseline_id: str
    license_key: str
    client_id: str
    name: str
    created_at: str
    
    # Baseline values (averages)
    avg_cpu_usage: float
    avg_memory_usage: float
    avg_disk_usage: float
    avg_network_usage: float
    
    # Normal ranges (std dev)
    cpu_std_dev: float
    memory_std_dev: float
    
    # Percentiles for anomaly detection
    cpu_p95: float
    memory_p95: float
    
    num_samples: int
    period_days: int


class BaselineManager:
    """Manage performance baselines for anomaly detection"""

    def __init__(self, storage_path: Optional[str] = None):
        if storage_path is None:
            storage_path = str(Path.home() / "DiagnosticPlatform" / "baselines")
        
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)

    def create_baseline(
        self,
        license_key: str,
        client_id: str,
        name: str,
        metrics_history: List[PerformanceMetrics]
    ) -> Baseline:
        """Create a baseline from historical metrics"""
        
        if not metrics_history:
            raise ValueError("Cannot create baseline without metrics")
        
        # Calculate statistics
        cpu_values = [m.cpu_usage for m in metrics_history]
        memory_values = [m.memory_usage for m in metrics_history]
        network_values = [
            m.network_in_mb_s + m.network_out_mb_s 
            for m in metrics_history
        ]
        
        baseline = Baseline(
            baseline_id=f"baseline_{license_key}_{client_id}",
            license_key=license_key,
            client_id=client_id,
            name=name,
            created_at=datetime.now(timezone.utc).isoformat(),
            
            # Averages
            avg_cpu_usage=statistics.mean(cpu_values),
            avg_memory_usage=statistics.mean(memory_values),
            avg_disk_usage=metrics_history[-1].disk_usage,  # Latest
            avg_network_usage=statistics.mean(network_values),
            
            # Standard deviations
            cpu_std_dev=statistics.stdev(cpu_values) if len(cpu_values) > 1 else 0,
            memory_std_dev=statistics.stdev(memory_values) if len(memory_values) > 1 else 0,
            
            # 95th percentiles
            cpu_p95=self._percentile(cpu_values, 95),
            memory_p95=self._percentile(memory_values, 95),
            
            num_samples=len(metrics_history),
            period_days=14  # Assuming 14-day baseline
        )
        
        self._save_baseline(baseline)
        return baseline

    def get_baseline(self, license_key: str, client_id: str) -> Optional[Baseline]:
        """Retrieve baseline for a client"""
        baseline_id = f"baseline_{license_key}_{client_id}"
        baseline_file = self.storage_path / f"{baseline_id}.json"
        
        if not baseline_file.exists():
            return None
        
        try:
            data = json.loads(baseline_file.read_text())
            return self._dict_to_baseline(data)
        except Exception:
            return None

    def detect_anomalies(
        self,
        license_key: str,
        client_id: str,
        current_metrics: PerformanceMetrics
    ) -> Dict[str, bool]:
        """Check if current metrics deviate from baseline"""
        
        baseline = self.get_baseline(license_key, client_id)
        if not baseline:
            return {}  # No baseline for comparison
        
        anomalies = {}
        
        # CPU anomaly: Beyond P95
        if current_metrics.cpu_usage > baseline.cpu_p95 * 1.2:  # 20% above P95
            anomalies["cpu_spike"] = True
        
        # Memory anomaly
        if current_metrics.memory_usage > baseline.memory_p95 * 1.2:
            anomalies["memory_spike"] = True
        
        # Memory leak detection (consistent growth)
        if current_metrics.memory_usage > baseline.avg_memory_usage + (baseline.memory_std_dev * 3):
            anomalies["possible_memory_leak"] = True
        
        # Disk space anomaly (rapid growth)
        if current_metrics.disk_usage > baseline.avg_disk_usage + 5:  # 5% growth
            anomalies["disk_growth"] = True
        
        return anomalies

    def get_performance_trend(
        self,
        license_key: str,
        client_id: str,
        metrics_history: List[PerformanceMetrics],
        metric_type: str = "cpu"  # cpu, memory, disk
    ) -> Dict[str, float]:
        """Analyze performance trend (improving/degrading)"""
        
        if not metrics_history or len(metrics_history) < 2:
            return {"trend": "insufficient_data"}
        
        baseline = self.get_baseline(license_key, client_id)
        
        # Get values for metric type
        if metric_type == "cpu":
            values = [m.cpu_usage for m in metrics_history]
            baseline_value = baseline.avg_cpu_usage if baseline else None
        elif metric_type == "memory":
            values = [m.memory_usage for m in metrics_history]
            baseline_value = baseline.avg_memory_usage if baseline else None
        elif metric_type == "disk":
            values = [m.disk_usage for m in metrics_history]
            baseline_value = baseline.avg_disk_usage if baseline else None
        else:
            return {}
        
        # Calculate trend
        first_half_avg = statistics.mean(values[:len(values)//2])
        second_half_avg = statistics.mean(values[len(values)//2:])
        
        trend_direction = "improving" if second_half_avg < first_half_avg else "degrading"
        trend_magnitude = abs(second_half_avg - first_half_avg)
        
        result = {
            "trend": trend_direction,
            "magnitude_percent": (trend_magnitude / first_half_avg * 100) if first_half_avg > 0 else 0,
            "current_avg": second_half_avg,
        }
        
        if baseline_value:
            result["vs_baseline"] = (second_half_avg - baseline_value) / baseline_value * 100 if baseline_value > 0 else 0
        
        return result

    def get_performance_report(
        self,
        license_key: str,
        client_id: str,
        metrics_history: List[PerformanceMetrics]
    ) -> Dict:
        """Generate comprehensive performance report"""
        
        if not metrics_history:
            return {}
        
        baseline = self.get_baseline(license_key, client_id)
        
        cpu_values = [m.cpu_usage for m in metrics_history]
        memory_values = [m.memory_usage for m in metrics_history]
        
        report = {
            "period": {
                "start": metrics_history[0].timestamp,
                "end": metrics_history[-1].timestamp,
                "samples": len(metrics_history)
            },
            "cpu": {
                "average": statistics.mean(cpu_values),
                "min": min(cpu_values),
                "max": max(cpu_values),
                "p95": self._percentile(cpu_values, 95),
                "vs_baseline": (statistics.mean(cpu_values) - baseline.avg_cpu_usage) if baseline else None
            },
            "memory": {
                "average": statistics.mean(memory_values),
                "min": min(memory_values),
                "max": max(memory_values),
                "p95": self._percentile(memory_values, 95),
                "vs_baseline": (statistics.mean(memory_values) - baseline.avg_memory_usage) if baseline else None
            },
            "disk": {
                "latest_usage": metrics_history[-1].disk_usage
            },
            "summary": self._get_performance_summary(metrics_history, baseline)
        }
        
        return report

    def _percentile(self, values: List[float], percentile: int) -> float:
        """Calculate percentile of values"""
        if not values:
            return 0
        sorted_values = sorted(values)
        index = (percentile / 100) * (len(sorted_values) - 1)
        lower = int(index)
        upper = lower + 1
        
        if upper >= len(sorted_values):
            return sorted_values[-1]
        
        # Linear interpolation
        weight = index - lower
        return sorted_values[lower] * (1 - weight) + sorted_values[upper] * weight

    def _get_performance_summary(
        self,
        metrics_history: List[PerformanceMetrics],
        baseline: Optional[Baseline]
    ) -> str:
        """Generate human-readable summary"""
        
        if not metrics_history:
            return "No data available"
        
        cpu_avg = statistics.mean([m.cpu_usage for m in metrics_history])
        memory_avg = statistics.mean([m.memory_usage for m in metrics_history])
        
        summary = f"Average CPU: {cpu_avg:.1f}%, Memory: {memory_avg:.1f}%"
        
        if baseline:
            cpu_diff = cpu_avg - baseline.avg_cpu_usage
            if cpu_diff > baseline.cpu_std_dev * 1.5:
                summary += " [CPU above baseline]"
            elif cpu_diff < -baseline.cpu_std_dev * 1.5:
                summary += " [CPU better than baseline]"
        
        return summary

    def _save_baseline(self, baseline: Baseline):
        """Save baseline to file"""
        baseline_id = baseline.baseline_id
        baseline_file = self.storage_path / f"{baseline_id}.json"
        
        data = {
            "baseline_id": baseline.baseline_id,
            "license_key": baseline.license_key,
            "client_id": baseline.client_id,
            "name": baseline.name,
            "created_at": baseline.created_at,
            "avg_cpu_usage": baseline.avg_cpu_usage,
            "avg_memory_usage": baseline.avg_memory_usage,
            "avg_disk_usage": baseline.avg_disk_usage,
            "avg_network_usage": baseline.avg_network_usage,
            "cpu_std_dev": baseline.cpu_std_dev,
            "memory_std_dev": baseline.memory_std_dev,
            "cpu_p95": baseline.cpu_p95,
            "memory_p95": baseline.memory_p95,
            "num_samples": baseline.num_samples,
            "period_days": baseline.period_days
        }
        
        baseline_file.write_text(json.dumps(data, indent=2))

    def _dict_to_baseline(self, data: Dict) -> Baseline:
        """Convert dict to Baseline object"""
        return Baseline(
            baseline_id=data["baseline_id"],
            license_key=data["license_key"],
            client_id=data["client_id"],
            name=data["name"],
            created_at=data["created_at"],
            avg_cpu_usage=data["avg_cpu_usage"],
            avg_memory_usage=data["avg_memory_usage"],
            avg_disk_usage=data["avg_disk_usage"],
            avg_network_usage=data["avg_network_usage"],
            cpu_std_dev=data["cpu_std_dev"],
            memory_std_dev=data["memory_std_dev"],
            cpu_p95=data["cpu_p95"],
            memory_p95=data["memory_p95"],
            num_samples=data["num_samples"],
            period_days=data["period_days"]
        )
