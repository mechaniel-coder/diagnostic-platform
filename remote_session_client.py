"""
Remote Session Client Agent
Runs on client computer to enable remote connections and fix execution
"""

import asyncio
import json
import sys
import platform
import subprocess
from pathlib import Path
from typing import Dict, Any, Optional
import websockets
import requests
from datetime import datetime

class RemoteSessionClient:
    """Client agent for remote session connections"""
    
    def __init__(self, server_url: str = "http://localhost:8000"):
        self.server_url = server_url
        self.ws_url = server_url.replace("http://", "ws://").replace("https://", "wss://")
        self.session_id: Optional[str] = None
        self.websocket: Optional[Any] = None
        self.running = False
    
    async def connect_with_access_code(self, access_code: str) -> bool:
        """Connect to remote session using 6-digit access code"""
        try:
            print(f"🔗 Connecting to technician with access code: {access_code}")
            
            # Join session
            response = requests.post(
                f"{self.server_url}/api/remote/session/join",
                json={'access_code': access_code}
            )
            
            if response.status_code != 200:
                print(f"❌ Failed to join session: {response.text}")
                return False
            
            data = response.json()
            self.session_id = data['session_id']
            
            print(f"✅ Connected! Session ID: {self.session_id}")
            print(f"👤 Technician: {data['technician_id']}")
            print(f"🔌 Connection Type: {data['connection_type']}")
            
            # Establish WebSocket connection
            await self._connect_websocket()
            
            return True
            
        except Exception as e:
            print(f"❌ Connection error: {e}")
            return False
    
    async def _connect_websocket(self):
        """Establish WebSocket connection for real-time communication"""
        try:
            ws_endpoint = f"{self.ws_url}/api/remote/ws/{self.session_id}"
            self.websocket = await websockets.connect(ws_endpoint)
            
            # Wait for connection confirmation
            welcome = await self.websocket.recv()
            welcome_data = json.loads(welcome)
            
            if welcome_data.get('type') == 'connected':
                print("✅ Real-time connection established")
                
                # Send system information
                await self._send_system_info()
                
                # Start listening for commands
                self.running = True
                await self._listen_for_commands()
            
        except Exception as e:
            print(f"❌ WebSocket error: {e}")
    
    async def _send_system_info(self):
        """Send system information to technician"""
        system_info = {
            'os': platform.system(),
            'os_version': platform.version(),
            'machine': platform.machine(),
            'processor': platform.processor(),
            'python_version': platform.python_version(),
            'hostname': platform.node(),
            'timestamp': datetime.now().isoformat()
        }
        
        await self.websocket.send(json.dumps({
            'type': 'system_info',
            'info': system_info
        }))
        
        print(f"📊 System info sent: {platform.system()} {platform.version()}")
    
    async def _listen_for_commands(self):
        """Listen for commands from technician"""
        print("👂 Listening for remote commands...")
        print("Press Ctrl+C to disconnect")
        print()
        
        try:
            async for message in self.websocket:
                data = json.loads(message)
                message_type = data.get('type')
                
                if message_type == 'command':
                    # Execute remote command
                    command_data = data.get('data')
                    await self._execute_command(command_data)
                
                elif message_type == 'pong':
                    # Heartbeat response
                    pass
                    
        except websockets.exceptions.ConnectionClosed:
            print("🔌 Connection closed")
        except KeyboardInterrupt:
            print("\n👋 Disconnecting...")
        finally:
            self.running = False
    
    async def _execute_command(self, command_data: Dict[str, Any]):
        """Execute a command received from technician"""
        command_id = command_data.get('command_id')
        command_type = command_data.get('command_type')
        payload = command_data.get('payload', {})
        
        print(f"⚙️  Executing: {command_type}")
        print(f"   Command ID: {command_id}")
        
        result = None
        error = None
        
        try:
            # Route to appropriate handler
            if command_type == 'restart_service':
                result = await self._restart_service(payload)
            elif command_type == 'kill_process':
                result = await self._kill_process(payload)
            elif command_type == 'clear_cache':
                result = await self._clear_cache(payload)
            elif command_type == 'run_command':
                result = await self._run_command(payload)
            elif command_type == 'download_file':
                result = await self._download_file(payload)
            else:
                error = f"Unsupported command type: {command_type}"
            
            if error:
                print(f"   ❌ Error: {error}")
            else:
                print(f"   ✅ Success: {result.get('message', 'Completed')}")
        
        except Exception as e:
            error = str(e)
            print(f"   ❌ Exception: {error}")
        
        # Send result back to technician
        await self.websocket.send(json.dumps({
            'type': 'command_result',
            'command_id': command_id,
            'result': {
                'success': error is None,
                'data': result,
                'error': error,
                'executed_at': datetime.now().isoformat()
            }
        }))
    
    async def _restart_service(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Restart Windows service"""
        service_name = params.get('service_name')
        
        if platform.system() != 'Windows':
            raise Exception("Service restart only supported on Windows")
        
        # Stop service
        stop_cmd = f'net stop "{service_name}"'
        subprocess.run(stop_cmd, shell=True, check=True, capture_output=True)
        
        # Start service
        start_cmd = f'net start "{service_name}"'
        subprocess.run(start_cmd, shell=True, check=True, capture_output=True)
        
        return {
            'success': True,
            'service': service_name,
            'message': f'Service {service_name} restarted successfully'
        }
    
    async def _kill_process(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Terminate process"""
        process_name = params.get('process_name')
        
        if platform.system() == 'Windows':
            cmd = f'taskkill /F /IM "{process_name}"'
        else:
            cmd = f'pkill -9 "{process_name}"'
        
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        
        return {
            'success': result.returncode == 0,
            'process': process_name,
            'output': result.stdout,
            'message': f'Process {process_name} terminated'
        }
    
    async def _clear_cache(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Clear system caches"""
        cache_type = params.get('cache_type', 'temp')
        cleared_files = 0
        freed_space = 0
        
        if platform.system() == 'Windows':
            if cache_type == 'temp':
                # Clear Windows temp folders
                temp_paths = [
                    Path(r'C:\Windows\Temp'),
                    Path.home() / 'AppData' / 'Local' / 'Temp'
                ]
                
                for temp_path in temp_paths:
                    if temp_path.exists():
                        for item in temp_path.iterdir():
                            try:
                                if item.is_file():
                                    freed_space += item.stat().st_size
                                    item.unlink()
                                    cleared_files += 1
                                elif item.is_dir():
                                    import shutil
                                    shutil.rmtree(item, ignore_errors=True)
                                    cleared_files += 1
                            except:
                                pass
            
            elif cache_type == 'dns':
                # Flush DNS cache
                subprocess.run('ipconfig /flushdns', shell=True, capture_output=True)
        
        return {
            'success': True,
            'cache_type': cache_type,
            'files_cleared': cleared_files,
            'space_freed_mb': round(freed_space / (1024 * 1024), 2),
            'message': f'Cleared {cache_type} cache'
        }
    
    async def _run_command(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute arbitrary command"""
        command = params.get('command')
        shell_type = params.get('shell', 'cmd')
        
        if platform.system() == 'Windows':
            if shell_type == 'powershell':
                cmd = ['powershell', '-Command', command]
            else:
                cmd = command
        else:
            cmd = command
        
        result = subprocess.run(
            cmd,
            shell=True,
            capture_output=True,
            text=True,
            timeout=30
        )
        
        return {
            'success': result.returncode == 0,
            'command': command,
            'exit_code': result.returncode,
            'stdout': result.stdout[:1000],  # Limit output
            'stderr': result.stderr[:1000],
            'message': 'Command executed'
        }
    
    async def _download_file(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Download file from URL"""
        url = params.get('url')
        destination = params.get('destination')
        
        response = requests.get(url, stream=True)
        response.raise_for_status()
        
        dest_path = Path(destination)
        dest_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(dest_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        
        file_size = dest_path.stat().st_size
        
        return {
            'success': True,
            'file': str(dest_path),
            'size_bytes': file_size,
            'size_mb': round(file_size / (1024 * 1024), 2),
            'message': f'File downloaded to {destination}'
        }
    
    async def send_heartbeat(self):
        """Send periodic heartbeat to keep connection alive"""
        while self.running:
            try:
                await self.websocket.send(json.dumps({'type': 'ping'}))
                await asyncio.sleep(30)  # Every 30 seconds
            except:
                break
    
    async def disconnect(self):
        """Disconnect from remote session"""
        if self.websocket:
            await self.websocket.send(json.dumps({'type': 'disconnect'}))
            await self.websocket.close()
        
        print("👋 Disconnected from remote session")

async def main():
    """Main entry point"""
    print("╔══════════════════════════════════════════════════════════╗")
    print("║       DIAGNOSTIC PLATFORM - REMOTE SESSION CLIENT       ║")
    print("╚══════════════════════════════════════════════════════════╝")
    print()
    
    # Get server URL
    server_url = input("Server URL [http://localhost:8000]: ").strip()
    if not server_url:
        server_url = "http://localhost:8000"
    
    client = RemoteSessionClient(server_url)
    
    # Get access code from user
    print()
    print("Enter the 6-digit access code provided by your technician:")
    access_code = input("Access Code: ").strip()
    
    if len(access_code) != 6 or not access_code.isdigit():
        print("❌ Invalid access code format. Must be 6 digits.")
        return
    
    print()
    
    # Connect to session
    connected = await client.connect_with_access_code(access_code)
    
    if not connected:
        print("❌ Failed to connect to remote session")
        return
    
    print()
    print("✅ Remote session active!")
    print("The technician can now send commands to your computer.")
    print()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n👋 Session terminated by user")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)
