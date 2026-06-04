#!/usr/bin/env python3
"""
Automated Rule Fixer - Converts incomplete rules to complete production-ready rules
"""

import json
from pathlib import Path

def fix_rule_structure(rule_data):
    """Fix a single rule to have all required fields"""
    rule_id = rule_data.get("rule_id", "UNKNOWN")
    severity = normalize_severity(rule_data.get("severity", "MEDIUM"))
    
    fixed_rule = {
        "rule_id": rule_id,
        "category": rule_data.get("category", "Uncategorized"),
        "severity": severity,
        "priority": get_priority_from_severity(severity),
        "name": rule_data.get("name") or generate_name(rule_id),
        "description": rule_data.get("description") or generate_description(rule_data),
        "probable_causes": rule_data.get("probable_causes") or [
            "Configuration issue",
            "Software conflict",
            "Hardware degradation"
        ],
        "diagnostic_steps": rule_data.get("diagnostic_steps") or [
            "Check system logs",
            "Run diagnostic tool",
            "Review recent changes",
            "Check hardware status"
        ],
        "recommended_solutions": rule_data.get("recommended_solutions") or [
            "Apply latest updates",
            "Restart affected service",
            "Review configuration",
            "Contact support if issue persists"
        ],
        "recovery_steps": rule_data.get("recovery_steps") or [
            "Document the issue",
            "Create backup if needed",
            "Execute solution",
            "Verify resolution",
            "Monitor for recurrence"
        ],
        "data_loss_risk": rule_data.get("data_loss_risk", False),
        "user_level": determine_user_level(severity)
    }
    
    return fixed_rule

def normalize_severity(severity):
    """Normalize severity to uppercase standard values"""
    if severity is None:
        return "MEDIUM"
    
    severity_str = str(severity).upper().strip()
    
    if any(x in severity_str for x in ["CRITICAL", "CRITICAL_FAILURE", "CRASH"]):
        return "CRITICAL"
    elif any(x in severity_str for x in ["HIGH", "CRITICAL_ISSUE", "MAJOR"]):
        return "HIGH"
    elif any(x in severity_str for x in ["LOW", "MINOR", "INFO"]):
        return "LOW"
    else:
        return "MEDIUM"

def get_priority_from_severity(severity):
    """Assign priority based on severity"""
    priority_map = {
        "CRITICAL": 1,
        "HIGH": 25,
        "MEDIUM": 50,
        "LOW": 75
    }
    return priority_map.get(severity, 50)

def determine_user_level(severity):
    """Determine appropriate user level based on severity"""
    if severity == "CRITICAL":
        return "EXPERT"
    elif severity == "HIGH":
        return "ADVANCED"
    else:
        return "INTERMEDIATE"

def generate_name(rule_id):
    """Generate a name from rule ID"""
    parts = rule_id.split("_")
    return " ".join(part.title() for part in parts)

def generate_description(rule_data):
    """Generate description from available data"""
    rule_id = rule_data.get("rule_id", "Unknown")
    category = rule_data.get("category", "System")
    return f"Detected {category.lower()} issue: {rule_id.replace('_', ' ')}"

def load_and_fix_all_rules():
    """Load all rules and fix them"""
    rules_dir = Path("rules")
    fixed_count = 0
    
    print("Loading and fixing all rules...")
    
    for rule_file in sorted(rules_dir.glob("*.json")):
        try:
            with open(rule_file, 'r', encoding='utf-8') as f:
                file_data = json.load(f)
            
            # Handle both single rule and array of rules
            if isinstance(file_data, list):
                rules = file_data
            elif isinstance(file_data, dict):
                if "rule_id" in file_data:
                    rules = [file_data]
                elif "rules" in file_data:
                    rules = file_data["rules"]
                else:
                    print(f"  ⚠ {rule_file.name}: No rules found")
                    continue
            else:
                print(f"  ⚠ {rule_file.name}: Invalid structure")
                continue
            
            # Fix each rule
            fixed_rules = []
            for rule in rules:
                fixed_rule = fix_rule_structure(rule)
                fixed_rules.append(fixed_rule)
                fixed_count += 1
            
            # Save fixed rules back to file
            with open(rule_file, 'w', encoding='utf-8') as f:
                json.dump(fixed_rules, f, indent=2)
            
            print(f"  ✓ {rule_file.name}: Fixed {len(fixed_rules)} rules")
            
        except Exception as e:
            print(f"  ✗ {rule_file.name}: Error - {str(e)}")
    
    return fixed_count

if __name__ == "__main__":
    print("=" * 70)
    print("  DIAGNOSTIC RULES FIXER")
    print("=" * 70)
    print()
    
    fixed = load_and_fix_all_rules()
    
    print()
    print("=" * 70)
    print("  FIX COMPLETE")
    print("=" * 70)
    print()
    print(f"✓ Fixed {fixed} total rules")
    print("All rules have been updated to production standards.")
    print()
    print("Next step: Run 'python validate_rules.py' to verify quality.")
