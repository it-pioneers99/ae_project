# Nginx Server Name Conflict Resolution for ERPNext

## Problem
You're getting this warning:
```
nginx: [warn] conflicting server name "mnc.pioneers-holding.link" on 0.0.0.0:80, ignored
```

This means nginx found multiple server blocks with the same `server_name` directive, which can cause unpredictable behavior.

## Common Causes in ERPNext

1. **Duplicate site configurations** - Multiple site configs pointing to the same domain
2. **Multiple nginx configuration files** - Both main nginx.conf and site-specific configs
3. **Incorrect site setup** - Same site configured multiple times

## How to Fix

### Step 1: Locate nginx configuration files
```bash
# Find main nginx config
nginx -T 2>/dev/null | grep -A 5 -B 5 "mnc.pioneers-holding.link"

# Check common ERPNext nginx locations
ls -la /etc/nginx/sites-available/
ls -la /etc/nginx/sites-enabled/
ls -la /etc/nginx/conf.d/
```

### Step 2: Check for duplicate server blocks
```bash
# Search for all occurrences of the domain
grep -r "mnc.pioneers-holding.link" /etc/nginx/
```

### Step 3: Common ERPNext nginx file locations
- `/etc/nginx/sites-available/` - Available site configurations
- `/etc/nginx/sites-enabled/` - Active site configurations (usually symlinks)
- `/etc/nginx/conf.d/` - Additional configuration files
- `/home/frappe/frappe-bench/config/nginx.conf` - ERPNext bench nginx config

### Step 4: Fix the conflict

#### Option A: Remove duplicate site configuration
```bash
# If you have duplicate site configs, remove one
sudo rm /etc/nginx/sites-enabled/duplicate-site-config
sudo nginx -t
sudo systemctl reload nginx
```

#### Option B: Check ERPNext site configuration
```bash
# Check if site exists multiple times
bench --site mnc.pioneers-holding.link list-apps
bench --site mnc.pioneers-holding.link show-config

# If site doesn't exist, create it properly
bench new-site mnc.pioneers-holding.link
```

#### Option C: Check nginx configuration syntax
```bash
# Test nginx configuration
sudo nginx -t

# If test passes, reload nginx
sudo systemctl reload nginx
```

### Step 5: Verify the fix
```bash
# Test nginx configuration again
sudo nginx -t

# Check if warnings are gone
sudo nginx -t 2>&1 | grep -i warn

# Reload nginx if no errors
sudo systemctl reload nginx
```

## ERPNext Specific Commands

If you're using ERPNext bench:

```bash
# Navigate to your bench directory
cd /home/frappe/frappe-bench

# Check nginx configuration
bench config nginx

# Generate nginx configuration for all sites
bench setup nginx

# Restart nginx
sudo systemctl restart nginx
```

## Prevention

1. **Use unique domain names** for each site
2. **Don't create multiple configurations** for the same domain
3. **Use ERPNext bench commands** to manage sites instead of manual nginx configuration
4. **Regularly check** for duplicate configurations

## Troubleshooting

If the issue persists:

1. **Check all nginx config files** for the domain name
2. **Verify site exists** in ERPNext bench
3. **Check for typos** in domain names
4. **Ensure only one active configuration** per domain
5. **Use nginx -T** to see the complete configuration

## Example of correct ERPNext nginx configuration

```nginx
upstream mnc.pioneers-holding.link {
    server 127.0.0.1:8000;
}

server {
    listen 80;
    server_name mnc.pioneers-holding.link;
    
    location / {
        proxy_pass http://mnc.pioneers-holding.link;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

Remember: Only ONE server block should have `server_name mnc.pioneers-holding.link` for each port (80, 443).