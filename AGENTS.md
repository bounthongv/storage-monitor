# AGENTS.md - Storage Monitor Project

## Project Overview

This is a Flask web application that monitors server disk storage and sends email alerts when disk usage exceeds 80%. It runs as a systemd service on Ubuntu at port 5001.

**Main files:**
- `app.py` - Main Flask application with storage monitoring logic
- `templates/index.html` - HTML template for the web UI

## Dependencies

```
flask
psutil
```

Install with: `pip install flask psutil`

## Commands

### Running the Application

```bash
# Development
python app.py

# Production (via systemd)
sudo systemctl start storage-monitor
sudo systemctl status storage-monitor
sudo systemctl restart storage-monitor

# Check logs
sudo journalctl -u storage-monitor.service -b
```

### Testing

There are no automated tests in this project. To test manually:
- Start the app and visit `http://localhost:5001`
- Check storage alerts by filling disk beyond 80%

### Linting

No linting tools configured. Run basic checks manually:
```bash
python -m py_compile app.py  # Syntax check
python -m pyflakes app.py    # If pyflakes installed
```

## Code Style Guidelines

### General Rules

- Use 4 spaces for indentation (Python standard)
- Maximum line length: 100 characters
- Use descriptive variable and function names
- Add docstrings to public functions

### Imports

- Standard library imports first
- Third-party imports second
- Separate with blank lines
- Example:
```python
import logging
import smtplib
import threading
import time
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

import psutil
from flask import Flask, render_template
```

### Naming Conventions

- Functions: `snake_case` (e.g., `get_storage_details`)
- Variables: `snake_case` (e.g., `storage_info`, `last_alert_time`)
- Constants: `UPPER_SNAKE_CASE` (e.g., `EMAIL_SENDER`, `CHECK_INTERVAL`)
- Classes: `PascalCase` (rare in this project)

### Types

- Use type hints for function parameters and return values where beneficial
- Example: `def get_storage_details() -> list[dict]:`

### Error Handling

- Use try/except blocks for operations that may fail
- Log errors with `logger.error()` or `logger.info()`
- Avoid bare except clauses; catch specific exceptions when possible
- Example:
```python
try:
    usage = psutil.disk_usage(partition.mountpoint)
except PermissionError:
    continue  # Skip inaccessible partitions
```

### Logging

- Use the configured logger: `logger = logging.getLogger(__name__)`
- Log levels: DEBUG for verbose, INFO for normal, ERROR for failures
- Include context in log messages

### Functions

- Keep functions focused and reasonably sized
- Use early returns for validation
- Document purpose with docstrings

### Security

- Never commit credentials (passwords, API keys) - use environment variables
- The current code has hardcoded email credentials which should be externalized
- Sanitize user inputs if any are added

### Flask Patterns

- Routes go in `app.py` at top level
- Templates go in `templates/` directory
- Use `render_template()` with context variables

## Configuration

Key constants in `app.py`:
- `EMAIL_SENDER` / `EMAIL_PASSWORD` / `EMAIL_RECEIVER` - Email settings
- `SMTP_SERVER` / `SMTP_PORT` - SMTP configuration
- `ALERT_INTERVAL` - Cooldown between email alerts (seconds)
- `CHECK_INTERVAL` - Background check frequency (seconds)
- Alert threshold: 80% disk usage on root partition

## Systemd Service

The app runs as `storage-monitor.service`. Key settings:
- User: `apis`
- WorkingDirectory: `/home/apis/storage_monitor`
- Port: `5001`
- Auto-restart on failure enabled