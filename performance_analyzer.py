"""
Performance Analyzer
Analyzes performance trends and provides optimization recommendations
"""

from dataclasses import dataclass
from typing import List, Dict, Optional
from datetime import datetime, timedelta
import math

@dataclass
class PerformanceTrend:
    """Performance trend analysis"""
    metric: str
    current_value: float
    trend_direction: str  # up, down, stable
    trend_percentage: float  # % change
    average_value: float
    peak_value: float
    valley_value: float
    trend_days: int
    forecast_30days: float

class PerformanceAnalyzer:
    """Analyze performance trends and patterns"""
    
    def analyze_trends(self, 
                      metric_history: Dict[str, List[float]],
                      metric_names: Optional[List[str]] = None) -> List[PerformanceTrend]:
        """Analyze performance trends over time"""
        
        trends = []
        
        metrics_to_analyze = metric_names or list(metric_history.keys())
        
        for metric in metrics_to_analyze:
            if metric not in metric_history:
                continue
            
            values = metric_history[metric]
            if len(values) < 2:
                continue
            
            trend = self._analyze_metric_trend(metric, values)
            trends.append(trend)
        
        return trends
    
    def _analyze_metric_trend(self, metric: str, values: List[float]) -> PerformanceTrend:
        """Analyze trend for single metric"""
        
        # Calculate statistics
        avg = sum(values) / len(values) if values else 0
        peak = max(values) if values else 0
        valley = min(values) if values else 0
        
        # Calculate trend
        if len(values) >= 2:
            recent = values[-1]
            old = values[0]
            trend_pct = ((recent - old) / old * 100) if old != 0 else 0
        else:
            trend_pct = 0
            recent = values[0] if values else 0
        
        # Determine direction
        if trend_pct > 2:
            direction = "up"
        elif trend_pct < -2:
            direction = "down"
        else:
            direction = "stable"
        
        # Calculate slope for forecast
        slope = self._calculate_slope(values)
        forecast_30 = values[-1] + (slope * 30) if values else 0
        
        return PerformanceTrend(
            metric=metric,
            current_value=values[-1] if values else 0,
            trend_direction=direction,
            trend_percentage=trend_pct,
            average_value=avg,
            peak_value=peak,
            valley_value=valley,
            trend_days=len(values),
            forecast_30days=forecast_30
        )
    
    def _calculate_slope(self, values: List[float]) -> float:
        """Calculate trend slope"""
        
        if len(values) < 2:
            return 0
        
        n = len(values)
        x = list(range(n))
        
        x_mean = sum(x) / n
        y_mean = sum(values) / n
        
        numerator = sum((x[i] - x_mean) * (values[i] - y_mean) for i in range(n))
        denominator = sum((x[i] - x_mean) ** 2 for i in range(n))
        
        return numerator / denominator if denominator != 0 else 0
    
    def get_performance_score(self, diagnostics: Dict) -> float:
        """Calculate overall performance score (0-100)"""
        
        score = 100
        
        # CPU impact
        cpu = diagnostics.get("cpu", {}).get("usage", 0)
        if cpu > 80:
            score -= (cpu - 80) * 0.5
        
        # Memory impact
        memory = diagnostics.get("memory", {}).get("usage", 0)
        if memory > 85:
            score -= (memory - 85) * 0.6
        
        # Disk impact
        disk = diagnostics.get("disk", {}).get("usage", 0)
        if disk > 90:
            score -= (disk - 90) * 1.0
        
        # Boot time impact
        boot_time_ms = diagnostics.get("boot_time_ms", 0)
        if boot_time_ms > 180000:  # > 3 minutes
            score -= 10
        elif boot_time_ms > 120000:  # > 2 minutes
            score -= 5
        
        # Network impact
        latency = diagnostics.get("network", {}).get("latency_ms", 0)
        if latency > 100:
            score -= min(10, (latency - 100) / 10)
        
        return max(0, min(100, score))
    
    def get_optimization_recommendations(self, trends: List[PerformanceTrend]) -> List[str]:
        """Get optimization recommendations based on trends"""
        
        recommendations = []
        
        for trend in trends:
            if trend.metric == "cpu" and trend.trend_direction == "up":
                recommendations.append(
                    f"CPU trending up {trend.trend_percentage:.1f}% - monitor for runaway processes"
                )
            
            elif trend.metric == "memory" and trend.trend_direction == "up":
                recommendations.append(
                    f"Memory trending up {trend.trend_percentage:.1f}% - investigate for memory leaks"
                )
            
            elif trend.metric == "disk" and trend.trend_direction == "up":
                recommendations.append(
                    f"Disk usage trending up {trend.trend_percentage:.1f}% - plan for storage expansion"
                )
            
            # Alert if approaching limits
            if trend.metric in ["disk", "memory"] and trend.current_value > 80:
                recommendations.append(
                    f"{trend.metric.upper()} at {trend.current_value:.0f}% - take action soon"
                )
        
        return recommendations
    
    def compare_periods(self, 
                       period1_values: Dict[str, List[float]],
                       period2_values: Dict[str, List[float]]) -> Dict:
        """Compare performance between two time periods"""
        
        comparison = {}
        
        for metric in period1_values.keys():
            if metric not in period2_values:
                continue
            
            p1 = period1_values[metric]
            p2 = period2_values[metric]
            
            p1_avg = sum(p1) / len(p1) if p1 else 0
            p2_avg = sum(p2) / len(p2) if p2 else 0
            
            improvement = ((p1_avg - p2_avg) / p1_avg * 100) if p1_avg != 0 else 0
            
            comparison[metric] = {
                "period1_average": p1_avg,
                "period2_average": p2_avg,
                "improvement_percent": improvement,
                "improved": improvement > 0
            }
        
        return comparison
    
    def detect_performance_anomalies(self, 
                                    metric_history: Dict[str, List[float]]) -> Dict[str, List[Dict]]:
        """Detect anomalies in metric history"""
        
        anomalies = {}
        
        for metric, values in metric_history.items():
            if len(values) < 5:
                continue
            
            # Calculate mean and std dev
            mean = sum(values) / len(values)
            variance = sum((v - mean) ** 2 for v in values) / len(values)
            std_dev = math.sqrt(variance)
            
            # Find values outside 2 standard deviations
            metric_anomalies = []
            for i, value in enumerate(values):
                z_score = (value - mean) / std_dev if std_dev > 0 else 0
                
                if abs(z_score) > 2:
                    metric_anomalies.append({
                        "index": i,
                        "value": value,
                        "z_score": z_score,
                        "deviation_from_mean": value - mean,
                        "severity": "critical" if abs(z_score) > 3 else "warning"
                    })
            
            if metric_anomalies:
                anomalies[metric] = metric_anomalies
        
        return anomalies
