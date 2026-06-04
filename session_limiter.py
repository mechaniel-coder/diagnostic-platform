"""
Track and limit concurrent sessions per license tier
"""
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Dict, List, Optional


class SessionLimiter:
    """Enforce concurrent session limits"""
    
    def __init__(self, max_concurrent_default: int = 1):
        self.sessions_path = Path.home() / "DiagnosticPlatform" / "sessions"
        self.sessions_path.mkdir(parents=True, exist_ok=True)
        self.max_concurrent_default = max_concurrent_default
    
    def start_session(self, license_key: str, session_id: str, limit: int) -> bool:
        """
        Start a new concurrent session
        Returns False if limit would be exceeded
        """
        sessions_file = self.sessions_path / f"{license_key}_sessions.json"
        
        # Load existing sessions
        if sessions_file.exists():
            try:
                with open(sessions_file) as f:
                    sessions = json.load(f)
            except Exception:
                sessions = []
        else:
            sessions = []
        
        # Clean up expired sessions (older than 24 hours)
        cutoff = datetime.now(timezone.utc) - timedelta(hours=24)
        cleaned_sessions = []
        for session in sessions:
            try:
                started_at = datetime.fromisoformat(session.get("started_at", ""))
                # Handle naive datetime
                if started_at.tzinfo is None:
                    started_at = started_at.replace(tzinfo=timezone.utc)
                
                if started_at > cutoff:
                    cleaned_sessions.append(session)
            except Exception:
                # Skip invalid sessions
                pass
        
        sessions = cleaned_sessions
        
        # Clean up inactive sessions too
        active_sessions = [s for s in sessions if s.get("active")]
        if len(active_sessions) >= limit:
            return False
        
        # Add new session
        now = datetime.now(timezone.utc)
        sessions.append({
            "session_id": session_id,
            "started_at": now.isoformat(),
            "active": True,
            "technician_id": None  # Set by caller if needed
        })
        
        # Save
        try:
            with open(sessions_file, 'w') as f:
                json.dump(sessions, f)
        except Exception as e:
            print(f"Error saving sessions: {e}")
            return False
        
        return True
    
    def end_session(self, license_key: str, session_id: str):
        """Mark session as ended"""
        sessions_file = self.sessions_path / f"{license_key}_sessions.json"
        
        if not sessions_file.exists():
            return
        
        try:
            with open(sessions_file) as f:
                sessions = json.load(f)
        except Exception:
            return
        
        for session in sessions:
            if session.get("session_id") == session_id:
                session["active"] = False
                session["ended_at"] = datetime.now(timezone.utc).isoformat()
        
        try:
            with open(sessions_file, 'w') as f:
                json.dump(sessions, f)
        except Exception as e:
            print(f"Error updating sessions: {e}")
    
    def get_active_session_count(self, license_key: str) -> int:
        """Get number of currently active sessions"""
        sessions_file = self.sessions_path / f"{license_key}_sessions.json"
        
        if not sessions_file.exists():
            return 0
        
        try:
            with open(sessions_file) as f:
                sessions = json.load(f)
        except Exception:
            return 0
        
        return sum(1 for s in sessions if s.get("active"))
