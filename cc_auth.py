#!/usr/bin/env python3
"""
CLI tool to authenticate with Cisco Catalyst Center and provide a session token for read-only API calls.
This script is a template for other read-only client query scripts.
"""
import argparse
import getpass
import requests
import sys

def get_token(ip, port, username, password):
    url = f"https://{ip}:{port}/dna/system/api/v1/auth/token"
    try:
        response = requests.post(
            url,
            auth=(username, password),
            verify=False,  # WARNING: Insecure, for demo only. Use CA bundle in production.
            timeout=10
        )
        response.raise_for_status()
        return response.json().get("Token")
    except Exception as e:
        print(f"[ERROR] Authentication failed: {e}", file=sys.stderr)
        sys.exit(1)

def main():
    parser = argparse.ArgumentParser(description="Authenticate to Catalyst Center and get API token.")
    parser.add_argument("--ip", required=True, help="Catalyst Center IP address")
    parser.add_argument("--port", required=True, help="Catalyst Center port (e.g., 443)")
    parser.add_argument("--username", required=True, help="Username for Catalyst Center")
    args = parser.parse_args()

    password = getpass.getpass("Password: ")
    token = get_token(args.ip, args.port, args.username, password)
    if token:
        print(f"[INFO] Successfully authenticated. Token: {token[:8]}... (truncated)")
    else:
        print("[ERROR] Failed to retrieve token.", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
