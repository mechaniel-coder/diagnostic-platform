"""
White-Label & Multi-Tenancy Manager
MSP rebrand capabilities, custom domains, tenant isolation, partner portal
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any
from datetime import datetime
from uuid import uuid4
import json


@dataclass
class Tenant:
    """Multi-tenant organization"""
    tenant_id: str = field(default_factory=lambda: f"tenant_{uuid4().hex[:8]}")
    name: str = ""
    type: str = "msp"  # msp, enterprise, reseller
    
    # Branding
    logo_url: Optional[str] = None
    primary_color: str = "#0066CC"
    secondary_color: str = "#FF6600"
    custom_css: Optional[str] = None
    
    # Domain
    custom_domain: Optional[str] = None
    subdomain: str = ""  # tenant.platform.com
    
    # Features
    enabled_features: List[str] = field(default_factory=list)
    feature_flags: Dict[str, bool] = field(default_factory=dict)
    
    # Limits
    max_clients: Optional[int] = None
    max_systems: Optional[int] = None
    max_users: Optional[int] = None
    
    # Status
    status: str = "active"  # active, suspended, trial
    trial_end_date: Optional[str] = None
    
    # Billing
    billing_plan: str = "standard"
    monthly_fee: float = 0.0
    
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class WhiteLabelConfig:
    """White-label configuration"""
    config_id: str = field(default_factory=lambda: f"wl_{uuid4().hex[:8]}")
    tenant_id: str = ""
    
    # Company info
    company_name: str = ""
    tagline: str = ""
    support_email: str = ""
    support_phone: str = ""
    website_url: str = ""
    
    # Branding assets
    logo_light: Optional[str] = None
    logo_dark: Optional[str] = None
    favicon: Optional[str] = None
    login_background: Optional[str] = None
    
    # Email branding
    email_header_image: Optional[str] = None
    email_footer_text: str = ""
    email_from_name: str = ""
    email_from_address: str = ""
    
    # Legal
    privacy_policy_url: Optional[str] = None
    terms_of_service_url: Optional[str] = None
    
    # Custom text
    welcome_message: str = ""
    dashboard_title: str = "Dashboard"
    
    updated_at: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class TenantIsolation:
    """Tenant data isolation config"""
    isolation_id: str = field(default_factory=lambda: f"iso_{uuid4().hex[:8]}")
    tenant_id: str = ""
    
    # Database isolation
    db_schema: str = ""  # Dedicated schema
    encryption_key_id: str = ""
    
    # Storage isolation
    storage_bucket: str = ""
    storage_path: str = ""
    
    # Network isolation
    api_quota_per_hour: int = 10000
    bandwidth_limit_gb: int = 100
    
    # Access control
    ip_whitelist: List[str] = field(default_factory=list)
    sso_enabled: bool = False
    sso_provider: Optional[str] = None
    
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class PartnerProgram:
    """Partner/reseller program"""
    partner_id: str = field(default_factory=lambda: f"partner_{uuid4().hex[:8]}")
    tenant_id: str = ""
    
    # Program details
    tier: str = "silver"  # bronze, silver, gold, platinum
    commission_rate: float = 0.15  # 15%
    
    # Performance
    clients_referred: int = 0
    monthly_revenue_generated: float = 0.0
    commission_earned: float = 0.0
    commission_paid: float = 0.0
    
    # Status
    status: str = "active"  # active, probation, suspended
    joined_date: str = field(default_factory=lambda: datetime.now().isoformat())
    
    # Portal access
    portal_enabled: bool = True
    can_provision_tenants: bool = True
    can_set_pricing: bool = False


class TenantManager:
    """Manage multi-tenancy and white-labeling"""
    
    def __init__(self):
        self.tenants: Dict[str, Tenant] = {}
        self.whitelabel_configs: Dict[str, WhiteLabelConfig] = {}
        self.isolations: Dict[str, TenantIsolation] = {}
        self.partners: Dict[str, PartnerProgram] = {}
    
    def create_tenant(self, tenant_data: Dict) -> Tenant:
        """Create new tenant"""
        tenant = Tenant(
            name=tenant_data["name"],
            type=tenant_data.get("type", "msp"),
            subdomain=tenant_data["subdomain"],
            custom_domain=tenant_data.get("custom_domain"),
            enabled_features=tenant_data.get("features", []),
            billing_plan=tenant_data.get("plan", "standard"),
            max_clients=tenant_data.get("max_clients"),
            max_systems=tenant_data.get("max_systems"),
            max_users=tenant_data.get("max_users")
        )
        
        # Set up isolation
        isolation = self._create_isolation(tenant.tenant_id)
        
        self.tenants[tenant.tenant_id] = tenant
        return tenant
    
    def _create_isolation(self, tenant_id: str) -> TenantIsolation:
        """Set up tenant isolation"""
        isolation = TenantIsolation(
            tenant_id=tenant_id,
            db_schema=f"tenant_{tenant_id}",
            storage_bucket=f"tenant-{tenant_id}-data",
            storage_path=f"/tenants/{tenant_id}/",
            encryption_key_id=f"key_{uuid4().hex[:16]}"
        )
        
        self.isolations[isolation.isolation_id] = isolation
        return isolation
    
    def configure_whitelabel(self, tenant_id: str, config_data: Dict) -> WhiteLabelConfig:
        """Configure white-label branding"""
        config = WhiteLabelConfig(
            tenant_id=tenant_id,
            company_name=config_data.get("company_name", ""),
            tagline=config_data.get("tagline", ""),
            support_email=config_data.get("support_email", ""),
            support_phone=config_data.get("support_phone", ""),
            website_url=config_data.get("website", ""),
            logo_light=config_data.get("logo_light"),
            logo_dark=config_data.get("logo_dark"),
            favicon=config_data.get("favicon"),
            email_from_name=config_data.get("email_from_name", ""),
            email_from_address=config_data.get("email_from", ""),
            welcome_message=config_data.get("welcome_message", ""),
            privacy_policy_url=config_data.get("privacy_url"),
            terms_of_service_url=config_data.get("terms_url")
        )
        
        self.whitelabel_configs[config.config_id] = config
        return config
    
    def update_branding(self, tenant_id: str, branding_data: Dict) -> bool:
        """Update tenant branding"""
        if tenant_id not in self.tenants:
            return False
        
        tenant = self.tenants[tenant_id]
        tenant.logo_url = branding_data.get("logo_url", tenant.logo_url)
        tenant.primary_color = branding_data.get("primary_color", tenant.primary_color)
        tenant.secondary_color = branding_data.get("secondary_color", tenant.secondary_color)
        tenant.custom_css = branding_data.get("custom_css", tenant.custom_css)
        
        return True
    
    def set_custom_domain(self, tenant_id: str, domain: str) -> bool:
        """Set custom domain for tenant"""
        if tenant_id not in self.tenants:
            return False
        
        tenant = self.tenants[tenant_id]
        tenant.custom_domain = domain
        
        # In production, configure DNS, SSL certificates, etc.
        return True
    
    def enable_feature(self, tenant_id: str, feature: str) -> bool:
        """Enable feature for tenant"""
        if tenant_id not in self.tenants:
            return False
        
        tenant = self.tenants[tenant_id]
        if feature not in tenant.enabled_features:
            tenant.enabled_features.append(feature)
        
        tenant.feature_flags[feature] = True
        return True
    
    def disable_feature(self, tenant_id: str, feature: str) -> bool:
        """Disable feature for tenant"""
        if tenant_id not in self.tenants:
            return False
        
        tenant = self.tenants[tenant_id]
        if feature in tenant.enabled_features:
            tenant.enabled_features.remove(feature)
        
        tenant.feature_flags[feature] = False
        return True
    
    def check_tenant_limits(self, tenant_id: str, resource_type: str) -> Dict:
        """Check tenant resource limits"""
        if tenant_id not in self.tenants:
            return {"allowed": False, "reason": "Tenant not found"}
        
        tenant = self.tenants[tenant_id]
        
        # In production, query actual usage
        current_usage = {
            "clients": 45,
            "systems": 230,
            "users": 12
        }
        
        limits = {
            "clients": tenant.max_clients,
            "systems": tenant.max_systems,
            "users": tenant.max_users
        }
        
        if resource_type in current_usage:
            current = current_usage[resource_type]
            limit = limits[resource_type]
            
            if limit and current >= limit:
                return {
                    "allowed": False,
                    "current": current,
                    "limit": limit,
                    "reason": f"{resource_type} limit reached"
                }
        
        return {"allowed": True}
    
    def register_partner(self, tenant_id: str, program_data: Dict) -> PartnerProgram:
        """Register as partner/reseller"""
        partner = PartnerProgram(
            tenant_id=tenant_id,
            tier=program_data.get("tier", "silver"),
            commission_rate=program_data.get("commission_rate", 0.15),
            portal_enabled=True,
            can_provision_tenants=program_data.get("can_provision", True),
            can_set_pricing=program_data.get("can_set_pricing", False)
        )
        
        self.partners[partner.partner_id] = partner
        return partner
    
    def record_partner_referral(self, partner_id: str, client_id: str, 
                               monthly_value: float) -> bool:
        """Record partner referral"""
        if partner_id not in self.partners:
            return False
        
        partner = self.partners[partner_id]
        partner.clients_referred += 1
        partner.monthly_revenue_generated += monthly_value
        partner.commission_earned += monthly_value * partner.commission_rate
        
        return True
    
    def get_partner_performance(self, partner_id: str) -> Dict:
        """Get partner performance metrics"""
        if partner_id not in self.partners:
            return {}
        
        partner = self.partners[partner_id]
        
        return {
            "partner_id": partner_id,
            "tier": partner.tier,
            "clients_referred": partner.clients_referred,
            "monthly_revenue": partner.monthly_revenue_generated,
            "commission_rate": partner.commission_rate * 100,
            "commission_earned": partner.commission_earned,
            "commission_paid": partner.commission_paid,
            "commission_pending": partner.commission_earned - partner.commission_paid,
            "status": partner.status
        }
    
    def get_tenant_usage(self, tenant_id: str) -> Dict:
        """Get tenant usage statistics"""
        if tenant_id not in self.tenants:
            return {}
        
        tenant = self.tenants[tenant_id]
        
        # In production, query actual metrics
        return {
            "tenant_id": tenant_id,
            "clients": 45,
            "systems": 230,
            "users": 12,
            "api_calls_today": 8456,
            "storage_used_gb": 23.5,
            "bandwidth_used_gb": 12.3,
            "limits": {
                "clients": tenant.max_clients,
                "systems": tenant.max_systems,
                "users": tenant.max_users
            }
        }
    
    def generate_tenant_portal_url(self, tenant_id: str) -> str:
        """Generate portal URL for tenant"""
        if tenant_id not in self.tenants:
            return ""
        
        tenant = self.tenants[tenant_id]
        
        if tenant.custom_domain:
            return f"https://{tenant.custom_domain}"
        else:
            return f"https://{tenant.subdomain}.diagnosticplatform.com"
