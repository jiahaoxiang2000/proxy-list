# GFWList Proxy Management

A project for maintaining a merged proxy list that combines the upstream [GFWList](https://github.com/gfwlist/gfwlist) with local custom additions, automatically updated weekly.

## Overview

This project provides an automated system to:
- Fetch the latest GFWList from upstream weekly
- Merge it with your custom domain additions
- Maintain logs of updates
- Provide management utilities for easy maintenance

## Quick Start

1. **Manual Update**: Run the update script to fetch and merge the latest list:
   ```bash
   python3 update_list.py
   ```

2. **Add Custom Domains**: Add your custom blocked domains:
   ```bash
   python3 manage_list.py add --domain example.com
   ```

3. **Check Status**: View current status and statistics:
   ```bash
   python3 manage_list.py status
   ```

## File Structure

- `list.txt` - Main merged proxy list (auto-generated)
- `local-additions.txt` - Your custom domains to add to the list
- `config.json` - Configuration settings
- `update.log` - Update history and logs

## Configuration

Edit `config.json` to customize settings:

```json
{
    "upstream_url": "https://raw.githubusercontent.com/gfwlist/gfwlist/master/list.txt",
    "output_file": "list.txt",
    "local_additions_file": "local-additions.txt",
    "log_file": "update.log",
    "update_frequency": "weekly"
}
```

## Usage

### Automatic Updates

The system automatically updates weekly via GitHub Actions. The workflow:
1. Fetches the latest upstream GFWList
2. Merges with your local additions
3. Commits changes if any updates were made

### Manual Management

#### Update List
```bash
# Update from upstream and merge with local additions
python3 update_list.py
```

#### Manage Local Domains
```bash
# Add a domain to your local additions
python3 manage_list.py add --domain blocked-site.com

# Remove a domain from local additions
python3 manage_list.py remove --domain unblocked-site.com

# View current status
python3 manage_list.py status
```



### Adding Custom Domains

You can add custom domains in two ways:

1. **Via command line** (recommended):
   ```bash
   python3 manage_list.py add --domain example.com
   ```

2. **Manual editing**: Edit `local-additions.txt` directly:
   ```
   # Local additions to the GFWList
   # Add your custom domains/URLs here, one per line
   ||example.com^
   ||another-blocked-site.net^
   *.social-media-site.com
   ```

### List Format

The merged list follows the standard GFWList/AutoProxy format:
- `||domain.com^` - Block domain and all subdomains
- `|http://example.com` - Block specific URL
- `@@||whitelist.com^` - Whitelist (allow) domain
- `!` - Comments
- `/regex/` - Regular expression rules

## Automation

### GitHub Actions

The included workflow (`.github/workflows/update-gfwlist.yml`) automatically:
- Runs every Monday at 02:00 UTC
- Can be triggered manually from GitHub Actions tab
- Creates commits only when changes are detected
- Provides detailed summaries of updates

### Local Automation

For local automation, add to crontab:
```bash
# Update every Monday at 2 AM
0 2 * * 1 cd /path/to/proxy-list && python3 update_list.py
```


## Troubleshooting

### Common Issues

1. **Network errors during update**:
   - Check internet connection
   - Verify upstream URL is accessible
   - Check for corporate firewall blocking the request

2. **Permission errors**:
   - Ensure scripts are executable: `chmod +x *.py`
   - Check file permissions for config and data files

3. **Format issues**:
   - Some upstream entries may not follow strict format rules
   - This is normal and doesn't affect functionality
   - Check your local additions manually for proper format

### Logs

Check `update.log` for detailed update history and error messages:
```bash
tail -f update.log  # Follow live updates
cat update.log      # View full log
```
