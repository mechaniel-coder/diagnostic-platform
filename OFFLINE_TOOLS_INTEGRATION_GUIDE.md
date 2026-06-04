# Offline Diagnostics Tools & Integration Guide

## Overview

This guide details all the tools needed to create a comprehensive offline diagnostic environment that can run on computers that won't boot Windows.

---

## Essential Tier 1 Tools (Must Have)

### 1. MemTest86+ (RAM Testing)

**Purpose:** Test system RAM for hardware errors

**Capabilities:**
- Comprehensive RAM memory testing algorithm
- Can run for hours to thoroughly check all memory
- Detects failing RAM sticks before data corruption
- Boot-level testing (runs before OS)
- Works on nearly all hardware

**How to integrate:**
```
Download: https://www.memtest.org/
File: memtest86+-6.10.iso or newer
Integration: Boot from ISO or inclusion in WinPE USB
Cost: Free/Open Source
Typical Runtime: 30 minutes to 3+ hours depending on RAM size
```

**When used:**
```
System symptoms:
- Random crashes and reboots
- "MEMORY_MANAGEMENT" BSOD
- Errors in diagnostic logs about RAM
- System unstable under load
→ Run MemTest86+ for 1-2 hours minimum
→ If errors: RAM is bad, needs replacement
```

**Integration with diagnostics:**
```python
# In diagnostic backend, detect MemTest86 results:
"ram_diagnostic": {
    "test_name": "MemTest86+ Pass 1",
    "status": "COMPLETED",
    "errors_found": 0,
    "recommendation": "RAM is healthy"
}

If errors found:
"ram_diagnostic": {
    "status": "FAILED",
    "errors": 42,
    "recommendation": "REPLACE RAM URGENTLY"
}
```

---

### 2. CrystalDiskInfo (Drive Health)

**Purpose:** Read S.M.A.R.T. data from hard drives/SSDs

**Capabilities:**
- Real-time S.M.A.R.T. data reading
- Drive health assessment
- Predict drive failure before catastrophic loss
- Temperature monitoring
- Works with SATA, NVMe, USB drives
- Portable version available (no installation)

**How to integrate:**
```
Download: https://crystalmark.info/
File: CrystalDiskInfo (portable version)
Cost: Free
Integration: Include in bootable USB or call via WinPE
Typical Runtime: 30 seconds per drive check
```

**S.M.A.R.T. Attributes to Monitor:**
```
Critical Attributes:
1. Read Error Rate (5) - Raw read errors
2. Reallocated Sector Count (5) - Bad sectors reassigned
3. Current Pending Sector (197) - Unresolved bad sectors
4. Uncorrectable Error Count (187/198) - Errors CRC can't fix
5. CRC Error Count (199) - Communication errors
6. Temperature (194) - Thermal status

Alert Levels:
🟢 GREEN: All attributes normal
🟡 YELLOW: Some attributes starting to fail
🔴 RED: Critical attributes failing → IMMINENT FAILURE
```

**Integration example:**
```python
"disk_health": {
    "disk": "C: (Samsung SSD 970 EVO)",
    "status": "CRITICAL",
    "critical_attributes": {
        "reallocated_sectors": 157,
        "pending_sectors": 45,
        "uncorrectable_errors": 12,
        "temperature_celsius": 68
    },
    "prediction": "Failure within 1-2 weeks likely",
    "action": "BACKUP IMMEDIATELY - Disk failure predicted"
}
```

---

### 3. DiskPart (Partition Management)

**Purpose:** Analyze and manage disk partitions at low level

**Capabilities:**
- List all disks and partitions
- Check partition types (MBR vs GPT)
- Identify hidden/lost partitions
- Check partition alignment
- Detect boot sector issues
- Built into Windows (no download needed)

**How to integrate:**
```
Location: Built-in to Windows & WinPE
Commands: list disk, list partition, detail disk, etc.
Integration: Automate via script
Runtime: Instant
```

**Example DiskPart diagnostics:**
```batch
list disk                    # See all drives
select disk 0               # Select C: drive
detail disk                 # Shows partitions, sectors, errors
list partition              # Shows all partitions on disk
detail partition            # Info about current partition

Output example:
Disk 0
  Type             : MBR
  Sectors          : 2,097,152
  Bytes            : 1,073,741,824
  Partitions       : 2
    Partition 1 : SYSTEM (FAT32)
    Partition 2 : C: (NTFS)

Diagnostic rule checks:
- MBR vs GPT correct for BIOS/UEFI?
- Partition alignment correct?
- Boot partition marked as active?
- All partitions accounted for?
```

**Integration:**
```python
def check_disk_structure():
    """Run DiskPart commands to analyze disk"""
    results = run_diskpart_command("list disk")
    
    # Parse output
    disks = parse_disk_output(results)
    
    for disk in disks:
        issues = []
        
        # Check 1: MBR vs UEFI compatibility
        if is_uefi_system() and disk.type == "MBR":
            issues.append({
                "severity": "HIGH",
                "issue": "BIOS system set to UEFI but MBR partition",
                "fix": "Convert partition to GPT"
            })
        
        # Check 2: Partition alignment
        if disk.alignment % 4096 != 0:
            issues.append({
                "severity": "MEDIUM", 
                "issue": "Partition misaligned (SSD performance issue)",
                "fix": "Realign partitions"
            })
    
    return issues
```

---

### 4. CHKDSK (File System Check)

**Purpose:** Check file system integrity and repair issues

**Capabilities:**
- Scan NTFS/FAT32 file systems
- Detect and repair corrupted files
- Fix bad sector marks
- Recover orphaned files
- Fix directory structure issues
- Can run offline in WinPE (most effective)

**How to integrate:**
```
Location: Built into Windows
Command: chkdsk C: /F /R /B
Options:
  /F = Fix errors
  /R = Locate and recover bad sectors
  /B = Re-evaluate bad clusters (Windows 8+)
  /Scan = Online scan mode (Windows 8+)

Runtime: 5 minutes to several hours depending on drive size
Stage 1: Checking file system objects
Stage 2: Checking indexes (Stage 5 on large drives)
```

**When offline chkdsk is critical:**
```
System issues that require offline chkdsk:
1. File system corruption after power loss
2. Unclean shutdown (crashed)
3. Bad sectors detected
4. Missing system files
5. Cannot boot Windows
6. Recurring file access errors

Online chkdsk (from Windows):
- Limited functionality
- Restarts many times
- Some repairs deferred to next restart

Offline chkdsk (bootable media):
- Full functionality
- Maximum repair capability
- Can fix severe corruption
```

**Integration:**
```python
def run_offline_disk_check():
    """Run CHKDSK from WinPE for offline filesystem repair"""
    
    if environment == "Windows PE":
        # Run full offline check
        results = run_command("chkdsk C: /F /R /B /I /L:size:8192")
        
        # Parse results
        issues_found = parse_chkdsk_output(results)
        
        recommendations = []
        
        if "Bad clusters" in results and count > 10:
            recommendations.append({
                "severity": "CRITICAL",
                "message": "Drive has 15+ bad sectors. Drive failing.",
                "action": "Back up data, plan drive replacement"
            })
        
        if "Errors corrected" in results:
            recommendations.append({
                "severity": "HIGH",
                "message": "File system corruption repaired",
                "action": "Verify important files still intact"
            })
    
    return recommendations
```

---

### 5. TestDisk & PhotoRec (Partition Recovery)

**Purpose:** Recover lost partitions, data from formatted drives

**Capabilities:**
- Recover deleted partitions
- Find and recover lost files
- Supports all file systems
- Works from bootable media
- Can recover MBR and GPT structures
- Free and open source

**How to integrate:**
```
Download: https://www.cgsecurity.org/wiki/TestDisk
TestDisk: Partition table recovery
PhotoRec: File recovery
Cost: Free/Open Source
Integration: Bootable USB or WinPE bundle
```

**Recovery scenarios:**
```
Scenario 1: "Accidental format"
→ Run PhotoRec
→ Can recover 80-99% of files (depending on overwriting)
→ Recovers to external drive

Scenario 2: "Partition table corrupted"
→ Run TestDisk
→ Analyzes disk for lost partitions
→ Can rebuild partition table

Scenario 3: "Drive shows wrong size"
→ TestDisk can rebuild partition to full capacity
→ Recovers hidden/lost partitions
```

**Integration:**
```python
def assess_partition_recovery():
    """Determine if partitions are recoverable"""
    
    # Run TestDisk in scan mode
    results = run_testdisk_scan()
    
    if results.lost_partitions > 0:
        return {
            "severity": "HIGH",
            "issue": f"Found {results.lost_partitions} lost partitions",
            "recoverable_files": results.estimated_recoverable_files,
            "recommendation": {
                "tool": "PhotoRec",
                "time_estimate": f"{results.recovery_time_hours} hours",
                "storage_needed": f"{results.data_size_gb} GB external drive"
            }
        }
```

---

### 6. Recuva (File Recovery)

**Purpose:** Recover deleted files from any drive

**Capabilities:**
- File-by-file recovery preview
- Supports all file types
- Can preview images before recovery
- Shows recovery likelihood percentage
- Easy graphical interface

**How to integrate:**
```
Download: https://www.ccleaner.com/recuva
Cost: Free
Integration: Portable version on USB
When: User accidentally deleted important files
```

**Recovery scenarios:**
```
User deleted file by accident:
→ Run Recuva
→ File scan takes 5-30 minutes
→ Shows deleted files with green/yellow/red icons
→ Green: Likely 100% recoverable
→ Yellow: Likely 50% recoverable (fragmented)
→ Red: Unlikely recoverable (overwritten)
→ User clicks and recovers to external drive
```

---

## Important Tier 2 Tools (Should Have)

### 7. Autoruns (Startup Analysis)

**Purpose:** Analyze startup items and identify malware

**Capabilities:**
- Shows everything running at startup
- Source: Registry, scheduled tasks, services, BIT jobs, etc.
- Compare against VirusTotal
- Identify suspicious entries
- Verify legitimate software

**Integration:**
```
Download: https://docs.microsoft.com/en-us/sysinternals/downloads/autoruns
Cost: Free (Microsoft/Sysinternals)
Size: Single executable
Portable: Yes
```

---

### 8. Malwarebytes (Malware Scanning)

**Purpose:** Detect malware and PUPs (potentially unwanted programs)

**Capabilities:**
- Rootkit detection
- Ransomware early warning
- Trojan/spyware removal
- Behavioral analysis
- Can run in limited environment

**Integration:**
```
Download: https://www.malwarebytes.com/
Cost: Free (basic), Premium available
For Offline: Might require pre-download of latest definitions
```

---

### 9. Windows Defender Offline Scan

**Purpose:** Full Windows system scan at boot before Windows loads

**Capabilities:**
- Most comprehensive Windows malware detection
- Built into Windows 10/11
- Scans at boot before anything else loads
- Removes detected malware
- Defines updated regularly

**How to trigger:**
```powershell
# From Windows:
"Windows Security" → Virus & threat protection
→ Manage settings → "Scan options"
→ "Windows Defender Offline"
→ Schedule scan

# Or via command:
MPCMDRUN.exe -SignatureUpdate
MPCMDRUN.exe -Scan -ScanType 2
```

---

## Specialized Tier 3 Tools (Optional)

### 10. BIOS Diagnostics (Manufacturer-Specific)

**Purpose:** Deep hardware testing before OS loads

**Options:**
- **Dell:** Dell Diagnostics (pre-installed, press F12 at boot)
- **HP:** HP Diagnostics (pre-installed, press F2)
- **Lenovo:** Lenovo Diagnostics (ThinkPad built-in)
- **ASUS:** ASUS Diagnostics (in BIOS utility)
- **Generic:** Hiren's Boot CD (multi-manufacturer tools)

**Tests available:**
```
- POST (Power-On Self Test)
- CPU stress test
- RAM comprehensive test
- Hard drive test
- Video memory test
- Optical drive test
- Network card test
- Super I/O test (chipset)
```

---

### 11. Prime95 (CPU Stress Test)

**Purpose:** Stress test CPU for stability issues

**Download:** https://www.mersenne.org/download/

**Use case:**
```
If system reboots randomly:
1. Run Prime95 for 1-2 hours
2. If crashes → CPU or cooling issue
3. If stable → Not CPU related
```

---

### 12. GPU Diagnostics

**Purpose:** Test graphics card issues

**Tools:**
- **GPU-Z:** Monitor GPU status
- **FurMark:** GPU stress test
- **3DMark:** Performance benchmark

---

### 13. Disk Cloning (Emergency Backup)

**Purpose:** Copy entire drive to external drive (emergency backup)

**Tools:**
- **Clonezilla:** Free, open source, bootable
- **Macrium Reflect:** Free personal version
- **Acronis True Image:** Commercial but comprehensive

**Use case:**
```
Before any destructive repairs:
1. Boot diagnostic USB
2. Connect external drive (2TB+ recommended)
3. Clone entire drive to external
4. Now safe to attempt risky repairs
5. If something breaks, have original copy
```

---

## Integration Architecture

### Complete Bootable Diagnostic Offline Engine

```
┌─────────────────────────────────────────────────────┐
│         BOOTABLE DIAGNOSTIC USB/ISO                 │
├─────────────────────────────────────────────────────┤
│                                                     │
│  BOOT ENVIRONMENT                                   │
│  ├─ Windows PE or Linux                            │
│  ├─ Network drivers (boot time)                    │
│  ├─ Storage drivers (SATA, NVMe)                   │
│  └─ USB drivers                                    │
│                                                     │
│  DIAGNOSTIC SYSTEM                                  │
│  ├─ Python 3.11 (portable)                         │
│  ├─ FastAPI backend                                │
│  ├─ 140+ diagnostic rules (JSON)                   │
│  ├─ SQLite database                                │
│  └─ Diagnostic engine                              │
│                                                     │
│  HARDWARE DIAGNOSTICS                               │
│  ├─ MemTest86+         (RAM testing)               │
│  ├─ CrystalDiskInfo    (Drive health)              │
│  ├─ CPU-Z              (CPU info)                  │
│  ├─ GPU-Z              (GPU info)                  │
│  └─ HWINFO             (All sensors)               │
│                                                     │
│  PARTITION RECOVERY                                 │
│  ├─ TestDisk           (Partition recovery)        │
│  ├─ PhotoRec           (File recovery)             │
│  ├─ Recuva             (Deleted file recovery)     │
│  └─ DiskPart           (Low-level partition mgmt)  │
│                                                     │
│  FILE SYSTEM REPAIR                                 │
│  ├─ CHKDSK             (Fix filesystem)            │
│  ├─ Bootrec            (Boot repair)               │
│  └─ System File Checker (Offline SFC)              │
│                                                     │
│  MALWARE DETECTION                                  │
│  ├─ Windows Def Offline (Full scan)                │
│  ├─ Autoruns          (Startup analysis)           │
│  ├─ Malwarebytes      (Malware removal)            │
│  └─ Kaspersky Rescue  (Advanced threats)           │
│                                                     │
│  UTILITIES & UI                                     │
│  ├─ Command Prompt                                 │
│  ├─ PowerShell                                     │
│  ├─ Text Editor                                    │
│  ├─ File Explorer                                  │
│  ├─ Network Connectivity                           │
│  └─ Technician Dashboard UI                        │
│                                                     │
└─────────────────────────────────────────────────────┘
```

### Workflow Execution

```python
# Diagnostics/offline_diagnostics.py

class OfflineDiagnosticsEngine:
    """Run on bootable media, analyzes dead system"""
    
    def __init__(self):
        self.rules = load_all_diagnostic_rules()
        self.environment = detect_boot_environment()
    
    def execute_full_diagnostic_scan(self):
        """Complete offline diagnostics"""
        
        findings = {}
        
        # 1. Hardware Detection
        findings['hardware'] = self.detect_hardware()
        
        # 2. RAM Testing
        if auto_run_memtest:
            findings['ram'] = self.run_memtest86()
        
        # 3. Disk Health
        findings['disks'] = self.check_disk_health()
        
        # 4. Partition Analysis
        findings['partitions'] = self.analyze_partitions()
        
        # 5. File System Integrity
        findings['filesystem'] = self.check_filesystem()
        
        # 6. Boot Configuration
        findings['boot'] = self.check_boot_config()
        
        # 7. Malware Scan
        findings['malware'] = self.run_offline_malware_scan()
        
        # 8. Generate Report
        report = self.generate_diagnostic_report(findings)
        
        # 9. Upload to Remote Server (if network available)
        if network_available:
            self.upload_report_to_server(report)
        else:
            self.save_to_external_drive(report)
        
        return report
    
    def run_memtest86(self, duration_hours=2):
        """Execute RAM test"""
        print("Starting MemTest86+ RAM testing...")
        results = execute_tool('memtest86', 
                             duration=duration_hours * 60)
        return parse_memtest_results(results)
    
    def check_disk_health(self):
        """Check S.M.A.R.T. data"""
        disks = []
        for drive in enumerate_drives():
            smart_data = execute_tool('CrystalDiskInfo', drive)
            disks.append({
                'drive': drive,
                'health': parse_smart_data(smart_data),
                'prediction': predict_failure(smart_data)
            })
        return disks
    
    def analyze_partitions(self):
        """Use DiskPart to analyze structure"""
        diskpart_output = execute_diskpart_command('list disk')
        
        issues = []
        for disk in parse_diskpart(diskpart_output):
            # Check MBR vs GPT
            if self.is_firmware_mismatch(disk):
                issues.append({
                    'disk': disk.name,
                    'issue': 'MBR/GPT mismatch with firmware',
                    'severity': 'HIGH'
                })
        
        return issues
    
    def check_filesystem(self):
        """Run offline file system check"""
        print("Running CHKDSK for file system integrity...")
        results = execute_command('chkdsk C: /F /R /B')
        return parse_chkdsk_output(results)
    
    def run_offline_malware_scan(self):
        """Execute malware scanning"""
        print("Running offline malware scans...")
        
        scans = []
        
        # Windows Defender Offline
        scans.append(self.run_windows_defender_offline())
        
        # Autoruns analysis
        scans.append(self.analyze_autoruns())
        
        return scans
    
    def generate_diagnostic_report(self, findings):
        """Create comprehensive report"""
        return {
            'timestamp': datetime.now(),
            'environment': self.environment,
            'system_info': findings['hardware'],
            'ram_status': findings['ram'],
            'disk_health': findings['disks'],
            'partition_analysis': findings['partitions'],
            'filesystem_status': findings['filesystem'],
            'boot_status': findings['boot'],
            'malware_scan': findings['malware'],
            'recommendations': self.generate_recommendations(findings)
        }
```

---

## Creating Your Bootable Diagnostic ISO

### Step-by-step Creation

```powershell
# 1. Download and install Windows ADK
# - Go to: https://docs.microsoft.com/en-us/windows-hardware/get-started/adk-install

# 2. Create WinPE base
copype amd64 C:\WinPE_build
cd C:\WinPE_build

# 3. Mount the boot.wim
dism /mount-image /imagefile:media\sources\boot.wim /index:1 /mountdir:mount

# 4. Add diagnostic tools
copy "C:\DiagnosticTools\memtest86+.iso" mount\memtest86.iso
copy "C:\DiagnosticTools\CrystalDiskInfo.exe" mount\Program Files\
# ... etc for other tools

# 5. Add Python and diagnostic backend
copy "C:\Python311-portable\*" mount\Python311\
copy "C:\DiagnosticPlatform\backend\*" mount\Diagnostics\

# 6. Unmount
dism /unmount-image /mountdir:mount /commit

# 7. Create bootable ISO
oscdimg -n -m -o -u1 -udfver102 media C:\DiagnosticMedia.iso

# 8. Write to USB (from admin PowerShell)
$disk = Get-Disk | Where-Object BusType -eq USB
Format-Volume -DriveLetter F -FileSystem FAT32
$SourceISO = "C:\DiagnosticMedia.iso"
$DestinationDevice = "\\.\PHYSICALDRIVE$($disk.DiskNumber)"
Invoke-Command { & "C:\Program Files (x86)\Windows Kits\10\Assessment and Deployment Kit\Deployment Tools\amd64\Oscdimg\oscdimg.exe" -m "$SourceISO" "$DestinationDevice" }
```

---

## Summary: Your Offline Diagnostics Capability

When complete, you'll have:
- ✅ Bootable USB/ISO for any computer
- ✅ Comprehensive hardware testing
- ✅ File system repair capabilities
- ✅ Data recovery tools
- ✅ Malware detection at boot
- ✅ Partition recovery options
- ✅ Professional technician toolkit

This enables you to **recover or diagnose nearly any dead system** from the field, dramatically improving your service delivery.
