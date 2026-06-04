"""
Automated Billing Integration
Connect to QuickBooks, Xero, Stripe - usage-based billing, invoice generation
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any
from datetime import datetime, timedelta
from uuid import uuid4
import json


@dataclass
class BillingIntegration:
    """Billing system integration config"""
    integration_id: str = field(default_factory=lambda: f"billing_{uuid4().hex[:8]}")
    provider: str = ""  # quickbooks, xero, stripe, square
    client_id: str = ""
    
    # Credentials (encrypted in production)
    api_key: str = ""
    api_secret: str = ""
    account_id: str = ""
    
    # Settings
    auto_invoice: bool = False
    invoice_frequency: str = "monthly"  # weekly, monthly, quarterly
    payment_terms: str = "net_30"
    
    # Status
    status: str = "active"  # active, inactive, error
    last_sync: Optional[str] = None
    
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class UsageBilling:
    """Usage-based billing record"""
    usage_id: str = field(default_factory=lambda: f"usage_{uuid4().hex[:8]}")
    client_id: str = ""
    billing_period_start: str = ""
    billing_period_end: str = ""
    
    # Usage metrics
    devices_monitored: int = 0
    checks_performed: int = 0
    alerts_generated: int = 0
    reports_generated: int = 0
    api_calls: int = 0
    storage_gb: float = 0.0
    
    # Pricing
    base_fee: float = 0.0
    per_device_fee: float = 0.0
    per_check_fee: float = 0.0
    overage_fees: float = 0.0
    
    # Totals
    subtotal: float = 0.0
    tax: float = 0.0totalamount: float = 0.0
    
    # Status
    invoiced: bool = False
    invoice_id: Optional[str] = None
    
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class Invoice:
    """Invoice record"""
    invoice_id: str = field(default_factory=lambda: f"inv_{uuid4().hex[:8]}")
    client_id: str = ""
    
    # Invoice details
    invoice_number: str = ""
    invoice_date: str = ""
    due_date: str = ""
    
    # Line items
    line_items: List[Dict] = field(default_factory=list)
    
    # Amounts
    subtotal: float = 0.0
    tax: float = 0.0
    discount: float = 0.0
    total: float = 0.0
    
    # Status
    status: str = "draft"  # draft, sent, paid, overdue, cancelled
    payment_date: Optional[str] = None
    payment_method: Optional[str] = None
    
    # Integration
    external_invoice_id: Optional[str] = None
    integration_provider: Optional[str] = None
    
    # Notes
    notes: str = ""
    
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class PricingTier:
    """Pricing tier definition"""
    tier_id: str = field(default_factory=lambda: f"tier_{uuid4().hex[:8]}")
    name: str = ""
    description: str = ""
    
    # Pricing
    monthly_base: float = 0.0
    included_devices: int = 0
    per_device_price: float = 0.0
    included_checks: int = 0
    per_check_price: float = 0.0
    included_storage_gb: int = 0
    per_gb_price: float = 0.0
    
    # Features
    features: List[str] = field(default_factory=list)
    
    # Limits
    max_devices: Optional[int] = None
    max_users: Optional[int] = None
    
    active: bool = True


@dataclass
class SLAViolationCharge:
    """Charge for SLA violation"""
    charge_id: str = field(default_factory=lambda: f"sla_charge_{uuid4().hex[:8]}")
    client_id: str = ""
    violation_date: str = ""
    policy_name: str = ""
    violation_type: str = ""  # uptime, response_time, resolution_time
    severity: str = ""
    
    # Financial impact
    credit_amount: float = 0.0
    penalty_amount: float = 0.0
    
    # Status
    applied_to_invoice: bool = False
    invoice_id: Optional[str] = None
    
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())


class BillingIntegrationManager:
    """Manage billing integrations and automated invoicing"""
    
    def __init__(self):
        self.integrations: Dict[str, BillingIntegration] = {}
        self.usage_records: Dict[str, UsageBilling] = {}
        self.invoices: Dict[str, Invoice] = {}
        self.pricing_tiers: Dict[str, PricingTier] = {}
        self.sla_charges: Dict[str, SLAViolationCharge] = {}
    
    def connect_billing_system(self, client_id: str, provider: str, 
                               credentials: Dict) -> BillingIntegration:
        """Connect to billing system"""
        integration = BillingIntegration(
            provider=provider,
            client_id=client_id,
            api_key=credentials.get("api_key", ""),
            api_secret=credentials.get("api_secret", ""),
            account_id=credentials.get("account_id", ""),
            auto_invoice=credentials.get("auto_invoice", False),
            invoice_frequency=credentials.get("frequency", "monthly")
        )
        
        # Test connection
        if self._test_connection(integration):
            integration.status = "active"
            integration.last_sync = datetime.now().isoformat()
        else:
            integration.status = "error"
        
        self.integrations[integration.integration_id] = integration
        return integration
    
    def _test_connection(self, integration: BillingIntegration) -> bool:
        """Test billing system connection"""
        # In production, actually test API connection
        return True
    
    def create_pricing_tier(self, tier_data: Dict) -> PricingTier:
        """Create pricing tier"""
        tier = PricingTier(
            name=tier_data["name"],
            description=tier_data.get("description", ""),
            monthly_base=tier_data["base_price"],
            included_devices=tier_data.get("included_devices", 0),
            per_device_price=tier_data.get("per_device", 0.0),
            included_checks=tier_data.get("included_checks", 0),
            per_check_price=tier_data.get("per_check", 0.0),
            included_storage_gb=tier_data.get("included_storage", 0),
            per_gb_price=tier_data.get("per_gb", 0.0),
            features=tier_data.get("features", []),
            max_devices=tier_data.get("max_devices"),
            max_users=tier_data.get("max_users")
        )
        
        self.pricing_tiers[tier.tier_id] = tier
        return tier
    
    def track_usage(self, client_id: str, usage_data: Dict) -> UsageBilling:
        """Track usage for billing period"""
        period_end = datetime.now()
        period_start = period_end - timedelta(days=30)  # Monthly
        
        usage = UsageBilling(
            client_id=client_id,
            billing_period_start=period_start.isoformat(),
            billing_period_end=period_end.isoformat(),
            devices_monitored=usage_data.get("devices", 0),
            checks_performed=usage_data.get("checks", 0),
            alerts_generated=usage_data.get("alerts", 0),
            reports_generated=usage_data.get("reports", 0),
            api_calls=usage_data.get("api_calls", 0),
            storage_gb=usage_data.get("storage_gb", 0.0),
            base_fee=usage_data.get("base_fee", 0.0),
            per_device_fee=usage_data.get("device_fee", 0.0),
            per_check_fee=usage_data.get("check_fee", 0.0)
        )
        
        # Calculate totals
        usage.subtotal = self._calculate_usage_cost(usage)
        usage.tax = usage.subtotal * 0.08  # 8% tax
        usage.total = usage.subtotal + usage.tax
        
        self.usage_records[usage.usage_id] = usage
        return usage
    
    def _calculate_usage_cost(self, usage: UsageBilling) -> float:
        """Calculate cost from usage"""
        cost = usage.base_fee
        cost += usage.devices_monitored * usage.per_device_fee
        cost += usage.checks_performed * usage.per_check_fee
        cost += usage.overage_fees
        return round(cost, 2)
    
    def generate_invoice(self, client_id: str, usage_id: Optional[str] = None) -> Invoice:
        """Generate invoice from usage"""
        invoice_number = f"INV-{datetime.now().strftime('%Y%m%d')}-{len(self.invoices) + 1:04d}"
        invoice_date = datetime.now()
        due_date = invoice_date + timedelta(days=30)
        
        line_items = []
        subtotal = 0.0
        
        # Add usage line items
        if usage_id and usage_id in self.usage_records:
            usage = self.usage_records[usage_id]
            
            if usage.base_fee > 0:
                line_items.append({
                    "description": "Monthly base fee",
                    "quantity": 1,
                    "rate": usage.base_fee,
                    "amount": usage.base_fee
                })
                subtotal += usage.base_fee
            
            if usage.devices_monitored > 0:
                line_items.append({
                    "description": f"Device monitoring ({usage.devices_monitored} devices)",
                    "quantity": usage.devices_monitored,
                    "rate": usage.per_device_fee,
                    "amount": usage.devices_monitored * usage.per_device_fee
                })
                subtotal += usage.devices_monitored * usage.per_device_fee
            
            usage.invoiced = True
        
        # Add SLA violation credits
        violations = [v for v in self.sla_charges.values() 
                     if v.client_id == client_id and not v.applied_to_invoice]
        
        for violation in violations:
            if violation.credit_amount > 0:
                line_items.append({
                    "description": f"SLA credit - {violation.policy_name}",
                    "quantity": 1,
                    "rate": -violation.credit_amount,
                    "amount": -violation.credit_amount
                })
                subtotal -= violation.credit_amount
                violation.applied_to_invoice = True
        
        invoice = Invoice(
            client_id=client_id,
            invoice_number=invoice_number,
            invoice_date=invoice_date.isoformat(),
            due_date=due_date.isoformat(),
            line_items=line_items,
            subtotal=subtotal,
            tax=subtotal * 0.08,
            total=subtotal * 1.08,
            status="draft"
        )
        
        if usage_id:
            self.usage_records[usage_id].invoice_id = invoice.invoice_id
        
        self.invoices[invoice.invoice_id] = invoice
        return invoice
    
    def send_invoice(self, invoice_id: str) -> bool:
        """Send invoice to client"""
        if invoice_id not in self.invoices:
            return False
        
        invoice = self.invoices[invoice_id]
        invoice.status = "sent"
        
        # Find integration for this client
        integration = self._get_client_integration(invoice.client_id)
        
        if integration and integration.status == "active":
            # Push to external system
            external_id = self._push_to_billing_system(invoice, integration)
            if external_id:
                invoice.external_invoice_id = external_id
                invoice.integration_provider = integration.provider
        
        return True
    
    def _get_client_integration(self, client_id: str) -> Optional[BillingIntegration]:
        """Get billing integration for client"""
        for integration in self.integrations.values():
            if integration.client_id == client_id and integration.status == "active":
                return integration
        return None
    
    def _push_to_billing_system(self, invoice: Invoice, 
                                integration: BillingIntegration) -> Optional[str]:
        """Push invoice to external billing system"""
        
        if integration.provider == "quickbooks":
            # QuickBooks API call
            return f"QB-{invoice.invoice_number}"
        
        elif integration.provider == "xero":
            # Xero API call
            return f"XERO-{invoice.invoice_number}"
        
        elif integration.provider == "stripe":
            # Stripe invoice creation
            return f"in_{uuid4().hex[:24]}"
        
        return None
    
    def record_payment(self, invoice_id: str, payment_data: Dict) -> bool:
        """Record payment for invoice"""
        if invoice_id not in self.invoices:
            return False
        
        invoice = self.invoices[invoice_id]
        invoice.status = "paid"
        invoice.payment_date = payment_data.get("date", datetime.now().isoformat())
        invoice.payment_method = payment_data.get("method", "")
        
        return True
    
    def record_sla_violation_charge(self, client_id: str, violation_data: Dict) -> SLAViolationCharge:
        """Record SLA violation charge/credit"""
        charge = SLAViolationCharge(
            client_id=client_id,
            violation_date=violation_data["date"],
            policy_name=violation_data["policy"],
            violation_type=violation_data["type"],
            severity=violation_data.get("severity", "medium"),
            credit_amount=violation_data.get("credit", 0.0),
            penalty_amount=violation_data.get("penalty", 0.0)
        )
        
        self.sla_charges[charge.charge_id] = charge
        return charge
    
    def get_billing_summary(self, client_id: str) -> Dict:
        """Get billing summary for client"""
        invoices = [i for i in self.invoices.values() if i.client_id == client_id]
        
        return {
            "total_invoices": len(invoices),
            "outstanding": len([i for i in invoices if i.status in ["sent", "overdue"]]),
            "overdue": len([i for i in invoices if i.status == "overdue"]),
            "total_billed": sum(i.total for i in invoices),
            "total_paid": sum(i.total for i in invoices if i.status == "paid"),
            "outstanding_amount": sum(i.total for i in invoices if i.status in ["sent", "overdue"])
        }
