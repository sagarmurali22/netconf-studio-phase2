# NETCONF Connection Troubleshooting Guide

This guide helps diagnose and fix common connection issues when connecting to NETCONF servers.

## Quick Diagnostic Checklist

- [ ] Device IP/hostname is correct
- [ ] NETCONF port (830) is accessible
- [ ] SSH service is running on device
- [ ] NETCONF is enabled on device
- [ ] Username and password are correct
- [ ] Firewall allows NETCONF port
- [ ] Device supports NETCONF protocol
- [ ] Python dependencies are installed

---

## Common Error Messages and Solutions

### 1. Connection Refused / Connection Timeout

**Error:**
```
Failed to connect: [Errno 111] Connection refused
```
or
```
Failed to connect: [Errno 110] Connection timed out
```

**Possible Causes:**
- Device is not reachable
- NETCONF port (830) is blocked by firewall
- NETCONF service is not running on device
- Wrong IP address or hostname

**Solutions:**

1. **Ping the device:**
   ```bash
   ping <device_ip>
   ```

2. **Check if NETCONF port is open:**
   ```bash
   # Windows
   telnet <device_ip> 830
   
   # Linux/Mac
   nc -zv <device_ip> 830
   ```

3. **Verify NETCONF is enabled on device:**
   - Check device configuration
   - Ensure NETCONF subsystem is enabled
   - Verify SSH service includes NETCONF

4. **Check firewall rules:**
   - Allow TCP port 830 (NETCONF)
   - Allow TCP port 22 (SSH, if NETCONF uses SSH)

5. **Try different port:**
   ```bash
   python main.py --host <device_ip> --port 830 --username <user> --password <pass>
   ```

---

### 2. Authentication Failed

**Error:**
```
Failed to connect: Authentication failed
```
or
```
Failed to connect: [Errno 13] Permission denied
```

**Possible Causes:**
- Incorrect username or password
- User account is locked/disabled
- User doesn't have NETCONF access permissions
- SSH key authentication required instead of password

**Solutions:**

1. **Verify credentials:**
   ```bash
   # Test SSH connection manually
   ssh <username>@<device_ip> -p 830
   ```

2. **Check user permissions:**
   - Verify user has NETCONF access
   - Check device user configuration
   - Ensure user is in correct group/role

3. **Try different authentication method:**
   - Some devices require key-based authentication
   - Check if device supports password authentication

4. **Verify username format:**
   - Some devices require domain prefix (e.g., `domain\user`)
   - Check device documentation for username format

---

### 3. Host Key Verification Failed

**Error:**
```
Failed to connect: Host key verification failed
```
or
```
Failed to connect: Host key does not match
```

**Solutions:**

1. **Add `--hostkey-verify` flag:**
   ```bash
   python main.py --host <device_ip> --username <user> --password <pass> --hostkey-verify
   ```

2. **Manually accept host key:**
   ```bash
   # Connect via SSH first to accept host key
   ssh <username>@<device_ip> -p 830
   # Type 'yes' when prompted
   ```

3. **Disable host key verification (not recommended for production):**
   - The framework defaults to `hostkey_verify=False`
   - For production, use proper key management

---

### 4. Module Not Found: ncclient

**Error:**
```
ModuleNotFoundError: No module named 'ncclient'
```

**Solutions:**

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Verify virtual environment is activated:**
   ```bash
   # Windows
   .\venv\Scripts\Activate.ps1
   
   # Linux/Mac
   source venv/bin/activate
   ```

3. **Check Python version:**
   ```bash
   python --version  # Should be 3.7 or higher
   ```

4. **Reinstall ncclient:**
   ```bash
   pip uninstall ncclient
   pip install ncclient
   ```

---

### 5. XML Parsing Errors

**Error:**
```
xml.etree.ElementTree.ParseError: not well-formed
```
or
```
Failed to parse XML
```

**Possible Causes:**
- Invalid XML syntax in test cases
- Missing namespace declarations
- Malformed RPC payload

**Solutions:**

1. **Validate XML syntax:**
   ```bash
   # Use an XML validator
   xmllint --noout test_cases.xml
   ```

2. **Check test case XML:**
   - Ensure all tags are properly closed
   - Verify namespace declarations
   - Check for special characters that need escaping

3. **Use CDATA for complex XML:**
   ```xml
   <raw-rpc><![CDATA[
   <!-- Your XML here -->
   ]]></raw-rpc>
   ```

---

### 6. RPC Error: Operation Not Supported

**Error:**
```
RPC Error: operation-not-supported
```

**Possible Causes:**
- Device doesn't support the requested operation
- Operation requires specific capabilities
- Device firmware version doesn't support feature

**Solutions:**

1. **Check device capabilities:**
   - Query device capabilities
   - Verify operation is supported
   - Check device documentation

2. **Try alternative operation:**
   - Some devices have vendor-specific operations
   - Check device-specific NETCONF documentation

3. **Verify device firmware:**
   - Update device firmware if needed
   - Check release notes for NETCONF support

---

### 7. Access Denied / Permission Denied

**Error:**
```
RPC Error: access-denied
```
or
```
error-tag: access-denied
```

**Possible Causes:**
- User doesn't have permission for the operation
- NACM rules are blocking the operation
- Operation requires higher privilege level

**Solutions:**

1. **This is expected for NACM testing:**
   - If testing NACM, `access-denied` may be the expected result
   - Verify your test case has correct `expected-result`

2. **Check user permissions:**
   - Verify user has necessary privileges
   - Check device role-based access control (RBAC)

3. **Review NACM configuration:**
   - Check NACM rules on device
   - Verify test user permissions

---

### 8. Session Already Exists

**Error:**
```
Failed to connect: Session already exists
```

**Solutions:**

1. **Close existing sessions:**
   - Check device for active NETCONF sessions
   - Close sessions via device CLI if needed

2. **Wait and retry:**
   - Some devices limit concurrent sessions
   - Wait a few seconds and retry

3. **Check session limits:**
   - Verify device session limits
   - Close other NETCONF connections

---

## Diagnostic Commands

### Test Network Connectivity

```bash
# Ping test
ping <device_ip>

# Port connectivity test
# Windows
Test-NetConnection -ComputerName <device_ip> -Port 830

# Linux/Mac
nc -zv <device_ip> 830
```

### Test SSH/NETCONF Connection

```bash
# Manual SSH test
ssh <username>@<device_ip> -p 830

# Test with verbose output
ssh -v <username>@<device_ip> -p 830
```

### Test Python Connection

Create a simple test script:

```python
from ncclient import manager

try:
    with manager.connect(
        host='<device_ip>',
        port=830,
        username='<username>',
        password='<password>',
        hostkey_verify=False
    ) as m:
        print("Connection successful!")
        print(f"Capabilities: {m.server_capabilities}")
except Exception as e:
    print(f"Connection failed: {e}")
```

---

## Device-Specific Issues

### RAD Devices

1. **Check NETCONF subsystem:**
   ```
   # On device CLI
   show netconf status
   ```

2. **Verify SSH configuration:**
   ```
   show ssh server
   ```

3. **Check user permissions:**
   ```
   show user <username>
   ```

### Cisco Devices

1. **Enable NETCONF:**
   ```
   # On device
   netconf-yang agent ssh
   ```

2. **Verify NETCONF status:**
   ```
   show netconf-yang status
   ```

### Juniper Devices

1. **Enable NETCONF:**
   ```
   # On device
   set system services netconf ssh
   ```

2. **Verify NETCONF:**
   ```
   show system services netconf
   ```

---

## Framework-Specific Troubleshooting

### Issue: Tests Not Loading from XML

**Symptoms:**
- Framework says "No test cases found"
- Tests from Python file work but XML doesn't

**Solutions:**

1. **Check XML file location:**
   - Ensure `test_cases.xml` is in project root
   - Or specify path with `--test-file`

2. **Validate XML syntax:**
   ```bash
   python -c "import xml.etree.ElementTree as ET; ET.parse('test_cases.xml')"
   ```

3. **Check file permissions:**
   - Ensure file is readable
   - Check file encoding (should be UTF-8)

4. **Review logs:**
   - Run with `--log-level DEBUG`
   - Check for XML parsing errors

### Issue: Reports Not Generated

**Symptoms:**
- Tests run but no reports created
- Report directory doesn't exist

**Solutions:**

1. **Check report directory:**
   ```bash
   ls reports/  # Should show report files
   ```

2. **Verify write permissions:**
   - Ensure you have write access to report directory
   - Check disk space

3. **Specify custom report directory:**
   ```bash
   python main.py ... --report-dir ./my_reports
   ```

---

## Debug Mode

Enable detailed logging to diagnose issues:

```bash
python main.py \
    --host <device_ip> \
    --username <user> \
    --password <pass> \
    --log-level DEBUG
```

This will show:
- Connection attempts
- XML being sent
- Responses received
- Detailed error information

---

## Network Configuration

### Firewall Rules

Ensure these ports are open:
- **TCP 830** - NETCONF (primary)
- **TCP 22** - SSH (if NETCONF uses SSH transport)

### Windows Firewall

```powershell
# Allow NETCONF port
New-NetFirewallRule -DisplayName "NETCONF" -Direction Inbound -LocalPort 830 -Protocol TCP -Action Allow
```

### Linux Firewall (iptables)

```bash
# Allow NETCONF port
sudo iptables -A INPUT -p tcp --dport 830 -j ACCEPT
```

---

## Common Configuration Mistakes

### 1. Wrong Port Number
- **Default:** 830
- **Alternative:** 22 (if NETCONF uses SSH)
- **Check:** Device documentation

### 2. Incorrect Username Format
- Some devices: `username`
- Some devices: `domain\username`
- Some devices: `username@domain`

### 3. Missing NETCONF Enablement
- NETCONF must be explicitly enabled on many devices
- Check device configuration

### 4. Timeout Issues
- Increase timeout for slow networks
- Check network latency

---

## Getting Help

If issues persist:

1. **Collect Information:**
   - Device model and firmware version
   - Python version (`python --version`)
   - ncclient version (`pip show ncclient`)
   - Full error message with stack trace
   - Network configuration

2. **Enable Debug Logging:**
   ```bash
   python main.py ... --log-level DEBUG > debug.log 2>&1
   ```

3. **Test with Simple RPC:**
   - Try a basic `get` operation
   - Verify device responds

4. **Check Device Logs:**
   - Review device system logs
   - Check NETCONF-specific logs

---

## Quick Reference

| Issue | Quick Fix |
|-------|-----------|
| Connection refused | Check IP, port, firewall |
| Authentication failed | Verify username/password |
| Host key error | Add `--hostkey-verify` or accept key manually |
| Module not found | `pip install -r requirements.txt` |
| XML parse error | Validate XML syntax |
| Access denied | Check user permissions (may be expected for NACM tests) |
| No test cases | Check XML file location and syntax |

---

## Test Connection Script

Save this as `test_connection.py`:

```python
#!/usr/bin/env python3
"""Quick connection test script"""

import sys
from nacm_testing.client import NETCONFClient

if len(sys.argv) < 4:
    print("Usage: python test_connection.py <host> <username> <password> [port]")
    sys.exit(1)

host = sys.argv[1]
username = sys.argv[2]
password = sys.argv[3]
port = int(sys.argv[4]) if len(sys.argv) > 4 else 830

print(f"Testing connection to {host}:{port}...")
print(f"Username: {username}")

client = NETCONFClient(
    host=host,
    port=port,
    username=username,
    password=password,
    hostkey_verify=False
)

if client.connect():
    print("✅ Connection successful!")
    
    # Try a simple get operation
    print("\nTesting get operation...")
    result = client.get()
    
    if result["success"]:
        print("✅ Get operation successful!")
    else:
        print(f"❌ Get operation failed: {result.get('error', 'Unknown error')}")
    
    client.close_session()
    print("\n✅ Connection test completed!")
else:
    print("❌ Connection failed!")
    sys.exit(1)
```

**Usage:**
```bash
python test_connection.py <device_ip> <username> <password> [port]
```

---

## Still Having Issues?

1. Review device-specific NETCONF documentation
2. Check device firmware version and release notes
3. Verify network connectivity and firewall rules
4. Test with a known working NETCONF client (e.g., `netconf-console`)
5. Enable debug logging and review detailed error messages
6. Check device system logs for NETCONF-related errors

