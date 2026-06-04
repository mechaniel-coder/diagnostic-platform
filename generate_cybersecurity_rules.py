#!/usr/bin/env python3
"""
Comprehensive Cybersecurity Diagnostics Rule Generator
Adds enterprise-grade security scanning to all platforms
"""

import json
import os
from pathlib import Path

def generate_macos_security_rules():
    """Generate comprehensive security rules for macOS"""
    rules_dir = Path('rules/macos')
    rules_dir.mkdir(exist_ok=True, parents=True)
    
    categories = {
        'firewall_advanced': [
            {'id': 1, 'title': 'Application Firewall Status', 'cmd': 'defaults read /Library/Preferences/com.apple.alf globalstate', 'severity': 'critical'},
            {'id': 2, 'title': 'Firewall Stealth Mode', 'cmd': 'defaults read /Library/Preferences/com.apple.alf stealthenabled', 'severity': 'high'},
            {'id': 3, 'title': 'Firewall Logging', 'cmd': 'defaults read /Library/Preferences/com.apple.alf loggingenabled', 'severity': 'medium'},
            {'id': 4, 'title': 'Blocked Connections', 'cmd': 'log show --predicate "process == \\"socketfilterfw\\"" --last 1h', 'severity': 'medium'},
            {'id': 5, 'title': 'Allowed Applications', 'cmd': '/usr/libexec/ApplicationFirewall/socketfilterfw --listapps', 'severity': 'medium'},
        ],
        'encryption_security': [
            {'id': 1, 'title': 'FileVault Full Disk Encryption', 'cmd': 'fdesetup status', 'severity': 'critical'},
            {'id': 2, 'title': 'Recovery Key Validation', 'cmd': 'fdesetup hasinstitutionalrecoverykey', 'severity': 'high'},
            {'id': 3, 'title': 'Secure Token Users', 'cmd': 'sysadminctl -secureTokenStatus admin', 'severity': 'high'},
            {'id': 4, 'title': 'Encrypted Volumes', 'cmd': 'diskutil apfs list | grep -i encrypted', 'severity': 'high'},
            {'id': 5, 'title': 'APFS Encryption Type', 'cmd': 'diskutil info disk1s1 | grep "FileVault"', 'severity': 'medium'},
        ],
        'malware_protection': [
            {'id': 1, 'title': 'XProtect Version', 'cmd': 'system_profiler SPInstallHistoryDataType | grep -A 3 "XProtect"', 'severity': 'critical'},
            {'id': 2, 'title': 'Gatekeeper Status', 'cmd': 'spctl --status', 'severity': 'critical'},
            {'id': 3, 'title': 'MRT (Malware Removal Tool)', 'cmd': 'system_profiler SPInstallHistoryDataType | grep -A 2 MRT', 'severity': 'high'},
            {'id': 4, 'title': 'Quarantine Attributes', 'cmd': 'xattr -l /Applications/*.app | grep quarantine', 'severity': 'medium'},
            {'id': 5, 'title': 'Gatekeeper Assessment', 'cmd': 'spctl --assess --verbose /Applications/Safari.app', 'severity': 'medium'},
        ],
        'authentication_security': [
            {'id': 1, 'title': 'Password Policy', 'cmd': 'pwpolicy getaccountpolicies', 'severity': 'critical'},
            {'id': 2, 'title': 'Failed Login Attempts', 'cmd': 'log show --predicate "process == \\"loginwindow\\"" --last 24h | grep -i fail', 'severity': 'high'},
            {'id': 3, 'title': 'SSH Key Authentication', 'cmd': 'ls -la ~/.ssh/', 'severity': 'high'},
            {'id': 4, 'title': 'Keychain Status', 'cmd': 'security list-keychains', 'severity': 'medium'},
            {'id': 5, 'title': 'Touch ID/Face ID Config', 'cmd': 'bioutil -r', 'severity': 'medium'},
        ],
        'vulnerability_scan': [
            {'id': 1, 'title': 'Open Ports Scan', 'cmd': 'lsof -i -P -n | grep LISTEN', 'severity': 'critical'},
            {'id': 2, 'title': 'Rootkit Detection', 'cmd': 'rkhunter --check --skip-keypress', 'severity': 'critical'},
            {'id': 3, 'title': 'SUID Files', 'cmd': 'find / -perm -4000 -type f 2>/dev/null', 'severity': 'high'},
            {'id': 4, 'title': 'World Writable Files', 'cmd': 'find / -type f -perm -002 2>/dev/null | head -50', 'severity': 'high'},
            {'id': 5, 'title': 'Suspicious Processes', 'cmd': 'ps aux | grep -E "(nc|ncat|telnet|bash.*tcp)" ', 'severity': 'critical'},
        ],
        'network_security': [
            {'id': 1, 'title': 'Active Network Connections', 'cmd': 'netstat -an | grep ESTABLISHED', 'severity': 'high'},
            {'id': 2, 'title': 'DNS Configuration Security', 'cmd': 'scutil --dns', 'severity': 'medium'},
            {'id': 3, 'title': 'VPN Connections', 'cmd': 'scutil --nc list', 'severity': 'medium'},
            {'id': 4, 'title': 'Proxy Settings', 'cmd': 'networksetup -getwebproxy Wi-Fi', 'severity': 'medium'},
            {'id': 5, 'title': 'IPv6 Security', 'cmd': 'networksetup -getinfo Wi-Fi | grep IPv6', 'severity': 'low'},
        ],
        'system_integrity': [
            {'id': 1, 'title': 'System Integrity Protection', 'cmd': 'csrutil status', 'severity': 'critical'},
            {'id': 2, 'title': 'Kernel Extensions', 'cmd': 'kextstat | grep -v com.apple', 'severity': 'high'},
            {'id': 3, 'title': 'Launch Agents/Daemons', 'cmd': 'launchctl list | grep -v com.apple', 'severity': 'high'},
            {'id': 4, 'title': 'Startup Items', 'cmd': 'ls -la /Library/StartupItems/', 'severity': 'medium'},
            {'id': 5, 'title': 'System File Integrity', 'cmd': 'sudo /usr/libexec/repair_packages --verify --standard-pkgs', 'severity': 'high'},
        ],
        'privilege_escalation': [
            {'id': 1, 'title': 'Sudo Configuration', 'cmd': 'sudo -l', 'severity': 'critical'},
            {'id': 2, 'title': 'Admin Users', 'cmd': 'dscl . -read /Groups/admin GroupMembership', 'severity': 'high'},
            {'id': 3, 'title': 'Passwordless Sudo', 'cmd': 'sudo grep NOPASSWD /etc/sudoers', 'severity': 'critical'},
            {'id': 4, 'title': 'SetUID Binaries', 'cmd': 'find /usr -perm -4000 2>/dev/null', 'severity': 'high'},
            {'id': 5, 'title': 'User Shell Access', 'cmd': 'dscl . list /Users UserShell', 'severity': 'medium'},
        ],
    }
    
    all_rules = {'rules': []}
    for category, rule_list in categories.items():
        for rule_info in rule_list:
            rule = {
                'os': 'macos',
                'os_version_min': '12.0',
                'category': f'cybersecurity_{category}',
                'rule_id': f'MACOS_SEC_{category.upper()}_{str(rule_info["id"]).zfill(3)}',
                'title': rule_info['title'],
                'description': f'Security check: {rule_info["title"]}',
                'severity': rule_info['severity'],
                'commands': {'macos': [rule_info['cmd']]},
                'checks': [{'type': 'output_contains', 'command': 0, 'pattern': '.', 'expected': True}]
            }
            all_rules['rules'].append(rule)
    
    with open(rules_dir / 'cybersecurity_comprehensive.json', 'w') as f:
        json.dump(all_rules, f, indent=2)
    
    return len(all_rules['rules'])

def generate_linux_security_rules():
    """Generate comprehensive security rules for Linux"""
    rules_dir = Path('rules/linux')
    rules_dir.mkdir(exist_ok=True, parents=True)
    
    categories = {
        'firewall_security': [
            {'id': 1, 'title': 'UFW Firewall Status', 'cmd': 'ufw status verbose', 'severity': 'critical'},
            {'id': 2, 'title': 'iptables Rules', 'cmd': 'iptables -L -n -v', 'severity': 'critical'},
            {'id': 3, 'title': 'Open Ports', 'cmd': 'ss -tulpn', 'severity': 'critical'},
            {'id': 4, 'title': 'Firewalld Status', 'cmd': 'firewall-cmd --state', 'severity': 'high'},
            {'id': 5, 'title': 'Port Forwarding Rules', 'cmd': 'iptables -t nat -L -n -v', 'severity': 'high'},
        ],
        'selinux_security': [
            {'id': 1, 'title': 'SELinux Status', 'cmd': 'getenforce', 'severity': 'critical'},
            {'id': 2, 'title': 'SELinux Policy', 'cmd': 'sestatus', 'severity': 'high'},
            {'id': 3, 'title': 'SELinux Denials', 'cmd': 'ausearch -m avc -ts recent', 'severity': 'high'},
            {'id': 4, 'title': 'SELinux Boolean Settings', 'cmd': 'getsebool -a', 'severity': 'medium'},
            {'id': 5, 'title': 'SELinux Contexts', 'cmd': 'ls -Z /var/www/html/', 'severity': 'medium'},
        ],
        'vulnerability_detection': [
            {'id': 1, 'title': 'Unattended Upgrades', 'cmd': 'systemctl status unattended-upgrades', 'severity': 'high'},
            {'id': 2, 'title': 'Security Updates Available', 'cmd': 'apt list --upgradable 2>/dev/null | grep -i security', 'severity': 'critical'},
            {'id': 3, 'title': 'CVE Scanner', 'cmd': 'lynis audit system --quick', 'severity': 'critical'},
            {'id': 4, 'title': 'Outdated Packages', 'cmd': 'apt-cache policy | grep -i security', 'severity': 'high'},
            {'id': 5, 'title': 'Kernel Version', 'cmd': 'uname -r && curl -s https://www.kernel.org/ | grep -A2 latest', 'severity': 'medium'},
        ],
        'intrusion_detection': [
            {'id': 1, 'title': 'Failed SSH Attempts', 'cmd': 'grep "Failed password" /var/log/auth.log | tail -50', 'severity': 'critical'},
            {'id': 2, 'title': 'Suspicious Login Times', 'cmd': 'last | grep -v "^reboot"', 'severity': 'high'},
            {'id': 3, 'title': 'Active SSH Sessions', 'cmd': 'who', 'severity': 'high'},
            {'id': 4, 'title': 'Unusual Network Connections', 'cmd': 'netstat -antup | grep ESTABLISHED', 'severity': 'critical'},
            {'id': 5, 'title': 'Modified System Files', 'cmd': 'debsums -c', 'severity': 'critical'},
        ],
        'malware_scanning': [
            {'id': 1, 'title': 'ClamAV Status', 'cmd': 'systemctl status clamav-daemon', 'severity': 'high'},
            {'id': 2, 'title': 'Rootkit Hunter', 'cmd': 'rkhunter --check --skip-keypress --report-warnings-only', 'severity': 'critical'},
            {'id': 3, 'title': 'Chkrootkit Scan', 'cmd': 'chkrootkit', 'severity': 'critical'},
            {'id': 4, 'title': 'Suspicious Cron Jobs', 'cmd': 'find /etc/cron* -type f -exec cat {} \\;', 'severity': 'high'},
            {'id': 5, 'title': 'Hidden Files in /tmp', 'cmd': 'find /tmp -name ".*" -type f', 'severity': 'medium'},
        ],
        'access_control': [
            {'id': 1, 'title': 'Password Policy', 'cmd': 'cat /etc/login.defs | grep PASS', 'severity': 'critical'},
            {'id': 2, 'title': 'PAM Configuration', 'cmd': 'cat /etc/pam.d/common-password', 'severity': 'high'},
            {'id': 3, 'title': 'Sudo Configuration', 'cmd': 'cat /etc/sudoers', 'severity': 'critical'},
            {'id': 4, 'title': 'SSH Key Authentication', 'cmd': 'ls -la /root/.ssh/', 'severity': 'high'},
            {'id': 5, 'title': 'Failed Login Tracking', 'cmd': 'faillog -a', 'severity': 'medium'},
        ],
        'file_integrity': [
            {'id': 1, 'title': 'AIDE Database Check', 'cmd': 'aide --check', 'severity': 'critical'},
            {'id': 2, 'title': 'World Writable Files', 'cmd': 'find / -xdev -type f -perm -0002 -ls 2>/dev/null | head -50', 'severity': 'critical'},
            {'id': 3, 'title': 'SUID/SGID Files', 'cmd': 'find / -type f \\( -perm -4000 -o -perm -2000 \\) -exec ls -l {} \\; 2>/dev/null', 'severity': 'high'},
            {'id': 4, 'title': 'No Owner Files', 'cmd': 'find / -xdev -nouser -o -nogroup 2>/dev/null', 'severity': 'high'},
            {'id': 5, 'title': 'Recently Modified Files', 'cmd': 'find /etc -type f -mtime -7', 'severity': 'medium'},
        ],
        'ssl_tls_security': [
            {'id': 1, 'title': 'Installed Certificates', 'cmd': 'ls -la /etc/ssl/certs/', 'severity': 'medium'},
            {'id': 2, 'title': 'OpenSSL Version', 'cmd': 'openssl version -a', 'severity': 'high'},
            {'id': 3, 'title': 'SSL Certificate Expiry', 'cmd': 'find /etc/ssl/certs -name "*.pem" -exec openssl x509 -noout -enddate -in {} \\;', 'severity': 'high'},
            {'id': 4, 'title': 'Weak Ciphers', 'cmd': 'sslscan localhost:443', 'severity': 'critical'},
            {'id': 5, 'title': 'TLS Configuration', 'cmd': 'cat /etc/ssl/openssl.cnf | grep -A5 MinProtocol', 'severity': 'medium'},
        ],
    }
    
    all_rules = {'rules': []}
    for category, rule_list in categories.items():
        for rule_info in rule_list:
            rule = {
                'os': 'linux',
                'os_version_min': '16.04',
                'category': f'cybersecurity_{category}',
                'rule_id': f'LINUX_SEC_{category.upper()}_{str(rule_info["id"]).zfill(3)}',
                'title': rule_info['title'],
                'description': f'Security check: {rule_info["title"]}',
                'severity': rule_info['severity'],
                'commands': {'linux': [rule_info['cmd']]},
                'checks': [{'type': 'output_contains', 'command': 0, 'pattern': '.', 'expected': True}]
            }
            all_rules['rules'].append(rule)
    
    with open(rules_dir / 'cybersecurity_comprehensive.json', 'w') as f:
        json.dump(all_rules, f, indent=2)
    
    return len(all_rules['rules'])

def generate_windows_security_rules():
    """Generate comprehensive security rules for Windows (Desktop)"""
    rules_dir = Path('rules/windows')
    rules_dir.mkdir(exist_ok=True, parents=True)
    
    categories = {
        'windows_defender': [
            {'id': 1, 'title': 'Real-Time Protection', 'cmd': 'Get-MpPreference | Select-Object DisableRealtimeMonitoring', 'severity': 'critical'},
            {'id': 2, 'title': 'Threat Detection', 'cmd': 'Get-MpThreat', 'severity': 'critical'},
            {'id': 3, 'title': 'Signature Updates', 'cmd': 'Get-MpComputerStatus | Select-Object AntivirusSignatureLastUpdated', 'severity': 'high'},
            {'id': 4, 'title': 'Quick Scan Status', 'cmd': 'Get-MpComputerStatus | Select-Object QuickScanAge', 'severity': 'medium'},
            {'id': 5, 'title': 'Exclusion List', 'cmd': 'Get-MpPreference | Select-Object ExclusionPath', 'severity': 'high'},
        ],
        'firewall_advanced': [
            {'id': 1, 'title': 'Firewall Profile Status', 'cmd': 'Get-NetFirewallProfile | Select-Object Name,Enabled', 'severity': 'critical'},
            {'id': 2, 'title': 'Inbound Rules', 'cmd': 'Get-NetFirewallRule -Direction Inbound -Enabled True | Select-Object DisplayName,Action', 'severity': 'high'},
            {'id': 3, 'title': 'Open Ports', 'cmd': 'Get-NetTCPConnection -State Listen | Select-Object LocalAddress,LocalPort,OwningProcess', 'severity': 'critical'},
            {'id': 4, 'title': 'Firewall Logs', 'cmd': 'Get-Content C:\\Windows\\System32\\LogFiles\\Firewall\\pfirewall.log -Tail 50', 'severity': 'medium'},
            {'id': 5, 'title': 'Block Rules Count', 'cmd': 'Get-NetFirewallRule -Action Block | Measure-Object', 'severity': 'low'},
        ],
        'vulnerability_assessment': [
            {'id': 1, 'title': 'Missing Security Updates', 'cmd': 'Get-HotFix | Where-Object {$_.InstalledOn -gt (Get-Date).AddDays(-30)}', 'severity': 'critical'},
            {'id': 2, 'title': 'Windows Update Status', 'cmd': 'Get-WindowsUpdateLog', 'severity': 'high'},
            {'id': 3, 'title': 'SMBv1 Protocol Status', 'cmd': 'Get-WindowsOptionalFeature -Online -FeatureName SMB1Protocol', 'severity': 'critical'},
            {'id': 4, 'title': 'PowerShell Version', 'cmd': '$PSVersionTable.PSVersion', 'severity': 'medium'},
            {'id': 5, 'title': 'Outdated Software', 'cmd': 'Get-ItemProperty HKLM:\\Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\* | Select-Object DisplayName,DisplayVersion', 'severity': 'high'},
        ],
        'user_account_security': [
            {'id': 1, 'title': 'Local Administrator Accounts', 'cmd': 'Get-LocalUser | Where-Object {$_.Enabled -eq $True}', 'severity': 'critical'},
            {'id': 2, 'title': 'Password Never Expires', 'cmd': 'Get-LocalUser | Where-Object {$_.PasswordNeverExpires -eq $True}', 'severity': 'high'},
            {'id': 3, 'title': 'Account Lockout Policy', 'cmd': 'net accounts', 'severity': 'high'},
            {'id': 4, 'title': 'Guest Account Status', 'cmd': 'Get-LocalUser -Name Guest | Select-Object Enabled', 'severity': 'high'},
            {'id': 5, 'title': 'User Groups', 'cmd': 'Get-LocalGroup | Select-Object Name', 'severity': 'medium'},
        ],
        'audit_logging': [
            {'id': 1, 'title': 'Security Event Log', 'cmd': 'Get-EventLog -LogName Security -Newest 100 -EntryType FailureAudit', 'severity': 'critical'},
            {'id': 2, 'title': 'Failed Logon Attempts', 'cmd': 'Get-EventLog -LogName Security -InstanceId 4625 -Newest 50', 'severity': 'critical'},
            {'id': 3, 'title': 'Account Lockouts', 'cmd': 'Get-EventLog -LogName Security -InstanceId 4740 -Newest 50', 'severity': 'high'},
            {'id': 4, 'title': 'Privilege Escalation', 'cmd': 'Get-EventLog -LogName Security -InstanceId 4672 -Newest 50', 'severity': 'high'},
            {'id': 5, 'title': 'Audit Policy Settings', 'cmd': 'auditpol /get /category:*', 'severity': 'medium'},
        ],
        'encryption_security': [
            {'id': 1, 'title': 'BitLocker Status', 'cmd': 'Get-BitLockerVolume', 'severity': 'critical'},
            {'id': 2, 'title': 'EFS Encrypted Files', 'cmd': 'cipher /u /n', 'severity': 'medium'},
            {'id': 3, 'title': 'SSL/TLS Protocols', 'cmd': 'Get-TlsCipherSuite | Select-Object Name', 'severity': 'high'},
            {'id': 4, 'title': 'Certificate Store', 'cmd': 'Get-ChildItem Cert:\\LocalMachine\\My', 'severity': 'medium'},
            {'id': 5, 'title': 'Expired Certificates', 'cmd': 'Get-ChildItem Cert:\\LocalMachine\\My | Where-Object {$_.NotAfter -lt (Get-Date)}', 'severity': 'high'},
        ],
        'privilege_management': [
            {'id': 1, 'title': 'Local Administrators', 'cmd': 'Get-LocalGroupMember -Group "Administrators"', 'severity': 'critical'},
            {'id': 2, 'title': 'User Rights Assignment', 'cmd': 'secedit /export /cfg C:\\temp\\secedit.txt && type C:\\temp\\secedit.txt', 'severity': 'high'},
            {'id': 3, 'title': 'Scheduled Tasks Running as SYSTEM', 'cmd': 'Get-ScheduledTask | Where-Object {$_.Principal.UserId -eq "SYSTEM"}', 'severity': 'high'},
            {'id': 4, 'title': 'Services Running as Admin', 'cmd': 'Get-WmiObject Win32_Service | Where-Object {$_.StartName -like "*Admin*"}', 'severity': 'critical'},
            {'id': 5, 'title': 'UAC Settings', 'cmd': 'Get-ItemProperty HKLM:\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Policies\\System -Name EnableLUA', 'severity': 'critical'},
        ],
        'network_security': [
            {'id': 1, 'title': 'Active Connections', 'cmd': 'Get-NetTCPConnection -State Established', 'severity': 'high'},
            {'id': 2, 'title': 'Network Profiles', 'cmd': 'Get-NetConnectionProfile', 'severity': 'medium'},
            {'id': 3, 'title': 'WiFi Security', 'cmd': 'netsh wlan show profiles', 'severity': 'high'},
            {'id': 4, 'title': 'Network Shares', 'cmd': 'Get-SmbShare | Select-Object Name,Path,Description', 'severity': 'high'},
            {'id': 5, 'title': 'Remote Desktop Status', 'cmd': 'Get-ItemProperty "HKLM:\\System\\CurrentControlSet\\Control\\Terminal Server" -Name fDenyTSConnections', 'severity': 'critical'},
        ],
    }
    
    all_rules = {'rules': []}
    for category, rule_list in categories.items():
        for rule_info in rule_list:
            rule = {
                'os': 'windows',
                'os_version_min': '10',
                'category': f'cybersecurity_{category}',
                'rule_id': f'WIN_SEC_{category.upper()}_{str(rule_info["id"]).zfill(3)}',
                'title': rule_info['title'],
                'description': f'Security check: {rule_info["title"]}',
                'severity': rule_info['severity'],
                'commands': {'powershell': [rule_info['cmd']]},
                'checks': [{'type': 'output_contains', 'command': 0, 'pattern': '.', 'expected': True}]
            }
            all_rules['rules'].append(rule)
    
    with open(rules_dir / 'cybersecurity_comprehensive.json', 'w') as f:
        json.dump(all_rules, f, indent=2)
    
    return len(all_rules['rules'])

def generate_windows_server_security_rules():
    """Generate comprehensive security rules for Windows Server"""
    rules_dir = Path('rules/windows_server')
    rules_dir.mkdir(exist_ok=True, parents=True)
    
    categories = {
        'windows_defender': [
            {'id': 1, 'title': 'Real-Time Protection', 'cmd': 'Get-MpPreference | Select-Object DisableRealtimeMonitoring', 'severity': 'critical'},
            {'id': 2, 'title': 'Threat Detection', 'cmd': 'Get-MpThreat', 'severity': 'critical'},
            {'id': 3, 'title': 'Signature Updates', 'cmd': 'Get-MpComputerStatus | Select-Object AntivirusSignatureLastUpdated', 'severity': 'high'},
            {'id': 4, 'title': 'Quick Scan Status', 'cmd': 'Get-MpComputerStatus | Select-Object QuickScanAge', 'severity': 'medium'},
            {'id': 5, 'title': 'Exclusion List', 'cmd': 'Get-MpPreference | Select-Object ExclusionPath', 'severity': 'high'},
        ],
        'firewall_advanced': [
            {'id': 1, 'title': 'Firewall Profile Status', 'cmd': 'Get-NetFirewallProfile | Select-Object Name,Enabled', 'severity': 'critical'},
            {'id': 2, 'title': 'Inbound Rules', 'cmd': 'Get-NetFirewallRule -Direction Inbound -Enabled True | Select-Object DisplayName,Action', 'severity': 'high'},
            {'id': 3, 'title': 'Open Ports', 'cmd': 'Get-NetTCPConnection -State Listen | Select-Object LocalAddress,LocalPort,OwningProcess', 'severity': 'critical'},
            {'id': 4, 'title': 'Firewall Logs', 'cmd': 'Get-Content C:\\Windows\\System32\\LogFiles\\Firewall\\pfirewall.log -Tail 50', 'severity': 'medium'},
            {'id': 5, 'title': 'Block Rules Count', 'cmd': 'Get-NetFirewallRule -Action Block | Measure-Object', 'severity': 'low'},
        ],
        'vulnerability_assessment': [
            {'id': 1, 'title': 'Missing Security Updates', 'cmd': 'Get-HotFix | Where-Object {$_.InstalledOn -gt (Get-Date).AddDays(-30)}', 'severity': 'critical'},
            {'id': 2, 'title': 'Windows Update Status', 'cmd': 'Get-WindowsUpdateLog', 'severity': 'high'},
            {'id': 3, 'title': 'SMBv1 Protocol Status', 'cmd': 'Get-WindowsOptionalFeature -Online -FeatureName SMB1Protocol', 'severity': 'critical'},
            {'id': 4, 'title': 'PowerShell Version', 'cmd': '$PSVersionTable.PSVersion', 'severity': 'medium'},
            {'id': 5, 'title': 'Outdated Software', 'cmd': 'Get-ItemProperty HKLM:\\Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\* | Select-Object DisplayName,DisplayVersion', 'severity': 'high'},
        ],
        'active_directory_security': [
            {'id': 1, 'title': 'Domain Admin Accounts', 'cmd': 'Get-ADGroupMember "Domain Admins"', 'severity': 'critical'},
            {'id': 2, 'title': 'Password Policy', 'cmd': 'Get-ADDefaultDomainPasswordPolicy', 'severity': 'critical'},
            {'id': 3, 'title': 'Locked Accounts', 'cmd': 'Search-ADAccount -LockedOut', 'severity': 'high'},
            {'id': 4, 'title': 'Expired Passwords', 'cmd': 'Search-ADAccount -PasswordExpired', 'severity': 'high'},
            {'id': 5, 'title': 'Privileged Groups', 'cmd': 'Get-ADGroup -Filter {AdminCount -eq 1} | Select-Object Name', 'severity': 'high'},
        ],
        'audit_logging': [
            {'id': 1, 'title': 'Security Event Log', 'cmd': 'Get-EventLog -LogName Security -Newest 100 -EntryType FailureAudit', 'severity': 'critical'},
            {'id': 2, 'title': 'Failed Logon Attempts', 'cmd': 'Get-EventLog -LogName Security -InstanceId 4625 -Newest 50', 'severity': 'critical'},
            {'id': 3, 'title': 'Account Lockouts', 'cmd': 'Get-EventLog -LogName Security -InstanceId 4740 -Newest 50', 'severity': 'high'},
            {'id': 4, 'title': 'Privilege Escalation', 'cmd': 'Get-EventLog -LogName Security -InstanceId 4672 -Newest 50', 'severity': 'high'},
            {'id': 5, 'title': 'Audit Policy Settings', 'cmd': 'auditpol /get /category:*', 'severity': 'medium'},
        ],
        'encryption_security': [
            {'id': 1, 'title': 'BitLocker Status', 'cmd': 'Get-BitLockerVolume', 'severity': 'critical'},
            {'id': 2, 'title': 'EFS Encrypted Files', 'cmd': 'cipher /u /n', 'severity': 'medium'},
            {'id': 3, 'title': 'SSL/TLS Protocols', 'cmd': 'Get-TlsCipherSuite | Select-Object Name', 'severity': 'high'},
            {'id': 4, 'title': 'Certificate Store', 'cmd': 'Get-ChildItem Cert:\\LocalMachine\\My', 'severity': 'medium'},
            {'id': 5, 'title': 'Expired Certificates', 'cmd': 'Get-ChildItem Cert:\\LocalMachine\\My | Where-Object {$_.NotAfter -lt (Get-Date)}', 'severity': 'high'},
        ],
        'privilege_management': [
            {'id': 1, 'title': 'Local Administrators', 'cmd': 'Get-LocalGroupMember -Group "Administrators"', 'severity': 'critical'},
            {'id': 2, 'title': 'User Rights Assignment', 'cmd': 'secedit /export /cfg C:\\temp\\secedit.txt && type C:\\temp\\secedit.txt', 'severity': 'high'},
            {'id': 3, 'title': 'Scheduled Tasks Running as SYSTEM', 'cmd': 'Get-ScheduledTask | Where-Object {$_.Principal.UserId -eq "SYSTEM"}', 'severity': 'high'},
            {'id': 4, 'title': 'Services Running as Admin', 'cmd': 'Get-WmiObject Win32_Service | Where-Object {$_.StartName -like "*Admin*"}', 'severity': 'critical'},
            {'id': 5, 'title': 'UAC Settings', 'cmd': 'Get-ItemProperty HKLM:\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Policies\\System -Name EnableLUA', 'severity': 'critical'},
        ],
        'network_security': [
            {'id': 1, 'title': 'Active Connections', 'cmd': 'Get-NetTCPConnection -State Established', 'severity': 'high'},
            {'id': 2, 'title': 'DNS Security', 'cmd': 'Get-DnsServerZone', 'severity': 'medium'},
            {'id': 3, 'title': 'IPSec Policies', 'cmd': 'Get-NetIPsecRule', 'severity': 'high'},
            {'id': 4, 'title': 'Network Shares', 'cmd': 'Get-SmbShare | Select-Object Name,Path,Description', 'severity': 'high'},
            {'id': 5, 'title': 'Remote Desktop Status', 'cmd': 'Get-ItemProperty "HKLM:\\System\\CurrentControlSet\\Control\\Terminal Server" -Name fDenyTSConnections', 'severity': 'critical'},
        ],
    }
    
    all_rules = {'rules': []}
    for category, rule_list in categories.items():
        for rule_info in rule_list:
            rule = {
                'os': 'windows_server',
                'os_version_min': '2019',
                'category': f'cybersecurity_{category}',
                'rule_id': f'WINSRV_SEC_{category.upper()}_{str(rule_info["id"]).zfill(3)}',
                'title': rule_info['title'],
                'description': f'Security check: {rule_info["title"]}',
                'severity': rule_info['severity'],
                'commands': {'powershell': [rule_info['cmd']]},
                'checks': [{'type': 'output_contains', 'command': 0, 'pattern': '.', 'expected': True}]
            }
            all_rules['rules'].append(rule)
    
    with open(rules_dir / 'cybersecurity_comprehensive.json', 'w') as f:
        json.dump(all_rules, f, indent=2)
    
    return len(all_rules['rules'])

def generate_android_security_rules():
    """Generate comprehensive security rules for Android"""
    rules_dir = Path('rules/android')
    rules_dir.mkdir(exist_ok=True, parents=True)
    
    rules = {'rules': []}
    
    # Android security categories
    security_checks = [
        ('Device Encryption Status', 'getprop ro.crypto.state', 'critical'),
        ('Screen Lock Security', 'dumpsys trust', 'critical'),
        ('Google Play Protect', 'dumpsys package com.google.android.gms | grep -A5 "Play Protect"', 'high'),
        ('Unknown Sources', 'settings get secure install_non_market_apps', 'critical'),
        ('USB Debugging Status', 'getprop persist.sys.usb.config', 'high'),
        ('Root Detection', 'which su', 'critical'),
        ('SELinux Status', 'getenforce', 'critical'),
        ('Installed App Permissions', 'dumpsys package | grep "android.permission.DANGEROUS"', 'high'),
        ('Device Admin Apps', 'dumpsys device_policy', 'high'),
        ('VPN Status', 'dumpsys connectivity | grep VPN', 'medium'),
        ('WiFi Security', 'dumpsys wifi | grep -A5 security', 'high'),
        ('Bluetooth Security', 'dumpsys bluetooth_manager', 'medium'),
        ('App Verification', 'settings get global package_verifier_enable', 'high'),
        ('Security Patch Level', 'getprop ro.build.version.security_patch', 'critical'),
        ('Biometric Authentication', 'dumpsys fingerprint', 'medium'),
        ('Malicious Apps Check', 'pm list packages -3', 'high'),
        ('Certificate Pinning', 'dumpsys package | grep "android:debuggable"', 'high'),
        ('Factory Reset Protection', 'getprop ro.frp.pst', 'medium'),
        ('Knox Security (Samsung)', 'getprop ro.boot.warranty_bit', 'medium'),
        ('Device Integrity', 'getprop ro.boot.verifiedbootstate', 'critical'),
    ]
    
    for idx, (title, cmd, severity) in enumerate(security_checks, 1):
        rule = {
            'os': 'android',
            'os_version_min': '10',
            'category': 'cybersecurity_mobile',
            'rule_id': f'ANDROID_SEC_{str(idx).zfill(3)}',
            'title': title,
            'description': f'Mobile security check: {title}',
            'severity': severity,
            'commands': {'adb': [cmd]},
            'checks': [{'type': 'output_contains', 'command': 0, 'pattern': '.', 'expected': True}]
        }
        rules['rules'].append(rule)
    
    with open(rules_dir / 'cybersecurity_mobile.json', 'w') as f:
        json.dump(rules, f, indent=2)
    
    return len(rules['rules'])

def generate_ios_security_rules():
    """Generate comprehensive security rules for iOS"""
    rules_dir = Path('rules/ios')
    rules_dir.mkdir(exist_ok=True, parents=True)
    
    rules = {'rules': []}
    
    # iOS security categories
    security_checks = [
        ('Data Protection Status', '/security/data_protection', 'critical'),
        ('Passcode Enabled', '/security/passcode_enabled', 'critical'),
        ('Touch ID/Face ID Status', '/security/biometric_enabled', 'high'),
        ('Find My iPhone', '/security/find_my_enabled', 'high'),
        ('iCloud Keychain', '/security/keychain_sync', 'high'),
        ('Two-Factor Authentication', '/security/2fa_enabled', 'critical'),
        ('Jailbreak Detection', '/security/jailbreak_status', 'critical'),
        ('iOS Version Current', '/security/ios_version_check', 'critical'),
        ('App Store Trust', '/security/enterprise_apps', 'high'),
        ('VPN Configuration', '/security/vpn_profiles', 'medium'),
        ('Certificate Trust', '/security/trusted_certificates', 'high'),
        ('Bluetooth Security', '/security/bluetooth_status', 'medium'),
        ('WiFi Security Protocol', '/security/wifi_encryption', 'high'),
        ('Location Services Privacy', '/security/location_permissions', 'medium'),
        ('App Permissions Review', '/security/app_permissions', 'high'),
        ('Backup Encryption', '/security/backup_encrypted', 'critical'),
        ('Automatic Updates', '/security/auto_updates_enabled', 'high'),
        ('Screen Time Restrictions', '/security/screen_time_passcode', 'medium'),
        ('Safari Security Settings', '/security/safari_settings', 'medium'),
        ('Stolen Device Protection', '/security/stolen_device_protection', 'critical'),
    ]
    
    for idx, (title, endpoint, severity) in enumerate(security_checks, 1):
        rule = {
            'os': 'ios',
            'os_version_min': '14',
            'category': 'cybersecurity_mobile',
            'rule_id': f'IOS_SEC_{str(idx).zfill(3)}',
            'title': title,
            'description': f'iOS security check: {title}',
            'severity': severity,
            'commands': {'http_api': [f'GET {endpoint}']},
            'checks': [{'type': 'json_key_exists', 'response_key': 'status', 'expected': True}]
        }
        rules['rules'].append(rule)
    
    with open(rules_dir / 'cybersecurity_mobile.json', 'w') as f:
        json.dump(rules, f, indent=2)
    
    return len(rules['rules'])

def main():
    """Generate all cybersecurity diagnostic rules"""
    print('='*70)
    print('CYBERSECURITY DIAGNOSTICS - COMPREHENSIVE RULE GENERATOR')
    print('='*70)
    print()
    
    print('Generating macOS cybersecurity rules...')
    macos_count = generate_macos_security_rules()
    print(f'✓ Created {macos_count} macOS security rules\n')
    
    print('Generating Linux cybersecurity rules...')
    linux_count = generate_linux_security_rules()
    print(f'✓ Created {linux_count} Linux security rules\n')
    
    print('Generating Windows cybersecurity rules...')
    windows_count = generate_windows_security_rules()
    print(f'✓ Created {windows_count} Windows security rules\n')
    
    print('Generating Windows Server cybersecurity rules...')
    windows_server_count = generate_windows_server_security_rules()
    print(f'✓ Created {windows_server_count} Windows Server security rules\n')
    
    print('Generating Android cybersecurity rules...')
    android_count = generate_android_security_rules()
    print(f'✓ Created {android_count} Android security rules\n')
    
    print('Generating iOS cybersecurity rules...')
    ios_count = generate_ios_security_rules()
    print(f'✓ Created {ios_count} iOS security rules\n')
    
    total = macos_count + linux_count + windows_count + windows_server_count + android_count + ios_count
    
    print('='*70)
    print('CYBERSECURITY RULES GENERATION COMPLETE')
    print('='*70)
    print(f'macOS:           {macos_count:>3} security rules')
    print(f'Linux:           {linux_count:>3} security rules')
    print(f'Windows:         {windows_count:>3} security rules')
    print(f'Windows Server:  {windows_server_count:>3} security rules')
    print(f'Android:         {android_count:>3} security rules')
    print(f'iOS:             {ios_count:>3} security rules')
    print('-'*70)
    print(f'TOTAL:           {total:>3} cybersecurity rules')
    print('='*70)
    print()
    print('Security Categories Added:')
    print('  • Firewall & Network Security')
    print('  • Malware & Intrusion Detection')
    print('  • Vulnerability Scanning')
    print('  • Encryption & Data Protection')
    print('  • Access Control & Authentication')
    print('  • System Integrity Monitoring')
    print('  • Privilege Escalation Detection')
    print('  • SSL/TLS Security')
    print('  • Audit Logging & Compliance')
    print('  • Mobile Device Security')
    print('='*70)

if __name__ == '__main__':
    main()
