# NACM Testing Framework

A comprehensive Python automation framework for validating **NETCONF Access Control Model (NACM)** implementation on RAD devices acting as NETCONF servers.

## Features

- ✅ Full NETCONF operation support (get, get-config, edit-config, copy-config, delete-config, close-session)
- ✅ Comprehensive error parsing (error-tag, error-app-tag, error-message, error-info)
- ✅ **XML-based test case definitions** - Define tests in XML files for better RPC management
- ✅ Python-based test cases - Alternative method using Python dictionaries
- ✅ User-defined test cases with manual descriptions
- ✅ Automatic test report generation (Markdown and HTML)
- ✅ YANG module support for validation
- ✅ Reusable NETCONF client class
- ✅ Detailed logging and error handling

## Installation

1. **Install Python 3.7+**

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Install Web Dependencies (Optional):**
   ```bash
   pip install -r web/requirements.txt
   ```

## Web Interface

NETCONF Studio now includes a lightweight web interface for easier access to expectations and uploads.

### Running the Web App

From the `Test_functions` directory:

```bash
uvicorn web.app:app --reload
```

Access the API at `http://127.0.0.1:8000`.
Docs: `http://127.0.0.1:8000/docs`.

## Project Structure

```
.
├── nacm_testing/
│   ├── __init__.py          # Package initialization
│   ├── client.py            # NETCONF client module
│   ├── test_runner.py       # Test execution engine
│   ├── reporter.py          # Report generation
│   ├── xml_parser.py         # XML test case parser
│   └── tests.py              # Python test case definitions (fallback)
├── test_cases.xml           # XML test case definitions (RECOMMENDED)
├── main.py                  # Main entry point
├── test_connection.py      # Connection test script
├── requirements.txt         # Python dependencies
├── STEP_BY_STEP_TESTING.md # Complete step-by-step testing guide
├── XML_TEST_GUIDE.md       # XML test case documentation
├── RAW_RPC_GUIDE.md        # Raw RPC XML guide
├── RAD_DEVICE_EXAMPLES.md  # RAD device examples
├── TROUBLESHOOTING.md      # Connection troubleshooting guide
├── VSCODE_SETUP.md         # VS Code setup guide
├── web/                    # Web application scaffold
│   ├── app.py              # FastAPI application
│   └── requirements.txt    # Web dependencies
└── README.md               # This file
```

## Usage

### 1. Define Test Cases

You can define test cases in **two ways**:

#### Option A: XML File (Recommended)

Edit `test_cases.xml` in the project root:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<tests>
    <test>
        <name>Test 1 – user cannot edit interface</name>
        <description>Verify NACM denies edit-config on interface for user X</description>
        <rpc-type>edit-config</rpc-type>
        <expected-result>access-denied</expected-result>
        <rpc-payload>
            <config>
                <interfaces xmlns="urn:ietf:params:xml:ns:yang:ietf-interfaces">
                    <interface>
                        <name>eth0</name>
                        <enabled>true</enabled>
                    </interface>
                </interfaces>
            </config>
        </rpc-payload>
    </test>
</tests>
```

See `XML_TEST_GUIDE.md` for complete XML examples and documentation.

#### Option B: Python File

Edit `nacm_testing/tests.py` to define your test cases:

```python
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
    # Add more test cases...
]
```

**Note:** The framework automatically loads from `test_cases.xml` if it exists, otherwise uses Python `TESTS` list.

### 2. Run Tests

Execute the framework:

```bash
python main.py --host <device_ip> --username <user> --password <pass>
```

**Full command options:**
```bash
python main.py \
    --host 192.168.1.100 \
    --port 830 \
    --username admin \
    --password secret \
    --hostkey-verify \
    --log-level INFO \
    --report-format both \
    --report-dir reports \
    --test-file test_cases.xml \
    --no-xml  # Use this to disable XML and use Python TESTS list
```

**XML-specific options:**
- `--test-file <path>` - Specify custom XML test file
- `--no-xml` - Disable XML loading, use Python TESTS list only

### 3. View Reports

Reports are generated in the `reports/` directory (or custom directory specified):
- **Markdown**: `nacm_test_report_YYYYMMDD_HHMMSS.md`
- **HTML**: `nacm_test_report_YYYYMMDD_HHMMSS.html`

**Quick way to open latest report:**
```powershell
# PowerShell
.\open_report.ps1

# Command Prompt
open_report.bat
```

Or manually navigate to the `reports/` folder and open the HTML file in your browser.

## Test Case Format

Each test case is a dictionary with the following fields:

| Field | Required | Description |
|-------|----------|-------------|
| `name` | Yes | Test case name |
| `description` | Yes | Manual description of what the test validates |
| `rpc_type` | Yes | NETCONF operation: `get`, `get-config`, `edit-config`, `copy-config`, `delete-config`, `close-session` |
| `rpc_payload` | Yes | RPC payload (XML string or dict with parameters) |
| `expected_result` | Yes | Expected result: `ok`, `access-denied`, `missing-element`, `error` |

### RPC Payload Formats

#### For `edit-config`:
```python
"rpc_payload": """<config>
    <interfaces xmlns="urn:ietf:params:xml:ns:yang:ietf-interfaces">
        <interface>
            <name>eth0</name>
        </interface>
    </interfaces>
</config>"""
```

Or with parameters:
```python
"rpc_payload": {
    "target": "running",  # or "candidate"
    "config_xml": "<config>...</config>"
}
```

#### For `get-config`:
```python
"rpc_payload": {
    "source": "running",  # or "candidate", "startup"
    "filter_xml": """<filter>
        <interfaces xmlns="urn:ietf:params:xml:ns:yang:ietf-interfaces"/>
    </filter>"""
}
```

#### For `get`:
```python
"rpc_payload": {
    "filter_xml": """<filter>
        <interfaces xmlns="urn:ietf:params:xml:ns:yang:ietf-interfaces"/>
    </filter>"""
}
```

#### For `copy-config`:
```python
"rpc_payload": {
    "target": "candidate",
    "source": "running"
}
```

#### For `delete-config`:
```python
"rpc_payload": {
    "target": "candidate"
}
```

## Expected Results

The `expected_result` field accepts:
- `ok` / `success` - Operation should succeed
- `access-denied` - NACM should deny the operation
- `missing-element` - Expected missing element error
- `error` / `fail` - Any error is expected

## YANG Module Support

The framework supports YANG modules for validation. To use YANG modules:

1. Place YANG files in a `yang_modules/` directory
2. Load them in your test cases for XPath validation
3. Use proper namespaces in your RPC payloads

Example with namespace:
```xml
<config>
    <interfaces xmlns="urn:ietf:params:xml:ns:yang:ietf-interfaces">
        <!-- content -->
    </interfaces>
</config>
```

## Report Format

Reports include:
- **Summary**: Total tests, passed, failed, success rate
- **Test Details**: For each test:
  - Test name and description
  - RPC type and payload
  - Expected vs actual result
  - Error details (if any)
  - Full RPC reply
  - PASS/FAIL status

## Important Notes

⚠️ **Configuration Loading**: The framework does **NOT** send target configuration XML to the device for loading. Configuration XML is used only for reference/testing NACM permissions.

⚠️ **NACM Configuration**: NACM configuration must be **manually loaded** to the device before running tests.

⚠️ **Multiple Runs**: The framework supports multiple runs - each run generates a new timestamped report.

## Examples

### Example 1: Test Access Denial
```python
{
    "name": "User cannot modify system settings",
    "description": "Verify that user 'operator' cannot edit system configuration",
    "rpc_type": "edit-config",
    "rpc_payload": """<config>
        <system xmlns="urn:example:system">
            <hostname>unauthorized-change</hostname>
        </system>
    </config>""",
    "expected_result": "access-denied"
}
```

### Example 2: Test Read Permission
```python
{
    "name": "User can read interface status",
    "description": "Verify that user 'operator' can read interface configuration",
    "rpc_type": "get-config",
    "rpc_payload": {
        "source": "running",
        "filter_xml": """<filter>
            <interfaces xmlns="urn:ietf:params:xml:ns:yang:ietf-interfaces"/>
        </filter>"""
    },
    "expected_result": "ok"
}
```

## Troubleshooting

For detailed troubleshooting help, see **[TROUBLESHOOTING.md](TROUBLESHOOTING.md)** - a comprehensive guide covering:

- Common connection errors and solutions
- Diagnostic commands
- Device-specific issues
- Framework troubleshooting
- Network configuration
- Test connection script

### Quick Connection Test

Test your NETCONF connection before running tests:

```bash
python test_connection.py <device_ip> <username> <password> [port]
```

### Common Issues

**Connection Refused:**
- Verify device IP and port (default: 830)
- Check firewall allows NETCONF port
- Ensure NETCONF is enabled on device

**Authentication Failed:**
- Verify username and password
- Check user has NETCONF permissions
- Try different authentication method

**Module Not Found:**
- Run `pip install -r requirements.txt`
- Ensure virtual environment is activated

**XML Parse Errors:**
- Validate XML syntax in test cases
- Check for proper namespace declarations
- Use CDATA for complex XML

For more help, see [TROUBLESHOOTING.md](TROUBLESHOOTING.md)

## License

This framework is provided as-is for testing purposes.

## Support

For issues or questions, refer to the NETCONF and NACM RFCs:
- RFC 6241: NETCONF Configuration Protocol
- RFC 8341: Network Configuration Access Control Model

