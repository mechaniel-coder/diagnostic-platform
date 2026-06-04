"""
Asset & License Management
Hardware inventory, software license tracking, warranty management, depreciation
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any
from datetime import datetime, timedelta
from uuid import uuid4
import json


@dataclass
class HardwareAsset:
    """Hardware asset tracking"""
    asset_id: str = field(default_factory=lambda: f"asset_{uuid4().hex[:8]}")
    client_id: str = ""
    asset_type: str = ""  # server, workstation, laptop, network_device, printer
    
    # Identification
    manufacturer: str = ""
    model: str = ""
    serial_number: str = ""
    asset_tag: str = ""
    
    # Specifications
    cpu: str = ""
    ram_gb: int = 0
    storage_gb: int = 0
    
    # Ownership
    purchase_date: Optional[str] = None
    purchase_price: float = 0.0
    vendor: str = ""
    warranty_expiry: Optional[str] = None
    lease_end_date: Optional[str] = None
    
    # Location
    location: str = ""
    assigned_to: Optional[str] = None
    
    # Status
    status: str = "active"  # active, maintenance, retired, disposed
    condition: str = "good"  # excellent, good, fair, poor
    
    # Financials
    current_value: float = 0.0
    depreciation_method: str = "straight_line"
    useful_life_years: int = 5
    
    # Tracking
    last_audit_date: Optional[str] = None
    notes: str = ""
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class SoftwareLicense:
    """Software license tracking"""
    license_id: str = field(default_factory=lambda: f"lic_{uuid4().hex[:8]}")
    client_id: str = ""
    
    # Software info
    software_name: str = ""
    version: str = ""
    vendor: str = ""
    license_type: str = "perpetual"  # perpetual, subscription, volume, oem
    
    # License details
    license_key: str = ""
    seats_total: int = 1
    seats_used: int = 0
    
    # Dates
    purchase_date: str = ""
    activation_date: Optional[str] = None
    expiry_date: Optional[str] = None
    renewal_date: Optional[str] = None
    
    # Financial
    purchase_cost: float = 0.0
    annual_cost: float = 0.0
    
    # Compliance
    compliance_status: str = "compliant"  # compliant, warning, over_licensed, under_licensed
    auto_renew: bool = False
    
    # Assignments
    assigned_systems: List[str] = field(default_factory=list)
    
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class Certificate:
    """SSL/TLS Certificate tracking"""
    cert_id: str = field(default_factory=lambda: f"cert_{uuid4().hex[:8]}")
    client_id: str = ""
    
    # Certificate info
    domain: str = ""
    cert_type: str = "ssl"  # ssl, code_signing, email
    issuer: str = ""
    
    # Dates
    issue_date: str = ""
    expiry_date: str = ""
    
    # Details
    key_size: int = 2048
    algorithm: str = "RSA"
    wildcard: bool = False
    
    # Status
    status: str = "valid"  # valid, expiring_soon, expired, revoked
    auto_renew: bool = False
    
    # Alert settings
    alert_days_before: int = 30
    
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class PurchaseRecord:
    """Purchase history record"""
    purchase_id: str = field(default_factory=lambda: f"purch_{uuid4().hex[:8]}")
    client_id: str = ""
    
    # Purchase details
    item_type: str = ""  # hardware, software, service
    item_description: str = ""
    vendor: str = ""
    purchase_date: str = ""
    
    # Financial
    quantity: int = 1
    unit_price: float = 0.0
    tax: float = 0.0
    total_cost: float = 0.0
    
    # Tracking
    po_number: Optional[str] = None
    invoice_number: Optional[str] = None
    payment_status: str = "paid"  # pending, paid, overdue
    
    # Related assets
    related_assets: List[str] = field(default_factory=list)
    
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())


class AssetManager:
    """Manage assets and licenses"""
    
    def __init__(self):
        self.hardware_assets: Dict[str, HardwareAsset] = {}
        self.software_licenses: Dict[str, SoftwareLicense] = {}
        self.certificates: Dict[str, Certificate] = {}
        self.purchase_records: Dict[str, PurchaseRecord] = {}
    
    def add_hardware_asset(self, client_id: str, asset_data: Dict) -> HardwareAsset:
        """Add hardware asset"""
        asset = HardwareAsset(
            client_id=client_id,
            asset_type=asset_data["type"],
            manufacturer=asset_data.get("manufacturer", ""),
            model=asset_data.get("model", ""),
            serial_number=asset_data.get("serial", ""),
            asset_tag=asset_data.get("asset_tag", ""),
            cpu=asset_data.get("cpu", ""),
            ram_gb=asset_data.get("ram_gb", 0),
            storage_gb=asset_data.get("storage_gb", 0),
            purchase_date=asset_data.get("purchase_date"),
            purchase_price=asset_data.get("purchase_price", 0.0),
            vendor=asset_data.get("vendor", ""),
            warranty_expiry=asset_data.get("warranty_expiry"),
            location=asset_data.get("location", ""),
            useful_life_years=asset_data.get("useful_life", 5)
        )
        
        # Calculate initial depreciation
        asset.current_value = self.calculate_current_value(asset)
        
        self.hardware_assets[asset.asset_id] = asset
        return asset
    
    def calculate_current_value(self, asset: HardwareAsset) -> float:
        """Calculate current asset value with depreciation"""
        if not asset.purchase_date or asset.purchase_price == 0:
            return 0.0
        
        purchase_date = datetime.fromisoformat(asset.purchase_date)
        years_owned = (datetime.now() - purchase_date).days / 365.25
        
        if asset.depreciation_method == "straight_line":
            annual_depreciation = asset.purchase_price / asset.useful_life_years
            total_depreciation = annual_depreciation * years_owned
            current_value = max(0, asset.purchase_price - total_depreciation)
        else:
            current_value = asset.purchase_price * 0.8  # Simplified
        
        return round(current_value, 2)
    
    def add_software_license(self, client_id: str, license_data: Dict) -> SoftwareLicense:
        """Add software license"""
        license = SoftwareLicense(
            client_id=client_id,
            software_name=license_data["software"],
            version=license_data.get("version", ""),
            vendor=license_data.get("vendor", ""),
            license_type=license_data.get("type", "perpetual"),
            license_key=license_data.get("key", ""),
            seats_total=license_data.get("seats", 1),
            seats_used=license_data.get("seats_used", 0),
            purchase_date=license_data["purchase_date"],
            expiry_date=license_data.get("expiry_date"),
            renewal_date=license_data.get("renewal_date"),
            purchase_cost=license_data.get("cost", 0.0),
            annual_cost=license_data.get("annual_cost", 0.0),
            auto_renew=license_data.get("auto_renew", False)
        )
        
        # Check compliance
        license.compliance_status = self.check_license_compliance(license)
        
        self.software_licenses[license.license_id] = license
        return license
    
    def check_license_compliance(self, license: SoftwareLicense) -> str:
        """Check license compliance status"""
        if license.seats_used > license.seats_total:
            return "over_licensed"
        elif license.seats_used < license.seats_total * 0.5:
            return "under_licensed"
        
        if license.expiry_date:
            expiry = datetime.fromisoformat(license.expiry_date)
            days_until_expiry = (expiry - datetime.now()).days
            
            if days_until_expiry < 0:
                return "expired"
            elif days_until_expiry < 30:
                return "expiring_soon"
        
        return "compliant"
    
    def add_certificate(self, client_id: str, cert_data: Dict) -> Certificate:
        """Add SSL/TLS certificate"""
        cert = Certificate(
            client_id=client_id,
            domain=cert_data["domain"],
            cert_type=cert_data.get("type", "ssl"),
            issuer=cert_data.get("issuer", ""),
            issue_date=cert_data["issue_date"],
            expiry_date=cert_data["expiry_date"],
            key_size=cert_data.get("key_size", 2048),
            algorithm=cert_data.get("algorithm", "RSA"),
            wildcard=cert_data.get("wildcard", False),
            auto_renew=cert_data.get("auto_renew", False),
            alert_days_before=cert_data.get("alert_days", 30)
        )
        
        # Check status
        cert.status = self.check_certificate_status(cert)
        
        self.certificates[cert.cert_id] = cert
        return cert
    
    def check_certificate_status(self, cert: Certificate) -> str:
        """Check certificate status"""
        expiry = datetime.fromisoformat(cert.expiry_date)
        days_until_expiry = (expiry - datetime.now()).days
        
        if days_until_expiry < 0:
            return "expired"
        elif days_until_expiry <= cert.alert_days_before:
            return "expiring_soon"
        
        return "valid"
    
    def get_expiring_licenses(self, days: int = 30) -> List[SoftwareLicense]:
        """Get licenses expiring within specified days"""
        expiring = []
        threshold = datetime.now() + timedelta(days=days)
        
        for license in self.software_licenses.values():
            if license.expiry_date:
                expiry = datetime.fromisoformat(license.expiry_date)
                if expiry <= threshold:
                    expiring.append(license)
        
        return sorted(expiring, key=lambda l: l.expiry_date)
    
    def get_expiring_certificates(self, days: int = 30) -> List[Certificate]:
        """Get certificates expiring within specified days"""
        expiring = []
        threshold = datetime.now() + timedelta(days=days)
        
        for cert in self.certificates.values():
            expiry = datetime.fromisoformat(cert.expiry_date)
            if expiry <= threshold:
                expiring.append(cert)
        
        return sorted(expiring, key=lambda c: c.expiry_date)
    
    def get_warranty_expiring(self, days: int = 30) -> List[HardwareAsset]:
        """Get assets with warranty expiring soon"""
        expiring = []
        threshold = datetime.now() + timedelta(days=days)
        
        for asset in self.hardware_assets.values():
            if asset.warranty_expiry:
                expiry = datetime.fromisoformat(asset.warranty_expiry)
                if expiry <= threshold and asset.status == "active":
                    expiring.append(asset)
        
        return sorted(expiring, key=lambda a: a.warranty_expiry)
    
    def record_purchase(self, client_id: str, purchase_data: Dict) -> PurchaseRecord:
        """Record purchase"""
        purchase = PurchaseRecord(
            client_id=client_id,
            item_type=purchase_data["type"],
            item_description=purchase_data["description"],
            vendor=purchase_data["vendor"],
            purchase_date=purchase_data["date"],
            quantity=purchase_data.get("quantity", 1),
            unit_price=purchase_data["unit_price"],
            tax=purchase_data.get("tax", 0.0),
            total_cost=purchase_data["total"],
            po_number=purchase_data.get("po_number"),
            invoice_number=purchase_data.get("invoice"),
            payment_status=purchase_data.get("payment_status", "paid")
        )
        
        self.purchase_records[purchase.purchase_id] = purchase
        return purchase
    
    def get_asset_inventory_report(self, client_id: str) -> Dict:
        """Generate asset inventory report"""
        assets = [a for a in self.hardware_assets.values() if a.client_id == client_id]
        
        total_value = sum(a.current_value for a in assets)
        original_cost = sum(a.purchase_price for a in assets)
        
        return {
            "client_id": client_id,
            "total_assets": len(assets),
            "by_type": self._count_by_field(assets, "asset_type"),
            "by_status": self._count_by_field(assets, "status"),
            "financial": {
                "original_cost": original_cost,
                "current_value": total_value,
                "total_depreciation": original_cost - total_value
            },
            "warranty_expiring_30d": len(self.get_warranty_expiring(30))
        }
    
    def get_license_compliance_report(self, client_id: str) -> Dict:
        """Generate license compliance report"""
        licenses = [l for l in self.software_licenses.values() if l.client_id == client_id]
        
        return {
            "client_id": client_id,
            "total_licenses": len(licenses),
            "by_status": self._count_by_field(licenses, "compliance_status"),
            "total_seats": sum(l.seats_total for l in licenses),
            "seats_used": sum(l.seats_used for l in licenses),
            "annual_cost": sum(l.annual_cost for l in licenses),
            "expiring_30d": len(self.get_expiring_licenses(30))
        }
    
    def _count_by_field(self, items: List, field: str) -> Dict[str, int]:
        """Count items by field value"""
        counts = {}
        for item in items:
            value = getattr(item, field, "unknown")
            counts[value] = counts.get(value, 0) + 1
        return counts
