#!/usr/bin/env python3
"""
Print clients connected to one or more switches (by name) from Cisco Catalyst Center over the last X days.
Strictly read-only. Output is terminal-padded CSV.
"""
import argparse
import getpass
import requests
import sys
import csv
from io import StringIO
from datetime import datetime, timedelta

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

def get_clients_over_time(ip, port, token, switch_name, days):
    # The API only allows a max 7-day range per request
    max_days = 7
    all_batches = []
    end = datetime.utcnow()
    start = end - timedelta(days=days)
    current_start = start
    headers = {"X-Auth-Token": token}
    while current_start < end:
        current_end = min(current_start + timedelta(days=max_days), end)
        start_epoch = int(current_start.timestamp() * 1000)
        end_epoch = int(current_end.timestamp() * 1000)
        url = f"https://{ip}:{port}/dna/data/api/v1/clients?connectedNetworkDeviceName={switch_name}&startTime={start_epoch}&endTime={end_epoch}"
        try:
            response = requests.get(url, headers=headers, verify=False, timeout=15)
            response.raise_for_status()
            batch = response.json().get("response", [])
            all_batches.append((current_start, current_end, batch))
        except requests.exceptions.RequestException as e:
            print(f"[ERROR] Failed to get clients for {switch_name} ({current_start} to {current_end}): {e}", file=sys.stderr)
            if hasattr(e, 'response') and e.response is not None:
                print(f"[ERROR] Response body: {e.response.text}", file=sys.stderr)
        current_start = current_end
    return all_batches

def print_clients_summary(clients, switch_name):
    if not clients:
        print(f"No clients found for switch: {switch_name}")
        return
    print(f"{'Client Name':25} {'IP Address':15} {'Status/Last Seen':30} {'VLAN':8} {'Interface':21} {'Duplex/Speed':15}")
    print("-"*117)
    for c in clients:
        name = c.get('name') or c.get('userId') or c.get('username') or c.get('macAddress') or ''
        ip = c.get('ipv4Address') or (c.get('ipv6Addresses')[0] if c.get('ipv6Addresses') else '') or ''
        # Status/Last Seen
        status = c.get('connectionStatus') or ''
        if not status and c.get('lastUpdatedTime'):
            try:
                from datetime import datetime
                status = datetime.utcfromtimestamp(int(c['lastUpdatedTime'])/1000).strftime('%Y-%m-%d %H:%M:%S')
            except Exception:
                status = str(c.get('lastUpdatedTime'))
        elif status and status.lower() != 'connected' and c.get('lastUpdatedTime'):
            try:
                from datetime import datetime
                last_seen = datetime.utcfromtimestamp(int(c['lastUpdatedTime'])/1000).strftime('%Y-%m-%d %H:%M:%S')
                status = f"{status} ({last_seen})"
            except Exception:
                pass
        vlan = ''
        if c.get('connection'):
            vlan = c['connection'].get('vlanId') or ''
        interface = ''
        duplex = ''
        speed = ''
        if c.get('connectedNetworkDevice'):
            interface = c['connectedNetworkDevice'].get('interfaceName') or ''
            duplex = c['connectedNetworkDevice'].get('duplexMode') or ''
            speed = c['connectedNetworkDevice'].get('interfaceSpeed') or ''
        duplex_speed = f"{duplex}/{speed}" if duplex or speed else ''
        print(f"{str(name)[:25]:25} {str(ip)[:15]:15} {str(status)[:30]:30} {str(vlan)[:8]:8} {str(interface)[:21]:21} {str(duplex_speed)[:15]:15}")

def main():
    parser = argparse.ArgumentParser(description="Print clients connected to specified switch(es) over the last X days from Catalyst Center.")
    parser.add_argument("--ip", required=True, help="Catalyst Center IP address")
    parser.add_argument("--port", required=True, help="Catalyst Center port (e.g., 443)")
    parser.add_argument("--username", required=True, help="Username for Catalyst Center")
    parser.add_argument("--switch", required=True, nargs='+', help="Switch name(s) to query")
    parser.add_argument("--days", required=True, type=int, help="Number of days in the past to query")
    args = parser.parse_args()

    if args.days > 30:
        print("[ERROR] Cannot request more than 30 days of history due to API limitation.", file=sys.stderr)
        sys.exit(1)

    password = getpass.getpass("Password: ")
    token = get_token(args.ip, args.port, args.username, password)
    for switch_name in args.switch:
        print(f"\n=== Clients for switch: {switch_name} (last {args.days} days) ===")
        batches = get_clients_over_time(args.ip, args.port, token, switch_name, args.days)
        for batch_start, batch_end, clients in batches:
            print(f"\n--- Results for {batch_start.strftime('%Y-%m-%d %H:%M:%S')} to {batch_end.strftime('%Y-%m-%d %H:%M:%S')} ---")
            print_clients_summary(clients, switch_name)

if __name__ == "__main__":
    main()
