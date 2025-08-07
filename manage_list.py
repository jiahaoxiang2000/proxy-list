#!/usr/bin/env python3
"""
GFWList Management Script
Provides utilities for managing the proxy list
"""

import argparse
import json
import os
import sys
from datetime import datetime


def load_config(config_file: str = "config.json") -> dict:
    """Load configuration from JSON file"""
    try:
        with open(config_file, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Config file {config_file} not found")
        sys.exit(1)




def add_domain(domain: str, local_additions_file: str):
    """Add a domain to local additions"""
    if not domain:
        print("Domain cannot be empty")
        sys.exit(1)
    
    # Validate domain format
    if not domain.replace('.', '').replace('-', '').replace('*', '').isalnum():
        print("Invalid domain format")
        sys.exit(1)
    
    # Read existing additions
    existing = set()
    if os.path.exists(local_additions_file):
        with open(local_additions_file, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#'):
                    existing.add(line)
    
    # Check if already exists
    domain_rule = f"||{domain}^" if not domain.startswith('||') else domain
    if domain in existing or domain_rule in existing:
        print(f"Domain {domain} already exists in local additions")
        return
    
    # Add domain
    with open(local_additions_file, 'a', encoding='utf-8') as f:
        f.write(f"||{domain}^\n")
    
    print(f"Added {domain} to local additions")


def remove_domain(domain: str, local_additions_file: str):
    """Remove a domain from local additions"""
    if not os.path.exists(local_additions_file):
        print("Local additions file not found")
        sys.exit(1)
    
    # Read all lines
    lines = []
    found = False
    with open(local_additions_file, 'r', encoding='utf-8') as f:
        for line in f:
            line_clean = line.strip()
            if line_clean and not line_clean.startswith('#'):
                if domain in line_clean:
                    found = True
                    continue  # Skip this line
            lines.append(line)
    
    if not found:
        print(f"Domain {domain} not found in local additions")
        return
    
    # Write back
    with open(local_additions_file, 'w', encoding='utf-8') as f:
        f.writelines(lines)
    
    print(f"Removed {domain} from local additions")


def show_status(config: dict):
    """Show current status"""
    output_file = config['output_file']
    local_additions_file = config['local_additions_file']
    log_file = config.get('log_file')
    
    print("GFWList Status:")
    print(f"  Output file: {output_file}")
    
    if os.path.exists(output_file):
        stat = os.stat(output_file)
        size = stat.st_size
        modified = datetime.fromtimestamp(stat.st_mtime)
        print(f"  Last modified: {modified.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"  File size: {size:,} bytes")
        
        # Count lines
        with open(output_file, 'r', encoding='utf-8') as f:
            line_count = sum(1 for _ in f)
        print(f"  Total lines: {line_count:,}")
    else:
        print("  Status: Not found")
    
    print(f"\n  Local additions file: {local_additions_file}")
    if os.path.exists(local_additions_file):
        with open(local_additions_file, 'r', encoding='utf-8') as f:
            additions = [line.strip() for line in f if line.strip() and not line.startswith('#')]
        print(f"  Local additions: {len(additions)}")
    else:
        print("  Local additions: File not found")
    
    if log_file and os.path.exists(log_file):
        print(f"\n  Last update log:")
        with open(log_file, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            if lines:
                print(f"    {lines[-1].strip()}")


def main():
    """Main management function"""
    parser = argparse.ArgumentParser(description='GFWList Management Tool')
    parser.add_argument('command', choices=['status', 'add', 'remove'],
                       help='Command to execute')
    parser.add_argument('--domain', help='Domain for add/remove commands')
    
    args = parser.parse_args()
    config = load_config()
    
    if args.command == 'status':
        show_status(config)
    
    elif args.command == 'add':
        if not args.domain:
            print("--domain argument required for add command")
            sys.exit(1)
        add_domain(args.domain, config['local_additions_file'])
    
    elif args.command == 'remove':
        if not args.domain:
            print("--domain argument required for remove command")
            sys.exit(1)
        remove_domain(args.domain, config['local_additions_file'])


if __name__ == "__main__":
    main()