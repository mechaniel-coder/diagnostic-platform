"""
Diagnostic Scheduling Module
Schedule diagnostics to run at specific times with recurring support
"""

from typing import Optional, Dict, List
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from enum import Enum
import uuid


class ScheduleFrequency(Enum):
    """Frequency options for scheduled diagnostics"""
    ONCE = "once"
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    QUARTERLY = "quarterly"
    CUSTOM_HOURLY = "custom_hourly"


class ScheduleStatus(Enum):
    """Status of a scheduled diagnostic"""
    PENDING = "pending"
    ACTIVE = "active"
    PAUSED = "paused"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class ScheduledDiagnostic:
    """A scheduled diagnostic task"""
    schedule_id: str
    license_key: str
    client_id: str
    
    # Schedule details
    name: str
    description: str
    frequency: ScheduleFrequency
    status: ScheduleStatus
    
    # Timing
    start_time: str  # ISO format datetime
    next_run: str  # ISO format
    last_run: Optional[str] = None
    
    # Execution
    diagnostic_rules: List[str] = field(default_factory=list)  # Rule file names to run
    auto_repair: bool = False
    max_retries: int = 3
    
    # Recurrence (for WEEKLY/MONTHLY)
    days_of_week: List[int] = field(default_factory=list)  # 0=Monday, 6=Sunday
    day_of_month: Optional[int] = None
    
    # Notifications
    email_on_completion: bool = True
    email_on_failure: bool = True
    email_recipients: List[str] = field(default_factory=list)
    
    # Metadata
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    created_by: str = ""
    last_modified: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


@dataclass
class ScheduleExecution:
    """Record of a scheduled diagnostic execution"""
    execution_id: str
    schedule_id: str
    start_time: str
    end_time: Optional[str]
    status: str  # "pending", "running", "completed", "failed"
    result_summary: Optional[Dict] = None
    error_message: Optional[str] = None
    duration_seconds: Optional[int] = None
    success: bool = False


class ScheduleManager:
    """Manage diagnostic schedules and execution"""

    def __init__(self):
        self.schedules: Dict[str, ScheduledDiagnostic] = {}
        self.executions: Dict[str, List[ScheduleExecution]] = {}

    def create_schedule(
        self,
        license_key: str,
        client_id: str,
        name: str,
        frequency: ScheduleFrequency,
        diagnostic_rules: List[str],
        start_time: datetime,
        description: str = "",
        auto_repair: bool = False,
        email_recipients: Optional[List[str]] = None,
        **kwargs
    ) -> ScheduledDiagnostic:
        """Create a new scheduled diagnostic"""
        
        schedule_id = f"sched_{uuid.uuid4().hex[:12]}"
        
        next_run = self._calculate_next_run(start_time, frequency, kwargs)
        
        schedule = ScheduledDiagnostic(
            schedule_id=schedule_id,
            license_key=license_key,
            client_id=client_id,
            name=name,
            description=description,
            frequency=frequency,
            status=ScheduleStatus.ACTIVE,
            start_time=start_time.isoformat(),
            next_run=next_run.isoformat(),
            diagnostic_rules=diagnostic_rules,
            auto_repair=auto_repair,
            email_recipients=email_recipients or [],
            days_of_week=kwargs.get("days_of_week", []),
            day_of_month=kwargs.get("day_of_month"),
            created_by=kwargs.get("created_by", "system")
        )
        
        self.schedules[schedule_id] = schedule
        self.executions[schedule_id] = []
        
        return schedule

    def get_due_schedules(self) -> List[ScheduledDiagnostic]:
        """Get all schedules that are due to run"""
        now = datetime.now(timezone.utc)
        due = []
        
        for schedule in self.schedules.values():
            if schedule.status != ScheduleStatus.ACTIVE:
                continue
            
            try:
                next_run = datetime.fromisoformat(schedule.next_run)
                if next_run <= now:
                    due.append(schedule)
            except (ValueError, TypeError):
                pass
        
        return due

    def execute_schedule(
        self,
        schedule_id: str,
        diagnostic_results: Optional[Dict] = None,
        success: bool = False,
        error_message: Optional[str] = None
    ) -> ScheduleExecution:
        """Record execution of a scheduled diagnostic"""
        
        if schedule_id not in self.schedules:
            raise ValueError(f"Schedule {schedule_id} not found")
        
        schedule = self.schedules[schedule_id]
        
        execution_id = f"exec_{uuid.uuid4().hex[:12]}"
        start_time = datetime.now(timezone.utc)
        end_time = datetime.now(timezone.utc)
        
        execution = ScheduleExecution(
            execution_id=execution_id,
            schedule_id=schedule_id,
            start_time=start_time.isoformat(),
            end_time=end_time.isoformat(),
            status="completed" if success else "failed",
            result_summary=diagnostic_results,
            error_message=error_message,
            duration_seconds=int((end_time - start_time).total_seconds()),
            success=success
        )
        
        # Record execution
        self.executions[schedule_id].append(execution)
        
        # Update schedule
        schedule.last_run = start_time.isoformat()
        schedule.next_run = self._calculate_next_run(
            start_time, schedule.frequency
        ).isoformat()
        
        return execution

    def pause_schedule(self, schedule_id: str) -> bool:
        """Pause a scheduled diagnostic"""
        if schedule_id not in self.schedules:
            return False
        
        self.schedules[schedule_id].status = ScheduleStatus.PAUSED
        return True

    def resume_schedule(self, schedule_id: str) -> bool:
        """Resume a paused schedule"""
        if schedule_id not in self.schedules:
            return False
        
        schedule = self.schedules[schedule_id]
        if schedule.status == ScheduleStatus.PAUSED:
            schedule.status = ScheduleStatus.ACTIVE
            return True
        
        return False

    def update_schedule(
        self,
        schedule_id: str,
        **updates
    ) -> Optional[ScheduledDiagnostic]:
        """Update schedule properties"""
        if schedule_id not in self.schedules:
            return None
        
        schedule = self.schedules[schedule_id]
        
        # Updateable fields
        updateable = [
            "name", "description", "auto_repair", "email_recipients",
            "email_on_completion", "email_on_failure"
        ]
        
        for key, value in updates.items():
            if key in updateable:
                setattr(schedule, key, value)
        
        schedule.last_modified = datetime.now(timezone.utc).isoformat()
        
        return schedule

    def get_execution_history(
        self,
        schedule_id: str,
        limit: int = 50
    ) -> List[ScheduleExecution]:
        """Get execution history for a schedule"""
        if schedule_id not in self.executions:
            return []
        
        return self.executions[schedule_id][-limit:]

    def _calculate_next_run(
        self,
        from_time: datetime,
        frequency: ScheduleFrequency,
        kwargs: Optional[Dict] = None
    ) -> datetime:
        """Calculate when the next run should occur"""
        kwargs = kwargs or {}
        
        if frequency == ScheduleFrequency.ONCE:
            # No next run
            return from_time + timedelta(days=365*100)  # Far future
        
        elif frequency == ScheduleFrequency.DAILY:
            return from_time + timedelta(days=1)
        
        elif frequency == ScheduleFrequency.WEEKLY:
            return from_time + timedelta(weeks=1)
        
        elif frequency == ScheduleFrequency.MONTHLY:
            # Add 1 month
            if from_time.month == 12:
                next_run = from_time.replace(year=from_time.year + 1, month=1)
            else:
                next_run = from_time.replace(month=from_time.month + 1)
            return next_run
        
        elif frequency == ScheduleFrequency.QUARTERLY:
            # Add 3 months
            month = from_time.month + 3
            year = from_time.year
            if month > 12:
                year += month // 12
                month = month % 12
            return from_time.replace(year=year, month=month)
        
        elif frequency == ScheduleFrequency.CUSTOM_HOURLY:
            hours = kwargs.get("interval_hours", 1)
            return from_time + timedelta(hours=hours)
        
        else:
            return from_time + timedelta(days=1)

    def get_schedule_stats(self, schedule_id: str) -> Dict:
        """Get statistics for a schedule"""
        if schedule_id not in self.schedules:
            return {}
        
        executions = self.executions.get(schedule_id, [])
        successful = sum(1 for e in executions if e.success)
        failed = sum(1 for e in executions if not e.success)
        
        avg_duration = 0
        if executions:
            durations = [e.duration_seconds for e in executions if e.duration_seconds]
            avg_duration = sum(durations) / len(durations) if durations else 0
        
        return {
            "total_executions": len(executions),
            "successful": successful,
            "failed": failed,
            "success_rate": (successful / len(executions) * 100) if executions else 0,
            "avg_duration_seconds": avg_duration,
            "last_execution": executions[-1] if executions else None
        }
