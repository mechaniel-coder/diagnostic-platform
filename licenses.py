"""
License API endpoints
Handle license validation, activation, and management
"""
from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime, timezone
import sys
from pathlib import Path

# Add scripts directory to path for hardware fingerprint
sys.path.append(str(Path(__file__).parent.parent.parent.parent / "scripts"))

from ...database import get_db
from ...models.license import License, LicenseActivation
from ...core.license import LicenseValidator, LicenseManager
from pydantic import BaseModel, EmailStr

try:
    from hardware_fingerprint import HardwareFingerprint
except ImportError:
    HardwareFingerprint = None


router = APIRouter(prefix="/licenses", tags=["licenses"])


# Pydantic models
class LicenseActivateRequest(BaseModel):
    license_key: str
    hardware_id: Optional[str] = None
    customer_info: Optional[dict] = None


class LicenseValidateRequest(BaseModel):
    license_key: str
    hardware_id: str


class LicenseCreateRequest(BaseModel):
    customer_email: EmailStr
    plan: str
    duration_days: int = 365
    price_paid: int = 0
    currency: str = "USD"
    stripe_customer_id: Optional[str] = None
    stripe_subscription_id: Optional[str] = None
    stripe_payment_intent_id: Optional[str] = None


# Initialize validator and manager
validator = LicenseValidator()
manager = LicenseManager(validator)


@router.post("/activate")
async def activate_license(
    request: LicenseActivateRequest,
    req: Request,
    db: Session = Depends(get_db)
):
    """
    Activate a license on a specific machine
    
    This binds the license to the hardware ID and records the activation.
    """
    try:
        # Get hardware ID if not provided
        hardware_id = request.hardware_id
        if not hardware_id and HardwareFingerprint:
            hardware_id = HardwareFingerprint.generate_fingerprint()
        
        if not hardware_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Hardware ID is required for activation"
            )
        
        # Find license in database
        license_obj = db.query(License).filter(
            License.license_key == request.license_key
        ).first()
        
        if not license_obj:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="License not found"
            )
        
        # Check if license is valid
        if not license_obj.is_valid():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="License is not valid (expired or revoked)"
            )
        
        # Check if already activated on this machine
        existing_activation = db.query(LicenseActivation).filter(
            LicenseActivation.license_key == request.license_key,
            LicenseActivation.hardware_id == hardware_id,
            LicenseActivation.is_active == True
        ).first()
        
        if existing_activation:
            # Update last seen
            existing_activation.last_seen_at = datetime.now(timezone.utc)
            db.commit()
            
            return {
                "success": True,
                "message": "License already activated on this machine",
                "license": license_obj.to_dict(),
                "activation_id": existing_activation.id
            }
        
        # Check activation limit
        if not license_obj.can_activate():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Maximum activations ({license_obj.max_activations}) reached"
            )
        
        # Create new activation
        activation = LicenseActivation(
            license_key=request.license_key,
            license_id=license_obj.license_id,
            hardware_id=hardware_id,
            hardware_info=request.customer_info,
            ip_address=req.client.host if req.client else None,
            is_active=True
        )
        
        # Update license
        if not license_obj.hardware_id:
            license_obj.hardware_id = hardware_id
        license_obj.activation_count += 1
        if not license_obj.activated_at:
            license_obj.activated_at = datetime.now(timezone.utc)
        
        db.add(activation)
        db.commit()
        db.refresh(activation)
        
        return {
            "success": True,
            "message": "License activated successfully",
            "license": license_obj.to_dict(),
            "activation_id": activation.id,
            "activations_remaining": license_obj.max_activations - license_obj.activation_count
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Activation failed: {str(e)}"
        )


@router.post("/validate")
async def validate_license(
    request: LicenseValidateRequest,
    db: Session = Depends(get_db)
):
    """
    Validate a license key
    
    Checks:
    - License exists
    - License is not expired
    - License is not revoked
    - Hardware ID matches (if bound)
    """
    try:
        # Find license
        license_obj = db.query(License).filter(
            License.license_key == request.license_key
        ).first()
        
        if not license_obj:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="License not found"
            )
        
        # Check if valid
        if not license_obj.is_valid():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="License is not valid"
            )
        
        # Check hardware binding
        if license_obj.hardware_id and license_obj.hardware_id != request.hardware_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="License is bound to a different machine"
            )
        
        # Update last validated timestamp
        license_obj.last_validated_at = datetime.now(timezone.utc)
        
        # Update activation last seen
        activation = db.query(LicenseActivation).filter(
            LicenseActivation.license_key == request.license_key,
            LicenseActivation.hardware_id == request.hardware_id,
            LicenseActivation.is_active == True
        ).first()
        
        if activation:
            activation.last_seen_at = datetime.now(timezone.utc)
        
        db.commit()
        
        return {
            "valid": True,
            "message": "License is valid",
            "license": license_obj.to_dict(),
            "expires_in_days": (license_obj.expires_at - datetime.now(timezone.utc)).days
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Validation failed: {str(e)}"
        )


@router.get("/status/{license_key}")
async def get_license_status(
    license_key: str,
    db: Session = Depends(get_db)
):
    """Get license status and details"""
    license_obj = db.query(License).filter(
        License.license_key == license_key
    ).first()
    
    if not license_obj:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="License not found"
        )
    
    # Get activations
    activations = db.query(LicenseActivation).filter(
        LicenseActivation.license_key == license_key,
        LicenseActivation.is_active == True
    ).all()
    
    return {
        "license": license_obj.to_dict(),
        "activations": [
            {
                "hardware_id": act.hardware_id[:16] + "...",
                "activated_at": act.activated_at.isoformat(),
                "last_seen_at": act.last_seen_at.isoformat()
            }
            for act in activations
        ]
    }


@router.post("/hardware-id")
async def get_hardware_id():
    """
    Get current machine's hardware ID
    
    This is used by clients to get their hardware fingerprint
    for license activation.
    """
    if not HardwareFingerprint:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Hardware fingerprinting not available"
        )
    
    try:
        hw_data = HardwareFingerprint.collect_all()
        fingerprint = HardwareFingerprint.generate_fingerprint()
        short_fp = HardwareFingerprint.generate_short_fingerprint()
        is_vm = HardwareFingerprint.is_virtual_machine()
        
        return {
            "hardware_id": fingerprint,
            "hardware_id_short": short_fp,
            "is_virtual_machine": is_vm,
            "hardware_info": hw_data
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate hardware ID: {str(e)}"
        )


@router.post("/deactivate")
async def deactivate_license(
    license_key: str,
    hardware_id: str,
    db: Session = Depends(get_db)
):
    """
    Deactivate a license on a specific machine
    
    This allows users to move their license to a different machine.
    """
    try:
        # Find activation
        activation = db.query(LicenseActivation).filter(
            LicenseActivation.license_key == license_key,
            LicenseActivation.hardware_id == hardware_id,
            LicenseActivation.is_active == True
        ).first()
        
        if not activation:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Activation not found"
            )
        
        # Deactivate
        activation.is_active = False
        activation.deactivated_at = datetime.now(timezone.utc)
        
        # Update license activation count
        license_obj = db.query(License).filter(
            License.license_key == license_key
        ).first()
        
        if license_obj:
            license_obj.activation_count = max(0, license_obj.activation_count - 1)
        
        db.commit()
        
        return {
            "success": True,
            "message": "License deactivated successfully",
            "activations_remaining": license_obj.max_activations - license_obj.activation_count if license_obj else 0
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Deactivation failed: {str(e)}"
        )


@router.get("/check-vm")
async def check_vm_status():
    """Check if running in a virtual machine"""
    if not HardwareFingerprint:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Hardware fingerprinting not available"
        )
    
    is_vm = HardwareFingerprint.is_virtual_machine()
    
    return {
        "is_virtual_machine": is_vm,
        "message": "Virtual machine detected" if is_vm else "Physical machine detected"
    }
