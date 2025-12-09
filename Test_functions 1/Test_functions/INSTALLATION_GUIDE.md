# NETCONF Studio - Quick Start Guide

This guide will help you install and use the **NETCONF Studio** application.

---

## 1. Installation

**No complex setup required.**

1.  **Locate the File**: Find the `NETCONF Studio.exe` file (or the Installer) you received.
2.  **Launch**: Double-click the file to start the application.
3.  *(Optional)*: You can right-click the file and choose "Send to > Desktop (create shortcut)" for easy access later.

> **Note**: If you see a "Windows protected your PC" popup, click **More info** -> **Run anyway**. This happens because the custom application is not signed by Microsoft.

---

## 2. Configuration (First Run)

Before running tests, you must configure the connection to your test device (DUT).

1.  Click **Settings** in the left sidebar.
2.  Enter your device details:
    *   **Host**: IP address of the NETCONF server (e.g., `192.168.1.10`).
    *   **Port**: Usually `830`.
    *   **Username / Password**: SSH Login credentials.
3.  Click **Save Connection Settings**.

![Connection Settings](docs/images/settings.png)

---

## 3. Running Test Suites

Once connected, you can verify your device's NACM implementation.

1.  Click **Run Tests** in the sidebar.
2.  Select your **Customer Suite** (e.g., "AT&T") from the dropdown.
3.  Click the Green **Run Tests** button.
4.  Watch the **Console** for live progress.
5.  When finished, click **Open Report** to view the HTML results.

![Run Tests Screen](docs/images/run_tests.png)

---

## 4. Troubleshooting

*   **Connection Failed?** Check that your PC can ping the Host IP and that Port 830 is open.
*   **Missing Features?** Ensure you are running the latest version of the `.exe`.
