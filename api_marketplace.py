"""
API Marketplace & Developer Portal
Public API keys, rate limiting, plugin system, community integrations
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional
from datetime import datetime
from uuid import uuid4


@dataclass
class APIKey:
    """API key for developers"""
    key_id: str = field(default_factory=lambda: f"key_{uuid4().hex[:8]}")
    api_key: str = field(default_factory=lambda: f"pk_{uuid4().hex[:32]}")
    secret_key: str = field(default_factory=lambda: f"sk_{uuid4().hex[:32]}")
    
    # Owner
    owner_email: str = ""
    owner_name: str = ""
    
    # Access
    scopes: List[str] = field(default_factory=list)
    rate_limit_per_hour: int = 1000
    
    # Status
    active: bool = True
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    last_used: Optional[str] = None
    
    # Usage stats
    total_requests: int = 0
    requests_today: int = 0


@dataclass
class Plugin:
    """Community plugin"""
    plugin_id: str = field(default_factory=lambda: f"plugin_{uuid4().hex[:8]}")
    name: str = ""
    description: str = ""
    author: str = ""
    version: str = "1.0.0"
    
    # Code
    entry_point: str = ""
    dependencies: List[str] = field(default_factory=list)
    
    # Stats
    downloads: int = 0
    rating: float = 0.0
    
    published_at: str = field(default_factory=lambda: datetime.now().isoformat())


class APIMarketplace:
    """Manage API marketplace"""
    
    def __init__(self):
        self.api_keys: Dict[str, APIKey] = {}
        self.plugins: Dict[str, Plugin] = {}
        self.rate_limit_tracker: Dict[str, List] = {}
    
    def create_api_key(self, owner_data: Dict) -> APIKey:
        """Generate API key for developer"""
        key = APIKey(
            owner_email=owner_data["email"],
            owner_name=owner_data.get("name", ""),
            scopes=owner_data.get("scopes", ["read"]),
            rate_limit_per_hour=owner_data.get("rate_limit", 1000)
        )
        
        self.api_keys[key.key_id] = key
        return key
    
    def validate_api_key(self, api_key: str) -> Optional[APIKey]:
        """Validate API key"""
        for key in self.api_keys.values():
            if key.api_key == api_key and key.active:
                key.last_used = datetime.now().isoformat()
                key.total_requests += 1
                return key
        return None
    
    def check_rate_limit(self, api_key: str) -> bool:
        """Check if request is within rate limit"""
        key = self.validate_api_key(api_key)
        if not key:
            return False
        
        # Simple rate limiting
        if key.requests_today >= key.rate_limit_per_hour:
            return False
        
        key.requests_today += 1
        return True
    
    def publish_plugin(self, plugin_data: Dict) -> Plugin:
        """Publish community plugin"""
        plugin = Plugin(
            name=plugin_data["name"],
            description=plugin_data.get("description", ""),
            author=plugin_data["author"],
            version=plugin_data.get("version", "1.0.0"),
            entry_point=plugin_data["entry_point"],
            dependencies=plugin_data.get("dependencies", [])
        )
        
        self.plugins[plugin.plugin_id] = plugin
        return plugin
    
    def search_plugins(self, query: str) -> List[Plugin]:
        """Search available plugins"""
        results = []
        query_lower = query.lower()
        
        for plugin in self.plugins.values():
            if query_lower in plugin.name.lower() or query_lower in plugin.description.lower():
                results.append(plugin)
        
        return results
