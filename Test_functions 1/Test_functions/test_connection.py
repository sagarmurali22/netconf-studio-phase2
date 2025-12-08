#!/usr/bin/env python3
"""
Quick NETCONF Connection Test Script
Tests connection to NETCONF server and performs basic operations.
"""

import sys
import logging
from nacm_testing.client import NETCONFClient


def test_connection(host: str, username: str, password: str, port: int = 830):
    """
    Test NETCONF connection to device.
    
    Args:
        host: Device hostname or IP
        username: SSH username
        password: SSH password
        port: NETCONF port (default: 830)
    """
    print("=" * 60)
    print("NETCONF Connection Test")
    print("=" * 60)
    print(f"Host: {host}")
    print(f"Port: {port}")
    print(f"Username: {username}")
    print("-" * 60)
    
    # Setup logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(levelname)s: %(message)s'
    )
    
    # Initialize client
    client = NETCONFClient(
        host=host,
        port=port,
        username=username,
        password=password,
        hostkey_verify=False
    )
    
    # Test connection
    print("\n[1/3] Testing connection...")
    if not client.connect():
        print("❌ Connection failed!")
        print("\nTroubleshooting tips:")
        print("  - Verify device IP/hostname is correct")
        print("  - Check NETCONF port (default: 830) is accessible")
        print("  - Ensure NETCONF is enabled on device")
        print("  - Verify firewall allows NETCONF port")
        print("  - Check username and password")
        return False
    
    print("✅ Connection successful!")
    
    # Test get operation
    print("\n[2/3] Testing get operation...")
    result = client.get()
    
    if result["success"]:
        print("✅ Get operation successful!")
        if result.get("rpc_reply"):
            print(f"   Reply length: {len(result['rpc_reply'])} characters")
    else:
        print(f"❌ Get operation failed!")
        error = result.get("error", "Unknown error")
        print(f"   Error: {error}")
        if result.get("error_info", {}).get("has_error"):
            error_info = result["error_info"]
            print(f"   Error Tag: {error_info.get('error_tag', 'N/A')}")
            print(f"   Error Message: {error_info.get('error_message', 'N/A')}")
    
    # Test get-config operation
    print("\n[3/3] Testing get-config operation...")
    result = client.get_config(source="running")
    
    if result["success"]:
        print("✅ Get-config operation successful!")
        if result.get("rpc_reply"):
            print(f"   Reply length: {len(result['rpc_reply'])} characters")
    else:
        print(f"❌ Get-config operation failed!")
        error = result.get("error", "Unknown error")
        print(f"   Error: {error}")
        if result.get("error_info", {}).get("has_error"):
            error_info = result["error_info"]
            print(f"   Error Tag: {error_info.get('error_tag', 'N/A')}")
            print(f"   Error Message: {error_info.get('error_message', 'N/A')}")
    
    # Close session
    print("\n[Cleanup] Closing session...")
    client.close_session()
    print("✅ Session closed")
    
    print("\n" + "=" * 60)
    print("Connection test completed!")
    print("=" * 60)
    
    return True


def main():
    """Main function."""
    if len(sys.argv) < 4:
        print("Usage: python test_connection.py <host> <username> <password> [port]")
        print("\nExample:")
        print("  python test_connection.py 192.168.1.100 admin secret")
        print("  python test_connection.py 192.168.1.100 admin secret 830")
        sys.exit(1)
    
    host = sys.argv[1]
    username = sys.argv[2]
    password = sys.argv[3]
    port = int(sys.argv[4]) if len(sys.argv) > 4 else 830
    
    try:
        success = test_connection(host, username, password, port)
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()

