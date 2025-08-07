#!/usr/bin/env python3
"""
GFWList Update Script
Fetches upstream GFWList and merges with local additions
"""

import json
import os
import sys
from datetime import datetime
from pathlib import Path
from typing import List
import urllib.request
import urllib.error


def load_config(config_file: str = "config.json") -> dict:
    """Load configuration from JSON file"""
    try:
        with open(config_file, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Config file {config_file} not found")
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(f"Invalid JSON in config file: {e}")
        sys.exit(1)


def log_message(message: str, log_file: str = None):
    """Log message with timestamp"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_entry = f"[{timestamp}] {message}"
    print(log_entry)
    
    if log_file:
        with open(log_file, 'a', encoding='utf-8') as f:
            f.write(log_entry + "\n")




def fetch_upstream_list(url: str) -> List[str]:
    """Fetch upstream GFWList content"""
    try:
        with urllib.request.urlopen(url, timeout=30) as response:
            content = response.read().decode('utf-8')
            return content.splitlines()
    except urllib.error.URLError as e:
        raise Exception(f"Failed to fetch upstream list: {e}")
    except Exception as e:
        raise Exception(f"Error processing upstream content: {e}")


def load_local_additions(file_path: str) -> List[str]:
    """Load local additions, filtering out comments and empty lines"""
    additions = []
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#'):
                    additions.append(line)
    except FileNotFoundError:
        log_message(f"Local additions file {file_path} not found, creating empty file")
        Path(file_path).touch()
    
    return additions


def merge_lists(upstream_lines: List[str], local_additions: List[str]) -> List[str]:
    """Merge upstream list with local additions, avoiding duplicates"""
    # Find the insertion point (after header, before whitelist)
    merged = []
    header_end = 0
    whitelist_start = len(upstream_lines)
    
    # Find header end and whitelist start
    for i, line in enumerate(upstream_lines):
        if line.strip().startswith('!') or line.strip().startswith('['):
            header_end = i + 1
        elif '################Whitelist Start' in line:
            whitelist_start = i
            break
    
    # Add header
    merged.extend(upstream_lines[:header_end])
    
    # Add upstream rules (before whitelist)
    upstream_rules = upstream_lines[header_end:whitelist_start]
    merged.extend(upstream_rules)
    
    # Add local additions if any
    if local_additions:
        merged.append("!")
        merged.append("! === Local Additions ===")
        merged.append("!")
        
        # Remove duplicates while preserving order
        existing_rules = set(upstream_rules)
        for addition in local_additions:
            if addition not in existing_rules:
                merged.append(addition)
                existing_rules.add(addition)
    
    # Add whitelist and footer
    merged.extend(upstream_lines[whitelist_start:])
    
    return merged


def write_merged_list(content: List[str], output_file: str):
    """Write merged content to output file"""
    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            for line in content:
                f.write(line + '\n')
    except Exception as e:
        raise Exception(f"Failed to write output file: {e}")


def main():
    """Main update function"""
    config = load_config()
    
    upstream_url = config['upstream_url']
    output_file = config['output_file']
    local_additions_file = config['local_additions_file']
    log_file = config.get('log_file')
    
    log_message("Starting GFWList update process", log_file)
    
    try:
        
        # Fetch upstream content
        log_message(f"Fetching upstream list from {upstream_url}", log_file)
        upstream_lines = fetch_upstream_list(upstream_url)
        log_message(f"Downloaded {len(upstream_lines)} lines from upstream", log_file)
        
        # Load local additions
        local_additions = load_local_additions(local_additions_file)
        log_message(f"Loaded {len(local_additions)} local additions", log_file)
        
        # Merge lists
        merged_content = merge_lists(upstream_lines, local_additions)
        log_message(f"Merged content contains {len(merged_content)} total lines", log_file)
        
        # Write output
        write_merged_list(merged_content, output_file)
        log_message(f"Successfully updated {output_file}", log_file)
        
        # Print summary
        print(f"\nUpdate Summary:")
        print(f"- Upstream lines: {len(upstream_lines)}")
        print(f"- Local additions: {len(local_additions)}")
        print(f"- Total merged lines: {len(merged_content)}")
        print(f"- Output file: {output_file}")
        
    except Exception as e:
        log_message(f"Update failed: {e}", log_file)
        sys.exit(1)


if __name__ == "__main__":
    main()