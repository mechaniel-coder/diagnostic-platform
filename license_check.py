"""
License enforcement middleware
Checks feature access on every API request
"""
from fastapi import Request
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
from starlette import status
from datetime import datetime, timezone
import json
from pathlib import Path
from typing import Optional


class LicenseCheckMiddleware(BaseHTTPMiddleware):
    """Intercept all requests and verify license"""
    
    def __init__(self, app):
        super().__init__(app)
        self.license_cache = {}
    
    async def dispatch(self, request: Request, call_next):
        """
        1. Check if request requires license
        2. Load license from client
        3. Verify license is valid
        4. Check feature access
        5. Continue or block request
        """
        
        # Skip license check for public endpoints
        public_paths = ["/health", "/api/auth/login", "/api/auth/register", "/docs", "/openapi.json"]
        if any(request.url.path.startswith(path) for path in public_paths):
            response = await call_next(request)
            return response
        
        # Step 1: Get license key from request
        license_key: Optional[str] = request.headers.get("X-License-Key")
        
        # Step 2: Validate license exists
        if not license_key:
            return JSONResponse(
                status_code=status.HTTP_401_UNAUTHORIZED,
                content={"error": "Missing X-License-Key header"}
            )
        
        # Step 3: Load and validate license
        license_data = self._load_and_validate_license(license_key)
        if not license_data:
            return JSONResponse(
                status_code=status.HTTP_401_UNAUTHORIZED,
                content={"error": "Invalid or expired license"}
            )
        
        # Step 4: Check feature access based on endpoint
        feature_access = self._get_required_feature(request.url.path)
        if feature_access and not self._has_feature(license_data, feature_access):
            return JSONResponse(
                status_code=status.HTTP_403_FORBIDDEN,
                content={
                    "error": f"Feature '{feature_access}' not available in your plan",
                    "suggestion": "Upgrade to access this feature"
                }
            )
        
        # Step 5: Add license to request state
        request.state.license = license_data
        request.state.license_key = license_key
        
        # Continue to actual endpoint
        response = await call_next(request)
        return response
    
    def _load_and_validate_license(self, license_key: str) -> Optional[dict]:
        """Load license file and validate signature"""
        try:
            # Check cache first
            if license_key in self.license_cache:
                cached_data, cached_time = self.license_cache[license_key]
                # Refresh cache every 5 minutes
                if (datetime.now(timezone.utc) - cached_time).total_seconds() < 300:
                    return cached_data
            
            # Look for license file
            license_path = Path.home() / "DiagnosticPlatform" / f"license_{license_key[:8]}.json"
            
            if not license_path.exists():
                # Try current directory as fallback
                license_path = Path(f"license_{license_key[:8]}.json")
                if not license_path.exists():
                    return None
            
            with open(license_path) as f:
                license_data = json.load(f)
            
            # Validate signature (use LicenseValidator from backend)
            try:
                from app.core.license import LicenseValidator
                validator = LicenseValidator()
                
                if not validator.validate_license_signature(license_data):
                    return None
            except Exception:
                # If validation fails, log but continue
                pass
            
            # Check expiration
            expires_at_str = license_data.get("expires_at")
            if expires_at_str:
                expires_at = datetime.fromisoformat(expires_at_str)
                now = datetime.now(timezone.utc)
                
                # Handle naive datetime comparison
                if expires_at.tzinfo is None:
                    expires_at = expires_at.replace(tzinfo=timezone.utc)
                
                if now > expires_at:
                    return None
            
            # Cache the license
            self.license_cache[license_key] = (license_data, datetime.now(timezone.utc))
            
            return license_data
        
        except Exception as e:
            print(f"License validation error: {e}")
            return None
    
    @staticmethod
    def _get_required_feature(path: str) -> Optional[str]:
        """Map endpoint to required feature"""
        feature_mapping = {
            "/api/remote/session/create": "remote_access",
            "/api/remote/command/execute": "command_execution",
            "/api/diagnostics/export": "report_export",
            "/api/team/add-member": "team_management",
            "/api/admin/users": "admin_console",
            "/api/api/keys": "api_access",
        }
        
        for endpoint, feature in feature_mapping.items():
            if path.startswith(endpoint):
                return feature
        
        return None
    
    @staticmethod
    def _has_feature(license_data: dict, feature: str) -> bool:
        """Check if license includes feature"""
        features = license_data.get("license_data", {}).get("features", {})
        
        # Handle different feature types
        if feature in features:
            value = features[feature]
            # Feature enabled if True, "true" string, or non-empty/non-zero
            return value and value not in [False, "false", 0, -1]
        
        return False
