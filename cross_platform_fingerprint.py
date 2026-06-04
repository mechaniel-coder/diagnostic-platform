"""
Cross-Platform Hardware Fingerprinting Module

Generates unique hardware signatures across all operating systems.
Supports Windows, macOS, Linux, Android, iOS with platform-specific hardware collection.
"""

import hashlib
import json
from typing import Dict, Optional, List
from datetime import datetime
from pathlib import Path

from backend.app.core.platform_detection import (
    PlatformDetector,
    PlatformInfo,
    OSType,
)


class PlatformCollector:
    """Base class for platform-specific hardware collection"""
    
    def collect(self) -> Dict[str, str]:
        """Collect hardware identifiers for this platform"""
        raise NotImplementedError
    
    def get_priority_identifiers(self) -> List[str]:
        """Get identifiers in priority order (for weighted fingerprinting)"""
        raise NotImplementedError


class WindowsCollector(PlatformCollector):
    """Windows hardware collection"""
    
    def collect(self) -> Dict[str, str]:
        """Collect Windows hardware info"""
        identifiers = {}
        
        # MAC Address
        identifiers["mac_address"] = self._get_mac_address() or "N/A"
        
        # Windows UUID
        identifiers["machine_uuid"] = self._get_machine_uuid() or "N/A"
        
        # CPU ID
        identifiers["cpu_id"] = self._get_cpu_id() or "N/A"
        
        # Motherboard Serial
        identifiers["motherboard_serial"] = self._get_motherboard_serial() or "N/A"
        
        # Disk Serial
        identifiers["disk_serial"] = self._get_disk_serial() or "N/A"
        
        # Windows Product ID
        identifiers["windows_product_id"] = self._get_windows_product_id() or "N/A"
        
        # BIOS Serial
        identifiers["bios_serial"] = self._get_bios_serial() or "N/A"
        
        return identifiers
    
    def get_priority_identifiers(self) -> List[str]:
        return [
            "machine_uuid",      # Most reliable
            "disk_serial",
            "motherboard_serial",
            "windows_product_id",
            "cpu_id",
            "mac_address",
            "bios_serial",
        ]
    
    @staticmethod
    def _get_mac_address() -> Optional[str]:
        """Get primary MAC address"""
        import uuid
        try:
            return str(uuid.getnode()).upper()
        except:
            return None
    
    @staticmethod
    def _get_machine_uuid() -> Optional[str]:
        """Get Windows machine UUID"""
        try:
            import uuid
            return str(uuid.getnode())
        except:
            return None
    
    @staticmethod
    def _get_cpu_id() -> Optional[str]:
        """Get CPU ID"""
        try:
            import subprocess
            result = subprocess.run(
                ["wmic", "cpu", "get", "Characteristics"],
                capture_output=True,
                text=True,
                timeout=5
            )
            # Return a hash of CPU info
            if result.returncode == 0:
                return hashlib.sha256(result.stdout.encode()).hexdigest()[:16]
        except:
            pass
        return None
    
    @staticmethod
    def _get_motherboard_serial() -> Optional[str]:
        """Get motherboard serial number"""
        try:
            import subprocess
            result = subprocess.run(
                ["wmic", "baseboard", "get", "serialnumber"],
                capture_output=True,
                text=True,
                timeout=5
            )
            if result.returncode == 0:
                lines = result.stdout.strip().split('\n')
                return lines[-1].strip() if lines else None
        except:
            pass
        return None
    
    @staticmethod
    def _get_disk_serial() -> Optional[str]:
        """Get disk serial number"""
        try:
            import subprocess
            result = subprocess.run(
                ["wmic", "logicaldisk", "where", "name='C:'", "get", "VolumeSerialNumber"],
                capture_output=True,
                text=True,
                timeout=5
            )
            if result.returncode == 0:
                lines = result.stdout.strip().split('\n')
                return lines[-1].strip() if lines else None
        except:
            pass
        return None
    
    @staticmethod
    def _get_windows_product_id() -> Optional[str]:
        """Get Windows Product ID from registry"""
        try:
            import winreg
            key = winreg.OpenKey(
                winreg.HKEY_LOCAL_MACHINE,
                r"SOFTWARE\Microsoft\Windows NT\CurrentVersion"
            )
            product_id, _ = winreg.QueryValueEx(key, "ProductId")
            winreg.CloseKey(key)
            return product_id
        except:
            return None
    
    @staticmethod
    def _get_bios_serial() -> Optional[str]:
        """Get BIOS serial number"""
        try:
            import subprocess
            result = subprocess.run(
                ["wmic", "bios", "get", "serialnumber"],
                capture_output=True,
                text=True,
                timeout=5
            )
            if result.returncode == 0:
                lines = result.stdout.strip().split('\n')
                return lines[-1].strip() if lines else None
        except:
            pass
        return None


class MacOSCollector(PlatformCollector):
    """macOS hardware collection"""
    
    def collect(self) -> Dict[str, str]:
        """Collect macOS hardware info"""
        identifiers = {}
        
        # Hardware UUID
        identifiers["hardware_uuid"] = self._get_hardware_uuid() or "N/A"
        
        # Serial Number
        identifiers["serial_number"] = self._get_serial_number() or "N/A"
        
        # Model Identifier
        identifiers["model_identifier"] = self._get_model_identifier() or "N/A"
        
        # MAC Address
        identifiers["mac_address"] = self._get_mac_address() or "N/A"
        
        # Board Serial
        identifiers["board_serial"] = self._get_board_serial() or "N/A"
        
        return identifiers
    
    def get_priority_identifiers(self) -> List[str]:
        return [
            "hardware_uuid",     # Most reliable
            "serial_number",
            "model_identifier",
            "board_serial",
            "mac_address",
        ]
    
    @staticmethod
    def _get_hardware_uuid() -> Optional[str]:
        """Get hardware UUID using ioreg"""
        try:
            import subprocess
            result = subprocess.run(
                ["ioreg", "-rd1", "-c", "IOPlatformExpertDevice"],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            # Parse for IOPlatformUUID
            for line in result.stdout.split('\n'):
                if "IOPlatformUUID" in line:
                    # Extract UUID value
                    parts = line.split("=")
                    if len(parts) > 1:
                        return parts[1].strip().strip('"')
        except:
            pass
        return None
    
    @staticmethod
    def _get_serial_number() -> Optional[str]:
        """Get system serial number"""
        try:
            import subprocess
            result = subprocess.run(
                ["system_profiler", "SPHardwareDataType"],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            for line in result.stdout.split('\n'):
                if "Serial Number" in line:
                    return line.split(":")[-1].strip()
        except:
            pass
        return None
    
    @staticmethod
    def _get_model_identifier() -> Optional[str]:
        """Get model identifier"""
        try:
            import subprocess
            result = subprocess.run(
                ["sysctl", "-n", "hw.model"],
                capture_output=True,
                text=True,
                timeout=5
            )
            return result.stdout.strip() if result.returncode == 0 else None
        except:
            pass
        return None
    
    @staticmethod
    def _get_mac_address() -> Optional[str]:
        """Get primary MAC address"""
        try:
            import uuid
            return str(uuid.getnode()).upper()
        except:
            return None
    
    @staticmethod
    def _get_board_serial() -> Optional[str]:
        """Get board serial number"""
        try:
            import subprocess
            result = subprocess.run(
                ["sysctl", "-n", "hw.serialnumber"],
                capture_output=True,
                text=True,
                timeout=5
            )
            return result.stdout.strip() if result.returncode == 0 else None
        except:
            pass
        return None


class LinuxCollector(PlatformCollector):
    """Linux hardware collection"""
    
    def collect(self) -> Dict[str, str]:
        """Collect Linux hardware info"""
        identifiers = {}
        
        # Machine ID (Linux Standard)
        identifiers["machine_id"] = self._get_machine_id() or "N/A"
        
        # CPU ID
        identifiers["cpu_id"] = self._get_cpu_id() or "N/A"
        
        # Motherboard Serial
        identifiers["motherboard_serial"] = self._get_motherboard_serial() or "N/A"
        
        # Disk Serial
        identifiers["disk_serial"] = self._get_disk_serial() or "N/A"
        
        # MAC Address
        identifiers["mac_address"] = self._get_mac_address() or "N/A"
        
        # BIOS Serial
        identifiers["bios_serial"] = self._get_bios_serial() or "N/A"
        
        return identifiers
    
    def get_priority_identifiers(self) -> List[str]:
        return [
            "machine_id",        # Most reliable
            "motherboard_serial",
            "disk_serial",
            "cpu_id",
            "mac_address",
            "bios_serial",
        ]
    
    @staticmethod
    def _get_machine_id() -> Optional[str]:
        """Get /etc/machine-id"""
        try:
            with open("/etc/machine-id", "r") as f:
                return f.read().strip()
        except:
            pass
        return None
    
    @staticmethod
    def _get_cpu_id() -> Optional[str]:
        """Get CPU ID from /proc/cpuinfo"""
        try:
            with open("/proc/cpuinfo", "r") as f:
                for line in f:
                    if line.startswith("Serial"):
                        return line.split(":")[-1].strip()
        except:
            pass
        return None
    
    @staticmethod
    def _get_motherboard_serial() -> Optional[str]:
        """Get motherboard serial from dmidecode (requires root)"""
        try:
            import subprocess
            result = subprocess.run(
                ["dmidecode", "-s", "baseboard-serial-number"],
                capture_output=True,
                text=True,
                timeout=5
            )
            return result.stdout.strip() if result.returncode == 0 else None
        except:
            pass
        return None
    
    @staticmethod
    def _get_disk_serial() -> Optional[str]:
        """Get disk serial number"""
        try:
            import subprocess
            result = subprocess.run(
                ["hdparm", "-I", "/dev/sda"],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            for line in result.stdout.split('\n'):
                if "Serial Number" in line:
                    return line.split(":")[-1].strip()
        except:
            pass
        return None
    
    @staticmethod
    def _get_mac_address() -> Optional[str]:
        """Get primary MAC address"""
        try:
            import uuid
            return str(uuid.getnode()).upper()
        except:
            return None
    
    @staticmethod
    def _get_bios_serial() -> Optional[str]:
        """Get BIOS serial number"""
        try:
            import subprocess
            result = subprocess.run(
                ["dmidecode", "-s", "system-serial-number"],
                capture_output=True,
                text=True,
                timeout=5
            )
            return result.stdout.strip() if result.returncode == 0 else None
        except:
            pass
        return None


class AndroidCollector(PlatformCollector):
    """Android hardware collection (limited by OS)"""
    
    def collect(self) -> Dict[str, str]:
        """Collect Android hardware info (limited)"""
        identifiers = {}
        
        # Build properties (limited access)
        identifiers["device_id"] = self._get_device_id() or "N/A"
        identifiers["build_id"] = self._get_build_id() or "N/A"
        identifiers["model"] = self._get_model() or "N/A"
        identifiers["manufacturer"] = self._get_manufacturer() or "N/A"
        
        return identifiers
    
    def get_priority_identifiers(self) -> List[str]:
        return [
            "device_id",
            "build_id",
            "model",
            "manufacturer",
        ]
    
    @staticmethod
    def _get_device_id() -> Optional[str]:
        """Get Android device ID"""
        try:
            import os
            # Try to access Android ANDROID_ID via environment
            return os.environ.get("ANDROID_ID", None)
        except:
            pass
        return None
    
    @staticmethod
    def _get_build_id() -> Optional[str]:
        """Get Android Build ID"""
        try:
            import os
            # Attempt to get from environment
            return os.environ.get("ANDROID_BUILD_ID", None)
        except:
            pass
        return None
    
    @staticmethod
    def _get_model() -> Optional[str]:
        """Get device model"""
        try:
            import os
            return os.environ.get("ANDROID_MODEL", None)
        except:
            pass
        return None
    
    @staticmethod
    def _get_manufacturer() -> Optional[str]:
        """Get manufacturer"""
        try:
            import os
            return os.environ.get("ANDROID_MANUFACTURER", None)
        except:
            pass
        return None


class iOSCollector(PlatformCollector):
    """iOS hardware collection (extremely limited)"""
    
    def collect(self) -> Dict[str, str]:
        """Collect iOS hardware info (extremely limited)"""
        identifiers = {}
        
        # iOS restricts hardware access significantly
        # Use vendor identifier as fallback
        identifiers["vendor_id"] = self._get_vendor_id() or "N/A"
        identifiers["model"] = self._get_model() or "N/A"
        
        return identifiers
    
    def get_priority_identifiers(self) -> List[str]:
        return ["vendor_id", "model"]
    
    @staticmethod
    def _get_vendor_id() -> Optional[str]:
        """Get vendor identifier (as close as we can get on iOS)"""
        try:
            import os
            return os.environ.get("IOS_VENDOR_ID", None)
        except:
            pass
        return None
    
    @staticmethod
    def _get_model() -> Optional[str]:
        """Get device model"""
        try:
            import os
            return os.environ.get("IOS_MODEL", None)
        except:
            pass
        return None


class CrossPlatformHardwareFingerprint:
    """
    Generate unique, stable hardware fingerprints across all operating systems.
    Uses platform-specific hardware identifiers for maximum entropy.
    """
    
    FINGERPRINT_VERSION = 2
    PRIORITY_WEIGHT = {
        0: 1.0,    # Highest priority = 100% weight
        1: 0.8,
        2: 0.6,
        3: 0.4,
        4: 0.2,
    }
    
    def __init__(self):
        """Initialize fingerprinter"""
        self.platform_info: Optional[PlatformInfo] = None
        self.collector: Optional[PlatformCollector] = None
        self.hardware_identifiers: Dict[str, str] = {}
    
    def collect(self) -> Dict[str, str]:
        """Collect hardware identifiers for current platform"""
        
        # Detect platform
        detector = PlatformDetector()
        self.platform_info = detector.detect()
        
        # Get appropriate collector
        self.collector = self._get_collector()
        
        # Collect hardware identifiers
        self.hardware_identifiers = self.collector.collect()
        
        # Add platform info to identifiers
        self.hardware_identifiers["os_type"] = self.platform_info.os_type.value
        self.hardware_identifiers["architecture"] = self.platform_info.architecture.value
        
        return self.hardware_identifiers
    
    def _get_collector(self) -> PlatformCollector:
        """Get platform-specific collector"""
        
        os_type = self.platform_info.os_type
        
        collectors = {
            OSType.WINDOWS: WindowsCollector,
            OSType.WINDOWS_SERVER: WindowsCollector,
            OSType.MACOS: MacOSCollector,
            OSType.LINUX: LinuxCollector,
            OSType.LINUX_EMBEDDED: LinuxCollector,
            OSType.ANDROID: AndroidCollector,
            OSType.IOS: iOSCollector,
            OSType.WSL: LinuxCollector,
        }
        
        collector_class = collectors.get(os_type, LinuxCollector)
        return collector_class()
    
    def generate_fingerprint(self) -> str:
        """
        Generate SHA-256 fingerprint from hardware identifiers.
        Returns 64-character hex string.
        """
        
        if not self.hardware_identifiers:
            self.collect()
        
        # Create fingerprint data
        fp_data = {
            "version": self.FINGERPRINT_VERSION,
            "identifiers": self.hardware_identifiers,
            "os": self.platform_info.os_type.value,
        }
        
        # Convert to JSON and hash
        fp_json = json.dumps(fp_data, sort_keys=True)
        fingerprint = hashlib.sha256(fp_json.encode()).hexdigest()
        
        return fingerprint
    
    def generate_short_fingerprint(self, length: int = 16) -> str:
        """
        Generate short fingerprint (first N characters).
        Default 16 characters for display purposes.
        """
        
        full_fp = self.generate_fingerprint()
        return full_fp[:length].upper()
    
    def is_virtual_machine(self) -> bool:
        """Check if running in virtual machine"""
        
        if not self.platform_info:
            detector = PlatformDetector()
            self.platform_info = detector.detect()
        
        return self.platform_info.is_vm
    
    def get_identifiers(self) -> Dict[str, str]:
        """Get collected hardware identifiers"""
        
        if not self.hardware_identifiers:
            self.collect()
        
        return self.hardware_identifiers.copy()
    
    def get_priority_identifiers(self) -> List[str]:
        """Get identifiers in priority order"""
        
        if not self.collector:
            detector = PlatformDetector()
            self.platform_info = detector.detect()
            self.collector = self._get_collector()
        
        return self.collector.get_priority_identifiers()
    
    def verify_fingerprint(self, stored_fingerprint: str) -> bool:
        """
        Verify if current hardware matches stored fingerprint.
        Returns True if fingerprints match (same hardware).
        """
        
        current_fp = self.generate_fingerprint()
        return current_fp == stored_fingerprint
    
    def export_to_json(self, filepath: str) -> None:
        """Export hardware information to JSON file"""
        
        if not self.hardware_identifiers:
            self.collect()
        
        data = {
            "timestamp": datetime.now().isoformat(),
            "version": self.FINGERPRINT_VERSION,
            "platform": self.platform_info.to_dict() if self.platform_info else None,
            "fingerprint": self.generate_fingerprint(),
            "short_fingerprint": self.generate_short_fingerprint(),
            "identifiers": self.hardware_identifiers,
            "is_virtual_machine": self.is_virtual_machine(),
        }
        
        Path(filepath).parent.mkdir(parents=True, exist_ok=True)
        
        with open(filepath, "w") as f:
            json.dump(data, f, indent=2)


# Convenience functions
def get_hardware_fingerprint() -> str:
    """Get current hardware fingerprint"""
    fp = CrossPlatformHardwareFingerprint()
    return fp.generate_fingerprint()


def get_short_hardware_fingerprint(length: int = 16) -> str:
    """Get short hardware fingerprint"""
    fp = CrossPlatformHardwareFingerprint()
    return fp.generate_short_fingerprint(length)


def verify_hardware_fingerprint(stored_fingerprint: str) -> bool:
    """Verify hardware fingerprint matches"""
    fp = CrossPlatformHardwareFingerprint()
    return fp.verify_fingerprint(stored_fingerprint)


if __name__ == "__main__":
    print("=" * 70)
    print("Cross-Platform Hardware Fingerprint Collector")
    print("=" * 70)
    
    fp = CrossPlatformHardwareFingerprint()
    
    # Collect identifiers
    print("\n📦 Collecting hardware identifiers...")
    identifiers = fp.collect()
    
    print("\n📋 Hardware Identifiers:")
    print("-" * 70)
    for key, value in identifiers.items():
        print(f"  {key:.<30} {value}")
    
    # Generate fingerprint
    print("\n" + "-" * 70)
    full_fp = fp.generate_fingerprint()
    short_fp = fp.generate_short_fingerprint()
    
    print(f"\n🔐 Full Fingerprint (SHA-256):")
    print(f"   {full_fp}")
    print(f"\n🔐 Short Fingerprint (16 chars):")
    print(f"   {short_fp}")
    
    # Check VM status
    is_vm = fp.is_virtual_machine()
    print(f"\n💻 Virtual Machine: {'YES ⚠️' if is_vm else 'NO'}")
    
    # Platform info
    if fp.platform_info:
        print(f"\n📱 Platform Info:")
        print(f"   OS: {fp.platform_info.os_name}")
        print(f"   Architecture: {fp.platform_info.architecture.value}")
        print(f"   Version: {fp.platform_info.os_version}")
    
    print("\n" + "=" * 70)
