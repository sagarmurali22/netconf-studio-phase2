# NETCONF Studio User Manual

**Version:** 1.0.0  
**Date:** December 2025  
**Document Status:** Release  

---

## Table of Contents

1.  [Introduction](#1-introduction)
2.  [System Requirements](#2-system-requirements)
3.  [Installation Guide](#3-installation-guide)
4.  [Getting Started](#4-getting-started)
5.  [Customer Selection](#5-customer-selection)
6.  [Running Test Suites](#6-running-test-suites)
7.  [Single RPC Mode](#7-single-rpc-mode)
8.  [Manual RPC Mode](#8-manual-rpc-mode)
9.  [Report Management](#9-report-management)
10. [Connection Settings](#10-connection-settings)
11. [Configuration Files](#11-configuration-files)
12. [Troubleshooting Guide](#12-troubleshooting-guide)
13. [Appendix](#13-appendix)

---

## 1. Introduction

**NETCONF Studio** is a specialized graphical user interface (GUI) designed for testing and verifying NETCONF implementations on network devices. It streamlines the process of running NACM (Network Configuration Access Control Model) verification suites, executing ad-hoc RPCs, and analyzing device responses.

### Key Features
*   **Intuitive GUI**: Clean, light-themed interface built for ease of use.
*   **Automated Test Suites**: Run pre-configured test suites for specific customers (e.g., AT&T, Frontier).
*   **Single RPC Execution**: Select and run individual methods from a suite to isolate behaviors.
*   **Manual RPC Mode**: Advanced editor for crafting and sending custom raw XML payloads.
*   **Report Management**: Built-in history viewer to open, manage, and delete HTML test reports.
*   **Threaded Execution**: Background processing ensures the UI remains responsive during long test runs.

### Target Audience
*   **QA Engineers**: For validating firmware releases against NACM requirements.
*   **Network Developers**: For debugging RPC handlers and access control logic.
*   **Integrators**: For verifying device compliance before deployment.

---

## 2. System Requirements

Ensure your system meets the following requirements before installation:

*   **Operating System**: Windows 10 or Windows 11 (64-bit).
*   **Processor**: Intel Core i5 or equivalent recommended.
*   **RAM**: 4 GB minimum (8 GB recommended).
*   **Disk Space**: 200 MB free space for application and reports.
*   **Network**: Active network connection to the target NETCONF device (SSH/Port 830).

**Dependencies**:
The standard installer includes all necessary runtime components, including the Python runtime, `PySide6` framework, and `ncclient` library. No external Python installation is required for the standalone version.

---

## 3. Installation Guide

### Running the Installer
1.  Download the latest `NETCONF Studio Installer.exe` from the official release location.
2.  Double-click the installer to launch the setup wizard.
3.  Follow the on-screen instructions to select the installation directory (Default: `C:\Program Files\NETCONF Studio`).
4.  Optionally, check the box to **Create a Desktop Shortcut**.

### First-Run Behavior
*   Upon first launch, the application will create a `config` folder and a `reports` folder in the installation directory if they do not exist.
*   Default connection settings will be generated in `config/settings.json`.

---

## 4. Getting Started

### Launching the Application
Double-click the **NETCONF Studio** icon on your desktop or run `NETCONF Studio.exe` from the installation folder.

### GUI Layout
The interface is divided into two main areas:

1.  **Sidebar (Left)**: Provides navigation between primary modules.
    *   **Run Tests**: The main dashboard for executing full validation suites.
    *   **Single RPC**: A tool for isolating and testing specific commands.
    *   **Reports**: Use this to view and manage legacy test results.
    *   **Settings**: Configure global connection parameters.

2.  **Content Area (Right)**: Displays the active workspace based on the selected sidebar module.

### Light Theme
The application utilizes a professional light theme designed for readability in office environments, featuring high-contrast text and clear button indicators.

---

## 5. Customer Selection

NETCONF Studio supports dynamic configuration for different customer requirements.

*   Located at the top of the **Run Tests** and **Single RPC** pages.
*   The **Customer Dropdown** is populated from `config/app_settings.json`.
*   **Available Options**:
    *   **AT&T**: Loads the AT&T specific test suite (`AT&T_rpc.xml`).
    *   **Frontier**: Loads the Frontier specific test suite (`frontier_rpc.xml`).
    *   **Custom File**: Allows loading an external XML test file (if enabled in settings).

*Note: Selecting a customer automatically loads the corresponding RPC definitions into the application context.*

---

## 6. Running Test Suites

Use this module to validate an entire set of requirements in one go.

1.  **Navigate** to the **Run Tests** page.
2.  **Select Customer**: Choose the target customer (e.g., "AT&T").
3.  **Run Tests**: Click the green **Run Tests** button.
4.  **Monitor Progress**:
    *   The **Live Console** will display real-time logs of each test case being executed.
    *   A **Progress Bar** indicates completion status.
5.  **View Report**:
    *   Once execution finishes, an **Open Report** button will appear on the right.
    *   Clicking this will launch the detailed HTML report in your default web browser.

---

## 7. Single RPC Mode

Use this mode to debug specific failures or verify single commands.

1.  **Navigate** to the **Single RPC** page.
2.  **Select Customer**: This loads the relevant suite into memory.
3.  **Select RPC**: Use the second dropdown to choose a specific test case (e.g., `get-config-running`).
4.  **Load RPC**: Click **Load RPC** to populate the **RPC Request** editor with the XML payload defined in the suite.
5.  **Edit (Optional)**: You can modify the XML in the editor area if you need to tweak parameters.
6.  **Run RPC**: Click **Run RPC**.
7.  **Analysis**:
    *   **Status Label**: Shows `ACCESS GRANTED` (Green), `ACCESS DENIED` (Orange), or `FAILED` (Red).
    *   **RPC Reply**: The right-hand panel displays the full XML response from the device.

---

## 8. Manual RPC Mode

For advanced users who need to send arbitrary XML execution.

1.  **Navigate** to the **Single RPC** page.
2.  **Clear Selection**: Ensure "Select RPC..." is chosen or simply overwrite the editor content.
3.  **Input XML**: Paste your raw `rpc` payload into the **RPC Request** editor.
    *   *Note: usage of `<rpc>` wrapper is optional; the client handles it if missing, but cleaner raw execution includes it.*
4.  **Run RPC**: Click **Run RPC**.
5.  **Result**: The application bypasses the test suite logic and sends your XML string directly to the device `ssh` channel.

**Example Payload:**
```xml
<get-config>
  <source><running/></source>
</get-config>
```

---

## 9. Report Management

The **Reports** module acts as a history center for all test artifacts.

*   **View Reports**: The list displays all generated `.html` reports, sorted by date (newest first).
*   **Open**: Double-click any item or select it and click **Open Selected**.
*   **Delete**:
    *   **Delete Selected**: Removes the highlighted file. requires confirmation.
    *   **Clear History**: **WARNING**. Deletes ALL report files in the `reports/` directory. Requires explicit confirmation.

**File Storage**: Reports are stored in `<InstallDir>/reports/`. Filenames follow the pattern: `test_report_YYYY-MM-DD_HH-MM-SS.html`.

---

## 10. Connection Settings

Configure the target device parameters here. These settings persist across application restarts.

*   **Host**: IP address of the NETCONF server.
*   **Port**: Default is `830`.
*   **Username**: SSH username (e.g., `admin`).
*   **Password**: SSH password.

**Saving**: Click **Save Connection Settings** to write changes to disk (`config/settings.json`).

*Security Note: Credentials are stored in plain text in the `config/settings.json` file on the local machine. Ensure appropriate file system permissions are set for shared computers.*

---

## 11. Configuration Files

Advanced users can customize the application behavior by editing JSON files in the `config/` directory.

### `app_settings.json`
Controls UI behavior and customer lists.
```json
{
  "visible_customers": ["AT&T", "Frontier", "Orange"],
  "enable_custom_rpc": true
}
```

### `settings.json`
Stores the default connection parameters used by the Test Worker.

### `*_rpc.xml`
The XML files in the root directory (e.g., `AT&T_rpc.xml`) define the test cases loaded by the application. These can be edited to add or remove test cases from the standard suites.

---

## 12. Troubleshooting Guide

| Issue | Possible Cause | Solution |
| :--- | :--- | :--- |
| **Connection Failed** | Incorrect IP/Port or Firewall blocking. | Verify ping to device. Check Port 830 is open. Check credentials in Settings. |
| **"Access Granted" when expecting "Denied"** | NACM rules not configured on device. | Ensure NACM is enabled on the DUT (`<nacm:enable-nacm>true</...>`). |
| **Empty RPC Request in Report** | Empty editor content. | Ensure you clicked "Load RPC" or typed XML before running. |
| **Application Crash on Launch** | Corrupt config files. | Delete `config/settings.json` and restart. The app will recreate defaults. |
| **Script/XML Error in Console** | Malformed XML payload. | Validate your XML syntax. Ensure tags are matched. |

---

## 13. Appendix

### Glossary
*   **NACM**: Network Configuration Access Control Model (RFC 8341).
*   **RPC**: Remote Procedure Call. The mechanism used by NETCONF.
*   **DUT**: Device Under Test.
*   **PySide6**: The GUI framework used to build this application (Qt for Python).

### Standard Folder Structure
```
NETCONF Studio/
├── NETCONF Studio.exe
├── gui_main.py (source)
├── config/
│   ├── app_settings.json
│   └── settings.json
├── reports/
│   ├── test_report_....html
│   └── single_test_report_....html
└── AT&T_rpc.xml
```

---
**End of Document**
