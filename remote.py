"""
Remote Session API Routes
Enables remote connections and fix execution
"""

from fastapi import APIRouter, HTTPException, WebSocket, WebSocketDisconnect, BackgroundTasks
from typing import Optional, Dict, Any, List
from pydantic import BaseModel
from datetime import datetime
import asyncio

from ...core.remote_session import (
    get_session_manager,
    get_fix_engine,
    ConnectionType,
    RemoteCommand,
    USBTransferManager
)
from ...core.command_catalog import CommandCatalog

router = APIRouter()

# Request/Response Models
class CreateSessionRequest(BaseModel):
    client_id: str
    technician_id: str
    connection_type: str  # "remote_web", "remote_agent", "usb_transfer", "direct_connect"

class SessionResponse(BaseModel):
    session_id: str
    access_code: str
    status: str
    connection_type: str
    created_at: str
    expires_at: str

class JoinSessionRequest(BaseModel):
    access_code: str

class ExecuteCommandRequest(BaseModel):
    command_type: str
    payload: Dict[str, Any]
    execution_target: Optional[str] = None  # client | server | auto
    approved: Optional[bool] = None
    dry_run: Optional[bool] = None

class CommandResponse(BaseModel):
    command_id: str
    status: str
    message: str

class USBExportRequest(BaseModel):
    report_data: Dict[str, Any]
    usb_path: str

class USBImportRequest(BaseModel):
    usb_path: str


@router.get("/commands")
async def list_available_commands(
    os_key: Optional[str] = None,
    role: Optional[str] = None,
    severity: Optional[str] = None,
    os_version: Optional[str] = None
):
    """List available automated command packs filtered by OS/role/severity."""
    catalog = CommandCatalog()
    platform_key = os_key or None
    commands = catalog.list_commands(platform_key, role, severity, os_version)
    return {
        "total": len(commands),
        "commands": commands
    }

# API Endpoints

@router.post("/session/create", response_model=SessionResponse)
async def create_remote_session(request: CreateSessionRequest):
    """
    Create a new remote session for technician-to-client connection
    
    Returns session ID and 6-digit access code for client to join
    """
    try:
        manager = get_session_manager()
        
        # Parse connection type
        try:
            conn_type = ConnectionType[request.connection_type.upper()]
        except KeyError:
            raise HTTPException(status_code=400, detail=f"Invalid connection type: {request.connection_type}")
        
        # Create session
        session = manager.create_session(
            client_id=request.client_id,
            technician_id=request.technician_id,
            connection_type=conn_type
        )
        
        return SessionResponse(
            session_id=session.session_id,
            access_code=session.access_code,
            status=session.status.value,
            connection_type=session.connection_type.value,
            created_at=session.created_at.isoformat(),
            expires_at=session.expires_at.isoformat()
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create session: {str(e)}")

@router.post("/session/join")
async def join_remote_session(request: JoinSessionRequest):
    """
    Client joins remote session using 6-digit access code
    
    Returns session details if code is valid and session is pending
    """
    try:
        manager = get_session_manager()
        
        # Find session by access code
        session = manager.get_session_by_access_code(request.access_code)
        
        if not session:
            raise HTTPException(status_code=404, detail="Invalid access code or session expired")
        
        # Start session
        session.start()
        
        return {
            'success': True,
            'session_id': session.session_id,
            'technician_id': session.technician_id,
            'connection_type': session.connection_type.value,
            'message': 'Connected to technician'
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to join session: {str(e)}")

@router.get("/session/{session_id}")
async def get_session_details(session_id: str):
    """Get details of a specific remote session"""
    try:
        manager = get_session_manager()
        session = manager.get_session(session_id)
        
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        return session.to_dict()
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get session: {str(e)}")

@router.get("/sessions/active")
async def get_active_sessions(technician_id: Optional[str] = None):
    """Get all active remote sessions, optionally filtered by technician"""
    try:
        manager = get_session_manager()
        sessions = manager.get_active_sessions(technician_id)
        
        return {
            'total': len(sessions),
            'sessions': [s.to_dict() for s in sessions]
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get sessions: {str(e)}")

@router.get("/sessions/client/{client_id}")
async def get_client_sessions(client_id: str):
    """Get all sessions for a specific client"""
    try:
        manager = get_session_manager()
        sessions = manager.get_client_sessions(client_id)
        
        return {
            'client_id': client_id,
            'total': len(sessions),
            'sessions': [s.to_dict() for s in sessions]
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get client sessions: {str(e)}")

@router.post("/session/{session_id}/command", response_model=CommandResponse)
async def execute_remote_command(session_id: str, request: ExecuteCommandRequest):
    """
    Execute a command on the remote client
    
    Supported command types:
    - restart_service: Restart Windows service
    - kill_process: Terminate process
    - clear_cache: Clear system caches
    - repair_file: Repair system files
    - update_driver: Update device driver
    - modify_registry: Modify registry keys
    - run_command: Execute arbitrary command
    - download_file: Download file to client
    - install_software: Install software package
    - uninstall_software: Uninstall software
    """
    try:
        manager = get_session_manager()
        fix_engine = get_fix_engine()
        
        # Create command
        from uuid import uuid4
        payload = dict(request.payload or {})
        if request.approved is not None:
            payload['approved'] = request.approved
        if request.dry_run is not None:
            payload['dry_run'] = request.dry_run

        command = RemoteCommand(
            command_id=str(uuid4()),
            command_type=request.command_type,
            payload=payload,
            execution_target=request.execution_target or "client"
        )
        
        # Execute command
        result = await manager.execute_remote_command(session_id, command, fix_engine)
        
        if not result['success']:
            raise HTTPException(status_code=400, detail=result['error'])
        
        return CommandResponse(
            command_id=command.command_id,
            status="queued",
            message=f"Command {request.command_type} queued for execution"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to execute command: {str(e)}")

@router.post("/session/{session_id}/pause")
async def pause_session(session_id: str):
    """Pause an active remote session"""
    try:
        manager = get_session_manager()
        session = manager.get_session(session_id)
        
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        session.pause()
        
        return {
            'success': True,
            'session_id': session_id,
            'status': session.status.value,
            'message': 'Session paused'
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to pause session: {str(e)}")

@router.post("/session/{session_id}/resume")
async def resume_session(session_id: str):
    """Resume a paused remote session"""
    try:
        manager = get_session_manager()
        session = manager.get_session(session_id)
        
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        session.resume()
        
        return {
            'success': True,
            'session_id': session_id,
            'status': session.status.value,
            'message': 'Session resumed'
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to resume session: {str(e)}")

@router.post("/session/{session_id}/complete")
async def complete_session(session_id: str):
    """Complete and close a remote session"""
    try:
        manager = get_session_manager()
        session = manager.get_session(session_id)
        
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        session.complete()
        manager.unregister_connection(session_id)
        
        return {
            'success': True,
            'session_id': session_id,
            'status': session.status.value,
            'duration_seconds': session.get_duration().total_seconds() if session.get_duration() else 0,
            'commands_executed': len(session.commands),
            'message': 'Session completed successfully'
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to complete session: {str(e)}")

@router.get("/session/{session_id}/logs")
async def get_session_logs(session_id: str):
    """Get session activity logs"""
    try:
        manager = get_session_manager()
        session = manager.get_session(session_id)
        
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        return {
            'session_id': session_id,
            'total_logs': len(session.logs),
            'logs': session.logs
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get logs: {str(e)}")

@router.get("/session/{session_id}/commands")
async def get_session_commands(session_id: str):
    """Get all commands executed in session"""
    try:
        manager = get_session_manager()
        session = manager.get_session(session_id)
        
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        return {
            'session_id': session_id,
            'total_commands': len(session.commands),
            'commands': [cmd.to_dict() for cmd in session.commands]
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get commands: {str(e)}")

# USB Transfer Endpoints

@router.post("/usb/export/report")
async def export_report_to_usb(request: USBExportRequest):
    """
    Export diagnostic report to USB drive for offline transfer
    
    Use this when internet connection is unavailable
    """
    try:
        usb_manager = USBTransferManager()
        result = usb_manager.export_diagnostic_report(
            report_data=request.report_data,
            usb_path=request.usb_path
        )
        
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to export to USB: {str(e)}")

@router.post("/usb/import/reports")
async def import_reports_from_usb(request: USBImportRequest):
    """
    Import diagnostic reports from USB drive
    
    Technician uses this to load reports from USB
    """
    try:
        usb_manager = USBTransferManager()
        reports = usb_manager.import_diagnostic_report(request.usb_path)
        
        return {
            'success': True,
            'reports_imported': len(reports),
            'reports': reports
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to import from USB: {str(e)}")

@router.post("/usb/export/fixes")
async def export_fixes_to_usb(usb_path: str, commands: List[Dict[str, Any]]):
    """
    Export fix commands to USB for offline execution
    
    Technician prepares fixes on USB, client executes offline
    """
    try:
        usb_manager = USBTransferManager()
        result = usb_manager.export_fix_commands(commands, usb_path)
        
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to export fixes: {str(e)}")

@router.post("/usb/import/results")
async def import_fix_results_from_usb(request: USBImportRequest):
    """
    Import fix execution results from USB
    
    After client executes fixes offline, results are imported
    """
    try:
        usb_manager = USBTransferManager()
        results = usb_manager.import_fix_results(request.usb_path)
        
        return {
            'success': True,
            'results_imported': len(results),
            'results': results
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to import results: {str(e)}")

# WebSocket for Real-Time Communication

@router.websocket("/ws/{session_id}")
async def websocket_endpoint(websocket: WebSocket, session_id: str):
    """
    WebSocket connection for real-time remote session communication
    
    Used for live command execution and status updates
    """
    await websocket.accept()
    
    manager = get_session_manager()
    session = manager.get_session(session_id)
    
    if not session:
        await websocket.send_json({'error': 'Session not found'})
        await websocket.close()
        return
    
    # Register connection
    manager.register_connection(session_id, websocket)
    
    try:
        # Send connection established message
        await websocket.send_json({
            'type': 'connected',
            'session_id': session_id,
            'status': session.status.value,
            'message': 'WebSocket connection established'
        })
        
        # Listen for messages
        while True:
            data = await websocket.receive_json()
            
            message_type = data.get('type')
            
            if message_type == 'ping':
                # Heartbeat
                await websocket.send_json({'type': 'pong', 'timestamp': datetime.now().isoformat()})
            
            elif message_type == 'command_result':
                # Client sending command execution result
                command_id = data.get('command_id')
                result = data.get('result')
                
                # Find and update command
                for command in session.commands:
                    if command.command_id == command_id:
                        command.status = 'completed'
                        command.result = result
                        command.executed_at = datetime.now()
                        break
                
                session.add_log('command_completed', {
                    'command_id': command_id,
                    'result': result
                })
                
                # Echo result back
                await websocket.send_json({
                    'type': 'command_acknowledged',
                    'command_id': command_id
                })
            
            elif message_type == 'system_info':
                # Client sending system information
                session.system_info = data.get('info', {})
                session.add_log('system_info_updated', {'keys': list(session.system_info.keys())})
            
            elif message_type == 'disconnect':
                # Client requesting disconnect
                break
                
    except WebSocketDisconnect:
        pass
    except Exception as e:
        print(f"WebSocket error: {e}")
    finally:
        # Unregister connection
        manager.unregister_connection(session_id)
        session.add_log('websocket_disconnected', {'message': 'Client disconnected'})

@router.get("/fixes/available")
async def get_available_fixes():
    """Get list of all available remote fix actions"""
    fix_engine = get_fix_engine()
    
    return {
        'total_fixes': len(fix_engine.supported_fixes),
        'fixes': [
            {
                'type': 'restart_service',
                'name': 'Restart Windows Service',
                'description': 'Stop and restart a Windows service',
                'parameters': {'service_name': 'string'},
                'risk_level': 'medium'
            },
            {
                'type': 'kill_process',
                'name': 'Terminate Process',
                'description': 'Force kill a running process',
                'parameters': {'process_name': 'string'},
                'risk_level': 'medium'
            },
            {
                'type': 'clear_cache',
                'name': 'Clear System Cache',
                'description': 'Clear temporary files and caches',
                'parameters': {'cache_type': 'string (temp|dns|browser)'},
                'risk_level': 'low'
            },
            {
                'type': 'repair_file',
                'name': 'Repair System Files',
                'description': 'Run SFC or DISM to repair corrupted files',
                'parameters': {'file_path': 'string'},
                'risk_level': 'high'
            },
            {
                'type': 'update_driver',
                'name': 'Update Device Driver',
                'description': 'Update driver for specific device',
                'parameters': {'device_id': 'string'},
                'risk_level': 'medium'
            },
            {
                'type': 'modify_registry',
                'name': 'Modify Registry',
                'description': 'Add or modify Windows registry keys',
                'parameters': {'key_path': 'string', 'value_name': 'string', 'value_data': 'any'},
                'risk_level': 'critical'
            },
            {
                'type': 'run_command',
                'name': 'Execute Command',
                'description': 'Run arbitrary command on client system',
                'parameters': {'command': 'string', 'shell': 'string (cmd|powershell)'},
                'risk_level': 'critical'
            },
            {
                'type': 'download_file',
                'name': 'Download File',
                'description': 'Download file from URL to client',
                'parameters': {'url': 'string', 'destination': 'string'},
                'risk_level': 'medium'
            },
            {
                'type': 'install_software',
                'name': 'Install Software',
                'description': 'Install software package on client',
                'parameters': {'package_name': 'string', 'installer_path': 'string'},
                'risk_level': 'high'
            },
            {
                'type': 'uninstall_software',
                'name': 'Uninstall Software',
                'description': 'Remove installed software',
                'parameters': {'package_name': 'string'},
                'risk_level': 'medium'
            }
        ]
    }

# Background cleanup task
@router.on_event("startup")
async def startup_cleanup():
    """Start background task to cleanup expired sessions"""
    async def cleanup_task():
        while True:
            manager = get_session_manager()
            manager.cleanup_expired_sessions()
            await asyncio.sleep(300)  # Every 5 minutes
    
    asyncio.create_task(cleanup_task())
