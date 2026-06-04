"""
Authentication & Security Components
JWT-based auth, role-based access control, rate limiting
"""

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthCredentials
from datetime import datetime, timedelta
from typing import Optional, Dict, List
from uuid import uuid4
import jwt
from dataclasses import dataclass, field


@dataclass
class User:
    """User with authentication"""
    user_id: str = field(default_factory=lambda: str(uuid4()))
    email: str = ""
    password_hash: str = ""
    roles: List[str] = field(default_factory=list)
    is_active: bool = True
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class APIKey:
    """API key for service authentication"""
    key_id: str = field(default_factory=lambda: str(uuid4()))
    key_hash: str = ""
    user_id: str = ""
    name: str = ""
    scopes: List[str] = field(default_factory=list)
    rate_limit: int = 1000  # requests per hour
    is_active: bool = True
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())


class AuthenticationManager:
    """Manage authentication and JWT tokens"""
    
    def __init__(self, secret_key: str = "your-secret-key-change-in-production"):
        self.secret_key = secret_key
        self.algorithm = "HS256"
        self.access_token_expire_minutes = 30
        self.users: Dict[str, User] = {}
        self.api_keys: Dict[str, APIKey] = {}
    
    def create_access_token(self, user_id: str) -> str:
        """Create JWT access token"""
        expire = datetime.utcnow() + timedelta(minutes=self.access_token_expire_minutes)
        to_encode = {
            "sub": user_id,
            "exp": expire,
            "iat": datetime.utcnow()
        }
        encoded_jwt = jwt.encode(to_encode, self.secret_key, algorithm=self.algorithm)
        return encoded_jwt
    
    def verify_token(self, token: str) -> Optional[str]:
        """Verify JWT token and return user_id"""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            user_id: str = payload.get("sub")
            if user_id is None:
                return None
            return user_id
        except jwt.PyJWTError:
            return None
    
    def register_user(self, email: str, password: str, roles: List[str] = None) -> User:
        """Register new user"""
        user = User(
            email=email,
            password_hash=self._hash_password(password),
            roles=roles or ["user"]
        )
        self.users[user.user_id] = user
        return user
    
    def authenticate_user(self, email: str, password: str) -> Optional[User]:
        """Authenticate user by email and password"""
        for user in self.users.values():
            if user.email == email and self._verify_password(password, user.password_hash):
                return user
        return None
    
    def _hash_password(self, password: str) -> str:
        """Hash password (simplified - use bcrypt in production)"""
        import hashlib
        return hashlib.sha256(password.encode()).hexdigest()
    
    def _verify_password(self, password: str, hash_: str) -> bool:
        """Verify password against hash"""
        return self._hash_password(password) == hash_
    
    def create_api_key(self, user_id: str, name: str, scopes: List[str]) -> APIKey:
        """Create API key for user"""
        key = APIKey(
            user_id=user_id,
            name=name,
            scopes=scopes
        )
        self.api_keys[key.key_id] = key
        return key


class RateLimiter:
    """Rate limiting for API endpoints"""
    
    def __init__(self):
        self.requests: Dict[str, List[datetime]] = {}
    
    def is_rate_limited(self, user_id: str, limit: int = 100, window_seconds: int = 60) -> bool:
        """Check if user has exceeded rate limit"""
        now = datetime.now()
        window_start = now - timedelta(seconds=window_seconds)
        
        if user_id not in self.requests:
            self.requests[user_id] = []
        
        # Remove old requests outside window
        self.requests[user_id] = [
            req_time for req_time in self.requests[user_id]
            if req_time > window_start
        ]
        
        # Check limit
        if len(self.requests[user_id]) >= limit:
            return True
        
        # Add current request
        self.requests[user_id].append(now)
        return False
    
    def get_remaining_requests(self, user_id: str, limit: int = 100) -> int:
        """Get remaining requests for user"""
        if user_id not in self.requests:
            return limit
        return max(0, limit - len(self.requests[user_id]))


class RoleBasedAccessControl:
    """RBAC for fine-grained access control"""
    
    def __init__(self):
        self.role_permissions: Dict[str, List[str]] = {
            "admin": [
                "user:create", "user:read", "user:update", "user:delete",
                "tenant:create", "tenant:read", "tenant:update", "tenant:delete",
                "audit:read", "audit:export"
            ],
            "manager": [
                "user:read", "user:update",
                "tenant:read", "tenant:update",
                "audit:read"
            ],
            "user": [
                "user:read",
                "tenant:read"
            ],
            "technician": [
                "remote:session:create", "remote:session:read",
                "systems:read", "systems:update"
            ]
        }
    
    def has_permission(self, roles: List[str], required_permission: str) -> bool:
        """Check if user has required permission"""
        for role in roles:
            if role in self.role_permissions:
                if required_permission in self.role_permissions[role]:
                    return True
        return False
    
    def add_role(self, role_name: str, permissions: List[str]):
        """Add new role with permissions"""
        self.role_permissions[role_name] = permissions
    
    def get_role_permissions(self, role: str) -> List[str]:
        """Get permissions for role"""
        return self.role_permissions.get(role, [])
