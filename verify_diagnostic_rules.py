"""
Verify all diagnostic rules are valid JSON and loadable
"""

import json
import os
from pathlib import Path

RULES_DIR = "rules"
RESULTS = {
    "total_files": 0,
    "valid_files": 0,
    "total_rules": 0,
    "files": {}
}

print("="*70)
print("DIAGNOSTIC RULES VALIDATION")
print("="*70)

# Check if rules directory exists
if not os.path.exists(RULES_DIR):
    print(f"❌ Rules directory not found: {RULES_DIR}")
    exit(1)

# List all JSON files in rules directory
json_files = sorted(Path(RULES_DIR).glob("*.json"))
RESULTS["total_files"] = len(json_files)

for json_file in json_files:
    filename = json_file.name
    print(f"\n📋 {filename}")
    
    try:
        with open(json_file, 'r') as f:
            rules = json.load(f)
        
        if isinstance(rules, list):
            rule_count = len(rules)
            RESULTS["total_rules"] += rule_count
            RESULTS["files"][filename] = {
                "status": "✓ VALID",
                "rule_count": rule_count,
                "rules": [r.get("rule_id", "UNKNOWN") for r in rules]
            }
            RESULTS["valid_files"] += 1
            print(f"   ✓ Valid JSON with {rule_count} rules")
            for rule in rules:
                rule_id = rule.get("rule_id", "UNKNOWN")
                severity = rule.get("severity", "UNKNOWN")
                print(f"      • {rule_id} [{severity}]")
        else:
            print(f"   ❌ Not a list of rules")
            RESULTS["files"][filename] = {"status": "❌ INVALID"}
            
    except json.JSONDecodeError as e:
        print(f"   ❌ Invalid JSON: {str(e)}")
        RESULTS["files"][filename] = {"status": "❌ JSON ERROR"}
    except Exception as e:
        print(f"   ❌ Error: {str(e)}")
        RESULTS["files"][filename] = {"status": "❌ ERROR"}

print("\n" + "="*70)
print("SUMMARY")
print("="*70)
print(f"Total Files: {RESULTS['total_files']}")
print(f"Valid Files: {RESULTS['valid_files']}")
print(f"Total Rules: {RESULTS['total_rules']}")
print(f"\n📊 Rules by Category:")

for filename in sorted(RESULTS["files"].keys()):
    file_info = RESULTS["files"][filename]
    if "rule_count" in file_info:
        status = file_info["status"]
        count = file_info["rule_count"]
        category = filename.replace("_diagnostics.json", "").replace(".json", "")
        print(f"   {category:25} {status:12} ({count:2} rules)")

if RESULTS["valid_files"] == RESULTS["total_files"]:
    print(f"\n✅ ALL RULES VALIDATED SUCCESSFULLY")
    print(f"✅ {RESULTS['total_rules']} total diagnostic rules ready for use")
else:
    print(f"\n❌ {RESULTS['total_files'] - RESULTS['valid_files']} files need attention")
