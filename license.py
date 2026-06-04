"""
License database model
"""
from sqlalchemy import Column, String, Integer, Boolean, DateTime, JSON, Text
from sqlalchemy.sql import func
from datetime import datetime
from typing import Optional, Dict
from ..database import Base


class License(Base):
    """License model for storing customer licenses"""
    __tablename__ = "licenses"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # License information
    license_key = Column(String(30), unique=True, index=True, nullable=False)
    license_id = Column(String(20), unique=True, index=True, nullable=False)
    
    # Customer information
    customer_email = Column(String(255), index=True, nullable=False)
    customer_name = Column(String(255), nullable=True)
    
    # Plan and pricing
    plan = Column(String(50), nullable=False)  # trial_1d, trial_3d, premium_user, premium_technician, business_trial_3d, business_admin, business_user, business_technician
    price_paid = Column(Integer, default=0)  # Amount in cents
    currency = Column(String(3), default="USD")
    
    # License validity
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    activated_at = Column(DateTime(timezone=True), nullable=True)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    last_validated_at = Column(DateTime(timezone=True), nullable=True)
    
    # Hardware binding
    hardware_id = Column(String(64), nullable=True, index=True)
    max_activations = Column(Integer, default=1)
    activation_count = Column(Integer, default=0)
    
    # Status
    is_active = Column(Boolean, default=True)
    is_trial = Column(Boolean, default=False)
    is_revoked = Column(Boolean, default=False)
    revoked_at = Column(DateTime(timezone=True), nullable=True)
    revoked_reason = Column(Text, nullable=True)
    
    # Features (JSON)
    features = Column(JSON, nullable=True)
    
    # License Metadata (renamed from 'metadata' to avoid SQLAlchemy conflict)
    license_metadata = Column(JSON, nullable=True)  # Store additional data
    
    # Stripe integration
    stripe_customer_id = Column(String(100), nullable=True, index=True)
    stripe_subscription_id = Column(String(100), nullable=True, index=True)
    stripe_payment_intent_id = Column(String(100), nullable=True)
    
    # Signature for validation
    signature = Column(Text, nullable=False)
    
    def __repr__(self):
        return f"<License {self.license_key} - {self.customer_email} ({self.plan})>"
    
    def is_expired(self) -> bool:
        """Check if license is expired"""
        if self.expires_at is None:
            return False
        return datetime.now(timezone.utc) > self.expires_at
    
    def is_valid(self) -> bool:
        """Check if license is currently valid"""
        return (
            (self.is_active == True) and
            (self.is_revoked == False) and
            (not self.is_expired())
        )
    
    def can_activate(self) -> bool:
        """Check if license can be activated on a new machine"""
        if not self.is_valid():
            return False
        activation_count = self.activation_count or 0
        max_activations = self.max_activations or 1
        return activation_count < max_activations
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            "license_key": self.license_key,
            "license_id": self.license_id,
            "customer_email": self.customer_email,
            "plan": self.plan,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "activated_at": self.activated_at.isoformat() if self.activated_at else None,
            "expires_at": self.expires_at.isoformat() if self.expires_at else None,
            "is_active": self.is_active,
            "is_trial": self.is_trial,
            "is_expired": self.is_expired(),
            "is_valid": self.is_valid(),
            "features": self.features,
            "max_activations": self.max_activations,
            "activation_count": self.activation_count
        }


class LicenseActivation(Base):
    """Track license activations on different machines"""
    __tablename__ = "license_activations"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # License reference
    license_key = Column(String(30), index=True, nullable=False)
    license_id = Column(String(20), index=True, nullable=False)
    
    # Hardware information
    hardware_id = Column(String(64), index=True, nullable=False)
    hardware_info = Column(JSON, nullable=True)  # Store detailed hardware data
    
    # Activation details
    activated_at = Column(DateTime(timezone=True), server_default=func.now())
    last_seen_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Status
    is_active = Column(Boolean, default=True)
    deactivated_at = Column(DateTime(timezone=True), nullable=True)
    
    # Metadata
    ip_address = Column(String(45), nullable=True)  # Support IPv6
    user_agent = Column(String(500), nullable=True)
    platform_info = Column(JSON, nullable=True)
    
    def __repr__(self):
        return f"<LicenseActivation {self.license_key} on {self.hardware_id[:8]}...>"
