"""Fix PerformanceMetrics missing timestamps"""
import re
from pathlib import Path

test_file = Path("backend/tests/test_baseline_manager.py")
content = test_file.read_text()

# Pattern to find PerformanceMetrics( without timestamp
pattern = r'PerformanceMetrics\(\s+cpu_usage'
replacement = r'PerformanceMetrics(\n        timestamp=datetime.now().isoformat(),\n        cpu_usage'

# Replace all occurrences
fixed_content = re.sub(pattern, replacement, content)

# Write back
test_file.write_text(fixed_content)

print(f"Fixed PerformanceMetrics timestamps in {test_file}")
print(f"Replacements made: {content.count('PerformanceMetrics(') - fixed_content.count('timestamp=')}")
