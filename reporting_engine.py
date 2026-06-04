"""
Advanced Reporting & Business Intelligence Engine
Executive dashboards, custom reports, scheduled reports, profitability analysis
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any
from datetime import datetime, timedelta
from uuid import uuid4
import json


@dataclass
class KPIDashboard:
    """Executive KPI dashboard"""
    dashboard_id: str = field(default_factory=lambda: f"dash_{uuid4().hex[:8]}")
    name: str = ""
    owner: str = ""
    widgets: List[Dict] = field(default_factory=list)
    kpis: Dict[str, Any] = field(default_factory=dict)
    refresh_interval: int = 300  # seconds
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    last_updated: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class CustomReport:
    """Custom report definition"""
    report_id: str = field(default_factory=lambda: f"report_{uuid4().hex[:8]}")
    name: str = ""
    description: str = ""
    report_type: str = "standard"  # standard, executive, technical, financial
    
    # Report configuration
    data_sources: List[str] = field(default_factory=list)
    metrics: List[str] = field(default_factory=list)
    filters: Dict = field(default_factory=dict)
    grouping: List[str] = field(default_factory=list)
    sorting: Dict = field(default_factory=dict)
    
    # Visualization
    charts: List[Dict] = field(default_factory=list)
    tables: List[Dict] = field(default_factory=list)
    
    # Scheduling
    schedule_enabled: bool = False
    schedule_frequency: str = "daily"  # daily, weekly, monthly
    schedule_time: str = "09:00"
    recipients: List[str] = field(default_factory=list)
    
    created_by: str = ""
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class ScheduledReport:
    """Scheduled report execution"""
    execution_id: str = field(default_factory=lambda: f"exec_{uuid4().hex[:8]}")
    report_id: str = ""
    scheduled_time: str = ""
    executed_at: Optional[str] = None
    status: str = "pending"  # pending, running, completed, failed
    recipients: List[str] = field(default_factory=list)
    output_format: str = "pdf"  # pdf, excel, html
    output_url: Optional[str] = None
    error_message: Optional[str] = None


@dataclass
class ProfitabilityAnalysis:
    """Client profitability analysis"""
    analysis_id: str = field(default_factory=lambda: f"profit_{uuid4().hex[:8]}")
    client_id: str = ""
    period_start: str = ""
    period_end: str = ""
    
    # Revenue
    monthly_revenue: float = 0.0
    one_time_revenue: float = 0.0
    total_revenue: float = 0.0
    
    # Costs
    labor_cost: float = 0.0
    tool_cost: float = 0.0
    overhead_cost: float = 0.0
    total_cost: float = 0.0
    
    # Metrics
    gross_profit: float = 0.0
    profit_margin: float = 0.0
    roi: float = 0.0
    
    # Time metrics
    total_hours_worked: float = 0.0
    billable_hours: float = 0.0
    utilization_rate: float = 0.0
    
    # Trend
    yoy_growth: float = 0.0
    trend: str = "stable"  # growing, stable, declining


@dataclass
class YearOverYearComparison:
    """Year-over-year comparison data"""
    comparison_id: str = field(default_factory=lambda: f"yoy_{uuid4().hex[:8]}")
    metric_name: str = ""
    current_year: Dict = field(default_factory=dict)
    previous_year: Dict = field(default_factory=dict)
    change_percent: float = 0.0
    change_absolute: float = 0.0
    trend: str = "up"  # up, down, flat


class ReportingEngine:
    """Advanced reporting and BI engine"""
    
    def __init__(self):
        self.dashboards: Dict[str, KPIDashboard] = {}
        self.custom_reports: Dict[str, CustomReport] = {}
        self.scheduled_reports: Dict[str, ScheduledReport] = {}
        self.profitability_data: Dict[str, ProfitabilityAnalysis] = {}
    
    def create_executive_dashboard(self, owner: str, name: str) -> KPIDashboard:
        """Create executive dashboard"""
        dashboard = KPIDashboard(
            name=name,
            owner=owner,
            widgets=[
                {"type": "kpi", "metric": "total_systems", "title": "Total Systems"},
                {"type": "kpi", "metric": "health_score", "title": "Avg Health Score"},
                {"type": "kpi", "metric": "alerts_active", "title": "Active Alerts"},
                {"type": "chart", "metric": "revenue", "title": "Monthly Revenue"},
                {"type": "chart", "metric": "tickets", "title": "Support Tickets"},
                {"type": "table", "metric": "top_clients", "title": "Top Clients"}
            ],
            kpis={
                "total_systems": 247,
                "health_score": 87.5,
                "alerts_active": 12,
                "monthly_revenue": 45600.00,
                "tickets_open": 23,
                "tickets_closed": 156,
                "avg_resolution_time": 4.2,
                "customer_satisfaction": 4.7
            }
        )
        
        self.dashboards[dashboard.dashboard_id] = dashboard
        return dashboard
    
    def update_dashboard_kpis(self, dashboard_id: str, kpis: Dict) -> bool:
        """Update dashboard KPIs"""
        if dashboard_id not in self.dashboards:
            return False
        
        dashboard = self.dashboards[dashboard_id]
        dashboard.kpis.update(kpis)
        dashboard.last_updated = datetime.now().isoformat()
        return True
    
    def create_custom_report(self, report_data: Dict) -> CustomReport:
        """Create custom report definition"""
        report = CustomReport(
            name=report_data["name"],
            description=report_data.get("description", ""),
            report_type=report_data.get("type", "standard"),
            data_sources=report_data.get("data_sources", []),
            metrics=report_data.get("metrics", []),
            filters=report_data.get("filters", {}),
            grouping=report_data.get("grouping", []),
            charts=report_data.get("charts", []),
            tables=report_data.get("tables", []),
            created_by=report_data.get("created_by", "system")
        )
        
        self.custom_reports[report.report_id] = report
        return report
    
    def schedule_report(self, report_id: str, schedule_config: Dict) -> bool:
        """Schedule report for automatic generation"""
        if report_id not in self.custom_reports:
            return False
        
        report = self.custom_reports[report_id]
        report.schedule_enabled = True
        report.schedule_frequency = schedule_config.get("frequency", "daily")
        report.schedule_time = schedule_config.get("time", "09:00")
        report.recipients = schedule_config.get("recipients", [])
        
        return True
    
    def execute_report(self, report_id: str, output_format: str = "pdf") -> ScheduledReport:
        """Execute report and generate output"""
        if report_id not in self.custom_reports:
            raise ValueError("Report not found")
        
        report = self.custom_reports[report_id]
        
        execution = ScheduledReport(
            report_id=report_id,
            scheduled_time=datetime.now().isoformat(),
            executed_at=datetime.now().isoformat(),
            status="running",
            recipients=report.recipients,
            output_format=output_format
        )
        
        # Simulate report generation
        execution.status = "completed"
        execution.output_url = f"/reports/{execution.execution_id}.{output_format}"
        
        self.scheduled_reports[execution.execution_id] = execution
        return execution
    
    def generate_profitability_analysis(self, client_id: str, 
                                       period_months: int = 1) -> ProfitabilityAnalysis:
        """Generate client profitability analysis"""
        end_date = datetime.now()
        start_date = end_date - timedelta(days=period_months * 30)
        
        # In production, calculate from actual data
        revenue = 5000 * period_months
        costs = 3200 * period_months
        hours = 80 * period_months
        
        analysis = ProfitabilityAnalysis(
            client_id=client_id,
            period_start=start_date.isoformat(),
            period_end=end_date.isoformat(),
            monthly_revenue=5000.0,
            total_revenue=revenue,
            labor_cost=2500.0 * period_months,
            tool_cost=500.0 * period_months,
            overhead_cost=200.0 * period_months,
            total_cost=costs,
            gross_profit=revenue - costs,
            profit_margin=((revenue - costs) / revenue * 100) if revenue > 0 else 0,
            total_hours_worked=hours,
            billable_hours=hours * 0.85,
            utilization_rate=85.0,
            yoy_growth=12.5,
            trend="growing"
        )
        
        analysis.roi = (analysis.gross_profit / analysis.total_cost * 100) if analysis.total_cost > 0 else 0
        
        self.profitability_data[analysis.analysis_id] = analysis
        return analysis
    
    def get_year_over_year_comparison(self, metric: str, client_id: Optional[str] = None) -> YearOverYearComparison:
        """Generate year-over-year comparison"""
        # Sample data - in production, query actual metrics
        current_value = 15000
        previous_value = 13000
        
        comparison = YearOverYearComparison(
            metric_name=metric,
            current_year={
                "value": current_value,
                "period": datetime.now().year
            },
            previous_year={
                "value": previous_value,
                "period": datetime.now().year - 1
            },
            change_absolute=current_value - previous_value,
            change_percent=((current_value - previous_value) / previous_value * 100) if previous_value > 0 else 0
        )
        
        comparison.trend = "up" if comparison.change_percent > 0 else "down" if comparison.change_percent < 0 else "flat"
        
        return comparison
    
    def get_top_clients_by_revenue(self, limit: int = 10) -> List[Dict]:
        """Get top clients by revenue"""
        # Sample data
        clients = [
            {"client_id": "client_001", "name": "Acme Corp", "monthly_revenue": 8500, "profit_margin": 35.5},
            {"client_id": "client_002", "name": "Tech Solutions", "monthly_revenue": 7200, "profit_margin": 42.0},
            {"client_id": "client_003", "name": "Global Industries", "monthly_revenue": 6800, "profit_margin": 28.5},
            {"client_id": "client_004", "name": "Start-up Inc", "monthly_revenue": 5500, "profit_margin": 45.0},
            {"client_id": "client_005", "name": "Enterprise LLC", "monthly_revenue": 4900, "profit_margin": 31.0}
        ]
        
        return sorted(clients, key=lambda x: x["monthly_revenue"], reverse=True)[:limit]
    
    def get_performance_trends(self, metric: str, period_days: int = 30) -> Dict:
        """Get performance trend data"""
        data_points = []
        base_date = datetime.now() - timedelta(days=period_days)
        
        for i in range(period_days):
            date = (base_date + timedelta(days=i)).strftime("%Y-%m-%d")
            value = 50 + (i % 7) * 5  # Sample pattern
            data_points.append({
                "date": date,
                "value": value
            })
        
        return {
            "metric": metric,
            "period_days": period_days,
            "data_points": data_points,
            "average": sum(d["value"] for d in data_points) / len(data_points),
            "min": min(d["value"] for d in data_points),
            "max": max(d["value"] for d in data_points),
            "trend": "stable"
        }
    
    def generate_financial_summary(self, period_start: str, period_end: str) -> Dict:
        """Generate financial summary report"""
        return {
            "period": {"start": period_start, "end": period_end},
            "revenue": {
                "recurring": 45000,
                "one_time": 8500,
                "total": 53500
            },
            "expenses": {
                "labor": 28000,
                "tools": 5000,
                "overhead": 3500,
                "total": 36500
            },
            "profit": {
                "gross": 17000,
                "margin_percent": 31.8
            },
            "metrics": {
                "clients_active": 47,
                "systems_managed": 247,
                "avg_revenue_per_client": 1138,
                "avg_revenue_per_system": 216
            }
        }
    
    def export_report_to_pdf(self, report_id: str) -> str:
        """Export report to PDF"""
        # In production, use PDF generation library
        execution = self.execute_report(report_id, "pdf")
        return execution.output_url
    
    def export_report_to_excel(self, report_id: str) -> str:
        """Export report to Excel"""
        # In production, use Excel generation library
        execution = self.execute_report(report_id, "excel")
        return execution.output_url
    
    def get_report_history(self, report_id: str, limit: int = 10) -> List[ScheduledReport]:
        """Get report execution history"""
        executions = [
            exec for exec in self.scheduled_reports.values()
            if exec.report_id == report_id
        ]
        
        return sorted(executions, key=lambda x: x.executed_at or "", reverse=True)[:limit]
