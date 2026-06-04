"""
SQLAlchemy Models for Enterprise Features
Replaces in-memory storage with PostgreSQL persistence
"""

from sqlalchemy import Column, String, Integer, Float, DateTime, Boolean, ForeignKey, JSON, Text, Enum as SQLEnum
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

Base = declarative_base()


# ==================== CLIENT PORTAL ====================

class PortalUserModel(Base):
    """Client portal user"""
    __tablename__ = "portal_users"
    
    user_id = Column(String(36), primary_key=True)
    email = Column(String(255), unique=True, index=True)
    name = Column(String(255))
    password_hash = Column(String(255))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    service_requests = relationship("ServiceRequestModel", back_populates="user")


class ServiceRequestModel(Base):
    """Support service request"""
    __tablename__ = "service_requests"
    
    request_id = Column(String(36), primary_key=True)
    user_id = Column(String(36), ForeignKey("portal_users.user_id"))
    title = Column(String(255))
    description = Column(Text)
    status = Column(String(50), default="open")
    priority = Column(String(50), default="normal")
    created_at = Column(DateTime, default=datetime.utcnow)
    resolved_at = Column(DateTime, nullable=True)
    
    # Relationships
    user = relationship("PortalUserModel", back_populates="service_requests")


# ==================== ASSET MANAGEMENT ====================

class HardwareAssetModel(Base):
    """Hardware inventory"""
    __tablename__ = "hardware_assets"
    
    asset_id = Column(String(36), primary_key=True)
    system_id = Column(String(100), index=True)
    asset_type = Column(String(100))
    model = Column(String(255))
    serial_number = Column(String(255), unique=True, nullable=True)
    purchase_price = Column(Float)
    purchase_date = Column(DateTime)
    warranty_end = Column(DateTime, nullable=True)
    depreciation_rate = Column(Float, default=0.2)
    created_at = Column(DateTime, default=datetime.utcnow)


class SoftwareLicenseModel(Base):
    """Software license tracking"""
    __tablename__ = "software_licenses"
    
    license_id = Column(String(36), primary_key=True)
    system_id = Column(String(100), index=True)
    software_name = Column(String(255))
    license_key = Column(String(255), unique=True)
    license_type = Column(String(50))
    expiry_date = Column(DateTime)
    cost = Column(Float)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class CertificateModel(Base):
    """SSL/TLS certificate tracking"""
    __tablename__ = "certificates"
    
    cert_id = Column(String(36), primary_key=True)
    system_id = Column(String(100), index=True)
    domain = Column(String(255))
    issuer = Column(String(255))
    issued_date = Column(DateTime)
    expiry_date = Column(DateTime)
    is_valid = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)


# ==================== BILLING ====================

class InvoiceModel(Base):
    """Invoice records"""
    __tablename__ = "invoices"
    
    invoice_id = Column(String(36), primary_key=True)
    tenant_id = Column(String(36), ForeignKey("tenants.tenant_id"))
    invoice_number = Column(String(50), unique=True)
    month = Column(String(7))  # YYYY-MM
    total_amount = Column(Float)
    status = Column(String(50), default="draft")
    sent_date = Column(DateTime, nullable=True)
    due_date = Column(DateTime)
    paid_date = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class UsageRecordModel(Base):
    """Usage tracking for billing"""
    __tablename__ = "usage_records"
    
    record_id = Column(String(36), primary_key=True)
    tenant_id = Column(String(36), ForeignKey("tenants.tenant_id"))
    metric = Column(String(100))  # devices, checks, storage
    quantity = Column(Integer)
    date = Column(DateTime, default=datetime.utcnow)


# ==================== MULTI-TENANCY ====================

class TenantModel(Base):
    """Tenant (MSP) configuration"""
    __tablename__ = "tenants"
    
    tenant_id = Column(String(36), primary_key=True)
    name = Column(String(255), unique=True)
    admin_email = Column(String(255))
    plan = Column(String(50), default="basic")
    max_systems = Column(Integer, default=100)
    max_users = Column(Integer, default=10)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    invoices = relationship("InvoiceModel", foreign_keys=[InvoiceModel.tenant_id])
    usage_records = relationship("UsageRecordModel", foreign_keys=[UsageRecordModel.tenant_id])
    white_label_config = relationship("WhiteLabelConfigModel", uselist=False, back_populates="tenant")


class WhiteLabelConfigModel(Base):
    """White-label branding per tenant"""
    __tablename__ = "white_label_configs"
    
    config_id = Column(String(36), primary_key=True)
    tenant_id = Column(String(36), ForeignKey("tenants.tenant_id"), unique=True)
    logo_url = Column(String(500), nullable=True)
    primary_color = Column(String(7))
    secondary_color = Column(String(7))
    custom_css = Column(Text, nullable=True)
    custom_domain = Column(String(255), unique=True, nullable=True)
    company_name = Column(String(255))
    support_email = Column(String(255))
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    tenant = relationship("TenantModel", back_populates="white_label_config")


# ==================== SECURITY ====================

class SecurityScoreModel(Base):
    """Security score history"""
    __tablename__ = "security_scores"
    
    score_id = Column(String(36), primary_key=True)
    system_id = Column(String(100), index=True)
    overall_score = Column(Float)
    antivirus_score = Column(Float)
    firewall_score = Column(Float)
    patching_score = Column(Float)
    password_score = Column(Float)
    grade = Column(String(2))
    recorded_at = Column(DateTime, default=datetime.utcnow)


class ThreatIntelModel(Base):
    """Threat intelligence records"""
    __tablename__ = "threat_intel"
    
    intel_id = Column(String(36), primary_key=True)
    source = Column(String(100))  # virustotal, alienvault, etc
    indicator_type = Column(String(50))  # hash, ip, domain
    indicator = Column(String(500))
    threat_level = Column(String(50))  # low, medium, high, critical
    last_seen = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)


class ComplianceReportModel(Base):
    """Compliance audit reports"""
    __tablename__ = "compliance_reports"
    
    report_id = Column(String(36), primary_key=True)
    system_id = Column(String(100), index=True)
    framework = Column(String(50))  # GDPR, HIPAA, SOC2, PCI-DSS
    total_controls = Column(Integer)
    controls_passed = Column(Integer)
    compliance_percentage = Column(Float)
    report_date = Column(DateTime, default=datetime.utcnow)


# ==================== PATCH MANAGEMENT ====================

class PatchModel(Base):
    """Software patches"""
    __tablename__ = "patches"
    
    patch_id = Column(String(36), primary_key=True)
    kb_number = Column(String(50), unique=True, nullable=True)
    title = Column(String(500))
    description = Column(Text)
    severity = Column(String(50))  # critical, important, moderate, low
    classification = Column(String(50))  # security, critical, feature
    release_date = Column(DateTime)
    size_mb = Column(Float)
    requires_reboot = Column(Boolean, default=False)


class PatchDeploymentModel(Base):
    """Patch deployment records"""
    __tablename__ = "patch_deployments"
    
    deployment_id = Column(String(36), primary_key=True)
    patch_id = Column(String(36), ForeignKey("patches.patch_id"))
    system_id = Column(String(100), index=True)
    status = Column(String(50))  # pending, deployed, failed
    deployment_date = Column(DateTime)
    completion_date = Column(DateTime, nullable=True)
    success = Column(Boolean, nullable=True)


# ==================== REMOTE ACCESS ====================

class RemoteSessionModel(Base):
    """Remote access sessions"""
    __tablename__ = "remote_sessions"
    
    session_id = Column(String(36), primary_key=True)
    system_id = Column(String(100), index=True)
    technician_id = Column(String(100), index=True)
    provider = Column(String(50))  # teamviewer, anydesk, rdp
    session_code = Column(String(50))
    status = Column(String(50), default="active")  # active, ended, disconnected
    start_time = Column(DateTime, default=datetime.utcnow)
    end_time = Column(DateTime, nullable=True)
    recording_enabled = Column(Boolean, default=True)
    recording_url = Column(String(500), nullable=True)


# ==================== BACKUP ====================

class BackupJobModel(Base):
    """Backup job records"""
    __tablename__ = "backup_jobs"
    
    job_id = Column(String(36), primary_key=True)
    system_id = Column(String(100), index=True)
    backup_type = Column(String(50))  # full, incremental, differential
    status = Column(String(50))  # completed, failed, running
    start_time = Column(DateTime)
    end_time = Column(DateTime, nullable=True)
    duration_minutes = Column(Integer)
    size_gb = Column(Float)
    files_backed_up = Column(Integer)
    verified = Column(Boolean, default=False)
    verification_date = Column(DateTime, nullable=True)


class RestoreTestModel(Base):
    """Backup restore test records"""
    __tablename__ = "restore_tests"
    
    test_id = Column(String(36), primary_key=True)
    backup_job_id = Column(String(36), ForeignKey("backup_jobs.job_id"))
    test_type = Column(String(50))  # file, full_system, database
    test_date = Column(DateTime, default=datetime.utcnow)
    success = Column(Boolean)
    restore_time_minutes = Column(Integer)
    data_integrity_verified = Column(Boolean, default=False)


# ==================== AUDIT LOG ====================

class AuditLogModel(Base):
    """Tamper-proof audit logs"""
    __tablename__ = "audit_logs"
    
    log_id = Column(String(36), primary_key=True)
    user_id = Column(String(100), index=True)
    user_email = Column(String(255))
    action = Column(String(100))
    resource_type = Column(String(100))
    resource_id = Column(String(36))
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    details = Column(JSON)
    result = Column(String(50))  # success, failure
    hash = Column(String(64))  # SHA256 hash for integrity


# ==================== KNOWLEDGE BASE ====================

class KBArticleModel(Base):
    """Knowledge base articles"""
    __tablename__ = "kb_articles"
    
    article_id = Column(String(36), primary_key=True)
    title = Column(String(500))
    content = Column(Text)
    category = Column(String(100))
    tags = Column(JSON)  # Array of tags
    video_url = Column(String(500), nullable=True)
    views = Column(Integer, default=0)
    helpful_votes = Column(Integer, default=0)
    not_helpful_votes = Column(Integer, default=0)
    published = Column(Boolean, default=True)
    author = Column(String(255))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# ==================== API KEYS ====================

class APIKeyModel(Base):
    """API keys for third-party integrations"""
    __tablename__ = "api_keys"
    
    key_id = Column(String(36), primary_key=True)
    user_id = Column(String(100), index=True)
    api_key = Column(String(100), unique=True)
    secret_key = Column(String(100))
    name = Column(String(255))
    scopes = Column(JSON)  # Array of scopes
    rate_limit_per_hour = Column(Integer, default=1000)
    active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    last_used = Column(DateTime, nullable=True)


# ==================== DATABASE SETUP ====================

def create_all_tables(engine):
    """Create all tables in database"""
    Base.metadata.create_all(engine)


def drop_all_tables(engine):
    """Drop all tables (for testing)"""
    Base.metadata.drop_all(engine)
