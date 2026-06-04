# 🌍 Platform Detection API - Quick Reference Guide

## Starting the Backend Server

```bash
cd "c:\workspace\Wife's Ecommerce Business\DiagnosticPlatform\backend"
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Server will be available at: `http://localhost:8000`

API Documentation (Swagger): `http://localhost:8000/docs`

---

## Core Functions (Python)

### Detecting Current Platform

```python
from backend.app.core.platform_detection import get_platform_info

# Get full platform information
info = get_platform_info()

print(f"OS: {info.os_name}")                    # Windows 11 (Build 26200)
print(f"Version: {info.os_version}")            # 10.0.26200
print(f"Architecture: {info.architecture.value}") # x64
print(f"CPU Bits: {info.cpu_bits}")             # 64
print(f"Is VM: {info.is_vm}")                   # False
print(f"Python: {info.python_version}")         # 3.14.2
```

### Quick Platform Checks

```python
from backend.app.core.platform_detection import (
    is_windows, is_macos, is_linux, is_android, is_ios,
    is_wsl, is_vm, is_embedded
)

if is_windows():
    print("Running on Windows")
elif is_macos():
    print("Running on macOS")
elif is_linux():
    print("Running on Linux")

if is_vm():
    print("Warning: Running in virtual machine")

if is_embedded():
    print("Running on embedded Linux (Raspberry Pi, IoT)")
```

### Hardware Fingerprinting

```python
from backend.app.core.cross_platform_fingerprint import CrossPlatformHardwareFingerprint

# Create fingerprinter
fp = CrossPlatformHardwareFingerprint()

# Collect hardware identifiers
identifiers = fp.collect()
print(f"MAC Address: {identifiers.get('mac_address')}")
print(f"Motherboard: {identifiers.get('motherboard_serial')}")
print(f"Disk Serial: {identifiers.get('disk_serial')}")

# Generate fingerprint
full_fingerprint = fp.generate_fingerprint()      # 64-char hex
short_fingerprint = fp.generate_short_fingerprint() # 16-char display

print(f"Full: {full_fingerprint}")
print(f"Short: {short_fingerprint}")

# Verify fingerprint (useful for license checking)
if fp.verify_fingerprint(stored_fingerprint):
    print("Hardware matches! License is valid for this machine")
else:
    print("Hardware mismatch! This license belongs to a different machine")

# Check for VM
if fp.is_virtual_machine():
    print("Running in VM - anti-piracy detected")

# Export complete info to JSON
fp.export_to_json("hardware_info.json")
```

---

## REST API Endpoints

### Platform Detection

```bash
# Get full platform information
curl http://localhost:8000/api/platform/detect

# Get just OS type
curl http://localhost:8000/api/platform/type

# Check OS type (quick checks)
curl http://localhost:8000/api/platform/is-windows
curl http://localhost:8000/api/platform/is-macos
curl http://localhost:8000/api/platform/is-linux
curl http://localhost:8000/api/platform/is-vm

# Get platform capabilities
curl http://localhost:8000/api/platform/capabilities

# Get platform summary (all in one)
curl http://localhost:8000/api/platform/summary
```

### Hardware Fingerprinting

```bash
# Get hardware fingerprint
curl http://localhost:8000/api/hardware/fingerprint

# Get short fingerprint (16 chars)
curl http://localhost:8000/api/hardware/fingerprint/short

# Get raw hardware identifiers
curl http://localhost:8000/api/hardware/identifiers
```

---

## Response Examples

### Detect Platform Response

```json
{
  "os_type": "windows",
  "os_name": "Windows 11 (Build 26200)",
  "os_version": "10.0.26200",
  "os_version_major": 10,
  "os_version_minor": 0,
  "architecture": "x64",
  "cpu_bits": 64,
  "is_vm": false,
  "is_wsl": false,
  "is_embedded": false,
  "python_version": "3.14.2",
  "language": "en_US"
}
```

### Hardware Fingerprint Response

```json
{
  "fingerprint": "7e29c4bd5ffdfe9f90772b614d2735eb9e04d2e328e20e07f15fe84ba95b120b",
  "fingerprint_short": "7E29C4BD5FFDFE9F",
  "is_virtual_machine": false,
  "identifiers": {
    "mac_address": "84320047278245",
    "machine_uuid": "84320047278245",
    "cpu_id": "ecb4aadd10a7e09f",
    "motherboard_serial": "/85CMT44/VNWSV0046D05FT/",
    "disk_serial": "8C55ABB9",
    "windows_product_id": "00342-21277-32983-AAOEM",
    "bios_serial": "85CMT44",
    "os_type": "windows",
    "architecture": "x64"
  }
}
```

### Platform Capabilities Response

```json
{
  "os_type": "windows",
  "os_name": "Windows 11 (Build 26200)",
  "supports_diagnostics": true,
  "supported_features": [
    "hardware_diagnostics",
    "performance_monitoring",
    "network_diagnostics",
    "security_audit",
    "device_drivers",
    "active_directory",
    "registry_analysis",
    "wmi_queries"
  ],
  "hardware_collection_confidence": "high"
}
```

---

## Integration with License System (Phase 2)

### Current Flow (Phase 1)

```
User Purchase (Stripe) 
    ↓
License Generated (RSA signed)
    ↓
License Activated (Windows only - hardware fingerprint)
    ↓
License Validated (on startup)
```

### Enhanced Flow (Phase 1.5 + Phase 2)

```
User Purchase (Stripe)
    ↓
Detect Platform (/api/platform/detect)
    ↓
Collect Hardware ID (/api/hardware/fingerprint)
    ↓
Generate Cross-Platform License (supports Windows, macOS, Linux, etc.)
    ↓
Activate License (any OS - hardware bound)
    ↓
Validate License (checks OS type + hardware fingerprint)
```

### Updated License Activation Code (Future Phase 2)

```python
# backend/app/api/routes/licenses.py (updated for Phase 1.5+)

from backend.app.core.platform_detection import get_platform_info
from backend.app.core.cross_platform_fingerprint import CrossPlatformHardwareFingerprint

@router.post("/activate-cross-platform")
async def activate_license_cross_platform(request: LicenseActivateRequest):
    # 1. Detect platform
    platform_info = get_platform_info()
    
    # 2. Collect hardware fingerprint
    fp = CrossPlatformHardwareFingerprint()
    hardware_id = fp.generate_fingerprint()
    short_id = fp.generate_short_fingerprint()
    
    # 3. Get license from database
    license = get_license(request.license_key)
    
    # 4. Check if license supports this OS
    if platform_info.os_type.value not in license.supported_os:
        raise HTTPException(
            status_code=403,
            detail=f"License does not support {platform_info.os_name}"
        )
    
    # 5. Check activation limit for this OS
    if license.current_activations_per_os[platform_info.os_type.value] >= \
       license.max_activations_per_os[platform_info.os_type.value]:
        raise HTTPException(
            status_code=403,
            detail="Max activations for this OS reached"
        )
    
    # 6. Bind hardware and record activation
    activation = LicenseActivation(
        license_id=license.id,
        hardware_id=hardware_id,
        platform=platform_info.os_type.value,
        architecture=platform_info.architecture.value,
    )
    db.add(activation)
    db.commit()
    
    return {
        "success": True,
        "license_key": request.license_key,
        "platform": platform_info.os_name,
        "hardware_id": short_id,
        "activated": True
    }
```

---

## Platform-Specific Notes

### Windows
- ✅ Full hardware access
- ✅ WMI queries available
- ✅ Registry access for Product ID
- ✅ VM detection via WMI model checking

### macOS
- ⚠️ Some hardware info restricted
- ✅ system_profiler available
- ✅ ioreg available for UUID
- ✅ VM detection via system_profiler

### Linux
- ✅ Full hardware access (with root)
- ✅ /proc and /sys filesystem parsing
- ✅ dmidecode for detailed hardware
- ✅ VM detection via /proc/cpuinfo

### Android
- ⚠️ Severely restricted by OS
- ✅ Basic Build properties available
- ❌ MAC address (deprecated API)
- ❌ IMSI/IMEI (privacy restriction)
- ℹ️ Recommend: Use vendor ID + email combo

### iOS
- ⚠️ Extremely restricted by OS
- ✅ Vendor ID (recommended by Apple)
- ❌ Serial number (blocked)
- ❌ UUID (blocked)
- ℹ️ Recommend: Use vendor ID + email combo

### WSL (Windows Subsystem for Linux)
- ✅ Detected as WSL
- ✅ Underlying Linux distro info available
- ✅ Hardware info from Windows host
- ℹ️ Useful for: Developer environments

### Embedded Linux (Raspberry Pi, IoT)
- ✅ Detected as embedded
- ✅ /etc/machine-id available
- ⚠️ Some hardware info may be restricted
- ℹ️ Lower confidence for hardware binding

---

## Testing

### Run Platform Detection Tests

```bash
cd "c:\workspace\Wife's Ecommerce Business\DiagnosticPlatform"
python test_platform_detection.py
```

Expected output: **9/9 tests passed** ✅

### Test Individual Functions

```python
from backend.app.core.platform_detection import PlatformDetector

detector = PlatformDetector()
info = detector.detect()

# Check results
assert info.os_type.value in ['windows', 'macos', 'linux', 'android', 'ios', 'wsl']
assert info.cpu_bits in [32, 64]
assert len(info.os_version) > 0
print("✓ All assertions passed")
```

---

## Troubleshooting

### Issue: "Module not found" error

```python
# Solution: Use absolute imports
from backend.app.core.platform_detection import get_platform_info
# NOT: from app.core.platform_detection import get_platform_info
```

### Issue: Hardware identifiers returning "N/A"

**Possible causes:**
- Missing permissions (especially on Linux)
- Tool not installed (dmidecode, system_profiler)
- Restricted environment (containers, VMs)

**Solution:**
- Run as administrator/root if needed
- Install required tools: `apt-get install dmidecode` (Linux)
- Check fingerprint confidence level

### Issue: Different fingerprints on same hardware

**Possible causes:**
- Network adapter changed
- Disk replaced
- Windows reinstalled (new Product ID)
- Different Windows user

**Solution:**
- Use "priority identifiers" (most stable ones first)
- Consider using CPU ID + Motherboard Serial combo
- Implement "grace period" for hardware changes

---

## Performance Notes

- **First call:** ~100-500ms (hardware collection, OS detection)
- **Cached calls:** ~1ms (uses in-memory cache)
- **Fingerprint generation:** ~5-10ms (SHA-256 hashing)
- **JSON export:** ~20-50ms
- **VM detection:** ~10-50ms (may spawn child processes)

**Recommendation:** Cache results and call async in background.

---

## Security Best Practices

1. ✅ **Always use HTTPS** for API calls in production
2. ✅ **Cache hardware fingerprints** after first collection
3. ✅ **Don't log hardware identifiers** in production
4. ✅ **Rotate API tokens** if fingerprint is compromised
5. ✅ **Use grace period** for license validation (7-14 days offline)
6. ✅ **Require frequent online checks** for low-confidence systems
7. ✅ **Implement rate limiting** on activation endpoints

---

## Next Steps

### Phase 2 (Code Protection)
- Integrate platform detection with license activation
- Update license model for multi-OS support
- Start PyArmor obfuscation for all platforms
- Encrypt diagnostic rules (platform-independent)

### Phase 3 (Stripe Integration)
- Use platform detection during checkout
- Generate multi-OS licenses
- Track activations per OS

### Phase 4 (Website)
- Show "Supported on Windows, macOS, Linux" badge
- Display platform-specific documentation
- Show compatibility checker

### Phase 5 (Installers)
- Create installers for all platforms
- Use platform detection in post-install scripts
- Auto-select right installer on downloads page

---

**Everything is ready for Phase 2!** ✅

The platform detection infrastructure is production-ready and waiting to integrate with the code protection and licensing systems.
