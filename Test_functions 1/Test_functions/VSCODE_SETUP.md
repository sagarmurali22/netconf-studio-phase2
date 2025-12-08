# VS Code Setup Guide - NACM Testing Framework

This guide provides step-by-step instructions for running the NACM Testing Framework in Visual Studio Code.

## Prerequisites

- Visual Studio Code installed
- Python 3.7 or higher installed
- Access to a RAD device with NETCONF enabled

---

## Step 1: Open Project in VS Code

1. **Open VS Code**
2. **File → Open Folder** (or press `Ctrl+K Ctrl+O`)
3. Navigate to the `Test_functions` folder
4. Click **Select Folder**

You should now see the project structure in the VS Code Explorer sidebar.

---

## Step 2: Install Python Extension (if not already installed)

1. Click the **Extensions** icon in the sidebar (or press `Ctrl+Shift+X`)
2. Search for **"Python"** (by Microsoft)
3. Click **Install** if not already installed
4. Reload VS Code if prompted

---

## Step 3: Select Python Interpreter

1. Press `Ctrl+Shift+P` to open the Command Palette
2. Type **"Python: Select Interpreter"**
3. Select your Python interpreter (Python 3.7+)
   - If you don't see it, click **"Enter interpreter path..."** and browse to your Python executable

---

## Step 4: Create Virtual Environment (Recommended)

1. Open the integrated terminal in VS Code:
   - **Terminal → New Terminal** (or press `` Ctrl+` ``)
2. Create a virtual environment:
   ```bash
   python -m venv venv
   ```
3. Activate the virtual environment:
   - **Windows PowerShell:**
     ```powershell
     .\venv\Scripts\Activate.ps1
     ```
   - **Windows Command Prompt:**
     ```cmd
     venv\Scripts\activate.bat
     ```
   - **Linux/Mac:**
     ```bash
     source venv/bin/activate
     ```
4. You should see `(venv)` in your terminal prompt

---

## Step 5: Install Dependencies

In the VS Code terminal (with virtual environment activated), run:

```bash
pip install -r requirements.txt
```

Wait for the installation to complete. You should see `ncclient` and its dependencies installed.

---

## Step 6: Configure Test Cases

You can define test cases in **two ways**:

### Option A: XML File (Recommended)

1. **Open** `test_cases.xml` in VS Code (create it if it doesn't exist)
2. **Edit** the XML to define your test cases
3. **Save** the file (`Ctrl+S`)

Example XML structure:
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

**Benefits of XML:**
- Better XML syntax highlighting in VS Code
- Easier to manage complex RPC payloads
- Cleaner separation of test definitions

See `XML_TEST_GUIDE.md` for detailed XML examples.

### Option B: Python File

1. **Open** `nacm_testing/tests.py` in VS Code
2. **Edit** the `TESTS` list to define your test cases
3. **Save** the file (`Ctrl+S`)

Example test case structure:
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

---

## Step 7: Configure Device Connection

You have two options:

### Option A: Command Line Arguments (Recommended)

Create a VS Code launch configuration (see Step 8) or run directly in terminal.

### Option B: Edit main.py Directly

Temporarily modify `main.py` to hardcode connection details (for testing only):

```python
# In main.py, replace argparse with:
args = argparse.Namespace(
    host="192.168.1.100",      # Your device IP
    port=830,
    username="admin",           # Your username
    password="secret",          # Your password
    hostkey_verify=False,
    log_level="INFO",
    report_format="both",
    report_dir="reports"
)
```

---

## Step 8: Create VS Code Launch Configuration

1. **Create** a `.vscode` folder in the project root (if it doesn't exist)
2. **Create** a file named `launch.json` in the `.vscode` folder
3. **Copy** the configuration from the `launch.json` file provided in this project
4. **Edit** the connection parameters (host, username, password) in the launch configuration

---

## Step 9: Run the Script

### Method 1: Using Launch Configuration (Easiest)

1. Click the **Run and Debug** icon in the sidebar (or press `Ctrl+Shift+D`)
2. Select **"NACM Test - Default Config"** from the dropdown (if configured)
3. Click the **green play button** (or press `F5`)
4. The script will run and output will appear in the **Debug Console**

### Method 2: Using Terminal (Recommended)

1. Open the integrated terminal (`` Ctrl+` ``)
2. Make sure your virtual environment is activated (you should see `(venv)`)
3. Run the script:
   ```bash
   python main.py --host 192.168.1.100 --username admin --password secret
   ```
   Replace with your actual device credentials.

**Additional options:**
```bash
# Use custom XML test file
python main.py --host 192.168.1.100 --username admin --password secret --test-file my_tests.xml

# Force Python TESTS list (disable XML)
python main.py --host 192.168.1.100 --username admin --password secret --no-xml

# Generate only HTML report
python main.py --host 192.168.1.100 --username admin --password secret --report-format html
```

### Method 3: Using Python Interactive

1. Open `main.py`
2. Right-click in the editor
3. Select **"Run Python File in Terminal"**
4. You'll need to modify the script to accept input or use launch configuration

---

## Step 10: View Results

1. **Check the terminal output** for execution summary
2. **Open the `reports/` folder** in VS Code Explorer
3. **Open** the generated report file:
   - Markdown: `nacm_test_report_YYYYMMDD_HHMMSS.md`
   - HTML: `nacm_test_report_YYYYMMDD_HHMMSS.html`
4. **Right-click** on the HTML file and select **"Open with Live Server"** (if you have the extension) or **"Reveal in File Explorer"** to open in your browser

---

## Step 11: Debugging (Optional)

If you encounter issues:

1. **Set breakpoints** by clicking in the gutter (left of line numbers)
2. **Start debugging** with `F5`
3. **Step through code** using:
   - `F10` - Step Over
   - `F11` - Step Into
   - `Shift+F11` - Step Out
   - `F5` - Continue

---

## Troubleshooting

### Issue: "ModuleNotFoundError: No module named 'ncclient'"

**Solution:**
- Make sure virtual environment is activated
- Run `pip install -r requirements.txt` again
- Verify Python interpreter is set correctly

### Issue: "Connection refused" or "Connection timeout"

**Solution:**
- Verify device IP address and port (default: 830)
- Check firewall settings
- Ensure NETCONF is enabled on the device
- Verify SSH credentials

### Issue: "Host key verification failed"

**Solution:**
- Add `--hostkey-verify` flag to the command
- Or set `hostkey_verify=True` in the launch configuration

### Issue: Script runs but no reports generated

**Solution:**
- Check if `reports/` folder exists (it should be created automatically)
- Look for error messages in the terminal
- Verify test cases are defined in `tests.py`

---

## Quick Reference

| Action | Shortcut |
|--------|----------|
| Open Terminal | `` Ctrl+` `` |
| Run/Debug | `F5` |
| Stop Debugging | `Shift+F5` |
| Command Palette | `Ctrl+Shift+P` |
| Save All | `Ctrl+K S` |

---

## Next Steps

- Customize test cases in `nacm_testing/tests.py`
- Modify launch configurations for different devices/users
- Review generated reports in the `reports/` folder
- Extend the framework with additional test cases

---

## Additional VS Code Extensions (Optional)

- **Python** - Core Python support (required)
- **Python Docstring Generator** - Auto-generate docstrings
- **XML Tools** - Better XML editing support
- **Markdown Preview Enhanced** - Preview Markdown reports
- **Live Server** - Preview HTML reports

