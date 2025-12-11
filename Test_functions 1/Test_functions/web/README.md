# NETCONF Studio Web App

This directory contains the web-based interface for NETCONF Studio.

## Prerequisites

- Python 3.7+
- Dependencies listed in `requirements.txt`

## Installation

1. Navigate to this directory (or the parent directory)
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Running the App

From the `Test_functions 1/Test_functions/` directory:

```bash
uvicorn web.app:app --reload
```

The API will be available at `http://127.0.0.1:8000`.
API Documentation: `http://127.0.0.1:8000/docs`.
