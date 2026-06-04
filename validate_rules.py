#!/usr/bin/env python3
"""
Comprehensive Diagnostic Rules Validation System
Verifies all 140+ rules are production-ready
"""

import json
import os
from pathlib import Path
from collections import defaultdict
from datetime import datetime

class RuleValidator:
    def __init__(self):
        self.rules_dir = Path("rules")
        self.all_rules = []
        self.validation_report = {
            "timestamp": datetime.now().isoformat(),
            "total_rules": 0,
            "total_files": 0,
            "errors": [],
            "warnings": [],
            "statistics": {},
            "coverage": {},
            "quality_score": 0
        }
        self.required_fields = {
            "rule_id", "category", "severity", "priority", "name", 
            "description", "probable_causes", "diagnostic_steps", 
            "recommended_solutions", "recovery_steps", "data_loss_risk", "user_level"
        }
        self.valid_severities = ["CRITICAL", "HIGH", "MEDIUM", "LOW"]
        self.valid_user_levels = ["BEGINNER", "INTERMEDIATE", "ADVANCED", "EXPERT"]
        self.rule_ids_seen = set()
        self.categories_seen = defaultdict(int)
        self.priority_distribution = defaultdict(int)
        
    def load_all_rules(self):
        """Load all JSON rule files"""
        for rule_file in sorted(self.rules_dir.glob("*.json")):
            try:
                with open(rule_file, 'r', encoding='utf-8') as f:
                    file_data = json.load(f)
                    
                    # Handle both single rule and array of rules
                    if isinstance(file_data, list):
                        rules = file_data
                    elif isinstance(file_data, dict):
                        # Check if it's a single rule
                        if "rule_id" in file_data:
                            rules = [file_data]
                        # Check if it has a "rules" key
                        elif "rules" in file_data:
                            rules = file_data["rules"]
                        else:
                            self.validation_report["errors"].append(
                                f"{rule_file.name}: Invalid file structure (no rules found)"
                            )
                            continue
                    else:
                        self.validation_report["errors"].append(
                            f"{rule_file.name}: Not a valid JSON object or array"
                        )
                        continue
                    
                    for rule in rules:
                        self.all_rules.append({
                            "file": rule_file.name,
                            "data": rule
                        })
                        
            except json.JSONDecodeError as e:
                self.validation_report["errors"].append(
                    f"{rule_file.name}: Invalid JSON - {str(e)}"
                )
            except Exception as e:
                self.validation_report["errors"].append(
                    f"{rule_file.name}: Error loading - {str(e)}"
                )
        
        self.validation_report["total_files"] = len(list(self.rules_dir.glob("*.json")))
        self.validation_report["total_rules"] = len(self.all_rules)
        
    def validate_rule_structure(self, rule_data, filename):
        """Validate individual rule has all required fields"""
        errors = []
        warnings = []
        
        rule_id = rule_data.get("rule_id", "UNKNOWN")
        
        # Check for required fields
        missing_fields = self.required_fields - set(rule_data.keys())
        if missing_fields:
            errors.append(f"{filename}:{rule_id}: Missing fields: {missing_fields}")
        
        # Validate field types and values
        if "severity" in rule_data:
            if rule_data["severity"] not in self.valid_severities:
                errors.append(
                    f"{filename}:{rule_id}: Invalid severity '{rule_data['severity']}' "
                    f"(must be {self.valid_severities})"
                )
        
        if "priority" in rule_data:
            if not isinstance(rule_data["priority"], int) or rule_data["priority"] < 1 or rule_data["priority"] > 100:
                errors.append(
                    f"{filename}:{rule_id}: Invalid priority {rule_data['priority']} (must be 1-100)"
                )
        
        if "user_level" in rule_data:
            if rule_data["user_level"] not in self.valid_user_levels:
                errors.append(
                    f"{filename}:{rule_id}: Invalid user_level '{rule_data['user_level']}' "
                    f"(must be {self.valid_user_levels})"
                )
        
        # Validate list fields have content
        for field in ["probable_causes", "diagnostic_steps", "recommended_solutions", "recovery_steps"]:
            if field in rule_data:
                if not isinstance(rule_data[field], list):
                    errors.append(f"{filename}:{rule_id}: {field} must be a list")
                elif len(rule_data[field]) == 0:
                    warnings.append(f"{filename}:{rule_id}: {field} is empty")
        
        # Validate text fields have content
        for field in ["name", "description", "category"]:
            if field in rule_data:
                if not isinstance(rule_data[field], str) or len(rule_data[field].strip()) == 0:
                    errors.append(f"{filename}:{rule_id}: {field} must be non-empty string")
        
        # Validate boolean fields
        if "data_loss_risk" in rule_data:
            if not isinstance(rule_data["data_loss_risk"], bool):
                errors.append(f"{filename}:{rule_id}: data_loss_risk must be boolean")
        
        return errors, warnings
    
    def validate_uniqueness(self):
        """Check for duplicate rule IDs"""
        errors = []
        
        for rule_entry in self.all_rules:
            rule_data = rule_entry["data"]
            rule_id = rule_data.get("rule_id")
            
            if rule_id in self.rule_ids_seen:
                errors.append(f"Duplicate rule_id: {rule_id}")
            else:
                self.rule_ids_seen.add(rule_id)
        
        return errors
    
    def validate_coverage(self):
        """Analyze rule coverage and gaps"""
        coverage = {
            "total_rules": len(self.all_rules),
            "by_severity": defaultdict(int),
            "by_category": defaultdict(int),
            "by_priority": defaultdict(int),
            "by_user_level": defaultdict(int),
            "data_loss_risk": {"high": 0, "low": 0}
        }
        
        for rule_entry in self.all_rules:
            rule_data = rule_entry["data"]
            
            coverage["by_severity"][rule_data.get("severity", "UNKNOWN")] += 1
            coverage["by_category"][rule_data.get("category", "UNKNOWN")] += 1
            coverage["by_priority"][rule_data.get("priority", 0)] += 1
            coverage["by_user_level"][rule_data.get("user_level", "UNKNOWN")] += 1
            
            if rule_data.get("data_loss_risk"):
                coverage["data_loss_risk"]["high"] += 1
            else:
                coverage["data_loss_risk"]["low"] += 1
        
        return coverage
    
    def validate_completeness(self):
        """Check if rules are actually actionable"""
        warnings = []
        
        for rule_entry in self.all_rules:
            rule_data = rule_entry["data"]
            rule_id = rule_data.get("rule_id")
            filename = rule_entry["file"]
            
            # Check if diagnostic steps are actionable
            steps = rule_data.get("diagnostic_steps", [])
            if not steps or all(len(s.strip()) < 10 for s in steps):
                warnings.append(f"{filename}:{rule_id}: Diagnostic steps may be too vague")
            
            # Check if solutions are actionable
            solutions = rule_data.get("recommended_solutions", [])
            if not solutions or all(len(s.strip()) < 10 for s in solutions):
                warnings.append(f"{filename}:{rule_id}: Solutions may be too vague")
            
            # Check recovery steps exist for high severity
            severity = rule_data.get("severity")
            recovery = rule_data.get("recovery_steps", [])
            if severity in ["CRITICAL", "HIGH"] and not recovery:
                warnings.append(f"{filename}:{rule_id}: High severity rule missing recovery steps")
        
        return warnings
    
    def calculate_quality_score(self):
        """Calculate overall quality score 0-100"""
        total_rules = len(self.all_rules)
        if total_rules == 0:
            return 0
        
        # Count issues
        error_count = len(self.validation_report["errors"])
        warning_count = len(self.validation_report["warnings"])
        
        # Score: 100 - (5 points per error, 1 point per warning)
        score = 100 - (error_count * 5) - (warning_count * 1)
        
        return max(0, score)
    
    def validate_all(self):
        """Run complete validation suite"""
        print("=" * 70)
        print("  DIAGNOSTIC RULES VALIDATION SYSTEM")
        print("=" * 70)
        print()
        
        # Phase 1: Load rules
        print("Phase 1: Loading rule files...")
        self.load_all_rules()
        print(f"  ✓ Loaded {self.validation_report['total_rules']} rules from {self.validation_report['total_files']} files")
        print()
        
        # Phase 2: Validate structure
        print("Phase 2: Validating rule structure...")
        structure_errors = []
        structure_warnings = []
        
        for rule_entry in self.all_rules:
            errors, warnings = self.validate_rule_structure(rule_entry["data"], rule_entry["file"])
            structure_errors.extend(errors)
            structure_warnings.extend(warnings)
        
        self.validation_report["errors"].extend(structure_errors)
        self.validation_report["warnings"].extend(structure_warnings)
        
        if structure_errors:
            print(f"  ✗ Found {len(structure_errors)} structure errors")
        else:
            print(f"  ✓ All rules have valid structure")
        
        if structure_warnings:
            print(f"  ⚠ Found {len(structure_warnings)} warnings")
        print()
        
        # Phase 3: Check uniqueness
        print("Phase 3: Checking for unique rule IDs...")
        uniqueness_errors = self.validate_uniqueness()
        self.validation_report["errors"].extend(uniqueness_errors)
        
        if uniqueness_errors:
            print(f"  ✗ Found {len(uniqueness_errors)} duplicate IDs")
        else:
            print(f"  ✓ All rule IDs are unique")
        print()
        
        # Phase 4: Validate coverage
        print("Phase 4: Analyzing coverage...")
        coverage = self.validate_coverage()
        self.validation_report["coverage"] = {
            "severity": dict(coverage["by_severity"]),
            "categories": dict(coverage["by_category"]),
            "user_levels": dict(coverage["by_user_level"]),
            "data_loss_risk": coverage["data_loss_risk"]
        }
        
        print(f"  Severity distribution:")
        for sev, count in sorted(coverage["by_severity"].items()):
            print(f"    {sev}: {count}")
        print(f"  Categories: {len(coverage['by_category'])} unique categories")
        print(f"  Data loss risk: {coverage['data_loss_risk']['high']} critical, {coverage['data_loss_risk']['low']} safe")
        print()
        
        # Phase 5: Check completeness
        print("Phase 5: Checking completeness...")
        completeness_warnings = self.validate_completeness()
        self.validation_report["warnings"].extend(completeness_warnings)
        
        if completeness_warnings:
            print(f"  ⚠ Found {len(completeness_warnings)} completeness warnings")
        else:
            print(f"  ✓ All rules appear complete and actionable")
        print()
        
        # Final score
        quality_score = self.calculate_quality_score()
        self.validation_report["quality_score"] = quality_score
        
        print("=" * 70)
        print(f"  VALIDATION COMPLETE")
        print("=" * 70)
        print(f"Quality Score: {quality_score}/100", end="")
        
        if quality_score >= 90:
            print("  ✓ PRODUCTION READY")
        elif quality_score >= 75:
            print("  ⚠ NEEDS REVIEW")
        else:
            print("  ✗ NEEDS FIXES")
        
        print()
        print(f"Total Errors: {len(self.validation_report['errors'])}")
        print(f"Total Warnings: {len(self.validation_report['warnings'])}")
        print()
        
        return self.validation_report
    
    def print_detailed_report(self):
        """Print detailed validation report"""
        if self.validation_report["errors"]:
            print("\n" + "=" * 70)
            print("  ERRORS (Must fix)")
            print("=" * 70)
            for i, error in enumerate(self.validation_report["errors"], 1):
                print(f"{i}. {error}")
        
        if self.validation_report["warnings"]:
            print("\n" + "=" * 70)
            print("  WARNINGS (Should review)")
            print("=" * 70)
            for i, warning in enumerate(self.validation_report["warnings"], 1):
                print(f"{i}. {warning}")
    
    def save_report(self, filename="validation_report.json"):
        """Save validation report to JSON file"""
        # Convert defaultdicts to regular dicts for JSON serialization
        report = {
            "timestamp": self.validation_report["timestamp"],
            "total_rules": self.validation_report["total_rules"],
            "total_files": self.validation_report["total_files"],
            "quality_score": self.validation_report["quality_score"],
            "error_count": len(self.validation_report["errors"]),
            "warning_count": len(self.validation_report["warnings"]),
            "errors": self.validation_report["errors"],
            "warnings": self.validation_report["warnings"],
            "coverage": self.validation_report["coverage"]
        }
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2)
        
        print(f"\n✓ Validation report saved: {filename}")
        

def main():
    validator = RuleValidator()
    report = validator.validate_all()
    validator.print_detailed_report()
    validator.save_report("rules_validation_report.json")
    
    # Return appropriate exit code
    if report["quality_score"] >= 90:
        print("\n✓ VALIDATION PASSED: All rules are production-ready!")
        return 0
    elif report["quality_score"] >= 75:
        print("\n⚠ VALIDATION PASSED WITH WARNINGS: Review issues before production")
        return 0
    else:
        print("\n✗ VALIDATION FAILED: Fix errors before using in production")
        return 1

if __name__ == "__main__":
    exit(main())
