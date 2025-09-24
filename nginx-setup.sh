#!/bin/bash

# Nginx Configuration Setup Script for ERPNext
# This script helps you apply the clean nginx configuration

echo "=== Nginx Configuration Setup for ERPNext ==="
echo

# Check if running as root
if [ "$EUID" -ne 0 ]; then
    echo "Please run this script as root (use sudo)"
    exit 1
fi

# Backup current nginx configuration
echo "1. Backing up current nginx configuration..."
if [ -f /etc/nginx/nginx.conf ]; then
    cp /etc/nginx/nginx.conf /etc/nginx/nginx.conf.backup.$(date +%Y%m%d_%H%M%S)
    echo "   ✓ Backup created at /etc/nginx/nginx.conf.backup.$(date +%Y%m%d_%H%M%S)"
else
    echo "   ⚠ No existing nginx.conf found"
fi

# Check which configuration to use
echo
echo "Choose configuration:"
echo "1) Clean consolidated configuration (recommended)"
echo "2) Separate domains configuration"
echo "3) Test current configuration only"
read -p "Enter choice (1-3): " choice

case $choice in
    1)
        echo
        echo "2. Applying clean consolidated configuration..."
        if [ -f /workspace/nginx-clean.conf ]; then
            cp /workspace/nginx-clean.conf /etc/nginx/sites-available/erpnext
            ln -sf /etc/nginx/sites-available/erpnext /etc/nginx/sites-enabled/erpnext
            echo "   ✓ Clean configuration applied"
        else
            echo "   ✗ nginx-clean.conf not found in /workspace/"
            exit 1
        fi
        ;;
    2)
        echo
        echo "2. Applying separate domains configuration..."
        if [ -f /workspace/nginx-separate-domains.conf ]; then
            cp /workspace/nginx-separate-domains.conf /etc/nginx/sites-available/erpnext
            ln -sf /etc/nginx/sites-available/erpnext /etc/nginx/sites-enabled/erpnext
            echo "   ✓ Separate domains configuration applied"
        else
            echo "   ✗ nginx-separate-domains.conf not found in /workspace/"
            exit 1
        fi
        ;;
    3)
        echo
        echo "2. Testing current configuration..."
        ;;
    *)
        echo "Invalid choice. Exiting."
        exit 1
        ;;
esac

# Test nginx configuration
echo
echo "3. Testing nginx configuration..."
if nginx -t; then
    echo "   ✓ Nginx configuration test passed"
    
    if [ "$choice" != "3" ]; then
        echo
        echo "4. Reloading nginx..."
        if systemctl reload nginx; then
            echo "   ✓ Nginx reloaded successfully"
            echo
            echo "=== Configuration Applied Successfully ==="
            echo "Your ERPNext sites should now be accessible at:"
            echo "  - https://mnc.pioneers-holding.link"
            echo "  - https://rac.pioneers-holding.link"
            echo "  - https://phc.pioneers-holding.link"
            echo "  - https://test.pioneers-holding.link"
        else
            echo "   ✗ Failed to reload nginx"
            echo "   Check nginx status: systemctl status nginx"
        fi
    else
        echo
        echo "=== Configuration Test Complete ==="
        echo "No changes were made. Configuration is valid."
    fi
else
    echo "   ✗ Nginx configuration test failed"
    echo "   Please check the configuration and try again"
    exit 1
fi

echo
echo "=== Setup Complete ==="