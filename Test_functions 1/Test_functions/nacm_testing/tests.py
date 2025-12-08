"""
Test Case Definitions
Manually edit this file to define your NACM test cases.

You can define test cases in two ways:
1. Python dictionaries in this file (TESTS list)
2. XML file (test_cases.xml) - recommended for complex RPC payloads

The framework will automatically load from XML if test_cases.xml exists,
otherwise it will use the TESTS list in this file.
"""

import os
import logging
from .xml_parser import XMLTestParser

# Example test cases - modify these according to your requirements
# These will be used if XML file is not found or XML loading is disabled

TESTS = [
    {
        "name": "Test 1 – user cannot edit interface",
        "description": "Verify NACM denies edit-config on interface for user X",
        "rpc_type": "edit-config",
        "rpc_payload": """<config>
    <interfaces xmlns="urn:ietf:params:xml:ns:yang:ietf-interfaces">
        <interface>
            <name>eth0</name>
            <enabled>true</enabled>
        </interface>
    </interfaces>
</config>""",
        "expected_result": "access-denied"
    },
    {
        "name": "Test 2 – user can read interface configuration",
        "description": "Verify NACM allows get-config on interface for user X",
        "rpc_type": "get-config",
        "rpc_payload": {
            "source": "running",
            "filter_xml": """<filter>
    <interfaces xmlns="urn:ietf:params:xml:ns:yang:ietf-interfaces">
        <interface>
            <name>eth0</name>
        </interface>
    </interfaces>
</filter>"""
        },
        "expected_result": "ok"
    },
    {
        "name": "Test 3 – user cannot delete configuration",
        "description": "Verify NACM denies delete-config operation for user X",
        "rpc_type": "delete-config",
        "rpc_payload": {
            "target": "candidate"
        },
        "expected_result": "access-denied"
    },
    {
        "name": "Test 4 – user can execute get operation",
        "description": "Verify NACM allows get operation for user X",
        "rpc_type": "get",
        "rpc_payload": {
            "filter_xml": """<filter>
    <interfaces xmlns="urn:ietf:params:xml:ns:yang:ietf-interfaces"/>
</filter>"""
        },
        "expected_result": "ok"
    },
    {
        "name": "Test 5 – user cannot copy configuration",
        "description": "Verify NACM denies copy-config operation for user X",
        "rpc_type": "copy-config",
        "rpc_payload": {
            "target": "candidate",
            "source": "running"
        },
        "expected_result": "access-denied"
    },
    {
        "name": "Test 6 – user cannot edit system configuration",
        "description": "Verify NACM denies edit-config on system settings for user X",
        "rpc_type": "edit-config",
        "rpc_payload": """<config>
    <system xmlns="urn:example:system">
        <hostname>test-host</hostname>
    </system>
</config>""",
        "expected_result": "access-denied"
    }
]

# You can also define test cases with more complex structures:
# 
# TESTS = [
#     {
#         "name": "Custom Test Name",
#         "description": "Detailed description of what this test validates",
#         "rpc_type": "edit-config",  # Options: get, get-config, edit-config, copy-config, delete-config, close-session
#         "rpc_payload": {
#             # For edit-config:
#             "target": "running",  # or "candidate"
#             "config_xml": "<config>...</config>"
#             
#             # For get-config:
#             "source": "running",  # or "candidate", "startup"
#             "filter_xml": "<filter>...</filter>"
#             
#             # For get:
#             "filter_xml": "<filter>...</filter>"
#             
#             # For copy-config:
#             "target": "candidate",
#             "source": "running"
#             
#             # For delete-config:
#             "target": "candidate"
#         },
#         "expected_result": "access-denied"  # Options: "ok", "access-denied", "missing-element", "error"
#     }
# ]


def load_tests(xml_file_path: str = None, use_xml: bool = True) -> list:
    """
    Load test cases from XML file or Python list.
    
    Args:
        xml_file_path: Path to XML file (default: test_cases.xml in project root)
        use_xml: Whether to attempt loading from XML first
        
    Returns:
        List of test case dictionaries
    """
    # Default XML file path
    if xml_file_path is None:
        xml_file_path = "test_cases.xml"
    
    # Try to load from XML if enabled and file exists
    if use_xml and os.path.exists(xml_file_path):
        parser = XMLTestParser()
        xml_tests = parser.parse_xml_file(xml_file_path)
        if xml_tests:
            return xml_tests
        else:
            # XML file exists but parsing returned no tests
            # This could mean: file is empty, all tests commented out, or parse error
            logger = logging.getLogger(__name__)
            logger.warning(f"XML file '{xml_file_path}' exists but contains no test cases.")
            logger.warning("This may be due to:")
            logger.warning("  - All test cases are commented out")
            logger.warning("  - XML syntax errors (check for nested comments)")
            logger.warning("  - Empty or malformed XML structure")
            logger.warning("Falling back to Python TESTS list.")
    
    # Fall back to Python TESTS list
    return TESTS


# Convenience function for backward compatibility
def get_tests(xml_file: str = None) -> list:
    """Get test cases, loading from XML if available."""
    return load_tests(xml_file_path=xml_file)

