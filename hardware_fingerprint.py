"""
Hardware Fingerprinting for License Binding
Collects unique hardware identifiers to tie licenses to specific machines

Usage:
    python hardware_fingerprint.py
"""

import hashlib
import platform
import subprocess
import uuid
from typing import Dict, Optional
import json


class HardwareFingerprint:
    """Collect hardware identifiers for license binding"""
    
    @staticmethod
    def get_mac_address() -> str:
        """Get MAC address of primary network adapter"""
        try:
            # Get MAC address using uuid.getnode() - most reliable cross-platform
            mac = uuid.getnode()
            mac_str = ':'.join(("%012X" % mac)[i:i+2] for i in range(0, 12, 2))
            return mac_str
        except Exception as e:
            return f"ERROR_MAC_{str(e)[:8]}"
    
    @staticmethod
    def get_machine_id() -> str:
        """Get Windows machine UUID"""
        try:
            if platform.system() == "Windows":
                # Use wmic to get UUID
                output = subprocess.check_output(
                    "wmic csproduct get uuid",
                    shell=True,
                    stderr=subprocess.DEVNULL
                ).decode()
                uuid_str = output.split('\n')[1].strip()
                return uuid_str
            else:
                # Fallback for non-Windows (Linux/Mac)
                return str(uuid.uuid4())
        except Exception as e:
            return f"ERROR_UUID_{str(e)[:8]}"
    
    @staticmethod
    def get_cpu_id() -> str:
        """Get CPU identifier"""
        try:
            if platform.system() == "Windows":
                output = subprocess.check_output(
                    "wmic cpu get processorid",
                    shell=True,
                    stderr=subprocess.DEVNULL
                ).decode()
                cpu_id = output.split('\n')[1].strip()
                return cpu_id if cpu_id else "UNKNOWN_CPU"
            else:
                # Fallback: use processor type
                return platform.processor() or "UNKNOWN_CPU"
        except Exception as e:
            return f"ERROR_CPU_{str(e)[:8]}"
    
    @staticmethod
    def get_motherboard_serial() -> str:
        """Get motherboard serial number"""
        try:
            if platform.system() == "Windows":
                output = subprocess.check_output(
                    "wmic baseboard get serialnumber",
                    shell=True,
                    stderr=subprocess.DEVNULL
                ).decode()
                serial = output.split('\n')[1].strip()
                return serial if serial else "UNKNOWN_MB"
            else:
                return "UNKNOWN_MB"
        except Exception as e:
            return f"ERROR_MB_{str(e)[:8]}"
    
    @staticmethod
    def get_disk_serial() -> str:
        """Get C: drive serial number"""
        try:
            if platform.system() == "Windows":
                output = subprocess.check_output(
                    "wmic diskdrive get serialnumber",
                    shell=True,
                    stderr=subprocess.DEVNULL
                ).decode()
                lines = output.strip().split('\n')
                if len(lines) > 1:
                    serial = lines[1].strip()
                    return serial if serial else "UNKNOWN_DISK"
            return "UNKNOWN_DISK"
        except Exception as e:
            return f"ERROR_DISK_{str(e)[:8]}"
    
    @staticmethod
    def get_windows_product_id() -> str:
        """Get Windows Product ID"""
        try:
            if platform.system() == "Windows":
                output = subprocess.check_output(
                    "wmic os get serialnumber",
                    shell=True,
                    stderr=subprocess.DEVNULL
                ).decode()
                product_id = output.split('\n')[1].strip()
                return product_id if product_id else "UNKNOWN_WIN"
            return "UNKNOWN_WIN"
        except Exception as e:
            return f"ERROR_WIN_{str(e)[:8]}"
    
    @classmethod
    def collect_all(cls) -> Dict[str, str]:
        """Collect all hardware identifiers"""
        return {
            "mac_address": cls.get_mac_address(),
            "machine_id": cls.get_machine_id(),
            "cpu_id": cls.get_cpu_id(),
            "motherboard_serial": cls.get_motherboard_serial(),
            "disk_serial": cls.get_disk_serial(),
            "windows_product_id": cls.get_windows_product_id(),
            "platform": platform.system(),
            "platform_version": platform.version()
        }
    
    @classmethod
    def generate_fingerprint(cls, algorithm: str = "sha256") -> str:
        """
        Generate a stable hardware fingerprint hash
        
        This creates a unique identifier for the machine that remains
        consistent across reboots but changes if hardware changes.
        
        Args:
            algorithm: Hash algorithm (sha256, sha512, md5)
        
        Returns:
            str: Hexadecimal hash string
        """
        # Collect hardware data
        hw_data = cls.collect_all()
        
        # Create stable fingerprint using most stable identifiers
        # Prioritize: Machine ID > MAC > CPU > Motherboard > Disk
        components = [
            hw_data.get("machine_id", ""),
            hw_data.get("mac_address", ""),
            hw_data.get("cpu_id", ""),
            hw_data.get("motherboard_serial", ""),
            hw_data.get("disk_serial", "")
        ]
        
        # Combine into single string
        fingerprint_string = "|".join(components)
        
        # Hash it
        if algorithm == "sha256":
            hash_obj = hashlib.sha256(fingerprint_string.encode())
        elif algorithm == "sha512":
            hash_obj = hashlib.sha512(fingerprint_string.encode())
        else:
            hash_obj = hashlib.md5(fingerprint_string.encode())
        
        return hash_obj.hexdigest()
    
    @classmethod
    def generate_short_fingerprint(cls) -> str:
        """Generate shorter 16-character fingerprint for display"""
        full_fingerprint = cls.generate_fingerprint()
        # Take first 16 characters
        return full_fingerprint[:16].upper()
    
    @classmethod
    def verify_fingerprint(cls, stored_fingerprint: str) -> bool:
        """
        Verify if current hardware matches stored fingerprint
        
        Args:
            stored_fingerprint: Previously generated fingerprint
        
        Returns:
            bool: True if matches, False otherwise
        """
        current_fingerprint = cls.generate_fingerprint()
        return current_fingerprint == stored_fingerprint
    
    @classmethod
    def is_virtual_machine(cls) -> bool:
        """
        Detect if running in a virtual machine
        Used for anti-piracy (prevent VM distribution)
        
        Returns:
            bool: True if VM detected
        """
        vm_indicators = []
        
        try:
            hw_data = cls.collect_all()
            
            # Check for VM-specific identifiers
            vm_keywords = [
                "vmware", "virtualbox", "qemu", "xen", "hyper-v",
                "parallels", "virtual", "kvm", "bochs"
            ]
            
            # Check in various fields
            check_fields = [
                hw_data.get("motherboard_serial", "").lower(),
                hw_data.get("disk_serial", "").lower(),
                platform.node().lower()
            ]
            
            for field in check_fields:
                for keyword in vm_keywords:
                    if keyword in field:
                        vm_indicators.append(f"Found '{keyword}' in {field}")
            
            # Check MAC address (VMs often use specific ranges)
            mac = hw_data.get("mac_address", "")
            vm_mac_prefixes = [
                "00:05:69",  # VMware
                "00:0C:29",  # VMware
                "00:1C:14",  # VMware
                "00:50:56",  # VMware
                "08:00:27",  # VirtualBox
                "00:15:5D",  # Hyper-V
                "00:16:3E",  # Xen
            ]
            
            for prefix in vm_mac_prefixes:
                if mac.startswith(prefix):
                    vm_indicators.append(f"VM MAC prefix detected: {prefix}")
            
        except Exception as e:
            pass  # Fail silently
        
        return len(vm_indicators) > 0


def main():
    """CLI entry point"""
    print("="*60)
    print("HARDWARE FINGERPRINT COLLECTOR")
    print("="*60)
    
    fp = HardwareFingerprint()
    
    # Collect all hardware data
    print("\nCollecting hardware identifiers...")
    hw_data = fp.collect_all()
    
    print("\n" + "="*60)
    print("HARDWARE IDENTIFIERS")
    print("="*60)
    
    for key, value in hw_data.items():
        print(f"{key:25} : {value}")
    
    # Generate fingerprints
    fingerprint = fp.generate_fingerprint()
    short_fp = fp.generate_short_fingerprint()
    
    print("\n" + "="*60)
    print("FINGERPRINTS")
    print("="*60)
    print(f"Full Fingerprint (SHA256) : {fingerprint}")
    print(f"Short Fingerprint (16-char): {short_fp}")
    
    # VM detection
    is_vm = fp.is_virtual_machine()
    print("\n" + "="*60)
    print("ENVIRONMENT CHECK")
    print("="*60)
    print(f"Virtual Machine Detected   : {'⚠️  YES' if is_vm else '✓ NO'}")
    
    if is_vm:
        print("\n⚠️  WARNING: Virtual machine detected!")
        print("This software may refuse to run in VMs for anti-piracy purposes.")
    
    # Export to JSON
    export_data = {
        "hardware_identifiers": hw_data,
        "fingerprint_sha256": fingerprint,
        "fingerprint_short": short_fp,
        "is_virtual_machine": is_vm
    }
    
    output_file = "hardware_fingerprint.json"
    with open(output_file, 'w') as f:
        json.dump(export_data, f, indent=2)
    
    print(f"\n✓ Hardware data exported to: {output_file}")
    print("="*60)


if __name__ == "__main__":
    main()
