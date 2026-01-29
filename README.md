# Catalyst Center Client Scripts

This repository contains Python CLI tools for querying Cisco Catalyst Center (formerly DNA Center) for client information in a strictly read-only manner.

## Scripts

- `cc_auth.py`: Authenticate and retrieve an API token from Catalyst Center.
- `cc_clients_now.py`: Print clients currently connected to one or more switches (by name).
- `cc_clients_history.py`: Print clients connected to one or more switches over the last X days (up to 30 days, in 7-day batches).

## Features
- Read-only: No changes are made to Catalyst Center.
- Secure: Prompts for username and password at runtime.
- Flexible: Accepts switch names, IP/port, and time range as arguments.
- Output: Terminal-padded, human-readable summary per client.

## Usage

```bash
# Print current clients for a switch
python3 cc_clients_now.py --ip <CATALYST_CENTER_IP> --port <PORT> --username <USERNAME> --switch <SWITCH_NAME>

# Print client history for a switch over the last 7 days
python3 cc_clients_history.py --ip <CATALYST_CENTER_IP> --port <PORT> --username <USERNAME> --switch <SWITCH_NAME> --days 7
```

- You will be prompted for your password securely.
- You can specify multiple switch names with repeated `--switch` arguments.
- For history, `--days` must be 30 or less (API limitation).

## Requirements
- Python 3.6+
- `requests` library (`pip install requests`)

## License
MIT
