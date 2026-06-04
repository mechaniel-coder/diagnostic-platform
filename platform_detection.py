"""
Platform Detection Module

Unified OS detection and platform information for cross-platform support.
Detects Windows, macOS, Linux, Android, iOS, WSL2, and provides detailed OS info.
"""

import platform
import sys
import os
import re
import subprocess
from enum import Enum
from dataclasses import dataclass
from typing import Optional, Dict, Tuple, List
from pathlib import Path


class OSType(Enum):
    """Supported operating systems"""
    WINDOWS = "windows"
    WINDOWS_SERVER = "windows_server"
    MACOS = "macos"
    LINUX = "linux"
    LINUX_EMBEDDED = "linux_embedded"
    ANDROID = "android"
    IOS = "ios"
    WSL = "wsl"
    UNKNOWN = "unknown"


class Architecture(Enum):
    """Supported CPU architectures"""
    X86 = "x86"
    X86_64 = "x64"
    ARM = "arm"
    ARM64 = "arm64"
    PPC = "ppc"
    PPC64 = "ppc64"
    MIPS = "mips"
    RISC_V = "riscv"
    UNKNOWN = "unknown"


class LinuxDistro(Enum):
    """Common Linux distributions"""
    UBUNTU = "ubuntu"
    DEBIAN = "debian"
    CENTOS = "centos"
    RHEL = "rhel"
    FEDORA = "fedora"
    ALPINE = "alpine"
    ARCH = "arch"
    OPENSUSE = "opensuse"
    RASPBIAN = "raspbian"
    UNKNOWN = "unknown"


@dataclass
class PlatformInfo:
    """Container for platform information"""
    os_type: OSType
    os_name: str                           # e.g. "Windows 11", "Ubuntu 22.04"
    os_version: str                        # e.g. "10.0.22631"
    os_version_major: int
    os_version_minor: int
    architecture: Architecture
    cpu_bits: int                          # 32 or 64
    python_version: str
    platform_str: str                      # Raw platform.platform() output
    is_wsl: bool
    is_vm: bool
    is_embedded: bool
    distro: Optional[LinuxDistro] = None  # For Linux
    language: str = ""                     # System language
    
    def __str__(self) -> str:
        """String representation"""
        return f"{self.os_name} ({self.architecture.value}, {self.cpu_bits}-bit)"
    
    def to_dict(self) -> Dict:
        """Convert to dictionary for JSON serialization"""
        return {
            "os_type": self.os_type.value,
            "os_name": self.os_name,
            "os_version": self.os_version,
            "os_version_major": self.os_version_major,
            "os_version_minor": self.os_version_minor,
            "architecture": self.architecture.value,
            "cpu_bits": self.cpu_bits,
            "python_version": self.python_version,
            "is_wsl": self.is_wsl,
            "is_vm": self.is_vm,
            "is_embedded": self.is_embedded,
            "distro": self.distro.value if self.distro else None,
            "language": self.language,
        }


class PlatformDetector:
    """Detect and analyze platform information"""
    
    # System command timeouts
    COMMAND_TIMEOUT = 5
    
    def __init__(self):
        """Initialize platform detector"""
        self._platform_info: Optional[PlatformInfo] = None
        self._cached_lsb_release: Optional[Dict] = None
        self._cached_os_release: Optional[Dict] = None
    
    @property
    def platform_info(self) -> PlatformInfo:
        """Get cached platform info (compute once)"""
        if self._platform_info is None:
            self._platform_info = self.detect()
        return self._platform_info
    
    # ==================== OS Detection ====================
    
    def detect(self) -> PlatformInfo:
        """Detect complete platform information"""
        
        # Detect OS type first
        python_system = platform.system()
        
        # Check for special cases
        if self._is_android():
            os_type = OSType.ANDROID
            os_name, os_version, ver_major, ver_minor = self._get_android_info()
        elif self._is_ios():
            os_type = OSType.IOS
            os_name, os_version, ver_major, ver_minor = self._get_ios_info()
        elif self._is_wsl():
            os_type = OSType.WSL
            os_name, os_version, ver_major, ver_minor = self._get_wsl_info()
        elif python_system == "Windows":
            os_type, os_name, os_version, ver_major, ver_minor = self._detect_windows()
        elif python_system == "Darwin":
            os_type = OSType.MACOS
            os_name, os_version, ver_major, ver_minor = self._get_macos_info()
        elif python_system == "Linux":
            os_type, os_name, os_version, ver_major, ver_minor = self._detect_linux()
        else:
            os_type = OSType.UNKNOWN
            os_name = "Unknown"
            os_version = "unknown"
            ver_major = 0
            ver_minor = 0
        
        # Detect architecture
        architecture, cpu_bits = self._detect_architecture()
        
        # Detect VM status
        is_vm = self._detect_vm() if os_type != OSType.ANDROID and os_type != OSType.IOS else False
        
        # Detect if embedded Linux
        is_embedded = self._is_embedded_linux() if os_type == OSType.LINUX or os_type == OSType.LINUX_EMBEDDED else False
        
        # Get Linux distro if applicable
        distro = None
        if os_type in (OSType.LINUX, OSType.LINUX_EMBEDDED):
            distro = self._detect_linux_distro()
        
        # Get language
        language = os.environ.get("LANG", "").split(".")[0] or ""
        
        # Create platform info
        info = PlatformInfo(
            os_type=os_type,
            os_name=os_name,
            os_version=os_version,
            os_version_major=ver_major,
            os_version_minor=ver_minor,
            architecture=architecture,
            cpu_bits=cpu_bits,
            python_version=platform.python_version(),
            platform_str=platform.platform(),
            is_wsl=os_type == OSType.WSL,
            is_vm=is_vm,
            is_embedded=is_embedded,
            distro=distro,
            language=language,
        )
        
        return info
    
    # ==================== Windows Detection ====================
    
    def _detect_windows(self) -> Tuple[OSType, str, str, int, int]:
        """Detect Windows version and edition"""
        
        try:
            # Get Windows version using platform module
            release = platform.release()  # e.g. "10", "11"
            version_info = platform.version()  # e.g. "10.0.22631"
            
            # Parse version
            parts = version_info.split(".")
            version_major = int(parts[0]) if parts else 0
            version_minor = int(parts[1]) if len(parts) > 1 else 0
            
            # Determine Windows edition
            os_name = self._get_windows_name(release, version_info)
            
            # Check if Windows Server
            is_server = self._is_windows_server()
            
            os_type = OSType.WINDOWS_SERVER if is_server else OSType.WINDOWS
            
            return os_type, os_name, version_info, version_major, version_minor
            
        except Exception as e:
            return OSType.WINDOWS, "Windows", "unknown", 0, 0
    
    def _get_windows_name(self, release: str, version: str) -> str:
        """Get friendly Windows version name"""
        
        # Major release mapping
        if release == "11":
            base = "Windows 11"
        elif release == "10":
            base = "Windows 10"
        elif release == "8":
            base = "Windows 8"
        elif release == "7":
            base = "Windows 7"
        else:
            base = f"Windows {release}"
        
        # Try to get build number for more detail
        try:
            import winreg
            key = winreg.OpenKey(
                winreg.HKEY_LOCAL_MACHINE,
                r"SOFTWARE\Microsoft\Windows NT\CurrentVersion"
            )
            build, _ = winreg.QueryValueEx(key, "CurrentBuild")
            winreg.CloseKey(key)
            return f"{base} (Build {build})"
        except:
            return base
    
    def _is_windows_server(self) -> bool:
        """Check if running Windows Server edition"""
        
        try:
            import winreg
            key = winreg.OpenKey(
                winreg.HKEY_LOCAL_MACHINE,
                r"SYSTEM\CurrentControlSet\Control\ProductOptions"
            )
            product_type, _ = winreg.QueryValueEx(key, "ProductType")
            winreg.CloseKey(key)
            
            # ProductType: 1=Workstation, 2=Server, 3=Advanced Server
            return product_type in (2, 3)
        except:
            return False
    
    # ==================== macOS Detection ====================
    
    def _get_macos_info(self) -> Tuple[str, str, int, int]:
        """Get macOS version information"""
        
        try:
            mac_ver = platform.mac_ver()[0]  # e.g. "13.2.1"
            
            if mac_ver:
                parts = mac_ver.split(".")
                major = int(parts[0]) if parts else 0
                minor = int(parts[1]) if len(parts) > 1 else 0
                
                # Get friendly name
                os_name = self._get_macos_name(major)
                return os_name, mac_ver, major, minor
            
        except Exception:
            pass
        
        return "macOS", "unknown", 0, 0
    
    def _get_macos_name(self, major_version: int) -> str:
        """Get friendly macOS version name"""
        
        names = {
            14: "macOS Sonoma",
            13: "macOS Ventura",
            12: "macOS Monterey",
            11: "macOS Big Sur",
            10: "macOS Catalina",
        }
        
        return names.get(major_version, f"macOS {major_version}")
    
    # ==================== Linux Detection ====================
    
    def _detect_linux(self) -> Tuple[OSType, str, str, int, int]:
        """Detect Linux distribution and version"""
        
        # Try to read /etc/os-release (Linux Standard)
        os_release = self._read_os_release()
        
        if os_release:
            name = os_release.get("NAME", "Linux")
            version = os_release.get("VERSION", "unknown")
            
            # Parse version
            parts = version.split(".")
            major = int(parts[0]) if parts and parts[0].isdigit() else 0
            minor = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 0
            
            return OSType.LINUX, name, version, major, minor
        
        # Fallback to lsb_release
        lsb = self._read_lsb_release()
        if lsb:
            name = lsb.get("DISTRIB_DESCRIPTION", "Linux")
            version = lsb.get("DISTRIB_RELEASE", "unknown")
            
            parts = version.split(".")
            major = int(parts[0]) if parts and parts[0].isdigit() else 0
            minor = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 0
            
            return OSType.LINUX, name, version, major, minor
        
        return OSType.LINUX, "Linux", "unknown", 0, 0
    
    def _read_os_release(self) -> Optional[Dict[str, str]]:
        """Read /etc/os-release file (Linux Standard)"""
        
        if self._cached_os_release is not None:
            return self._cached_os_release
        
        try:
            with open("/etc/os-release", "r") as f:
                data = {}
                for line in f:
                    line = line.strip()
                    if not line or line.startswith("#"):
                        continue
                    
                    if "=" in line:
                        key, value = line.split("=", 1)
                        value = value.strip('"')
                        data[key] = value
                
                self._cached_os_release = data
                return data
        except FileNotFoundError:
            self._cached_os_release = {}
            return None
    
    def _read_lsb_release(self) -> Optional[Dict[str, str]]:
        """Read /etc/lsb-release file (Older Linux Standard)"""
        
        if self._cached_lsb_release is not None:
            return self._cached_lsb_release
        
        try:
            with open("/etc/lsb-release", "r") as f:
                data = {}
                for line in f:
                    line = line.strip()
                    if not line or line.startswith("#"):
                        continue
                    
                    if "=" in line:
                        key, value = line.split("=", 1)
                        data[key] = value.strip('"')
                
                self._cached_lsb_release = data
                return data
        except FileNotFoundError:
            self._cached_lsb_release = {}
            return None
    
    def _detect_linux_distro(self) -> Optional[LinuxDistro]:
        """Detect specific Linux distribution"""
        
        os_release = self._read_os_release()
        if not os_release:
            return LinuxDistro.UNKNOWN
        
        distro_id = os_release.get("ID", "").lower()
        distro_like = os_release.get("ID_LIKE", "").lower()
        
        # Direct match
        distro_map = {
            "ubuntu": LinuxDistro.UBUNTU,
            "debian": LinuxDistro.DEBIAN,
            "centos": LinuxDistro.CENTOS,
            "rhel": LinuxDistro.RHEL,
            "fedora": LinuxDistro.FEDORA,
            "alpine": LinuxDistro.ALPINE,
            "arch": LinuxDistro.ARCH,
            "opensuse": LinuxDistro.OPENSUSE,
            "raspbian": LinuxDistro.RASPBIAN,
        }
        
        if distro_id in distro_map:
            return distro_map[distro_id]
        
        # Check ID_LIKE
        for like_id in distro_like.split():
            if like_id in distro_map:
                return distro_map[like_id]
        
        return LinuxDistro.UNKNOWN
    
    def _is_embedded_linux(self) -> bool:
        """Check if running embedded Linux (Raspberry Pi, IoT, etc.)"""
        
        os_release = self._read_os_release()
        if not os_release:
            return False
        
        distro_id = os_release.get("ID", "").lower()
        
        # Known embedded distros
        embedded_distros = ["raspbian", "alpine"]
        
        if distro_id in embedded_distros:
            return True
        
        # Check for device tree (common on embedded Linux)
        if Path("/proc/device-tree").exists():
            return True
        
        return False
    
    # ==================== Mobile Detection ====================
    
    def _is_android(self) -> bool:
        """Check if running on Android"""
        
        # Check sys.platform
        if hasattr(sys, "version_info"):
            if "android" in sys.platform.lower():
                return True
        
        # Check for Android-specific environment variables
        if os.environ.get("ANDROID_ROOT"):
            return True
        
        if Path("/system/app").exists() and Path("/data/data").exists():
            return True
        
        return False
    
    def _is_ios(self) -> bool:
        """Check if running on iOS"""
        
        # Check for iOS-specific features
        # iOS detection is challenging, typically Python doesn't run natively on iOS
        # This would primarily apply to Pythonista app
        
        if sys.platform == "darwin":
            # Check for iOS-specific paths (Pythonista)
            if Path("~/Library/Mobile Documents").expanduser().exists():
                return True
        
        return False
    
    def _get_android_info(self) -> Tuple[str, str, int, int]:
        """Get Android version information"""
        
        try:
            # Try to get Android version from environment or system call
            # This varies by Python environment (Kivy, Chaquopy, etc.)
            
            android_version = os.environ.get("ANDROID_VERSION", "unknown")
            
            parts = android_version.split(".")
            major = int(parts[0]) if parts and parts[0].isdigit() else 0
            minor = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 0
            
            # Map Android API level to version name
            api_level = os.environ.get("ANDROID_API_LEVEL", "0")
            
            return f"Android {android_version}", android_version, major, minor
        except:
            return "Android", "unknown", 0, 0
    
    def _get_ios_info(self) -> Tuple[str, str, int, int]:
        """Get iOS version information"""
        
        try:
            # iOS version detection is limited without native APIs
            ios_version = os.environ.get("IOS_VERSION", "unknown")
            
            parts = ios_version.split(".")
            major = int(parts[0]) if parts and parts[0].isdigit() else 0
            minor = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 0
            
            return f"iOS {ios_version}", ios_version, major, minor
        except:
            return "iOS", "unknown", 0, 0
    
    # ==================== WSL Detection ====================
    
    def _is_wsl(self) -> bool:
        """Check if running in Windows Subsystem for Linux"""
        
        # Method 1: Check /proc/version
        try:
            with open("/proc/version", "r") as f:
                content = f.read().lower()
                if "microsoft" in content or "wsl" in content:
                    return True
        except:
            pass
        
        # Method 2: Check for WSL environment variable
        if os.environ.get("WSL_DISTRO_NAME"):
            return True
        
        # Method 3: Check /proc/sys/kernel/osrelease
        try:
            with open("/proc/sys/kernel/osrelease", "r") as f:
                if "microsoft" in f.read().lower():
                    return True
        except:
            pass
        
        return False
    
    def _get_wsl_info(self) -> Tuple[str, str, int, int]:
        """Get WSL distro information"""
        
        # Get underlying Linux
        os_release = self._read_os_release()
        if os_release:
            name = os_release.get("NAME", "WSL")
            version = os_release.get("VERSION", "unknown")
        else:
            name = os.environ.get("WSL_DISTRO_NAME", "WSL")
            version = "unknown"
        
        parts = version.split(".")
        major = int(parts[0]) if parts and parts[0].isdigit() else 0
        minor = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 0
        
        return f"{name} (WSL)", version, major, minor
    
    # ==================== Architecture Detection ====================
    
    def _detect_architecture(self) -> Tuple[Architecture, int]:
        """Detect CPU architecture and bit width"""
        
        machine = platform.machine().lower()
        
        # Map machine type to architecture
        arch_map = {
            "x86_64": (Architecture.X86_64, 64),
            "amd64": (Architecture.X86_64, 64),
            "i386": (Architecture.X86, 32),
            "i686": (Architecture.X86, 32),
            "aarch64": (Architecture.ARM64, 64),
            "armv7l": (Architecture.ARM, 32),
            "armv6l": (Architecture.ARM, 32),
            "armv5l": (Architecture.ARM, 32),
            "ppc64": (Architecture.PPC64, 64),
            "ppc": (Architecture.PPC, 32),
            "mips": (Architecture.MIPS, 32),
            "mips64": (Architecture.MIPS, 64),
            "riscv64": (Architecture.RISC_V, 64),
        }
        
        if machine in arch_map:
            return arch_map[machine]
        
        # Fallback: try to use struct
        try:
            import struct
            bits = struct.calcsize("P") * 8
            return Architecture.UNKNOWN, bits
        except:
            return Architecture.UNKNOWN, 32
    
    # ==================== VM Detection ====================
    
    def _detect_vm(self) -> bool:
        """Detect if running in virtual machine"""
        
        # Windows VM detection
        if platform.system() == "Windows":
            return self._detect_vm_windows()
        
        # Linux VM detection
        if platform.system() == "Linux":
            return self._detect_vm_linux()
        
        # macOS VM detection
        if platform.system() == "Darwin":
            return self._detect_vm_macos()
        
        return False
    
    def _detect_vm_windows(self) -> bool:
        """Detect VMs on Windows"""
        
        try:
            # Check for VM-specific WMI classes
            import subprocess
            result = subprocess.run(
                ['wmic', 'computersystem', 'get', 'model'],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            model = result.stdout.lower()
            
            # Common VM signatures
            vm_signatures = [
                "virtual",
                "vmware",
                "virtualbox",
                "hyperv",
                "qemu",
                "xen",
                "parallels",
                "kvm",
            ]
            
            for sig in vm_signatures:
                if sig in model:
                    return True
        except:
            pass
        
        return False
    
    def _detect_vm_linux(self) -> bool:
        """Detect VMs on Linux"""
        
        # Check /proc/cpuinfo for hypervisor detection
        try:
            with open("/proc/cpuinfo", "r") as f:
                content = f.read().lower()
                if "hypervisor" in content:
                    return True
        except:
            pass
        
        # Check for VM-specific services
        try:
            result = subprocess.run(
                ["systemd-detect-virt"],
                capture_output=True,
                text=True,
                timeout=5
            )
            if result.returncode == 0 and result.stdout.strip() != "none":
                return True
        except:
            pass
        
        return False
    
    def _detect_vm_macos(self) -> bool:
        """Detect VMs on macOS"""
        
        try:
            result = subprocess.run(
                ["system_profiler", "SPHardwareDataType"],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            content = result.stdout.lower()
            
            vm_signatures = ["parallels", "vmware", "virtualbox", "hyperv"]
            
            for sig in vm_signatures:
                if sig in content:
                    return True
        except:
            pass
        
        return False


# Global detector instance
_detector = None


def get_platform_info() -> PlatformInfo:
    """Get cached platform information"""
    global _detector
    if _detector is None:
        _detector = PlatformDetector()
    return _detector.platform_info


def detect_platform() -> PlatformInfo:
    """Detect platform fresh (ignores cache)"""
    detector = PlatformDetector()
    return detector.detect()


# Convenience functions
def get_os_type() -> OSType:
    """Get OS type"""
    return get_platform_info().os_type


def is_windows() -> bool:
    """Check if running on Windows"""
    os_type = get_os_type()
    return os_type in (OSType.WINDOWS, OSType.WINDOWS_SERVER)


def is_macos() -> bool:
    """Check if running on macOS"""
    return get_os_type() == OSType.MACOS


def is_linux() -> bool:
    """Check if running on Linux"""
    os_type = get_os_type()
    return os_type in (OSType.LINUX, OSType.LINUX_EMBEDDED, OSType.WSL)


def is_android() -> bool:
    """Check if running on Android"""
    return get_os_type() == OSType.ANDROID


def is_ios() -> bool:
    """Check if running on iOS"""
    return get_os_type() == OSType.IOS


def is_wsl() -> bool:
    """Check if running on WSL"""
    return get_os_type() == OSType.WSL


def is_vm() -> bool:
    """Check if running in VM"""
    return get_platform_info().is_vm


def is_embedded() -> bool:
    """Check if running on embedded system"""
    return get_platform_info().is_embedded


def get_distro() -> Optional[LinuxDistro]:
    """Get Linux distribution (if applicable)"""
    info = get_platform_info()
    return info.distro if info.os_type in (OSType.LINUX, OSType.LINUX_EMBEDDED) else None


def get_architecture() -> Architecture:
    """Get CPU architecture"""
    return get_platform_info().architecture


def get_os_version() -> Tuple[int, int]:
    """Get OS major and minor version"""
    info = get_platform_info()
    return (info.os_version_major, info.os_version_minor)


if __name__ == "__main__":
    # Test the module
    print("=" * 60)
    print("Platform Detection Module Test")
    print("=" * 60)
    
    detector = PlatformDetector()
    info = detector.detect()
    
    print(f"\nOS Type:              {info.os_type.value}")
    print(f"OS Name:              {info.os_name}")
    print(f"OS Version:           {info.os_version}")
    print(f"Architecture:         {info.architecture.value} ({info.cpu_bits}-bit)")
    print(f"Python Version:       {info.python_version}")
    print(f"Is VM:                {'Yes ⚠️' if info.is_vm else 'No'}")
    print(f"Is WSL:               {'Yes' if info.is_wsl else 'No'}")
    print(f"Is Embedded:          {'Yes' if info.is_embedded else 'No'}")
    
    if info.distro:
        print(f"Linux Distro:         {info.distro.value}")
    
    if info.language:
        print(f"Language:             {info.language}")
    
    print("\n" + "=" * 60)
    print("Full Info Dictionary:")
    print("=" * 60)
    
    import json
    print(json.dumps(info.to_dict(), indent=2))
