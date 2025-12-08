"""
Main Entry Point
NACM Testing Framework - Main execution script.
"""

import logging
import sys
import os
import argparse
import getpass
import datetime
from typing import Optional, List, Dict, Any, Tuple

from nacm_testing.client import NETCONFClient
from nacm_testing.test_runner import TestRunner
from nacm_testing.reporter import TestReporter
from nacm_testing.tests import load_tests
from nacm_testing import config_loader
from nacm_testing import html_report_generator

# Global Connection Settings
# Loaded from config.ini on startup
SETTINGS = {}

# Predefined Customer Suites
CUSTOMER_MAP = {
    "1": {"name": "AT&T", "file": "AT&T_rpc.xml"},
    "2": {"name": "Frontier", "file": "frontier_rpc.xml"},
    "3": {"name": "Orange", "file": "orange_rpc.xml"},
    # 4 is Custom
}

def setup_logging(log_level: str = "INFO"):
    """
    Setup logging configuration.
    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR)
    """
    logging.basicConfig(
        level=getattr(logging, log_level.upper()),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    # Reduce noise from third-party libs
    logging.getLogger("paramiko").setLevel(logging.WARNING)
    logging.getLogger("ncclient").setLevel(logging.WARNING)

def clear_screen():
    """Clear console screen."""
    os.system('cls' if os.name == 'nt' else 'clear')

def print_header(title: str):
    """Print a formatted header."""
    print("\n" + "-" * 40)
    print(f"         {title}")
    print("-" * 40)

def pause():
    """Pause execution until user presses Enter."""
    input("\nPress Enter to continue...")

def validate_xml_file(path: str) -> bool:
    """Validate that the XML file exists and is readable."""
    if not os.path.exists(path):
        print(f"Error: File not found: {path}")
        return False
    if not os.path.isfile(path):
        print(f"Error: Not a file: {path}")
        return False
    return True

def get_client() -> Optional[NETCONFClient]:
    """
    Create and connect a NETCONF client using global settings.
    Returns connected client or None if connection fails.
    """
    if not SETTINGS["host"] or not SETTINGS["username"] or not SETTINGS["password"]:
        print("Error: Missing connection settings. Please configure them in the menu.")
        return None

    print(f"\nConnecting to {SETTINGS['host']}:{SETTINGS['port']} as {SETTINGS['username']}...")
    
    client = NETCONFClient(
        host=SETTINGS["host"],
        port=SETTINGS["port"],
        username=SETTINGS["username"],
        password=SETTINGS["password"],
        hostkey_verify=SETTINGS["hostkey_verify"]
    )
    
    if client.connect():
        print("Connected successfully.")
        return client
    else:
        print("Connection failed.")
        return None

def get_customer_choice() -> Tuple[str, str]:
    """
    Prompt user to select a customer.
    Returns: (Customer Name, XML File Path)
    """
    while True:
        clear_screen()
        print_header("SELECT CUSTOMER SUITE")
        print("1. AT&T")
        print("2. Frontier")
        print("3. Orange (Coming Soon)")
        print("4. Other (Custom File)")
        print("5. Back")
        print("-" * 40)
        
        choice = input("Enter choice: ").strip()
        
        if choice in CUSTOMER_MAP:
            mapping = CUSTOMER_MAP[choice]
            return mapping["name"], mapping["file"]
        elif choice == "4":
            path = input("Enter path to XML file: ").strip()
            return "Custom", path
        elif choice == "5":
            return "", ""
        else:
            print("Invalid option.")
            pause()

def run_test_suite_logic(xml_file: str, customer_name: str):
    """
    Core logic to run a test suite and generate reports.
    """
    if not validate_xml_file(xml_file):
        pause()
        return

    client = get_client()
    if not client:
        pause()
        return

    try:
        print(f"\nLoading tests from {xml_file}...")
        test_cases = load_tests(xml_file_path=xml_file, use_xml=True)
        
        if not test_cases:
            print("No test cases found in file.")
            pause()
            return

        runner = TestRunner(client)
        print(f"Executing {len(test_cases)} test cases for {customer_name}...")
        
        results = runner.run_tests(test_cases)
        
        # Display Console Summary
        reporter = TestReporter()
        print("\n" + reporter.format_summary(results))
        
        # Automatic HTML Report Generation
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        report_file = f"test_report_{timestamp}.html"
        
        device_str = f"{SETTINGS.get('host', 'Unknown')}:{SETTINGS.get('port', '830')}"
        
        context = {
            "customer": customer_name,
            "suite": os.path.basename(xml_file),
            "device": device_str,
            "user": SETTINGS.get('username', 'Unknown')
        }

        try:
            print(f"\nGenerating HTML report: {report_file}...")
            path = html_report_generator.generate_html_report(results, report_file, context)
            reporter.print_html_path(path)
        except Exception as e:
            print(f"Error generating HTML report: {e}")
        
    except Exception as e:
        logging.error(f"Error running tests: {e}")
        print(f"\nAn error occurred: {e}")
    finally:
        client.close_session()
        pause()

def run_single_rpc():
    """
    Menu to select and run a single RPC test case.
    """
    customer_name, xml_file = get_customer_choice()
    if not customer_name:  # User went back
        return
        
    if not validate_xml_file(xml_file):
        pause()
        return

    try:
        tests = load_tests(xml_file_path=xml_file, use_xml=True)
        if not tests:
            print("No tests found.")
            pause()
            return

        while True:
            clear_screen()
            print_header(f"RUN SINGLE RPC ({customer_name})")
            # List RPCs
            for i, test in enumerate(tests, 1):
                print(f"{i}. {test.get('name', 'Unnamed')}")
            
            print("-" * 40)
            print("0. Back")
            
            try:
                idx_str = input("Select RPC number: ").strip()
                idx = int(idx_str)
                if idx == 0:
                    break
                if idx < 1 or idx > len(tests):
                    print("Invalid selection.")
                    pause()
                    continue
                
                selected_test = tests[idx - 1]
                
                # Execute Single RPC
                client = get_client()
                if not client:
                    pause()
                    continue
                
                try:
                    runner = TestRunner(client)
                    print(f"\nExecuting: {selected_test.get('name')}...")
                    result = runner.run_test(selected_test)
                    
                    # Console Output
                    reporter = TestReporter()
                    print("\n" + reporter.format_single_result(result))
                    
                    # Automatic Single Report
                    timestamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
                    report_file = f"single_test_report_{timestamp}.html"
                    
                    device_str = f"{SETTINGS.get('host', 'Unknown')}:{SETTINGS.get('port', '830')}"
                    context = {
                        "customer": customer_name,
                        "suite": os.path.basename(xml_file),
                        "device": device_str,
                        "user": SETTINGS.get('username', 'Unknown')
                    }
                    path = html_report_generator.generate_html_report([result], report_file, context)
                    reporter.print_html_path(path)
                    
                finally:
                    client.close_session()
                    pause()
                    
            except ValueError:
                print("Invalid input.")
                pause()
                
    except Exception as e:
        print(f"Error loading/running test: {e}")
        pause()

def connection_menu():
    """Display and handle connection settings menu."""
    while True:
        clear_screen()
        print_header("CONNECTION SETTINGS")
        print(f"1. Host:     {SETTINGS['host']}")
        print(f"2. Port:     {SETTINGS['port']}")
        print(f"3. Username: {SETTINGS['username']}")
        print(f"4. Password: {'*' * len(SETTINGS['password']) if SETTINGS['password'] else '<not set>'}")
        print("5. Save & Back")
        print("-" * 40)
        
        choice = input("Enter choice: ").strip()
        
        if choice == "1":
            SETTINGS["host"] = input("Enter Host IP: ").strip()
        elif choice == "2":
            try:
                p = input(f"Enter Port [{SETTINGS['port']}]: ").strip()
                if p:
                    SETTINGS["port"] = int(p)
            except ValueError:
                print("Invalid port number.")
                pause()
        elif choice == "3":
            SETTINGS["username"] = input("Enter Username: ").strip()
        elif choice == "4":
            SETTINGS["password"] = getpass.getpass("Enter Password: ")
        elif choice == "5":
            print("Saving settings...")
            if config_loader.save_settings(SETTINGS):
                print("Settings saved.")
            else:
                print("Error saving settings.")
            break
        else:
            print("Invalid option.")
            pause()

def main_menu():
    """Display and handle the main menu."""
    while True:
        clear_screen()
        print_header("NETCONF STUDIO v1.0")
        print("1. Run Customer Test Suite")
        print("2. Run Single RPC")
        print("3. Run Custom Test File")
        print("4. Connection Settings")
        print("5. Exit")
        print("-" * 40)
        
        choice = input("Enter choice: ").strip()
        
        if choice == "1":
            # Run Customer Test Suite
            name, file = get_customer_choice()
            if name and file:
                run_test_suite_logic(file, name)
                
        elif choice == "2":
            # Run Single RPC
            run_single_rpc()
            
        elif choice == "3":
            # Run Custom Test File
            clear_screen()
            print_header("RUN CUSTOM TEST FILE")
            path = input("Enter path to XML file: ").strip()
            if path:
                # Basic check, defaulting customer name to Custom
                if validate_xml_file(path):
                    run_test_suite_logic(path, "Custom")
                else:
                    pause()
                    
        elif choice == "4":
            connection_menu()
            
        elif choice == "5":
            print("Exiting...")
            sys.exit(0)
        else:
            print("Invalid option.")
            pause()

def main():
    """Main execution function."""
    parser = argparse.ArgumentParser(
        description="NACM Testing Framework - Validate NETCONF Access Control Model"
    )
    # Optional args to override settings or run in headless mode if needed in future
    parser.add_argument("--host", help="NETCONF server hostname")
    parser.add_argument("--port", type=int, help="NETCONF port")
    parser.add_argument("--username", help="SSH username")
    parser.add_argument("--password", help="SSH password")
    parser.add_argument("--test-file", help="Run specific test file directly")
    parser.add_argument("--log-level", default="INFO", help="Logging level")
    
    args = parser.parse_args()
    
    setup_logging(args.log_level)
    
    # Load settings from config
    global SETTINGS
    SETTINGS = config_loader.load_settings()

    # Pre-populate settings from CLI if provided (overrides config)
    if args.host: SETTINGS["host"] = args.host
    if args.port: SETTINGS["port"] = args.port
    if args.username: SETTINGS["username"] = args.username
    if args.password: SETTINGS["password"] = args.password

    # Headless mode
    if args.test_file:
        run_test_suite_logic(args.test_file, "Automated")
        sys.exit(0)
        
    # Interactive Menu
    try:
        main_menu()
    except KeyboardInterrupt:
        print("\nExiting...")
        sys.exit(0)

if __name__ == "__main__":
    main()
