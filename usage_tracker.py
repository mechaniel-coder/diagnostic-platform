"""
Track usage per license - diagnostics run count, API calls, etc.
"""
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
from typing import Dict, Optional


class UsageTracker:
    """Track and enforce usage limits per license"""
    
    def __init__(self, storage_path: Optional[str] = None):
        if storage_path is None:
            storage_path = str(Path.home() / "DiagnosticPlatform" / "usage_tracking")
        
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)
    
    def get_usage(self, license_key: str) -> dict:
        """Get current usage stats for license"""
        usage_file = self.storage_path / f"{license_key}.json"
        
        if not usage_file.exists():
            return self._init_usage(license_key)
        
        try:
            with open(usage_file) as f:
                return json.load(f)
        except Exception:
            # If file is corrupted, reinitialize
            return self._init_usage(license_key)
    
    def increment_diagnostics(self, license_key: str, count: int = 1) -> bool:
        """
        Track diagnostic runs
        Returns False if limit exceeded
        """
        usage = self.get_usage(license_key)
        
        # Reset daily counter if new day
        last_date = usage.get("last_run_date")
        today = datetime.now(timezone.utc).date().isoformat()
        
        if last_date != today:
            usage["diagnostics_today"] = 0
            usage["last_run_date"] = today
        
        # Get limit from license
        license_limit = usage.get("max_diagnostics_per_day", 999)
        
        # Check if would exceed limit
        if usage["diagnostics_today"] + count > license_limit:
            return False
        
        # Increment and save
        usage["diagnostics_today"] += count
        usage["updated_at"] = datetime.now(timezone.utc).isoformat()
        self._save_usage(license_key, usage)
        return True
    
    def get_remaining_diagnostics(self, license_key: str) -> int:
        """Get remaining diagnostic runs for today"""
        usage = self.get_usage(license_key)
        limit = usage.get("max_diagnostics_per_day", 999)
        used = usage.get("diagnostics_today", 0)
        return max(0, limit - used)
    
    def check_api_limit(self, license_key: str) -> bool:
        """Check if API call would exceed rate limit"""
        usage = self.get_usage(license_key)
        
        # Reset hourly counter if new hour
        last_call = usage.get("last_api_call")
        now = datetime.now(timezone.utc)
        
        if last_call:
            try:
                last_call_dt = datetime.fromisoformat(last_call)
                # Handle naive datetime
                if last_call_dt.tzinfo is None:
                    last_call_dt = last_call_dt.replace(tzinfo=timezone.utc)
                
                if (now - last_call_dt).total_seconds() > 3600:
                    usage["api_calls_this_hour"] = 0
            except Exception:
                usage["api_calls_this_hour"] = 0
        
        # Get limit from license tier
        api_limit = usage.get("api_rate_limit_per_hour", 1000)
        
        if usage.get("api_calls_this_hour", 0) >= api_limit:
            return False
        
        # Increment
        usage["api_calls_this_hour"] = usage.get("api_calls_this_hour", 0) + 1
        usage["last_api_call"] = now.isoformat()
        self._save_usage(license_key, usage)
        return True
    
    def _init_usage(self, license_key: str) -> dict:
        """Create new usage tracking file"""
        now = datetime.now(timezone.utc)
        usage = {
            "license_key": license_key,
            "created_at": now.isoformat(),
            "updated_at": now.isoformat(),
            "diagnostics_today": 0,
            "last_run_date": now.date().isoformat(),
            "api_calls_this_hour": 0,
            "last_api_call": None,
            "max_diagnostics_per_day": 999,
            "api_rate_limit_per_hour": 1000,
        }
        self._save_usage(license_key, usage)
        return usage
    
    def _save_usage(self, license_key: str, usage: dict):
        """Save usage to file"""
        usage_file = self.storage_path / f"{license_key}.json"
        try:
            with open(usage_file, 'w') as f:
                json.dump(usage, f, indent=2)
        except Exception as e:
            print(f"Error saving usage: {e}")
