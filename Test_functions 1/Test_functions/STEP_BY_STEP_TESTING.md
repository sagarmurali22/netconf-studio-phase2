# Step-by-Step Testing Guide

This guide walks you through testing the NACM Testing Framework from start to finish.

---

## Prerequisites Checklist

Before starting, ensure you have:

- [ ] Python 3.7 or higher installed
- [ ] Access to a RAD device (or NETCONF server) with:
  - [ ] NETCONF enabled
  - [ ] IP address/hostname
  - [ ] Username and password
  - [ ] NETCONF port accessible (default: 830)
- [ ] Network connectivity to the device
- [ ] VS Code or any text editor

---

## Step 1: Verify Python Installation

### 1.1 Check Python Version

Open terminal/command prompt and run:

```bash
python --version
```

**Expected output:** `Python 3.7.x` or higher

**If Python is not installed:**
- Download from [python.org](https://www.python.org/downloads/)
- Install with "Add Python to PATH" option checked

---

## Step 2: Navigate to Project Directory

### 2.1 Open Terminal

- **Windows:** Press `Win + R`, type `cmd` or `powershell`, press Enter
- **Linux/Mac:** Open Terminal application

### 2.2 Change to Project Directory

```bash
cd D:\tasks\NACM\cursor\Test_functions
```

**Verify you're in the right directory:**
```bash
# Windows
dir

# Linux/Mac
ls
```

You should see files like:
- `main.py`
- `test_cases.xml`
- `requirements.txt`
- `nacm_testing/` folder

---

## Step 3: Create Virtual Environment (Recommended)

### 3.1 Create Virtual Environment

```bash
python -m venv venv
```

### 3.2 Activate Virtual Environment

**Windows PowerShell:**
```powershell
.\venv\Scripts\Activate.ps1
```

**Windows Command Prompt:**
```cmd
venv\Scripts\activate.bat
```

**Linux/Mac:**
```bash
source venv/bin/activate
```

**Verify activation:** You should see `(venv)` at the beginning of your prompt.

---

## Step 4: Install Dependencies

### 4.1 Install Required Packages

```bash
pip install -r requirements.txt
```

**Expected output:**
```
Collecting ncclient>=0.6.13
  Downloading ncclient-0.7.0...
  ...
Successfully installed ncclient-0.7.0 ...
```

### 4.2 Verify Installation

```bash
pip list | findstr ncclient
```

**Expected output:** `ncclient` should be listed

---

## Step 5: Test NETCONF Connection

### 5.1 Run Connection Test Script

Before running tests, verify you can connect to your device:

```bash
python test_connection.py <device_ip> <username> <password> [port]
```

**Example:**
```bash
python test_connection.py 192.168.1.100 admin secret123
```

**Expected output:**
```
============================================================
NETCONF Connection Test
============================================================
Host: 192.168.1.100
Port: 830
Username: admin
------------------------------------------------------------

[1/3] Testing connection...
✅ Connection successful!

[2/3] Testing get operation...
✅ Get operation successful!
   Reply length: 1234 characters

[3/3] Testing get-config operation...
✅ Get-config operation successful!
   Reply length: 5678 characters

[Cleanup] Closing session...
✅ Session closed

============================================================
Connection test completed!
============================================================
```

### 5.2 Troubleshoot Connection Issues

**If connection fails:**

1. **Check device IP:**
   ```bash
   ping <device_ip>
   ```

2. **Check NETCONF port:**
   ```bash
   # Windows
   telnet <device_ip> 830
   
   # Linux/Mac
   nc -zv <device_ip> 830
   ```

3. **Verify credentials:**
   - Double-check username and password
   - Ensure user has NETCONF permissions

4. **See TROUBLESHOOTING.md** for detailed solutions

---

## Step 6: Prepare Test Cases

You have two options for test cases:

1. **Manual Test Cases** (`test_cases.xml`) - Manually created and customized
2. **YANG-Generated Test Cases** (`yang_test_cases.xml`) - Auto-generated from YANG schema files

### 6.1 Option A: Use Manual Test Cases (Default)

#### 6.1.1 Review Test Cases File

Open `test_cases.xml` in your editor:

```bash
# VS Code
code test_cases.xml

# Or use any text editor
notepad test_cases.xml  # Windows
```

#### 6.1.2 Customize Test Cases (Optional)

Edit test cases according to your needs:

1. **Modify existing tests:**
   - Change device-specific namespaces
   - Update YANG paths
   - Adjust expected results

2. **Add new tests:**
   - Copy an existing `<test>` block
   - Modify name, description, and RPC content
   - Optionally set `expected-result` (if omitted, test will show actual result without PASS/FAIL evaluation)

**Example - Adding a new test:**

```xml
<test>
    <name>My Custom Test</name>
    <description>Test description here</description>
    <rpc-type>get</rpc-type>
    <expected-result>ok</expected-result>
    <filter>
        <!-- Your filter XML here -->
    </filter>
</test>
```

#### 6.1.3 Verify XML Syntax

**Quick validation:**
```bash
python -c "import xml.etree.ElementTree as ET; ET.parse('test_cases.xml'); print('XML is valid!')"
```

**If XML is invalid:** Fix syntax errors before proceeding.

### 6.2 Option B: Generate YANG-Based Test Cases

#### 6.2.1 Ensure YANG Files are Available

Place all your YANG files in the `yangdoc` folder. The generator will parse these files to extract RPC definitions.

#### 6.2.2 Generate Test Cases from YANG

Run the generator script:

```bash
python generate_yang_test_cases.py
```

**Expected output:**
```
2024-01-15 10:30:00 - INFO - Generating YANG test cases XML...
2024-01-15 10:30:00 - INFO - Parsing YANG files...
2024-01-15 10:30:00 - INFO - Found 101 YANG files in yangdoc
2024-01-15 10:30:01 - INFO - Parsed 89 RPC definitions
2024-01-15 10:30:01 - INFO - Generating 151 test cases...
2024-01-15 10:30:01 - INFO - Writing XML to yang_test_cases.xml...
2024-01-15 10:30:01 - INFO - Successfully generated yang_test_cases.xml with 151 test cases

Successfully generated yang_test_cases.xml
  You can now use this file with: --test-file yang_test_cases.xml or --use-yang
```

This creates `yang_test_cases.xml` with test cases for all RPCs defined in your YANG modules.

#### 6.2.3 Customize Generated Test Cases (Optional)

After generation, you can manually edit `yang_test_cases.xml` to:

- Add `expected-result` tags for specific test cases
- Modify RPC parameters (e.g., change datastore targets, add filters)
- Add or remove test cases
- Customize descriptions

**Note:** If you regenerate the file, manual edits will be lost. Consider keeping a backup.

#### 6.2.4 Regenerate When YANG Files Change

When YANG files are updated, regenerate the test cases:

```bash
python generate_yang_test_cases.py
```

This will overwrite the existing `yang_test_cases.xml` file.

**For more details:** See [YANG_TEST_CASES_GUIDE.md](YANG_TEST_CASES_GUIDE.md)

---

## Step 7: Run Tests

### 7.1 Basic Test Run

Run the framework with your device credentials:

```bash
python main.py --host <device_ip> --username <username> --password <password>
```

**Example:**
```bash
python main.py --host 192.168.205.65 --username su --password 1234
```

This uses `test_cases.xml` by default.

### 7.2 Using YANG-Generated Test Cases

To use YANG-generated test cases instead:

```bash
# Option 1: Use --use-yang flag (Recommended)
python main.py --host <device_ip> --username <username> --password <password> --use-yang

# Option 2: Specify file explicitly
python main.py --host <device_ip> --username <username> --password <password> --test-file yang_test_cases.xml

# Option 3: Use "yang" shortcut
python main.py --host <device_ip> --username <username> --password <password> --test-file yang
```

**Example:**
```bash
python main.py --host 192.168.205.65 --username su --password 1234 --use-yang
```

### 7.3 Full Command with Options

For more control, use additional options:

```bash
python main.py \
    --host 192.168.1.100 \
    --port 830 \
    --username admin \
    --password secret123 \
    --log-level INFO \
    --report-format both \
    --report-dir reports \
    --use-yang
```

**Command Options:**
- `--host` - Device IP address (required)
- `--port` - NETCONF port (default: 830)
- `--username` - SSH username (required)
- `--password` - SSH password (required)
- `--hostkey-verify` - Verify SSH host key (optional)
- `--log-level` - DEBUG, INFO, WARNING, ERROR (default: INFO)
- `--report-format` - markdown, html, or both (default: both)
- `--report-dir` - Report directory (default: reports)
- `--test-file` - Custom XML test file (default: test_cases.xml). Use 'yang' to use yang_test_cases.xml
- `--use-yang` - Use yang_test_cases.xml instead of test_cases.xml (shortcut)
- `--no-xml` - Use Python TESTS instead of XML

### 7.3 Expected Output

**During execution, you should see:**
```
============================================================
NACM Testing Framework
============================================================
2024-01-15 10:30:00 - INFO - Initializing NETCONF client...
2024-01-15 10:30:00 - INFO - Connecting to device...
2024-01-15 10:30:01 - INFO - NETCONF session established successfully
2024-01-15 10:30:01 - INFO - Loading test cases...
2024-01-15 10:30:01 - INFO - Loaded 12 test case(s)
2024-01-15 10:30:01 - INFO - Initializing test runner...
2024-01-15 10:30:01 - INFO - Executing 12 test case(s)...
2024-01-15 10:30:01 - INFO - Running test: Test 1 – user cannot edit interface
2024-01-15 10:30:02 - INFO - Test 'Test 1 – user cannot edit interface' result: PASS
...
2024-01-15 10:30:15 - INFO - Test execution completed: 8 passed, 4 failed
2024-01-15 10:30:15 - INFO - Generating test reports...
2024-01-15 10:30:15 - INFO - Markdown report: reports\nacm_test_report_20240115_103015.md
2024-01-15 10:30:15 - INFO - HTML report: reports\nacm_test_report_20240115_103015.html
============================================================
Test Execution Summary
============================================================
Total Tests: 12
Passed: 8
Failed: 4
Success Rate: 66.7%
============================================================
2024-01-15 10:30:15 - INFO - Closing NETCONF session...
2024-01-15 10:30:15 - INFO - Session closed.
```

---

## Step 8: View Test Results

### 8.1 Locate Report Files

Reports are saved in the `reports/` directory:

```bash
# Windows
dir reports

# Linux/Mac
ls reports
```

**Expected files:**
- `nacm_test_report_YYYYMMDD_HHMMSS.md` (Markdown)
- `nacm_test_report_YYYYMMDD_HHMMSS.html` (HTML)

### 8.2 View Markdown Report

**Option 1: Open in VS Code**
```bash
code reports\nacm_test_report_*.md
```

**Option 2: Open in any text editor**
```bash
notepad reports\nacm_test_report_*.md  # Windows
```

**Option 3: View in terminal**
```bash
# Windows
type reports\nacm_test_report_*.md

# Linux/Mac
cat reports/*.md
```

### 8.3 View HTML Report

**Option 1: Use helper script (Recommended)**
```powershell
# PowerShell
.\open_report.ps1

# Command Prompt
open_report.bat
```

**Option 2: Open in browser manually**
- Navigate to `reports/` folder
- Double-click the HTML file
- Or right-click → "Open with" → Browser

**Option 3: From terminal (PowerShell)**
```powershell
# PowerShell - Find and open latest HTML report
$latest = Get-ChildItem reports\nacm_test_report_*.html | Sort-Object LastWriteTime -Descending | Select-Object -First 1
if ($latest) { Start-Process $latest.FullName }
```

**Option 4: From terminal (Command Prompt)**
```cmd
# Command Prompt - Find and open latest HTML report
for /f "delims=" %f in ('dir /b /o-d reports\nacm_test_report_*.html') do start "" "reports\%f" & goto :done
:done
```

### 8.4 Understand Report Contents

**Report includes:**
- **Summary:** Total tests, passed, failed, success rate
- **Test Details:** For each test:
  - Test name and description
  - RPC type and payload
  - Expected vs actual result
  - Error details (if any)
  - Full RPC reply
  - PASS/FAIL status

---

## Step 9: Analyze Results

### 9.1 Check Test Status

**PASS:** Test result matches expected result (when expected-result is specified)
- ✅ If `expected-result: access-denied` and got `access-denied` → PASS
- ✅ If `expected-result: ok` and operation succeeded → PASS

**FAIL:** Test result doesn't match expected (when expected-result is specified)
- ❌ If `expected-result: access-denied` but got `ok` → FAIL
- ❌ If `expected-result: ok` but got `access-denied` → FAIL

**N/A:** No expected result specified
- ⚪ Test will show actual result without PASS/FAIL evaluation
- Useful when you want to see what the device returns without pre-defining expectations

### 9.2 Review Failed Tests

For each failed test:

1. **Check RPC Reply:**
   - Review the actual RPC reply in the report
   - Verify the RPC was sent correctly

2. **Check Error Details:**
   - Review error-tag, error-message
   - Understand why the operation failed

3. **Verify Expected Result:**
   - Ensure `expected-result` is correct for your NACM configuration
   - Adjust if needed

### 9.3 Common Scenarios

**Scenario 1: All tests PASS**
- ✅ NACM is working as expected
- ✅ Test cases are correctly configured

**Scenario 2: Some tests FAIL**
- Review which tests failed
- Check if NACM rules are configured correctly
- Verify test case expectations match NACM configuration

**Scenario 3: All tests FAIL**
- Check device connection
- Verify NACM is enabled on device
- Review device logs

---

## Step 10: Iterate and Improve

### 10.1 Adjust Test Cases

Based on results, you may need to:

1. **Update expected results:**
   - Change `expected-result` if NACM behavior differs
   - Example: Change `ok` to `access-denied` if user shouldn't have access

2. **Modify RPC payloads:**
   - Update YANG paths
   - Adjust namespaces
   - Fix XML syntax

3. **Add new tests:**
   - Add tests for additional scenarios
   - Test different user roles
   - Test different operations

### 10.2 Re-run Tests

After making changes:

```bash
python main.py --host <device_ip> --username <username> --password <password>
```

Compare new results with previous results.

---

## Step 11: Advanced Usage

### 11.1 Use Custom XML Test File

```bash
python main.py \
    --host <device_ip> \
    --username <username> \
    --password <password> \
    --test-file my_custom_tests.xml
```

### 11.1a Use YANG-Generated Test Cases

```bash
# Generate YANG test cases first
python generate_yang_test_cases.py

# Then use them
python main.py \
    --host <device_ip> \
    --username <username> \
    --password <password> \
    --use-yang
```

**Or specify explicitly:**
```bash
python main.py \
    --host <device_ip> \
    --username <username> \
    --password <password> \
    --test-file yang_test_cases.xml
```

### 11.2 Enable Debug Logging

For detailed debugging:

```bash
python main.py \
    --host <device_ip> \
    --username <username> \
    --password <password> \
    --log-level DEBUG
```

This shows:
- Detailed connection information
- XML being sent
- Responses received
- Internal processing steps

### 11.3 Generate Only HTML Report

```bash
python main.py \
    --host <device_ip> \
    --username <username> \
    --password <password> \
    --report-format html
```

### 11.4 Use Python TESTS Instead of XML

```bash
python main.py \
    --host <device_ip> \
    --username <username> \
    --password <password> \
    --no-xml
```

---

## Quick Reference Commands

### Test Connection
```bash
python test_connection.py <device_ip> <username> <password>
```

### Run Tests (Basic)
```bash
python main.py --host <device_ip> --username <username> --password <password>
```

### Run Tests (Full Options)
```bash
python main.py \
    --host <device_ip> \
    --port 830 \
    --username <username> \
    --password <password> \
    --log-level INFO \
    --report-format both
```

### Generate YANG Test Cases
```bash
python generate_yang_test_cases.py
```

### Run Tests with YANG Test Cases
```bash
python main.py --host 192.168.20.65 --username su --password 1234 --use-yang
```

### View Reports
```bash
# Open HTML report
start reports\nacm_test_report_*.html  # Windows
open reports/*.html  # Mac/Linux
```

---

## Troubleshooting Quick Fixes

| Issue | Quick Fix |
|-------|-----------|
| Connection refused | Check IP, port, firewall |
| Authentication failed | Verify username/password |
| Module not found | Run `pip install -r requirements.txt` |
| XML parse error | Validate XML syntax |
| No test cases found | Check `test_cases.xml` exists and is valid |
| Reports not generated | Check write permissions on `reports/` directory |

**For detailed troubleshooting:** See [TROUBLESHOOTING.md](TROUBLESHOOTING.md)

---

## Next Steps

After successful testing:

1. **Document your test cases** - Keep track of what you're testing
2. **Create test suites** - Organize tests by feature/functionality
3. **Automate testing** - Integrate into CI/CD pipeline
4. **Share results** - Use HTML reports for stakeholders

---

## Summary Checklist

- [ ] Python installed and verified
- [ ] Project directory located
- [ ] Virtual environment created and activated
- [ ] Dependencies installed
- [ ] Connection test passed
- [ ] Test cases prepared:
  - [ ] Option A: Manual test cases reviewed/customized (`test_cases.xml`)
  - [ ] Option B: YANG test cases generated (`yang_test_cases.xml`) - Optional
- [ ] Tests executed successfully
- [ ] Reports generated and viewed
- [ ] Results analyzed
- [ ] Test cases adjusted if needed
- [ ] Re-tested with improvements

---

## Need Help?

- **Connection issues:** See [TROUBLESHOOTING.md](TROUBLESHOOTING.md)
- **XML format:** See [XML_TEST_GUIDE.md](XML_TEST_GUIDE.md)
- **Raw RPC:** See [RAW_RPC_GUIDE.md](RAW_RPC_GUIDE.md)
- **RAD examples:** See [RAD_DEVICE_EXAMPLES.md](RAD_DEVICE_EXAMPLES.md)
- **YANG test cases:** See [YANG_TEST_CASES_GUIDE.md](YANG_TEST_CASES_GUIDE.md)
- **VS Code setup:** See [VSCODE_SETUP.md](VSCODE_SETUP.md)

