#!/usr/bin/env python3
"""Quick script to check how many test cases are loaded from yang_test_cases.xml"""

from nacm_testing.tests import load_tests

# Load tests from yang_test_cases.xml
tests = load_tests('yang_test_cases.xml', use_xml=True)

print(f"Total test cases loaded: {len(tests)}")
print("\nFirst 20 test case names:")
for i, test in enumerate(tests[:20], 1):
    print(f"{i}. {test.get('name', 'No name')}")

if len(tests) > 20:
    print(f"\n... and {len(tests) - 20} more test cases")

