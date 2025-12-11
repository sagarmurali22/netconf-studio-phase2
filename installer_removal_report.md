# Installer Removal Report

The following files and directories have been backed up to `backup/installer-preserve/` and will be removed or modified to support the web-first distribution.

| File/Path | Action | Reason |
|DIrectory | Action | Reason |
|---|---|---|
| `Test_functions 1/Test_functions/NETCONF Studio.spec` | REMOVE | PyInstaller spec file for building Windows EXE. |
| `Test_functions 1/Test_functions/build/` | REMOVE | Intermediate build artifacts from PyInstaller. |
| `Test_functions 1/Test_functions/dist/` | REMOVE | Distribution folder containing the built EXE. |
