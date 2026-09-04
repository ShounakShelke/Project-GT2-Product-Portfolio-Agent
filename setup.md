# Project GT2 - Run Guide

This guide explains how to run the backend for Project GT2.

## Prerequisites
- Python 3.10+
- The virtual environment (`.venv`) must be initialized in the `apps\backend` directory.

## How to Run the Backend

You can run the backend using one of the following methods:

### Method 1: Single-Click Script (Recommended)
Simply double-click or execute the `run_backend.ps1` file located in the root of the project.
If you are running it from a PowerShell terminal:
```powershell
.\run_backend.ps1
```

### Method 2: Manual Execution
If you prefer to start the server manually, make sure you change your directory to `apps\backend` first, because the virtual environment is located there.

```powershell
cd apps\backend
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```
*(Do not run this directly from the root `Project GT2` directory, otherwise PowerShell won't find the `.venv` folder).*
