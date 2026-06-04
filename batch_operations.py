"""
Batch Operations Module
Execute diagnostics and repairs across multiple systems simultaneously
"""

from typing import Dict, List, Optional
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
import uuid


class BatchStatus(Enum):
    """Status of batch operation"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class OperationType(Enum):
    """Type of operation to perform"""
    DIAGNOSTIC = "diagnostic"
    REPAIR = "repair"
    UPDATE = "update"


@dataclass
class SystemTarget:
    """A system to include in batch operation"""
    client_id: str
    system_name: str
    os_type: str
    status: str = "pending"  # pending, running, completed, failed, skipped


@dataclass
class BatchOperationResult:
    """Result from a single system in batch operation"""
    client_id: str
    system_name: str
    success: bool
    start_time: str
    end_time: str
    duration_seconds: int
    result_data: Optional[Dict] = None
    error_message: Optional[str] = None
    warnings: List[str] = field(default_factory=list)


@dataclass
class BatchOperation:
    """Batch operation across multiple systems"""
    operation_id: str
    license_key: str
    name: str
    description: str
    operation_type: OperationType
    status: BatchStatus
    
    # Target systems
    target_systems: List[SystemTarget]
    
    # Execution details
    diagnostic_rules: List[str]
    auto_repair: bool
    max_parallel_executions: int  # Don't overload network
    
    # Timing
    created_at: str
    started_at: Optional[str] = None
    completed_at: Optional[str] = None
    
    # Results
    results: List[BatchOperationResult] = field(default_factory=list)
    
    # Metadata
    created_by: str = ""
    priority: str = "normal"  # low, normal, high


class BatchOperationManager:
    """Manage batch operations across multiple systems"""

    def __init__(self):
        self.operations: Dict[str, BatchOperation] = {}
        self.active_operations: List[str] = []

    def create_batch_operation(
        self,
        license_key: str,
        name: str,
        operation_type: OperationType,
        target_systems: List[Dict],  # [{"client_id": "...", "system_name": "..."}, ...]
        diagnostic_rules: List[str],
        auto_repair: bool = False,
        max_parallel: int = 5,
        description: str = "",
        created_by: str = "system"
    ) -> BatchOperation:
        """Create a new batch operation"""
        
        operation_id = f"batch_{uuid.uuid4().hex[:12]}"
        
        # Convert target dicts to SystemTarget objects
        targets = [
            SystemTarget(
                client_id=t.get("client_id", "unknown"),
                system_name=t.get("system_name", "unknown"),
                os_type=t.get("os_type", "windows")
            )
            for t in target_systems
        ]
        
        operation = BatchOperation(
            operation_id=operation_id,
            license_key=license_key,
            name=name,
            description=description,
            operation_type=operation_type,
            status=BatchStatus.PENDING,
            target_systems=targets,
            diagnostic_rules=diagnostic_rules,
            auto_repair=auto_repair,
            max_parallel_executions=max_parallel,
            created_at=datetime.now(timezone.utc).isoformat(),
            created_by=created_by
        )
        
        self.operations[operation_id] = operation
        return operation

    def start_operation(self, operation_id: str) -> bool:
        """Start a batch operation"""
        if operation_id not in self.operations:
            return False
        
        operation = self.operations[operation_id]
        
        if operation.status != BatchStatus.PENDING:
            return False
        
        operation.status = BatchStatus.RUNNING
        operation.started_at = datetime.now(timezone.utc).isoformat()
        self.active_operations.append(operation_id)
        
        return True

    def add_result(
        self,
        operation_id: str,
        client_id: str,
        system_name: str,
        success: bool,
        result_data: Optional[Dict] = None,
        error_message: Optional[str] = None,
        warnings: Optional[List[str]] = None,
        duration_seconds: int = 0
    ) -> bool:
        """Record result from a system in batch operation"""
        
        if operation_id not in self.operations:
            return False
        
        operation = self.operations[operation_id]
        
        result = BatchOperationResult(
            client_id=client_id,
            system_name=system_name,
            success=success,
            start_time=datetime.now(timezone.utc).isoformat(),
            end_time=datetime.now(timezone.utc).isoformat(),
            duration_seconds=duration_seconds,
            result_data=result_data,
            error_message=error_message,
            warnings=warnings or []
        )
        
        operation.results.append(result)
        
        # Update target status
        for target in operation.target_systems:
            if target.client_id == client_id:
                target.status = "completed" if success else "failed"
                break
        
        return True

    def complete_operation(self, operation_id: str, success: bool = True) -> bool:
        """Mark batch operation as complete"""
        
        if operation_id not in self.operations:
            return False
        
        operation = self.operations[operation_id]
        operation.status = BatchStatus.COMPLETED if success else BatchStatus.FAILED
        operation.completed_at = datetime.now(timezone.utc).isoformat()
        
        if operation_id in self.active_operations:
            self.active_operations.remove(operation_id)
        
        return True

    def cancel_operation(self, operation_id: str) -> bool:
        """Cancel a running batch operation"""
        
        if operation_id not in self.operations:
            return False
        
        operation = self.operations[operation_id]
        operation.status = BatchStatus.CANCELLED
        operation.completed_at = datetime.now(timezone.utc).isoformat()
        
        if operation_id in self.active_operations:
            self.active_operations.remove(operation_id)
        
        return True

    def get_operation_summary(self, operation_id: str) -> Dict:
        """Get summary statistics for a batch operation"""
        
        if operation_id not in self.operations:
            return {}
        
        operation = self.operations[operation_id]
        results = operation.results
        
        successful = sum(1 for r in results if r.success)
        failed = sum(1 for r in results if not r.success)
        total_duration = sum(r.duration_seconds for r in results)
        
        return {
            "operation_id": operation_id,
            "name": operation.name,
            "status": operation.status.value,
            "operation_type": operation.operation_type.value,
            "total_systems": len(operation.target_systems),
            "completed_systems": len(results),
            "successful": successful,
            "failed": failed,
            "success_rate": (successful / len(results) * 100) if results else 0,
            "total_duration_seconds": total_duration,
            "avg_duration_per_system": (total_duration / len(results)) if results else 0,
            "created_at": operation.created_at,
            "started_at": operation.started_at,
            "completed_at": operation.completed_at
        }

    def get_systems_needing_attention(
        self,
        operation_id: str
    ) -> List[Dict]:
        """Get systems that failed or had warnings"""
        
        if operation_id not in self.operations:
            return []
        
        operation = self.operations[operation_id]
        attention_needed = []
        
        for result in operation.results:
            if not result.success or result.warnings:
                attention_needed.append({
                    "client_id": result.client_id,
                    "system_name": result.system_name,
                    "success": result.success,
                    "error": result.error_message,
                    "warnings": result.warnings
                })
        
        return attention_needed

    def get_next_pending_system(
        self,
        operation_id: str
    ) -> Optional[SystemTarget]:
        """Get next system to execute on (respecting parallel limit)"""
        
        if operation_id not in self.operations:
            return None
        
        operation = self.operations[operation_id]
        
        # Count running systems
        completed_count = len(operation.results)
        running_count = sum(
            1 for target in operation.target_systems 
            if target.status == "running"
        )
        
        # Check if we can start another
        if running_count >= operation.max_parallel_executions:
            return None
        
        # Find first pending
        for target in operation.target_systems:
            if target.status == "pending":
                target.status = "running"
                return target
        
        return None

    def export_results(self, operation_id: str) -> Dict:
        """Export operation results for reporting"""
        
        if operation_id not in self.operations:
            return {}
        
        operation = self.operations[operation_id]
        
        return {
            "operation": {
                "id": operation.operation_id,
                "name": operation.name,
                "type": operation.operation_type.value,
                "status": operation.status.value,
                "created_at": operation.created_at,
                "started_at": operation.started_at,
                "completed_at": operation.completed_at
            },
            "summary": self.get_operation_summary(operation_id),
            "results": [
                {
                    "client_id": r.client_id,
                    "system_name": r.system_name,
                    "success": r.success,
                    "duration_seconds": r.duration_seconds,
                    "error": r.error_message,
                    "warnings": r.warnings
                }
                for r in operation.results
            ]
        }
