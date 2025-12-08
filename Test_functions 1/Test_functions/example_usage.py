"""
Example Usage Script
Demonstrates how to use the NACM Testing Framework programmatically.
"""

import logging
from nacm_testing.client import NETCONFClient
from nacm_testing.test_runner import TestRunner
from nacm_testing.reporter import TestReporter

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# Example: Connect to device and run a single test
def example_single_test():
    """Example of running a single test programmatically."""
    
    # Initialize client
    client = NETCONFClient(
        host="192.168.1.100",
        port=830,
        username="admin",
        password="secret",
        hostkey_verify=False
    )
    
    # Connect
    if not client.connect():
        print("Failed to connect")
        return
    
    try:
        # Initialize test runner
        runner = TestRunner(client)
        
        # Define a test case
        test_case = {
            "name": "Example Test - Read Interface",
            "description": "Test that user can read interface configuration",
            "rpc_type": "get-config",
            "rpc_payload": {
                "source": "running",
                "filter_xml": """<filter>
    <interfaces xmlns="urn:ietf:params:xml:ns:yang:ietf-interfaces"/>
</filter>"""
            },
            "expected_result": "ok"
        }
        
        # Run test
        result = runner.run_test(test_case)
        
        # Print result
        print(f"Test: {result['name']}")
        print(f"Result: {result['result']}")
        print(f"Expected: {result['expected_result']}")
        print(f"Actual: {result['actual_result']}")
        
    finally:
        client.close_session()


# Example: Run multiple tests and generate report
def example_multiple_tests():
    """Example of running multiple tests and generating a report."""
    
    # Initialize client
    client = NETCONFClient(
        host="192.168.1.100",
        port=830,
        username="admin",
        password="secret",
        hostkey_verify=False
    )
    
    # Connect
    if not client.connect():
        print("Failed to connect")
        return
    
    try:
        # Initialize test runner
        runner = TestRunner(client)
        
        # Define test cases
        test_cases = [
            {
                "name": "Test 1 - Read Allowed",
                "description": "User can read configuration",
                "rpc_type": "get-config",
                "rpc_payload": {
                    "source": "running",
                    "filter_xml": "<filter/>"
                },
                "expected_result": "ok"
            },
            {
                "name": "Test 2 - Write Denied",
                "description": "User cannot write configuration",
                "rpc_type": "edit-config",
                "rpc_payload": """<config>
    <system xmlns="urn:example:system">
        <hostname>test</hostname>
    </system>
</config>""",
                "expected_result": "access-denied"
            }
        ]
        
        # Run tests
        results = runner.run_tests(test_cases)
        
        # Generate report
        reporter = TestReporter(report_dir="reports")
        md_report = reporter.generate_markdown_report(results)
        html_report = reporter.generate_html_report(results)
        
        print(f"Tests completed: {len(results)}")
        print(f"Markdown report: {md_report}")
        print(f"HTML report: {html_report}")
        
    finally:
        client.close_session()


if __name__ == "__main__":
    print("NACM Testing Framework - Example Usage")
    print("=" * 50)
    print("\nUncomment one of the example functions to run:")
    print("- example_single_test()")
    print("- example_multiple_tests()")
    
    # Uncomment to run examples:
    # example_single_test()
    # example_multiple_tests()

