"""
New Features API Routes
Health scoring, scheduling, reports, baselines, batch operations, and dashboard
Plus: Root cause analysis, predictive alerts, compliance, remediation, cost optimization, etc.
"""

from fastapi import APIRouter, HTTPException, Query
from typing import Optional, List, Dict
from pydantic import BaseModel
from datetime import datetime

# Import existing feature modules
from ...core.health_scoring import HealthScorer, HealthReport
from ...core.schedule_manager import ScheduleManager, ScheduleFrequency, ScheduleStatus
from ...core.baseline_manager import BaselineManager, PerformanceMetrics
from ...core.batch_operations import BatchOperationManager, OperationType
from ...core.report_generator import ReportGenerator, ReportConfig
from ...core.dashboard_manager import DashboardManager, AlertLevel

# Import all 11 new feature modules
from ...core.custom_rules_engine import CustomRuleManager, CustomRule
from ...core.root_cause_analyzer import RootCauseAnalyzer
from ...core.predictive_alerts_engine import PredictiveAlertsEngine
from ...core.automated_remediation import AutomatedRemediationEngine
from ...core.cost_optimizer import CostOptimizationEngine
from ...core.performance_analyzer import PerformanceAnalyzer
from ...core.network_mapper import NetworkMapper
from ...core.sla_tracker import SLATracker
from ...core.compliance_framework import ComplianceFlframework
from ...core.msp_integration import MSPIntegrationEngine, IntegrationType

router = APIRouter()

# Initialize existing managers
_health_scorer = HealthScorer()
_schedule_manager = ScheduleManager()
_baseline_manager = BaselineManager()
_batch_manager = BatchOperationManager()
_report_generator = ReportGenerator()
_dashboard_manager = DashboardManager()

# Initialize all 11 new feature managers
_rule_manager = CustomRuleManager()
_root_cause_analyzer = RootCauseAnalyzer()
_predictive_alerts = PredictiveAlertsEngine()
_remediation_engine = AutomatedRemediationEngine()
_cost_optimizer = CostOptimizationEngine()
_performance_analyzer = PerformanceAnalyzer()
_network_mapper = NetworkMapper()
_sla_tracker = SLATracker()
_compliance_framework = ComplianceFlframework()
_msp_integration = MSPIntegrationEngine()


# ============================================================================
# HEALTH SCORING ENDPOINTS
# ============================================================================

class HealthScoreRequest(BaseModel):
    """Request to calculate health score"""
    session_id: str
    license_key: str
    diagnostic_results: Dict
    historical_scores: Optional[List[float]] = None


@router.post("/health/score")
async def calculate_health_score(request: HealthScoreRequest):
    """Calculate system health score from diagnostic results"""
    
    try:
        report = _health_scorer.calculate_overall_health(
            request.diagnostic_results,
            request.historical_scores
        )
        
        return {
            "success": True,
            "overall_score": report.overall_score,
            "health_status": report.health_status,
            "recommendation": report.recommendation,
            "trend": report.trend,
            "components": [
                {
                    "name": c.name,
                    "score": c.score,
                    "status": c.status,
                    "metrics": c.metrics
                }
                for c in report.component_scores
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# SCHEDULING ENDPOINTS
# ============================================================================

class CreateScheduleRequest(BaseModel):
    """Request to create scheduled diagnostic"""
    license_key: str
    client_id: str
    name: str
    frequency: str  # daily, weekly, monthly, once
    diagnostic_rules: List[str]
    start_time: str  # ISO format
    auto_repair: Optional[bool] = False
    email_recipients: Optional[List[str]] = None


@router.post("/schedules/create")
async def create_schedule(request: CreateScheduleRequest):
    """Create a new diagnostic schedule"""
    
    try:
        freq = ScheduleFrequency[request.frequency.upper()]
        start_time = datetime.fromisoformat(request.start_time)
        
        schedule = _schedule_manager.create_schedule(
            license_key=request.license_key,
            client_id=request.client_id,
            name=request.name,
            frequency=freq,
            diagnostic_rules=request.diagnostic_rules,
            start_time=start_time,
            auto_repair=request.auto_repair or False,
            email_recipients=request.email_recipients
        )
        
        return {
            "success": True,
            "schedule_id": schedule.schedule_id,
            "name": schedule.name,
            "next_run": schedule.next_run,
            "status": schedule.status.value
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/schedules/due")
async def get_due_schedules():
    """Get schedules due to run"""
    
    due_schedules = _schedule_manager.get_due_schedules()
    
    return {
        "success": True,
        "count": len(due_schedules),
        "schedules": [
            {
                "schedule_id": s.schedule_id,
                "name": s.name,
                "next_run": s.next_run,
                "diagnostic_rules": s.diagnostic_rules
            }
            for s in due_schedules
        ]
    }


@router.get("/schedules/{schedule_id}/stats")
async def get_schedule_stats(schedule_id: str):
    """Get statistics for a schedule"""
    
    stats = _schedule_manager.get_schedule_stats(schedule_id)
    
    if not stats:
        raise HTTPException(status_code=404, detail="Schedule not found")
    
    return {"success": True, "stats": stats}


# ============================================================================
# BASELINE ENDPOINTS
# ============================================================================

class CreateBaselineRequest(BaseModel):
    """Request to create performance baseline"""
    license_key: str
    client_id: str
    baseline_name: str
    metrics_history: List[Dict]  # [{"cpu_usage": 45, "memory_usage": 60, ...}, ...]


@router.post("/baselines/create")
async def create_baseline(request: CreateBaselineRequest):
    """Create a performance baseline"""
    
    try:
        # Convert dicts to PerformanceMetrics
        metrics = []
        for m in request.metrics_history:
            metrics.append(PerformanceMetrics(**m))
        
        baseline = _baseline_manager.create_baseline(
            request.license_key,
            request.client_id,
            request.baseline_name,
            metrics
        )
        
        return {
            "success": True,
            "baseline_id": baseline.baseline_id,
            "avg_cpu": baseline.avg_cpu_usage,
            "avg_memory": baseline.avg_memory_usage,
            "samples": baseline.num_samples
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/baselines/detect-anomalies")
async def detect_anomalies(
    license_key: str = Query(...),
    client_id: str = Query(...),
    current_metrics: Dict = None
):
    """Check if current metrics deviate from baseline"""
    
    if not current_metrics:
        raise HTTPException(status_code=400, detail="current_metrics required")
    
    try:
        metrics = PerformanceMetrics(**current_metrics)
        anomalies = _baseline_manager.detect_anomalies(license_key, client_id, metrics)
        
        return {
            "success": True,
            "anomalies_detected": len(anomalies) > 0,
            "anomalies": list(anomalies.keys())
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# BATCH OPERATIONS ENDPOINTS
# ============================================================================

class CreateBatchRequest(BaseModel):
    """Request to create batch operation"""
    license_key: str
    name: str
    operation_type: str  # diagnostic, repair, update
    target_systems: List[Dict]  # [{"client_id": "...", "system_name": "..."}, ...]
    diagnostic_rules: List[str]
    auto_repair: Optional[bool] = False
    max_parallel: Optional[int] = 5


@router.post("/batch/create")
async def create_batch_operation(request: CreateBatchRequest):
    """Create a new batch operation"""
    
    try:
        op_type = OperationType[request.operation_type.upper()]
        
        operation = _batch_manager.create_batch_operation(
            license_key=request.license_key,
            name=request.name,
            operation_type=op_type,
            target_systems=request.target_systems,
            diagnostic_rules=request.diagnostic_rules,
            auto_repair=request.auto_repair or False,
            max_parallel=request.max_parallel or 5
        )
        
        return {
            "success": True,
            "operation_id": operation.operation_id,
            "name": operation.name,
            "total_systems": len(operation.target_systems),
            "status": operation.status.value
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/batch/{operation_id}/start")
async def start_batch_operation(operation_id: str):
    """Start a batch operation"""
    
    success = _batch_manager.start_operation(operation_id)
    
    if not success:
        raise HTTPException(status_code=404, detail="Operation not found or not in pending state")
    
    return {"success": True, "operation_id": operation_id}


@router.get("/batch/{operation_id}/summary")
async def get_batch_summary(operation_id: str):
    """Get summary of batch operation"""
    
    summary = _batch_manager.get_operation_summary(operation_id)
    
    if not summary:
        raise HTTPException(status_code=404, detail="Operation not found")
    
    return {"success": True, "summary": summary}


@router.get("/batch/{operation_id}/needing-attention")
async def get_systems_needing_attention(operation_id: str):
    """Get systems that failed or had warnings"""
    
    systems = _batch_manager.get_systems_needing_attention(operation_id)
    
    return {
        "success": True,
        "count": len(systems),
        "systems": systems
    }


# ============================================================================
# REPORT GENERATION ENDPOINTS
# ============================================================================

class GenerateReportRequest(BaseModel):
    """Request to generate report"""
    session_id: str
    license_key: str
    client_id: str
    diagnostic_results: Dict
    health_score: Optional[float] = None
    recommendations: Optional[List[str]] = None
    format_type: Optional[str] = "json"  # json, excel, html, pdf


@router.post("/reports/generate")
async def generate_report(request: GenerateReportRequest):
    """Generate diagnostic report"""
    
    try:
        config = ReportConfig(format_type=request.format_type)
        
        files = _report_generator.generate_report(
            session_id=request.session_id,
            license_key=request.license_key,
            client_id=request.client_id,
            diagnostic_results=request.diagnostic_results,
            health_score=request.health_score,
            recommendations=request.recommendations,
            config=config
        )
        
        return {
            "success": True,
            "report_id": f"report_{request.session_id}",
            "files_generated": files
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# DASHBOARD ENDPOINTS
# ============================================================================

class UpdateSystemStatusRequest(BaseModel):
    """Request to update system status"""
    client_id: str
    system_name: str
    online: bool
    health_score: float
    cpu_usage: float
    memory_usage: float
    disk_usage: float
    active_issues: Optional[int] = 0


@router.post("/dashboard/update-status")
async def update_system_status(request: UpdateSystemStatusRequest):
    """Update system status on dashboard"""
    
    status = _dashboard_manager.update_system_status(
        client_id=request.client_id,
        system_name=request.system_name,
        online=request.online,
        health_score=request.health_score,
        cpu_usage=request.cpu_usage,
        memory_usage=request.memory_usage,
        disk_usage=request.disk_usage,
        active_issues=request.active_issues
    )
    
    return {
        "success": True,
        "status": {
            "system_name": status.system_name,
            "health_status": status.health_status,
            "online": status.online
        }
    }


@router.get("/dashboard/overview")
async def get_dashboard_overview(license_key: str = Query(...)):
    """Get overall dashboard metrics"""
    
    metrics = _dashboard_manager.get_dashboard_overview(license_key)
    
    return {
        "success": True,
        "metrics": {
            "total_systems": metrics.total_monitored_systems,
            "online": metrics.online_systems,
            "offline": metrics.offline_systems,
            "with_issues": metrics.systems_with_issues,
            "avg_health": metrics.average_health_score,
            "critical_alerts": metrics.critical_alerts,
            "warning_alerts": metrics.warning_alerts
        }
    }


@router.get("/dashboard/alerts")
async def get_active_alerts(level: Optional[str] = None):
    """Get active dashboard alerts"""
    
    level_filter = AlertLevel[level.upper()] if level else None
    alerts = _dashboard_manager.get_active_alerts(level_filter)
    
    return {
        "success": True,
        "count": len(alerts),
        "alerts": [
            {
                "alert_id": a.alert_id,
                "level": a.level.value,
                "title": a.title,
                "description": a.description,
                "affected_systems": a.affected_systems
            }
            for a in alerts
        ]
    }


@router.get("/dashboard/{client_id}/stats")
async def get_client_stats(client_id: str):
    """Get quick stats for a specific client"""
    
    stats = _dashboard_manager.get_system_quick_stats(client_id)
    
    return {"success": True, "stats": stats}


@router.get("/dashboard/trending-issues")
async def get_trending_issues(hours: int = Query(24)):
    """Get trending issues from past N hours"""
    
    issues = _dashboard_manager.get_trending_issues(hours)
    
    return {
        "success": True,
        "period_hours": hours,
        "trending_issues": issues
    }


@router.get("/dashboard/health-distribution")
async def get_health_distribution():
    """Get distribution of system health statuses"""
    
    distribution = _dashboard_manager.get_health_distribution()
    
    return {
        "success": True,
        "distribution": distribution
    }


# ============================================================================
# CUSTOM RULES ENGINE ENDPOINTS
# ============================================================================

@router.post("/rules/custom/create")
async def create_custom_rule(license_key: str = Query(...),
                             client_id: str = Query(...),
                             rule_data: Dict = None):
    """Create custom alert rule"""
    try:
        rule = _rule_manager.create_rule(client_id, rule_data)
        return {
            "success": True,
            "rule_id": rule.rule_id,
            "name": rule.name
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/rules/custom/{client_id}")
async def list_custom_rules(client_id: str):
    """List all custom rules"""
    rules = _rule_manager.get_rules(client_id)
    return {
        "success": True,
        "count": len(rules),
        "rules": [{"rule_id": r.rule_id, "name": r.name, "enabled": r.enabled} for r in rules]
    }

@router.delete("/rules/custom/{rule_id}")
async def delete_custom_rule(rule_id: str):
    """Delete custom rule"""
    _rule_manager.delete_rule(rule_id)
    return {"success": True}


# ============================================================================
# ROOT CAUSE ANALYSIS ENDPOINTS
# ============================================================================

@router.post("/root-cause/analyze")
async def analyze_root_cause(license_key: str = Query(...),
                             client_id: str = Query(...),
                             diagnostics: Dict = None):
    """Perform root cause analysis"""
    try:
        analysis = _root_cause_analyzer.analyze(client_id, diagnostics)
        if not analysis:
            return {"success": False, "error": "No symptoms detected"}
        
        return {
            "success": True,
            "primary_cause": analysis.primary_cause,
            "confidence": analysis.confidence,
            "remediation_steps": analysis.remediation_steps,
            "prevention_tips": analysis.prevention_tips,
            "estimated_time": analysis.estimated_fix_time
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# PREDICTIVE ALERTS ENDPOINTS
# ============================================================================

@router.post("/predictive/analyze")
async def predict_violations(license_key: str = Query(...),
                            client_id: str = Query(...),
                            metric_history: Dict = None,
                            metric_timestamps: List[str] = None):
    """Predict future metric violations"""
    try:
        predictions = _predictive_alerts.predict_violations(
            client_id, metric_history, metric_timestamps or []
        )
        
        return {
            "success": True,
            "predictions_count": len(predictions),
            "predictions": [
                {
                    "metric": p.metric,
                    "current": p.current_value,
                    "predicted": p.predicted_value,
                    "time_to_threshold": p.time_to_threshold,
                    "confidence": p.confidence,
                    "severity": p.severity
                }
                for p in predictions
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# AUTOMATED REMEDIATION ENDPOINTS
# ============================================================================

@router.get("/remediation/available")
async def get_available_remediations(license_key: str = Query(...),
                                    client_id: str = Query(...),
                                    diagnostics: Dict = None):
    """Get available remediations"""
    available = _remediation_engine.get_available_remediations(diagnostics or {})
    return {
        "success": True,
        "available_remediations": available,
        "count": len(available)
    }

@router.post("/remediation/apply")
async def apply_remediation(license_key: str = Query(...),
                           client_id: str = Query(...),
                           remediation_id: str = Query(...)):
    """Apply specific remediation"""
    result = _remediation_engine.apply_remediation(remediation_id, client_id)
    return result


# ============================================================================
# COST OPTIMIZATION ENDPOINTS
# ============================================================================

@router.post("/cost-optimization/analyze")
async def analyze_costs(license_key: str = Query(...),
                       client_id: str = Query(...),
                       diagnostics: Dict = None):
    """Analyze for cost optimization opportunities"""
    try:
        optimizations = _cost_optimizer.analyze_costs(diagnostics or {})
        summary = _cost_optimizer.calculate_total_savings(optimizations)
        
        return {
            "success": True,
            "opportunities": len(optimizations),
            "monthly_savings": summary.get("monthly_savings"),
            "yearly_savings": summary.get("yearly_savings"),
            "payback_period_months": summary.get("payback_period_months"),
            "recommendations": [
                {
                    "title": o.title,
                    "description": o.description,
                    "monthly_savings": o.estimated_savings_monthly,
                    "priority": o.priority
                }
                for o in optimizations[:5]  # Top 5
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# PERFORMANCE ANALYSIS ENDPOINTS
# ============================================================================

@router.post("/performance/trends")
async def analyze_performance_trends(license_key: str = Query(...),
                                    client_id: str = Query(...),
                                    metric_history: Dict = None):
    """Analyze performance trends"""
    try:
        trends = _performance_analyzer.analyze_trends(metric_history or {})
        score = _performance_analyzer.get_performance_score({"metrics": metric_history})
        
        return {
            "success": True,
            "performance_score": score,
            "trends_count": len(trends),
            "trends": [
                {
                    "metric": t.metric,
                    "current": t.current_value,
                    "trend": t.trend_direction,
                    "change_percent": t.trend_percentage,
                    "average": t.average_value
                }
                for t in trends
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# NETWORK MAPPING ENDPOINTS
# ============================================================================

@router.post("/network/discover")
async def discover_network(license_key: str = Query(...),
                          client_id: str = Query(...),
                          diagnostics: Dict = None):
    """Discover network topology"""
    try:
        result = _network_mapper.discover_network_from_diagnostics(client_id, diagnostics or {})
        return {
            "success": True,
            "nodes_discovered": result.get("nodes_discovered"),
            "connections_mapped": result.get("connections_mapped")
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/network/diagram/{client_id}")
async def get_network_diagram(client_id: str):
    """Get network topology diagram"""
    diagram = _network_mapper.generate_network_diagram()
    return {
        "success": True,
        "diagram": diagram
    }

@router.post("/network/dependencies/{system_id}")
async def analyze_dependencies(system_id: str):
    """Analyze system dependencies"""
    deps = _network_mapper.analyze_dependencies(system_id)
    return {
        "success": True,
        "primary_system": deps.primary_node,
        "affected_systems": deps.affected_nodes,
        "severity": deps.impact_severity,
        "impact_time_minutes": deps.estimated_impact_time_minutes
    }


# ============================================================================
# SLA TRACKING ENDPOINTS
# ============================================================================

@router.post("/sla/policy/create")
async def create_sla_policy(license_key: str = Query(...),
                           client_id: str = Query(...),
                           policy_data: Dict = None):
    """Create SLA policy"""
    try:
        policy = _sla_tracker.create_policy(policy_data or {})
        return {
            "success": True,
            "policy_id": policy.policy_id,
            "name": policy.name,
            "uptime_target": policy.uptime_target_percent
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/sla/report")
async def get_sla_report(license_key: str = Query(...),
                        client_id: str = Query(...),
                        system_id: str = Query(...),
                        policy_id: str = Query(...),
                        days: int = Query(30)):
    """Get SLA compliance report"""
    report = _sla_tracker.get_sla_report(system_id, policy_id, days)
    return {
        "success": True,
        "report": report
    }


# ============================================================================
# COMPLIANCE FRAMEWORK ENDPOINTS
# ============================================================================

@router.post("/compliance/assess")
async def assess_compliance(license_key: str = Query(...),
                           client_id: str = Query(...),
                           framework: str = Query("PCI-DSS"),
                           diagnostics: Dict = None):
    """Assess compliance against framework"""
    try:
        report = _compliance_framework.assess_framework(framework, diagnostics or {})
        if not report:
            return {"success": False, "error": "Framework not supported"}
        
        return {
            "success": True,
            "framework": framework,
            "compliance_percent": report.compliance_percentage,
            "status": report.status,
            "failed_controls": report.failed_controls,
            "action_items_count": len(report.action_items)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/compliance/summary")
async def get_compliance_summary(license_key: str = Query(...),
                                client_id: str = Query(...),
                                diagnostics: Dict = None,
                                frameworks: List[str] = None):
    """Get compliance summary across frameworks"""
    try:
        fws = frameworks or ["PCI-DSS", "HIPAA", "SOC2"]
        summary = _compliance_framework.generate_compliance_summary(diagnostics or {}, fws)
        
        return {
            "success": True,
            "overall_compliance": summary.get("overall_compliance"),
            "overall_status": summary.get("overall_status"),
            "frameworks": summary.get("frameworks"),
            "recommendation": summary.get("recommendation")
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# MSP INTEGRATION ENDPOINTS
# ============================================================================

@router.post("/integrations/register")
async def register_integration(license_key: str = Query(...),
                              client_id: str = Query(...),
                              integration_type: str = Query(...),
                              config: Dict = None):
    """Register new MSP integration"""
    try:
        integration = _msp_integration.register_integration(integration_type, config or {})
        if isinstance(integration, dict) and "error" in integration:
            raise HTTPException(status_code=400, detail=integration["error"])
        
        return {
            "success": True,
            "integration_id": integration.integration_id,
            "type": integration_type,
            "status": "connected"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/integrations/broadcast-event")
async def broadcast_event(license_key: str = Query(...),
                         client_id: str = Query(...),
                         event_type: str = Query(...),
                         event_data: Dict = None):
    """Broadcast event to all enabled integrations"""
    try:
        data = event_data or {}
        data["type"] = event_type
        
        results = _msp_integration.broadcast_to_all_integrations(data)
        
        return {
            "success": True,
            "integrations_notified": len([r for r in results.values() if r]),
            "results": results
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/integrations/slack-alert")
async def send_slack_alert(license_key: str = Query(...),
                          client_id: str = Query(...),
                          webhook_url: str = Query(...),
                          message: Dict = None):
    """Send Slack alert"""
    success = _msp_integration.send_to_slack(webhook_url, message or {})
    return {"success": success}

@router.post("/integrations/teams-alert")
async def send_teams_alert(license_key: str = Query(...),
                          client_id: str = Query(...),
                          webhook_url: str = Query(...),
                          message: Dict = None):
    """Send Teams alert"""
    success = _msp_integration.send_to_teams(webhook_url, message or {})
    return {"success": success}

@router.post("/integrations/email-alert")
async def send_email_alert(license_key: str = Query(...),
                          client_id: str = Query(...),
                          recipients: List[str] = None,
                          subject: str = Query(...),
                          body: str = Query(...)):
    """Send email alert"""
    success = _msp_integration.send_email_alert(recipients or [], subject, body)
    return {"success": success}
