"""
Multi-OS Diagnostic Engine
Handles loading and executing diagnostic rules for Windows, macOS, Linux, Android, and iOS
"""

import json
import os
import subprocess
import re
from typing import Dict, List, Optional, Any
from pathlib import Path
from .platform_detection import detect_platform, get_os_version

class DiagnosticRule:
    """Represents a single diagnostic rule for an OS"""
    
    def __init__(self, rule_data: Dict[str, Any]):
        self.os = rule_data.get('os')
        self.os_version_min = rule_data.get('os_version_min')
        self.category = rule_data.get('category')
        self.rule_id = rule_data.get('rule_id')
        self.title = rule_data.get('title')
        self.description = rule_data.get('description')
        self.severity = rule_data.get('severity', 'medium')
        self.commands = rule_data.get('commands', {})
        self.checks = rule_data.get('checks', [])
        self.raw_data = rule_data
    
    def to_dict(self) -> Dict[str, Any]:
        return self.raw_data


class MultiOSDiagnosticEngine:
    """Main diagnostic engine for cross-platform diagnostics"""
    
    def __init__(self, rules_path: str = None):
        """Initialize the diagnostic engine with rules directory"""
        if rules_path is None:
            # Get rules path relative to this module
            current_dir = Path(__file__).parent
            rules_path = current_dir.parent.parent.parent / 'rules'
        
        self.rules_path = Path(rules_path)
        self.platform = None
        self.platform_version = None
        self.loaded_rules = {}
        self._load_all_rules()
    
    def _load_all_rules(self) -> None:
        """Load all diagnostic rules from the rules directory"""
        if not self.rules_path.exists():
            print(f"Rules path does not exist: {self.rules_path}")
            return
        
        # Load rules by platform subdirectory
        for platform_dir in self.rules_path.iterdir():
            if platform_dir.is_dir() and not platform_dir.name.startswith('__'):
                platform_name = platform_dir.name
                self.loaded_rules[platform_name] = []
                
                # Load all JSON files in this platform directory
                for rule_file in platform_dir.glob('*.json'):
                    try:
                        with open(rule_file, 'r') as f:
                            rule_data = json.load(f)
                            
                            # Handle both formats: single rule or array of rules
                            if 'rules' in rule_data and isinstance(rule_data['rules'], list):
                                # New format: array of rules
                                for rule_dict in rule_data['rules']:
                                    rule = DiagnosticRule(rule_dict)
                                    self.loaded_rules[platform_name].append(rule)
                            else:
                                # Old format: single rule
                                rule = DiagnosticRule(rule_data)
                                self.loaded_rules[platform_name].append(rule)
                    except Exception as e:
                        print(f"Error loading rule {rule_file}: {e}")
    
    def detect_platform_and_version(self) -> tuple:
        """Detect the current platform and version"""
        self.platform = detect_platform()
        self.platform_version = get_os_version()
        return self.platform, self.platform_version
    
    def get_applicable_rules(self, platform: str = None, category: str = None) -> List[DiagnosticRule]:
        """Get applicable diagnostic rules for the platform"""
        if platform is None:
            platform = self.platform
        
        if platform not in self.loaded_rules:
            return []
        
        rules = self.loaded_rules[platform]
        
        # Filter by category if specified
        if category:
            rules = [r for r in rules if r.category == category]
        
        return rules
    
    def run_command(self, command: str, shell: str = 'bash') -> tuple:
        """Execute a command and return output and status"""
        try:
            if shell == 'powershell':
                result = subprocess.run(
                    ['powershell', '-Command', command],
                    capture_output=True,
                    text=True,
                    timeout=30
                )
            elif shell == 'adb':
                result = subprocess.run(
                    ['adb'] + command.split(),
                    capture_output=True,
                    text=True,
                    timeout=30
                )
            else:
                result = subprocess.run(
                    command,
                    shell=True,
                    capture_output=True,
                    text=True,
                    timeout=30
                )
            
            return result.stdout, result.returncode
        except subprocess.TimeoutExpired:
            return "", -1
        except Exception as e:
            return str(e), -1
    
    def check_pattern(self, output: str, pattern: str, check_type: str = 'output_contains') -> bool:
        """Validate output against a pattern"""
        if check_type == 'output_contains':
            return pattern.lower() in output.lower()
        
        elif check_type == 'output_pattern':
            try:
                return re.search(pattern, output) is not None
            except:
                return False
        
        elif check_type == 'json_key_exists':
            try:
                data = json.loads(output)
                return pattern in data
            except:
                return False
        
        return False
    
    def execute_rule(self, rule: DiagnosticRule, platform: str = None) -> Dict[str, Any]:
        """Execute a single diagnostic rule and return results"""
        if platform is None:
            platform = self.platform
        
        result = {
            'rule_id': rule.rule_id,
            'title': rule.title,
            'category': rule.category,
            'severity': rule.severity,
            'status': 'unknown',
            'passed': False,
            'output': {},
            'errors': []
        }
        
        try:
            # Get commands for this platform
            commands = rule.commands.get(platform, rule.commands.get('linux', []))
            if isinstance(commands, str):
                commands = [commands]
            
            if not commands:
                result['status'] = 'skipped'
                result['errors'].append(f'No commands defined for {platform}')
                return result
            
            # Execute each command
            command_outputs = []
            for cmd in commands:
                output, return_code = self.run_command(cmd)
                command_outputs.append(output)
                result['output'][f'command_{len(command_outputs)-1}'] = {
                    'command': cmd,
                    'output': output[:1000],  # Truncate to first 1000 chars
                    'return_code': return_code
                }
            
            # Run checks
            checks_passed = 0
            for check in rule.checks:
                check_type = check.get('type', 'output_contains')
                command_idx = check.get('command', 0)
                pattern = check.get('pattern', '')
                expected = check.get('expected', True)
                
                if command_idx < len(command_outputs):
                    output = command_outputs[command_idx]
                    passed = self.check_pattern(output, pattern, check_type)
                    
                    if passed == expected:
                        checks_passed += 1
                    else:
                        result['errors'].append(
                            f"Check {check_type} failed for pattern '{pattern}'"
                        )
            
            # Determine overall status
            if len(rule.checks) == 0:
                result['status'] = 'executed'
                result['passed'] = True
            else:
                result['passed'] = checks_passed == len(rule.checks)
                result['status'] = 'passed' if result['passed'] else 'failed'
        
        except Exception as e:
            result['status'] = 'error'
            result['errors'].append(str(e))
        
        return result
    
    def run_diagnostics(self, platform: str = None, category: str = None) -> Dict[str, Any]:
        """Run all applicable diagnostics for the platform"""
        if platform is None:
            self.detect_platform_and_version()
            platform = self.platform
        
        diagnostic_results = {
            'platform': platform,
            'version': self.platform_version,
            'timestamp': None,
            'categories': {},
            'summary': {
                'total_rules': 0,
                'passed': 0,
                'failed': 0,
                'skipped': 0,
                'overall_score': 0.0
            }
        }
        
        import datetime
        diagnostic_results['timestamp'] = datetime.datetime.utcnow().isoformat()
        
        # Get applicable rules
        rules = self.get_applicable_rules(platform, category)
        
        for rule in rules:
            # Execute rule
            result = self.execute_rule(rule, platform)
            
            # Organize by category
            if rule.category not in diagnostic_results['categories']:
                diagnostic_results['categories'][rule.category] = []
            
            diagnostic_results['categories'][rule.category].append(result)
            
            # Update summary
            diagnostic_results['summary']['total_rules'] += 1
            if result['status'] == 'passed' or result['passed']:
                diagnostic_results['summary']['passed'] += 1
            elif result['status'] == 'failed':
                diagnostic_results['summary']['failed'] += 1
            elif result['status'] == 'skipped':
                diagnostic_results['summary']['skipped'] += 1
        
        # Calculate overall score
        if diagnostic_results['summary']['total_rules'] > 0:
            score = (diagnostic_results['summary']['passed'] / 
                    diagnostic_results['summary']['total_rules']) * 100
            diagnostic_results['summary']['overall_score'] = round(score, 2)
        
        return diagnostic_results
    
    def get_available_categories(self, platform: str = None) -> List[str]:
        """Get all available diagnostic categories for a platform"""
        if platform is None:
            platform = self.platform
        
        categories = set()
        rules = self.get_applicable_rules(platform)
        for rule in rules:
            categories.add(rule.category)
        
        return sorted(list(categories))
    
    def get_rule_count_by_platform(self) -> Dict[str, int]:
        """Get count of rules for each platform"""
        return {
            platform: len(rules)
            for platform, rules in self.loaded_rules.items()
        }


# Singleton instance
_engine_instance = None

def get_diagnostic_engine() -> MultiOSDiagnosticEngine:
    """Get or create the diagnostic engine singleton"""
    global _engine_instance
    if _engine_instance is None:
        _engine_instance = MultiOSDiagnosticEngine()
    return _engine_instance
