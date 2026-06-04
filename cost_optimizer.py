"""
Cost Optimization Engine
Identifies ways to reduce infrastructure and software costs
"""

from dataclasses import dataclass
from typing import List, Dict, Optional
from datetime import datetime

@dataclass
class CostOptimization:
    """Opportunity to reduce costs"""
    id: str
    category: str  # hardware, software, energy, infrastructure
    title: str
    description: str
    estimated_savings_monthly: float
    estimated_savings_yearly: float
    roi_percent: float
    implementation_cost: float
    payback_period_months: float
    difficulty: str  # easy, moderate, hard
    priority: int  # 1-5 (5 = highest priority)
    action_items: List[str]

class CostOptimizationEngine:
    """Analyze and recommend cost optimizations"""
    
    def analyze_costs(self, diagnostics: Dict) -> List[CostOptimization]:
        """Analyze system for cost optimization opportunities"""
        
        optimizations = []
        
        # Hardware Analysis
        hardware_opts = self._analyze_hardware(diagnostics)
        optimizations.extend(hardware_opts)
        
        # Software Analysis
        software_opts = self._analyze_software(diagnostics)
        optimizations.extend(software_opts)
        
        # Energy Analysis
        energy_opts = self._analyze_energy(diagnostics)
        optimizations.extend(energy_opts)
        
        # Infrastructure Analysis
        infra_opts = self._analyze_infrastructure(diagnostics)
        optimizations.extend(infra_opts)
        
        # Sort by ROI
        optimizations.sort(key=lambda x: x.roi_percent, reverse=True)
        
        return optimizations
    
    def _analyze_hardware(self, diagnostics: Dict) -> List[CostOptimization]:
        """Analyze hardware for cost savings"""
        
        optimizations = []
        hardware = diagnostics.get("hardware", {})
        
        # Check for underutilized CPU
        cpu_avg = diagnostics.get("cpu", {}).get("average_load", 0)
        if cpu_avg < 20:
            optimizations.append(CostOptimization(
                id="hw_001",
                category="hardware",
                title="Downgrade CPU or Consolidate Workloads",
                description="CPU utilization averaging only 20% - system is overprovisioned",
                estimated_savings_monthly=150,
                estimated_savings_yearly=1800,
                roi_percent=180,
                implementation_cost=200,
                payback_period_months=1.3,
                difficulty="moderate",
                priority=4,
                action_items=[
                    "Analyze current CPU workloads for 2 weeks",
                    "Identify consolidation opportunities",
                    "Plan migration to lower-tier CPU",
                    "Execute gradual migration"
                ]
            ))
        
        # Check for underutilized RAM
        memory_avg = diagnostics.get("memory", {}).get("average_usage", 0)
        if memory_avg < 40:
            optimizations.append(CostOptimization(
                id="hw_002",
                category="hardware",
                title="Reduce RAM Capacity",
                description="Memory utilization averaging only 40% - system has excess RAM",
                estimated_savings_monthly=75,
                estimated_savings_yearly=900,
                roi_percent=150,
                implementation_cost=150,
                payback_period_months=2,
                difficulty="moderate",
                priority=3,
                action_items=[
                    "Monitor memory usage patterns",
                    "Calculate optimal RAM size",
                    "Plan memory removal",
                    "Execute upgrade"
                ]
            ))
        
        # Check for old equipment
        hardware_age = hardware.get("age_years", 0)
        if hardware_age > 4:
            optimizations.append(CostOptimization(
                id="hw_003",
                category="hardware",
                title="Upgrade to Modern Hardware",
                description="Hardware over 4 years old - newer systems have better efficiency",
                estimated_savings_monthly=50,  # From energy savings
                estimated_savings_yearly=600,
                roi_percent=120,
                implementation_cost=800,
                payback_period_months=13,
                difficulty="hard",
                priority=2,
                action_items=[
                    "Benchmark current vs new hardware",
                    "Calculate total cost of ownership",
                    "Plan replacement schedule",
                    "Execute migration"
                ]
            ))
        
        return optimizations
    
    def _analyze_software(self, diagnostics: Dict) -> List[CostOptimization]:
        """Analyze software for cost savings"""
        
        optimizations = []
        software = diagnostics.get("software", {})
        
        # Check for duplicate/overlapping tools
        if software.get("duplicate_tools", 0) > 0:
            optimizations.append(CostOptimization(
                id="sw_001",
                category="software",
                title="Eliminate Duplicate Tools",
                description=f"Found {software.get('duplicate_tools')} overlapping tools performing same function",
                estimated_savings_monthly=200,
                estimated_savings_yearly=2400,
                roi_percent=300,
                implementation_cost=50,
                payback_period_months=0.25,
                difficulty="easy",
                priority=5,
                action_items=[
                    "Audit all installed software",
                    "Identify functionality overlaps",
                    "Select primary tools",
                    "Uninstall redundant tools"
                ]
            ))
        
        # Check for unused licenses
        if software.get("unused_licenses", 0) > 0:
            optimizations.append(CostOptimization(
                id="sw_002",
                category="software",
                title="Eliminate Unused Software Licenses",
                description=f"Found {software.get('unused_licenses')} licenses for unused software",
                estimated_savings_monthly=150,
                estimated_savings_yearly=1800,
                roi_percent=500,
                implementation_cost=100,
                payback_period_months=0.7,
                difficulty="easy",
                priority=5,
                action_items=[
                    "Audit license usage",
                    "Identify unused licenses",
                    "Cancel unused subscriptions",
                    "Redistribute licenses if needed"
                ]
            ))
        
        # Check for maintenance bloat
        if software.get("old_versions", 0) > 5:
            optimizations.append(CostOptimization(
                id="sw_003",
                category="software",
                title="Clean Up Old Software Versions",
                description="Multiple old versions of software consuming space and licenses",
                estimated_savings_monthly=25,
                estimated_savings_yearly=300,
                roi_percent=200,
                implementation_cost=100,
                payback_period_months=4,
                difficulty="moderate",
                priority=2,
                action_items=[
                    "Audit all software versions",
                    "Uninstall old/deprecated versions",
                    "Standardize on single versions",
                    "Update license counts"
                ]
            ))
        
        return optimizations
    
    def _analyze_energy(self, diagnostics: Dict) -> List[CostOptimization]:
        """Analyze energy consumption"""
        
        optimizations = []
        
        # Check for systems running 24/7
        uptime = diagnostics.get("uptime_days", 0)
        if uptime > 30:  # Running constantly
            optimizations.append(CostOptimization(
                id="en_001",
                category="energy",
                title="Schedule Power Down for Idle Systems",
                description="System running 24/7 when not needed after hours",
                estimated_savings_monthly=40,
                estimated_savings_yearly=480,
                roi_percent=150,
                implementation_cost=50,
                payback_period_months=1.25,
                difficulty="easy",
                priority=4,
                action_items=[
                    "Analyze usage patterns",
                    "Identify after-hours usage needs",
                    "Configure sleep/shutdown schedules",
                    "Monitor for user impact"
                ]
            ))
        
        # High power consumption
        power_draw = diagnostics.get("power", {}).get("wattage", 0)
        if power_draw > 500:
            optimizations.append(CostOptimization(
                id="en_002",
                category="energy",
                title="Optimize Power Settings",
                description="High baseline power consumption - power plan optimization opportunity",
                estimated_savings_monthly=30,
                estimated_savings_yearly=360,
                roi_percent=250,
                implementation_cost=30,
                payback_period_months=1,
                difficulty="easy",
                priority=4,
                action_items=[
                    "Configure power plan to 'Balanced'",
                    "Enable processor state management",
                    "Set display timeout",
                    "Monitor power consumption"
                ]
            ))
        
        return optimizations
    
    def _analyze_infrastructure(self, diagnostics: Dict) -> List[CostOptimization]:
        """Analyze infrastructure costs"""
        
        optimizations = []
        
        # Check for storage overprovisioning
        storage = diagnostics.get("storage", {})
        used = storage.get("used_gb", 0)
        total = storage.get("total_gb", 0)
        
        if total > 0 and (used / total) < 0.3:  # Less than 30% used
            optimizations.append(CostOptimization(
                id="if_001",
                category="infrastructure",
                title="Right-Size Storage",
                description="Storage capacity significantly exceeds usage needs",
                estimated_savings_monthly=50,
                estimated_savings_yearly=600,
                roi_percent=180,
                implementation_cost=100,
                payback_period_months=2,
                difficulty="moderate",
                priority=3,
                action_items=[
                    "Analyze storage growth trends",
                    "Archive old data",
                    "Plan storage downgrade",
                    "Monitor future growth"
                ]
            ))
        
        return optimizations
    
    def calculate_total_savings(self, optimizations: List[CostOptimization]) -> Dict:
        """Calculate total potential savings"""
        
        if not optimizations:
            return {
                "monthly_savings": 0,
                "yearly_savings": 0,
                "total_implementation_cost": 0,
                "payback_period_months": 0,
                "average_roi": 0
            }
        
        monthly = sum(o.estimated_savings_monthly for o in optimizations)
        yearly = sum(o.estimated_savings_yearly for o in optimizations)
        impl_cost = sum(o.implementation_cost for o in optimizations)
        avg_roi = sum(o.roi_percent for o in optimizations) / len(optimizations)
        
        payback = impl_cost / monthly if monthly > 0 else 999
        
        return {
            "monthly_savings": monthly,
            "yearly_savings": yearly,
            "total_implementation_cost": impl_cost,
            "payback_period_months": payback,
            "average_roi": avg_roi,
            "optimization_count": len(optimizations)
        }
