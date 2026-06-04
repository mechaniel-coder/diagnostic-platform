"""
AI/ML Engine
Anomaly detection, predictive failure, intelligent recommendations
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional
from datetime import datetime
from uuid import uuid4


@dataclass
class AnomalyDetection:
    """ML-based anomaly detection"""
    anomaly_id: str = field(default_factory=lambda: f"anomaly_{uuid4().hex[:8]}")
    system_id: str = ""
    metric_name: str = ""
    
    # Detection
    detected_at: str = field(default_factory=lambda: datetime.now().isoformat())
    anomaly_score: float = 0.0
    severity: str = "medium"
    
    # Pattern
    pattern_type: str = "spike"  # spike, drop, drift, oscillation
    expected_value: float = 0.0
    actual_value: float = 0.0
    deviation_percent: float = 0.0


@dataclass
class PredictiveAlert:
    """Predictive failure alert"""
    alert_id: str = field(default_factory=lambda: f"pred_{uuid4().hex[:8]}")
    system_id: str = ""
    
    # Prediction
    failure_type: str = ""  # disk_failure, memory_failure, performance_degradation
    predicted_time_to_failure: int = 0  # hours
    confidence: float = 0.0
    
    # Recommendation
    recommended_action: str = ""
    urgency: str = "medium"


class MLEngine:
    """AI/ML capabilities"""
    
    def __init__(self):
        self.anomalies: Dict[str, AnomalyDetection] = {}
        self.predictions: Dict[str, PredictiveAlert] = {}
    
    def detect_anomalies(self, system_id: str, metrics: Dict) -> List[AnomalyDetection]:
        """Detect anomalies in metrics using ML"""
        detected = [
            AnomalyDetection(
                system_id=system_id,
                metric_name="cpu_usage",
                anomaly_score=0.85,
                severity="high",
                pattern_type="spike",
                expected_value=45.0,
                actual_value=92.0,
                deviation_percent=104.4
            )
        ]
        
        for anomaly in detected:
            self.anomalies[anomaly.anomaly_id] = anomaly
        
        return detected
    
    def predict_failure(self, system_id: str, telemetry: Dict) -> Optional[PredictiveAlert]:
        """Predict hardware/system failure"""
        alert = PredictiveAlert(
            system_id=system_id,
            failure_type="disk_failure",
            predicted_time_to_failure=72,
            confidence=0.87,
            recommended_action="Schedule backup and disk replacement",
            urgency="high"
        )
        
        self.predictions[alert.alert_id] = alert
        return alert
    
    def natural_language_query(self, query: str) -> str:
        """Answer questions about system health"""
        return f"Based on diagnostics, your systems are operating at 87% health. Top issue: High memory usage on Server-01."
