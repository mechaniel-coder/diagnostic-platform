"""
Predictive Alerts Engine
Uses statistical analysis and trends to predict issues before they occur
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Tuple
from datetime import datetime, timedelta
import math

@dataclass
class Prediction:
    """Prediction of future metric value"""
    metric: str
    current_value: float
    predicted_value: float
    prediction_time: str  # "in 1 hour", "tomorrow", etc.
    confidence: float  # 0-1
    time_to_threshold: Optional[str]  # When will it breach threshold
    severity: str  # info, warning, critical

class PredictiveAlertsEngine:
    """Predict future issues based on trends"""
    
    # Thresholds for different metrics
    ALERT_THRESHOLDS = {
        "cpu": 90,
        "memory": 90,
        "disk": 95,
        "temperature": 95,
        "network_latency": 200,
        "disk_io": 95
    }
    
    def predict_violations(self,
                          client_id: str,
                          metric_history: Dict[str, List[float]],
                          metric_timestamps: List[str],
                          thresholds: Optional[Dict] = None) -> List[Prediction]:
        """Predict when metrics will violate thresholds"""
        
        thresholds = thresholds or self.ALERT_THRESHOLDS
        predictions = []
        
        for metric, values in metric_history.items():
            if len(values) < 3:  # Need minimum data points
                continue
            
            # Calculate trend
            slope = self._calculate_slope(values)
            
            if slope > 0:  # Metric is increasing
                # Predict when it will hit threshold
                current_value = values[-1]
                threshold = thresholds.get(metric, 100)
                
                if current_value < threshold:
                    time_to_threshold = self._calculate_time_to_threshold(
                        current_value,
                        threshold,
                        slope,
                        len(values)  # Number of measurements
                    )
                    
                    if time_to_threshold and time_to_threshold > 0:
                        prediction = Prediction(
                            metric=metric,
                            current_value=current_value,
                            predicted_value=min(threshold + 5, 100),
                            prediction_time=self._format_time_estimate(time_to_threshold),
                            confidence=self._calculate_confidence(values, slope),
                            time_to_threshold=self._format_time_estimate(time_to_threshold),
                            severity=self._calculate_severity(current_value, threshold)
                        )
                        predictions.append(prediction)
        
        return predictions
    
    def _calculate_slope(self, values: List[float]) -> float:
        """Calculate trend slope using linear regression"""
        if len(values) < 2:
            return 0
        
        n = len(values)
        x = list(range(n))
        
        # Simple linear regression
        x_mean = sum(x) / n
        y_mean = sum(values) / n
        
        numerator = sum((x[i] - x_mean) * (values[i] - y_mean) for i in range(n))
        denominator = sum((x[i] - x_mean) ** 2 for i in range(n))
        
        if denominator == 0:
            return 0
        
        return numerator / denominator
    
    def _calculate_time_to_threshold(self,
                                    current_value: float,
                                    threshold: float,
                                    slope: float,
                                    num_measurements: int) -> Optional[float]:
        """Calculate hours until threshold violation"""
        
        if slope <= 0:
            return None
        
        # Estimate hours between measurements (assume 1 measurement per 5 minutes)
        hours_per_measurement = 5 / 60
        
        remaining_capacity = threshold - current_value
        hours_to_threshold = (remaining_capacity / slope) * hours_per_measurement
        
        return hours_to_threshold if hours_to_threshold > 0 else None
    
    def _calculate_confidence(self, values: List[float], slope: float) -> float:
        """Calculate confidence in prediction"""
        
        # Higher confidence if trend is consistent
        if len(values) < 3:
            return 0.5
        
        # Calculate coefficient of variation (consistency)
        mean = sum(values) / len(values)
        variance = sum((v - mean) ** 2 for v in values) / len(values)
        std_dev = math.sqrt(variance)
        
        cv = (std_dev / mean) if mean != 0 else 1
        
        # Lower CV = more consistent = higher confidence
        consistency_score = max(0.3, 1 - cv)
        
        # Higher slope = more aggressive trend = higher confidence
        slope_score = min(1.0, abs(slope) / 10)  # Normalize slope
        
        # Combined confidence
        return (consistency_score * 0.6) + (slope_score * 0.4)
    
    def _calculate_severity(self, current_value: float, threshold: float) -> str:
        """Determine severity based on how close to threshold"""
        
        percentage_of_threshold = (current_value / threshold) * 100
        
        if percentage_of_threshold >= 95:
            return "critical"
        elif percentage_of_threshold >= 85:
            return "warning"
        else:
            return "info"
    
    def _format_time_estimate(self, hours: float) -> str:
        """Format time estimate as human-readable string"""
        
        if hours < 0.083:  # < 5 minutes
            return "in less than 5 minutes"
        elif hours < 1:
            minutes = int(hours * 60)
            return f"in {minutes} minutes"
        elif hours < 24:
            return f"in {int(hours)} hours"
        else:
            days = int(hours / 24)
            return f"in {days} days"
    
    def generate_alert_message(self, prediction: Prediction) -> str:
        """Generate human-readable alert message"""
        
        return (
            f"⚠️ PREDICTIVE ALERT: {prediction.metric.upper()}\n"
            f"Current: {prediction.current_value:.1f}%\n"
            f"Predicted: {prediction.time_to_threshold}\n"
            f"Confidence: {prediction.confidence * 100:.0f}%\n"
            f"Severity: {prediction.severity.upper()}"
        )
    
    def get_recommendations(self, prediction: Prediction) -> List[str]:
        """Get recommendations based on prediction"""
        
        recommendations = {
            "cpu": [
                "Close unnecessary applications",
                "Check Task Manager for high CPU processes",
                "Update drivers and BIOS",
                "Consider system upgrade if trend continues"
            ],
            "memory": [
                "Restart system to free memory",
                "Close memory-intensive applications",
                "Check for memory leaks using Performance Monitor",
                "Add more RAM if usage consistently high"
            ],
            "disk": [
                "Delete unnecessary files",
                "Empty Recycle Bin",
                "Run Disk Cleanup utility",
                "Archive old data to external storage",
                "Consider disk expansion"
            ],
            "temperature": [
                "Clean dust from heatsinks and fans",
                "Check fan operation in BIOS",
                "Improve case airflow",
                "Reduce ambient temperature",
                "Disable CPU overclocking"
            ]
        }
        
        return recommendations.get(prediction.metric, [
            "Monitor the metric closely",
            "Take proactive measures to reduce usage"
        ])
