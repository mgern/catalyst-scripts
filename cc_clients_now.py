#!/usr/bin/env python3
"""
Print clients currently connected to one or more switches (by name) from Cisco Catalyst Center.
Strictly read-only. Output is terminal-padded CSV.
"""
import argparse
import getpass
import requests
import sys
import csv
from io import StringIO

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

def get_clients(ip, port, token, switch_name):
    url = f"https://{ip}:{port}/dna/data/api/v1/clients?connectedNetworkDeviceName={switch_name}"
    headers = {"X-Auth-Token": token}
    try:
        response = requests.get(url, headers=headers, verify=False, timeout=15)
        response.raise_for_status()
        return response.json().get("response", [])
    except Exception as e:
        print(f"[ERROR] Failed to get clients for {switch_name}: {e}", file=sys.stderr)
        return []

def print_clients_summary(clients, switch_name):
    if not clients:
        print(f"No clients found for switch: {switch_name}")
        return
    # Print header
    print(f"{'Client Name':25} {'IP Address':15} {'VLAN':8} {'Interface':20} {'Duplex/Speed':15}")
    print("-"*86)
    for c in clients:
        # Name: prefer 'name', fallback to 'userId', 'username', or 'macAddress'
        name = c.get('name') or c.get('userId') or c.get('username') or c.get('macAddress') or ''
        ip = c.get('ipv4Address') or (c.get('ipv6Addresses')[0] if c.get('ipv6Addresses') else '') or ''
        vlan = ''
        if c.get('connection'):
            vlan = c['connection'].get('vlanId') or ''
        # Interface: from connectedNetworkDevice.interfaceName
        interface = ''
        duplex = ''
        speed = ''
        if c.get('connectedNetworkDevice'):
            interface = c['connectedNetworkDevice'].get('interfaceName') or ''
            duplex = c['connectedNetworkDevice'].get('duplexMode') or ''
            speed = c['connectedNetworkDevice'].get('interfaceSpeed') or ''
        duplex_speed = f"{duplex}/{speed}" if duplex or speed else ''
        print(f"{str(name)[:25]:25} {str(ip)[:15]:15} {str(vlan)[:8]:8} {str(interface)[:21]:21} {str(duplex_speed)[:15]:15}")

def main():
    parser = argparse.ArgumentParser(description="Print clients currently connected to specified switch(es) from Catalyst Center.")
    parser.add_argument("--ip", required=True, help="Catalyst Center IP address")
    parser.add_argument("--port", required=True, help="Catalyst Center port (e.g., 443)")
    parser.add_argument("--username", required=True, help="Username for Catalyst Center")
    parser.add_argument("--switch", required=True, nargs='+', help="Switch name(s) to query")
    args = parser.parse_args()

    password = getpass.getpass("Password: ")
    token = get_token(args.ip, args.port, args.username, password)
    for switch_name in args.switch:
        print(f"\n=== Clients for switch: {switch_name} ===")
        clients = get_clients(args.ip, args.port, token, switch_name)
        print_clients_summary(clients, switch_name)

if __name__ == "__main__":
    main()
