"""
Production Deployment - Security & Monitoring Middleware
Integrates authentication, rate limiting, and monitoring
"""

from fastapi import Request, HTTPException, status, Depends
from fastapi.responses import JSONResponse
import time
from typing import Callable, Optional


class ProductionMiddleware:
    """Middleware for production deployment"""
    
    def __init__(self, auth_manager, rate_limiter, metrics_collector, logger):
        self.auth_manager = auth_manager
        self.rate_limiter = rate_limiter
        self.metrics = metrics_collector
        self.logger = logger
    
    async def authenticate_request(self, request: Request) -> Optional[str]:
        """Extract and validate authentication from request"""
        auth_header = request.headers.get("Authorization")
        
        if not auth_header:
            return None
        
        try:
            scheme, token = auth_header.split()
            if scheme.lower() != "bearer":
                return None
            
            user_id = self.auth_manager.verify_token(token)
            return user_id
        except ValueError:
            return None
    
    async def apply_rate_limit(self, user_id: str, endpoint: str) -> bool:
        """Check rate limiting"""
        # Different limits for different endpoints
        limits = {
            "/api/enterprise/ml/": 50,
            "/api/enterprise/reporting/": 100,
            "/api/enterprise/audit/": 200,
        }
        
        limit = 100  # Default
        for path_prefix, path_limit in limits.items():
            if endpoint.startswith(path_prefix):
                limit = path_limit
                break
        
        return self.rate_limiter.is_rate_limited(user_id, limit=limit)
    
    async def log_request(self, request: Request, user_id: Optional[str]):
        """Log request details"""
        self.logger.info(
            "request_received",
            f"{request.method} {request.url.path}",
            {
                "method": request.method,
                "path": request.url.path,
                "user_id": user_id or "anonymous"
            }
        )
    
    async def log_response(self, endpoint: str, latency_ms: float, status_code: int, user_id: Optional[str]):
        """Log response details"""
        success = 200 <= status_code < 300
        
        self.metrics.record_request(endpoint, latency_ms, success)
        self.metrics.increment_counter(
            "http_responses",
            tags={"endpoint": endpoint, "status": str(status_code)}
        )
        
        if status_code >= 400:
            self.logger.error(
                "request_error",
                f"Request failed with status {status_code}",
                {
                    "endpoint": endpoint,
                    "status_code": status_code,
                    "latency_ms": latency_ms,
                    "user_id": user_id
                }
            )


class SecurityHeaders:
    """Add security headers to responses"""
    
    @staticmethod
    def add_security_headers(response: JSONResponse) -> JSONResponse:
        """Add security headers"""
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        response.headers["Content-Security-Policy"] = "default-src 'self'"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        return response


class InputValidation:
    """Validate and sanitize input"""
    
    @staticmethod
    def sanitize_string(value: str, max_length: int = 1000) -> str:
        """Sanitize string input"""
        if not isinstance(value, str):
            raise ValueError("Expected string")
        
        if len(value) > max_length:
            raise ValueError(f"String exceeds maximum length of {max_length}")
        
        # Remove potential injection patterns
        dangerous_chars = ["<", ">", "{", "}", "\\", ";"]
        for char in dangerous_chars:
            if char in value and not value.startswith(f"{char}"):
                value = value.replace(char, "")
        
        return value.strip()
    
    @staticmethod
    def validate_email(email: str) -> bool:
        """Validate email format"""
        import re
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, email))
    
    @staticmethod
    def validate_uuid(value: str) -> bool:
        """Validate UUID format"""
        import re
        pattern = r'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'
        return bool(re.match(pattern, value.lower()))


class ErrorHandling:
    """Centralized error handling"""
    
    @staticmethod
    def handle_validation_error(error: ValueError, logger) -> JSONResponse:
        """Handle validation errors"""
        logger.warning("validation_error", str(error))
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={"detail": str(error)}
        )
    
    @staticmethod
    def handle_auth_error(logger) -> JSONResponse:
        """Handle authentication errors"""
        logger.warning("auth_error", "Authentication failed")
        return JSONResponse(
            status_code=status.HTTP_401_UNAUTHORIZED,
            content={"detail": "Invalid authentication credentials"}
        )
    
    @staticmethod
    def handle_rate_limit_error(logger) -> JSONResponse:
        """Handle rate limit errors"""
        logger.warning("rate_limit_error", "Rate limit exceeded")
        return JSONResponse(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            content={"detail": "Rate limit exceeded"}
        )
    
    @staticmethod
    def handle_server_error(error: Exception, logger) -> JSONResponse:
        """Handle server errors"""
        logger.critical("server_error", str(error), error=str(error))
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"detail": "Internal server error"}
        )


class DataEncryption:
    """Encrypt sensitive data"""
    
    def __init__(self, encryption_key: str):
        self.encryption_key = encryption_key
    
    def encrypt_sensitive_field(self, value: str) -> str:
        """Encrypt sensitive field"""
        from cryptography.fernet import Fernet
        
        # Use a simple encryption for demo - use proper HSM in production
        key = Fernet.generate_key()
        cipher = Fernet(key)
        encrypted = cipher.encrypt(value.encode())
        return encrypted.decode()
    
    def mask_sensitive_value(self, value: str, show_chars: int = 4) -> str:
        """Mask sensitive value"""
        if len(value) <= show_chars:
            return "*" * len(value)
        
        return value[:show_chars] + "*" * (len(value) - show_chars)


class APIGateway:
    """API Gateway functionality"""
    
    def __init__(self):
        self.allowed_origins = [
            "https://example.com",
            "https://app.example.com"
        ]
        self.api_versions = ["v1", "v2"]
    
    def validate_origin(self, origin: str) -> bool:
        """Validate request origin"""
        return origin in self.allowed_origins
    
    def validate_api_version(self, version: str) -> bool:
        """Validate API version"""
        return version in self.api_versions
    
    def get_rate_limit_for_endpoint(self, endpoint: str) -> int:
        """Get rate limit for specific endpoint"""
        premium_endpoints = [
            "/api/enterprise/reporting/",
            "/api/enterprise/ml/"
        ]
        
        for premium in premium_endpoints:
            if endpoint.startswith(premium):
                return 500  # Premium endpoints
        
        return 100  # Standard endpoints
    
    def get_required_permissions(self, method: str, endpoint: str) -> list:
        """Get required permissions for endpoint"""
        permission_map = {
            ("GET", "/api/enterprise/audit"): ["audit:read"],
            ("POST", "/api/enterprise/audit"): ["audit:write"],
            ("DELETE", "/api/enterprise/audit"): ["audit:delete"],
            ("GET", "/api/enterprise/tenants"): ["tenant:read"],
            ("POST", "/api/enterprise/tenants"): ["tenant:create"],
        }
        
        return permission_map.get((method, endpoint), ["user:read"])
