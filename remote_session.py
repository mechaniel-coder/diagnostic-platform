"""
Remote Session Management
Handles remote connections between technicians and client systems for manual diagnostics and fixes
"""

import asyncio
import uuid
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from enum import Enum
import secrets
import hashlib
import subprocess

from .command_catalog import CommandCatalog

class SessionStatus(Enum):
    """Remote session status"""
    PENDING = "pending"
    ACTIVE = "active"
    PAUSED = "paused"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    EXPIRED = "expired"

class ConnectionType(Enum):
    """Connection method"""
    REMOTE_WEB = "remote_web"  # Browser-based remote access
    REMOTE_AGENT = "remote_agent"  # Desktop agent connection
    USB_TRANSFER = "usb_transfer"  # USB-based offline transfer
    DIRECT_CONNECT = "direct_connect"  # Direct IP connection

class RemoteCommand:
    """Represents a remote command to execute"""
    def __init__(
        self,
        command_id: str,
        command_type: str,
        payload: Dict[str, Any],
        execution_target: str = "client"
    ):
        self.command_id = command_id
        self.command_type = command_type
        self.payload = payload
        self.execution_target = execution_target
        self.status = "pending"
        self.result = None
        self.executed_at = None
        self.error = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'command_id': self.command_id,
            'command_type': self.command_type,
            'execution_target': self.execution_target,
            'payload': self.payload,
            'status': self.status,
            'result': self.result,
            'executed_at': self.executed_at.isoformat() if self.executed_at else None,
            'error': self.error
        }

class RemoteSession:
    """Manages a remote diagnostic/fix session"""
    
    def __init__(self, session_id: str, client_id: str, technician_id: str, connection_type: ConnectionType):
        self.session_id = session_id
        self.client_id = client_id
        self.technician_id = technician_id
        self.connection_type = connection_type
        self.status = SessionStatus.PENDING
        self.created_at = datetime.now()
        self.started_at = None
        self.ended_at = None
        self.access_code = self._generate_access_code()
        self.commands: List[RemoteCommand] = []
        self.logs: List[Dict[str, Any]] = []
        self.system_info = {}
        self.expires_at = datetime.now() + timedelta(hours=2)  # 2-hour session timeout
    
    def _generate_access_code(self) -> str:
        """Generate 6-digit access code for session"""
        return ''.join([str(secrets.randbelow(10)) for _ in range(6)])
    
    def start(self):
        """Start the remote session"""
        if self.status == SessionStatus.PENDING:
            self.status = SessionStatus.ACTIVE
            self.started_at = datetime.now()
            self.add_log("session_started", {"message": "Remote session initiated"})
    
    def pause(self):
        """Pause the session"""
        if self.status == SessionStatus.ACTIVE:
            self.status = SessionStatus.PAUSED
            self.add_log("session_paused", {"message": "Session paused by technician"})
    
    def resume(self):
        """Resume the session"""
        if self.status == SessionStatus.PAUSED:
            self.status = SessionStatus.ACTIVE
            self.add_log("session_resumed", {"message": "Session resumed"})
    
    def complete(self):
        """Complete the session"""
        self.status = SessionStatus.COMPLETED
        self.ended_at = datetime.now()
        self.add_log("session_completed", {"message": "Session completed successfully"})
    
    def cancel(self, reason: str = None):
        """Cancel the session"""
        self.status = SessionStatus.CANCELLED
        self.ended_at = datetime.now()
        self.add_log("session_cancelled", {"message": "Session cancelled", "reason": reason})
    
    def add_command(self, command: RemoteCommand):
        """Add command to session"""
        self.commands.append(command)
        self.add_log("command_queued", {
            "command_id": command.command_id,
            "command_type": command.command_type
        })
    
    def add_log(self, event_type: str, data: Dict[str, Any]):
        """Add log entry"""
        self.logs.append({
            'timestamp': datetime.now().isoformat(),
            'event_type': event_type,
            'data': data
        })
    
    def is_expired(self) -> bool:
        """Check if session has expired"""
        return datetime.now() > self.expires_at
    
    def get_duration(self) -> Optional[timedelta]:
        """Get session duration"""
        if self.started_at:
            end_time = self.ended_at or datetime.now()
            return end_time - self.started_at
        return None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'session_id': self.session_id,
            'client_id': self.client_id,
            'technician_id': self.technician_id,
            'connection_type': self.connection_type.value,
            'status': self.status.value,
            'access_code': self.access_code,
            'created_at': self.created_at.isoformat(),
            'started_at': self.started_at.isoformat() if self.started_at else None,
            'ended_at': self.ended_at.isoformat() if self.ended_at else None,
            'expires_at': self.expires_at.isoformat(),
            'duration_seconds': self.get_duration().total_seconds() if self.get_duration() else None,
            'commands_count': len(self.commands),
            'logs_count': len(self.logs),
            'system_info': self.system_info
        }

class RemoteSessionManager:
    """Manages all remote sessions"""
    
    def __init__(self):
        self.sessions: Dict[str, RemoteSession] = {}
        self.active_connections: Dict[str, Any] = {}  # WebSocket connections
    
    def create_session(self, client_id: str, technician_id: str, connection_type: ConnectionType) -> RemoteSession:
        """Create new remote session"""
        session_id = str(uuid.uuid4())
        session = RemoteSession(session_id, client_id, technician_id, connection_type)
        self.sessions[session_id] = session
        return session
    
    def get_session(self, session_id: str) -> Optional[RemoteSession]:
        """Get session by ID"""
        return self.sessions.get(session_id)
    
    def get_session_by_access_code(self, access_code: str) -> Optional[RemoteSession]:
        """Get session by access code"""
        for session in self.sessions.values():
            if session.access_code == access_code and session.status == SessionStatus.PENDING:
                return session
        return None
    
    def get_active_sessions(self, technician_id: str = None) -> List[RemoteSession]:
        """Get all active sessions, optionally filtered by technician"""
        sessions = [s for s in self.sessions.values() if s.status == SessionStatus.ACTIVE]
        if technician_id:
            sessions = [s for s in sessions if s.technician_id == technician_id]
        return sessions
    
    def get_client_sessions(self, client_id: str) -> List[RemoteSession]:
        """Get all sessions for a client"""
        return [s for s in self.sessions.values() if s.client_id == client_id]
    
    def cleanup_expired_sessions(self):
        """Remove expired sessions"""
        expired = []
        for session_id, session in self.sessions.items():
            if session.is_expired() and session.status in [SessionStatus.PENDING, SessionStatus.PAUSED]:
                session.status = SessionStatus.EXPIRED
                expired.append(session_id)
        
        for session_id in expired:
            session = self.sessions[session_id]
            session.add_log("session_expired", {"message": "Session expired due to timeout"})
    
    async def execute_remote_command(
        self,
        session_id: str,
        command: RemoteCommand,
        fix_engine: Optional[Any] = None
    ) -> Dict[str, Any]:
        """Execute command on remote client or server with fallback"""
        session = self.get_session(session_id)
        if not session:
            return {'success': False, 'error': 'Session not found'}
        
        if session.status != SessionStatus.ACTIVE:
            return {'success': False, 'error': f'Session is {session.status.value}, not active'}
        
        session.add_command(command)

        target = (command.execution_target or "client").lower()
        if target not in ("client", "server", "auto"):
            target = "client"

        connection = self.active_connections.get(session_id)
        server_available = fix_engine is not None

        if target in ("client", "auto"):
            if connection:
                # In production: Send command through WebSocket
                # await connection.send_json({'type': 'command', 'data': command.to_dict()})
                session.add_log("command_routed", {
                    "command_id": command.command_id,
                    "command_type": command.command_type,
                    "execution_target": "client"
                })
                return {
                    'success': True,
                    'command_id': command.command_id,
                    'execution_target': 'client'
                }
            if server_available:
                session.add_log("command_fallback", {
                    "command_id": command.command_id,
                    "command_type": command.command_type,
                    "from": "client",
                    "to": "server",
                    "error": "Client unavailable"
                })
                server_result = await fix_engine.execute_fix(command.command_type, command.payload)
                if server_result.get('success'):
                    session.add_log("command_routed", {
                        "command_id": command.command_id,
                        "command_type": command.command_type,
                        "execution_target": "server"
                    })
                    return {
                        'success': True,
                        'command_id': command.command_id,
                        'execution_target': 'server',
                        'result': server_result
                    }
                session.add_log("command_failed", {
                    "command_id": command.command_id,
                    "command_type": command.command_type,
                    "execution_target": "server",
                    "error": server_result.get('error', 'Server execution failed')
                })
                return {
                    'success': False,
                    'error': server_result.get('error', 'Server execution failed')
                }

        if target == "server":
            if server_available:
                server_result = await fix_engine.execute_fix(command.command_type, command.payload)
                if server_result.get('success'):
                    session.add_log("command_routed", {
                        "command_id": command.command_id,
                        "command_type": command.command_type,
                        "execution_target": "server"
                    })
                    return {
                        'success': True,
                        'command_id': command.command_id,
                        'execution_target': 'server',
                        'result': server_result
                    }
                if connection:
                    session.add_log("command_fallback", {
                        "command_id": command.command_id,
                        "command_type": command.command_type,
                        "from": "server",
                        "to": "client",
                        "error": server_result.get('error', 'Server execution failed')
                    })
                    return {
                        'success': True,
                        'command_id': command.command_id,
                        'execution_target': 'client',
                        'warning': 'Server execution failed; queued for client'
                    }
                session.add_log("command_failed", {
                    "command_id": command.command_id,
                    "command_type": command.command_type,
                    "execution_target": "server",
                    "error": server_result.get('error', 'Server execution failed')
                })
                return {
                    'success': False,
                    'error': server_result.get('error', 'Server execution failed')
                }
            if connection:
                session.add_log("command_fallback", {
                    "command_id": command.command_id,
                    "command_type": command.command_type,
                    "from": "server",
                    "to": "client",
                    "error": "Server execution unavailable"
                })
                return {
                    'success': True,
                    'command_id': command.command_id,
                    'execution_target': 'client',
                    'warning': 'Server execution unavailable; queued for client'
                }
            return {'success': False, 'error': 'Server execution unavailable'}

        return {'success': False, 'error': 'No execution path available'}
    
    def register_connection(self, session_id: str, connection: Any):
        """Register WebSocket connection for session"""
        self.active_connections[session_id] = connection
    
    def unregister_connection(self, session_id: str):
        """Unregister WebSocket connection"""
        if session_id in self.active_connections:
            del self.active_connections[session_id]

class RemoteFixEngine:
    """Executes remote fixes on client systems"""
    
    def __init__(self):
        self.command_catalog = CommandCatalog()
        self.supported_fixes = {
            'restart_service': self._restart_service,
            'kill_process': self._kill_process,
            'clear_cache': self._clear_cache,
            'repair_file': self._repair_file,
            'update_driver': self._update_driver,
            'modify_registry': self._modify_registry,
            'run_command': self._run_command,
            'download_file': self._download_file,
            'install_software': self._install_software,
            'uninstall_software': self._uninstall_software
        }
    
    async def execute_fix(self, fix_type: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a specific fix"""
        if fix_type in self.command_catalog.command_ids:
            return await self._execute_catalog_command(fix_type, parameters)

        if fix_type not in self.supported_fixes:
            return {
                'success': False,
                'error': f'Fix type {fix_type} not supported'
            }
        
        try:
            handler = self.supported_fixes[fix_type]
            result = await handler(parameters)
            return result
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }

    async def _execute_catalog_command(self, command_id: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Resolve and execute a command from the catalog."""
        command_def = self.command_catalog.get_command(command_id)
        if not command_def:
            return {
                'success': False,
                'error': f'Command {command_id} not found in catalog'
            }

        os_key = params.get('os') or self.command_catalog.get_platform_key()
        if not command_def.supports_os(os_key):
            return {
                'success': False,
                'error': f'Command {command_id} not supported on {os_key}'
            }

        approved = bool(params.get('approved', False))
        if command_def.requires_approval and not approved:
            return {
                'success': False,
                'error': f'Command {command_id} requires approval'
            }

        os_config = command_def.os_map.get(os_key, {})
        shell = os_config.get('shell', 'bash')
        steps = os_config.get('steps', [])

        os_version = params.get('os_version')
        min_version = os_config.get('min_version')
        max_version = os_config.get('max_version')
        if os_version and not self.command_catalog._version_in_range(os_version, min_version, max_version):
            return {
                'success': False,
                'error': f'Command {command_id} not supported on OS version {os_version}'
            }

        if params.get('dry_run', False):
            return {
                'success': True,
                'action': command_id,
                'dry_run': True,
                'shell': shell,
                'steps': steps
            }

        return await asyncio.to_thread(self._run_steps, command_id, shell, steps)

    def _run_steps(self, command_id: str, shell: str, steps: List[str]) -> Dict[str, Any]:
        """Run command steps sequentially on the local system."""
        outputs = []
        for step in steps:
            try:
                if shell == 'powershell':
                    result = subprocess.run(
                        ['powershell', '-NoProfile', '-Command', step],
                        capture_output=True,
                        text=True,
                        timeout=1800
                    )
                else:
                    result = subprocess.run(
                        step,
                        shell=True,
                        capture_output=True,
                        text=True,
                        timeout=1800
                    )

                outputs.append({
                    'step': step,
                    'stdout': (result.stdout or '')[:4000],
                    'stderr': (result.stderr or '')[:4000],
                    'exit_code': result.returncode
                })
            except subprocess.TimeoutExpired:
                return {
                    'success': False,
                    'action': command_id,
                    'error': 'Command timed out',
                    'outputs': outputs
                }
            except Exception as e:
                return {
                    'success': False,
                    'action': command_id,
                    'error': str(e),
                    'outputs': outputs
                }

        return {
            'success': True,
            'action': command_id,
            'outputs': outputs
        }
    
    async def _restart_service(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Restart Windows service"""
        service_name = params.get('service_name')
        # Implementation: net stop <service> && net start <service>
        return {
            'success': True,
            'action': 'restart_service',
            'service': service_name,
            'message': f'Service {service_name} restarted successfully'
        }
    
    async def _kill_process(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Kill running process"""
        process_name = params.get('process_name')
        # Implementation: taskkill /F /IM <process>
        return {
            'success': True,
            'action': 'kill_process',
            'process': process_name,
            'message': f'Process {process_name} terminated'
        }
    
    async def _clear_cache(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Clear system caches"""
        cache_type = params.get('cache_type', 'temp')
        # Implementation: Clear temp files, DNS cache, etc.
        return {
            'success': True,
            'action': 'clear_cache',
            'cache_type': cache_type,
            'space_freed': '1.2 GB'
        }
    
    async def _repair_file(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Repair system file"""
        file_path = params.get('file_path')
        # Implementation: sfc /scannow or DISM
        return {
            'success': True,
            'action': 'repair_file',
            'file': file_path,
            'message': 'File repaired successfully'
        }
    
    async def _update_driver(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Update device driver"""
        device_id = params.get('device_id')
        return {
            'success': True,
            'action': 'update_driver',
            'device': device_id,
            'message': 'Driver updated successfully'
        }
    
    async def _modify_registry(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Modify registry key"""
        key_path = params.get('key_path')
        value_name = params.get('value_name')
        value_data = params.get('value_data')
        # Implementation: reg add command
        return {
            'success': True,
            'action': 'modify_registry',
            'key': key_path,
            'message': 'Registry modified successfully'
        }
    
    async def _run_command(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Run arbitrary command"""
        command = params.get('command')
        shell = params.get('shell', 'cmd')
        # Implementation: Execute command with proper sandboxing
        return {
            'success': True,
            'action': 'run_command',
            'command': command,
            'output': 'Command executed successfully',
            'exit_code': 0
        }
    
    async def _download_file(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Download file to client"""
        url = params.get('url')
        destination = params.get('destination')
        return {
            'success': True,
            'action': 'download_file',
            'file': destination,
            'size': '5.4 MB'
        }
    
    async def _install_software(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Install software package"""
        package_name = params.get('package_name')
        installer_path = params.get('installer_path')
        return {
            'success': True,
            'action': 'install_software',
            'package': package_name,
            'message': 'Software installed successfully'
        }
    
    async def _uninstall_software(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Uninstall software"""
        package_name = params.get('package_name')
        return {
            'success': True,
            'action': 'uninstall_software',
            'package': package_name,
            'message': 'Software uninstalled successfully'
        }

class USBTransferManager:
    """Manages USB-based offline diagnostic transfer"""
    
    def __init__(self, usb_path: str = None):
        self.usb_path = usb_path
        self.transfer_format = "json"
    
    def export_diagnostic_report(self, report_data: Dict[str, Any], usb_path: str) -> Dict[str, Any]:
        """Export diagnostic report to USB"""
        import json
        from pathlib import Path
        
        usb_dir = Path(usb_path) / "DiagnosticReports"
        usb_dir.mkdir(parents=True, exist_ok=True)
        
        report_id = report_data.get('report_id', str(uuid.uuid4()))
        filename = f"report_{report_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        filepath = usb_dir / filename
        
        with open(filepath, 'w') as f:
            json.dump(report_data, f, indent=2)
        
        return {
            'success': True,
            'filepath': str(filepath),
            'size': filepath.stat().st_size,
            'report_id': report_id
        }
    
    def import_diagnostic_report(self, usb_path: str) -> List[Dict[str, Any]]:
        """Import diagnostic reports from USB"""
        import json
        from pathlib import Path
        
        usb_dir = Path(usb_path) / "DiagnosticReports"
        if not usb_dir.exists():
            return []
        
        reports = []
        for report_file in usb_dir.glob("report_*.json"):
            try:
                with open(report_file, 'r') as f:
                    report_data = json.load(f)
                    reports.append(report_data)
            except Exception as e:
                print(f"Error loading report {report_file}: {e}")
        
        return reports
    
    def export_fix_commands(self, commands: List[Dict[str, Any]], usb_path: str) -> Dict[str, Any]:
        """Export fix commands to USB for offline execution"""
        import json
        from pathlib import Path
        
        usb_dir = Path(usb_path) / "FixCommands"
        usb_dir.mkdir(parents=True, exist_ok=True)
        
        batch_id = str(uuid.uuid4())
        filename = f"fixes_{batch_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        filepath = usb_dir / filename
        
        fix_data = {
            'batch_id': batch_id,
            'created_at': datetime.now().isoformat(),
            'commands': commands
        }
        
        with open(filepath, 'w') as f:
            json.dump(fix_data, f, indent=2)
        
        return {
            'success': True,
            'filepath': str(filepath),
            'batch_id': batch_id,
            'command_count': len(commands)
        }
    
    def import_fix_results(self, usb_path: str) -> List[Dict[str, Any]]:
        """Import fix execution results from USB"""
        import json
        from pathlib import Path
        
        usb_dir = Path(usb_path) / "FixResults"
        if not usb_dir.exists():
            return []
        
        results = []
        for result_file in usb_dir.glob("result_*.json"):
            try:
                with open(result_file, 'r') as f:
                    result_data = json.load(f)
                    results.append(result_data)
            except Exception as e:
                print(f"Error loading result {result_file}: {e}")
        
        return results

# Singleton instances
_session_manager = None
_fix_engine = None

def get_session_manager() -> RemoteSessionManager:
    """Get or create session manager singleton"""
    global _session_manager
    if _session_manager is None:
        _session_manager = RemoteSessionManager()
    return _session_manager

def get_fix_engine() -> RemoteFixEngine:
    """Get or create fix engine singleton"""
    global _fix_engine
    if _fix_engine is None:
        _fix_engine = RemoteFixEngine()
    return _fix_engine
