"""
Platform Detection API Routes

Endpoints for OS detection, platform info, and hardware fingerprinting.
Supports all operating systems: Windows, macOS, Linux, Android, iOS, WSL.
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, Optional, List
import json

from backend.app.core.platform_detection import (
    PlatformDetector,
    PlatformInfo,
    get_platform_info,
    get_os_type,
    is_windows,
    is_macos,
    is_linux,
    is_android,
    is_ios,
    is_wsl,
    is_vm,
    is_embedded,
    get_distro,
    get_architecture,
    get_os_version,
    OSType,
    Architecture,
    LinuxDistro,
)
from backend.app.core.cross_platform_fingerprint import (
    CrossPlatformHardwareFingerprint,
    get_hardware_fingerprint,
    get_short_hardware_fingerprint,
)

router = APIRouter()


# ==================== Response Models ====================

class PlatformDetectionResponse(BaseModel):
    """Platform detection response"""
    os_type: str
    os_name: str
    os_version: str
    os_version_major: int
    os_version_minor: int
    architecture: str
    cpu_bits: int
    is_vm: bool
    is_wsl: bool
    is_embedded: bool
    python_version: str
    distro: Optional[str] = None
    language: str


class HardwareIdentifiersResponse(BaseModel):
    """Hardware identifiers response"""
    os_type: str
    architecture: str
    identifiers: Dict[str, str]
    priority_identifiers: List[str]


class HardwareFingerprintResponse(BaseModel):
    """Hardware fingerprint response"""
    fingerprint: str
    fingerprint_short: str
    is_virtual_machine: bool
    identifiers: Dict[str, str]


class PlatformCapabilitiesResponse(BaseModel):
    """Platform capabilities"""
    os_type: str
    os_name: str
    supports_diagnostics: bool
    supported_features: List[str]
    hardware_collection_confidence: str  # high, medium, low


# ==================== Platform Detection Endpoints ====================

@router.get("/api/platform/detect", response_model=PlatformDetectionResponse)
async def detect_platform():
    """
    Detect current platform and return detailed OS information.
    
    Returns:
        - OS type, name, version
        - Architecture (x86, x64, ARM, ARM64)
        - Virtual machine status
        - WSL status
        - Embedded system status
    """
    try:
        info = get_platform_info()
        
        return PlatformDetectionResponse(
            os_type=info.os_type.value,
            os_name=info.os_name,
            os_version=info.os_version,
            os_version_major=info.os_version_major,
            os_version_minor=info.os_version_minor,
            architecture=info.architecture.value,
            cpu_bits=info.cpu_bits,
            is_vm=info.is_vm,
            is_wsl=info.is_wsl,
            is_embedded=info.is_embedded,
            python_version=info.python_version,
            distro=info.distro.value if info.distro else None,
            language=info.language,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/api/platform/type")
async def get_os_type_endpoint() -> Dict:
    """
    Get OS type only (quick check).
    
    Returns one of:
    - windows, windows_server
    - macos
    - linux, linux_embedded
    - android, ios
    - wsl
    - unknown
    """
    try:
        os_type = get_os_type()
        return {"os_type": os_type.value}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/api/platform/capabilities", response_model=PlatformCapabilitiesResponse)
async def get_platform_capabilities():
    """
    Get platform capabilities and what diagnostics are supported.
    """
    try:
        info = get_platform_info()
        
        # Define capabilities per OS
        capabilities = {
            OSType.WINDOWS: {
                "supports": True,
                "features": [
                    "hardware_diagnostics",
                    "performance_monitoring",
                    "network_diagnostics",
                    "security_audit",
                    "device_drivers",
                    "active_directory",
                    "registry_analysis",
                    "wmi_queries",
                ],
                "confidence": "high",
            },
            OSType.WINDOWS_SERVER: {
                "supports": True,
                "features": [
                    "hardware_diagnostics",
                    "performance_monitoring",
                    "network_diagnostics",
                    "security_audit",
                    "active_directory",
                    "hyper_v",
                    "sql_server",
                    "iis_diagnostics",
                ],
                "confidence": "high",
            },
            OSType.MACOS: {
                "supports": True,
                "features": [
                    "hardware_diagnostics",
                    "performance_monitoring",
                    "network_diagnostics",
                    "security_audit",
                    "system_preferences",
                ],
                "confidence": "medium",
            },
            OSType.LINUX: {
                "supports": True,
                "features": [
                    "hardware_diagnostics",
                    "performance_monitoring",
                    "network_diagnostics",
                    "security_audit",
                    "package_management",
                    "service_status",
                    "kernel_analysis",
                ],
                "confidence": "high",
            },
            OSType.LINUX_EMBEDDED: {
                "supports": True,
                "features": [
                    "hardware_diagnostics",
                    "performance_monitoring",
                    "network_diagnostics",
                ],
                "confidence": "medium",
            },
            OSType.ANDROID: {
                "supports": True,
                "features": [
                    "battery_diagnostics",
                    "connectivity_diagnostics",
                    "performance_monitoring",
                    "storage_diagnostics",
                ],
                "confidence": "low",
            },
            OSType.IOS: {
                "supports": True,
                "features": [
                    "battery_diagnostics",
                    "storage_diagnostics",
                    "connectivity_diagnostics",
                ],
                "confidence": "low",
            },
            OSType.WSL: {
                "supports": True,
                "features": [
                    "linux_diagnostics",
                    "performance_monitoring",
                    "network_diagnostics",
                ],
                "confidence": "medium",
            },
        }
        
        cap = capabilities.get(info.os_type, {
            "supports": False,
            "features": [],
            "confidence": "unknown",
        })
        
        return PlatformCapabilitiesResponse(
            os_type=info.os_type.value,
            os_name=info.os_name,
            supports_diagnostics=cap["supports"],
            supported_features=cap["features"],
            hardware_collection_confidence=cap["confidence"],
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ==================== Hardware Fingerprint Endpoints ====================

@router.get("/api/hardware/fingerprint", response_model=HardwareFingerprintResponse)
async def get_hardware_fingerprint_endpoint():
    """
    Generate and return hardware fingerprint.
    
    Returns:
        - Full SHA-256 fingerprint (64 characters)
        - Short fingerprint (16 characters for display)
        - All hardware identifiers collected
        - Virtual machine detection
    """
    try:
        fp = CrossPlatformHardwareFingerprint()
        fp.collect()
        
        return HardwareFingerprintResponse(
            fingerprint=fp.generate_fingerprint(),
            fingerprint_short=fp.generate_short_fingerprint(),
            is_virtual_machine=fp.is_virtual_machine(),
            identifiers=fp.get_identifiers(),
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/api/hardware/fingerprint/short")
async def get_short_fingerprint() -> Dict:
    """
    Get short hardware fingerprint (16 characters).
    Quick endpoint for hardware ID display.
    """
    try:
        short_fp = get_short_hardware_fingerprint()
        return {"fingerprint_short": short_fp}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/api/hardware/identifiers", response_model=HardwareIdentifiersResponse)
async def get_hardware_identifiers():
    """
    Get raw hardware identifiers collected from this machine.
    
    Includes:
        - MAC address
        - Machine UUID
        - CPU ID
        - Motherboard serial
        - Disk serial
        - BIOS/Firmware info
        - Other platform-specific identifiers
    """
    try:
        fp = CrossPlatformHardwareFingerprint()
        identifiers = fp.collect()
        
        return HardwareIdentifiersResponse(
            os_type=fp.platform_info.os_type.value,
            architecture=fp.platform_info.architecture.value,
            identifiers=identifiers,
            priority_identifiers=fp.get_priority_identifiers(),
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ==================== OS-Specific Check Endpoints ====================

@router.get("/api/platform/is-windows")
async def check_is_windows() -> Dict:
    """Check if running on Windows"""
    return {"is_windows": is_windows()}


@router.get("/api/platform/is-macos")
async def check_is_macos() -> Dict:
    """Check if running on macOS"""
    return {"is_macos": is_macos()}


@router.get("/api/platform/is-linux")
async def check_is_linux() -> Dict:
    """Check if running on Linux"""
    return {"is_linux": is_linux()}


@router.get("/api/platform/is-android")
async def check_is_android() -> Dict:
    """Check if running on Android"""
    return {"is_android": is_android()}


@router.get("/api/platform/is-ios")
async def check_is_ios() -> Dict:
    """Check if running on iOS"""
    return {"is_ios": is_ios()}


@router.get("/api/platform/is-wsl")
async def check_is_wsl() -> Dict:
    """Check if running on WSL (Windows Subsystem for Linux)"""
    return {"is_wsl": is_wsl()}


@router.get("/api/platform/is-vm")
async def check_is_vm() -> Dict:
    """Check if running in virtual machine"""
    return {"is_vm": is_vm()}


@router.get("/api/platform/is-embedded")
async def check_is_embedded() -> Dict:
    """Check if running on embedded system (Raspberry Pi, IoT, etc.)"""
    return {"is_embedded": is_embedded()}


# ==================== Platform Info Endpoints ====================

@router.get("/api/platform/version")
async def get_version() -> Dict:
    """Get OS version major and minor"""
    major, minor = get_os_version()
    return {"version_major": major, "version_minor": minor}


@router.get("/api/platform/architecture")
async def get_arch() -> Dict:
    """Get CPU architecture"""
    arch = get_architecture()
    info = get_platform_info()
    return {
        "architecture": arch.value,
        "cpu_bits": info.cpu_bits,
    }


@router.get("/api/platform/distro")
async def get_linux_distro() -> Dict:
    """Get Linux distribution (only on Linux)"""
    distro = get_distro()
    
    if distro is None:
        return {"distro": None, "error": "Not running on Linux"}
    
    return {"distro": distro.value}


# ==================== Summary Endpoint ====================

@router.get("/api/platform/summary")
async def get_platform_summary() -> Dict:
    """
    Get complete platform summary in single call.
    
    Useful for dashboard displays and initial system info.
    """
    try:
        info = get_platform_info()
        fp = CrossPlatformHardwareFingerprint()
        fp.collect()
        
        return {
            "os": {
                "type": info.os_type.value,
                "name": info.os_name,
                "version": info.os_version,
                "version_major": info.os_version_major,
                "version_minor": info.os_version_minor,
            },
            "hardware": {
                "architecture": info.architecture.value,
                "cpu_bits": info.cpu_bits,
                "fingerprint": fp.generate_fingerprint(),
                "fingerprint_short": fp.generate_short_fingerprint(),
            },
            "environment": {
                "is_vm": info.is_vm,
                "is_wsl": info.is_wsl,
                "is_embedded": info.is_embedded,
                "python_version": info.python_version,
            },
            "capabilities": {
                "supports_diagnostics": True,
                "hardware_confidence": "high" if not info.is_vm else "medium",
            },
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
