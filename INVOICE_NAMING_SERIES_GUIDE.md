# ERPNext Invoice Naming Series Change Guide

This guide explains how to change the naming series for existing invoices in ERPNext using the custom patches provided.

## Overview

The naming series in ERPNext determines how documents are automatically numbered. For Sales Invoices, the default series is typically `SINV-.YYYY.-` (e.g., SINV-2024-0001). This guide provides multiple approaches to change this naming series.

## Files Created

1. **`update_invoice_naming_series.py`** - Basic patch for simple naming series changes
2. **`invoice_naming_series_migration.py`** - Comprehensive migration script with multiple options
3. **`naming_series_config.py`** - Configuration management and utilities

## Quick Start

### Option 1: Simple Naming Series Change (Recommended)

1. **Edit the migration script**:
   ```python
   # In invoice_naming_series_migration.py, modify these lines:
   OLD_SERIES = "SINV-.YYYY.-"      # Your current series
   NEW_SERIES = "INV-.YYYY.-"       # Your desired new series
   MIGRATION_TYPE = "change_series"  # Keep this as is
   ```

2. **Run the patch**:
   ```bash
   bench --site your-site-name migrate
   ```

### Option 2: Reset Counter Only

If you want to keep the same series but reset the counter:

1. **Edit the migration script**:
   ```python
   MIGRATION_TYPE = "reset_counter"
   NEW_SERIES = "SINV-.YYYY.-"      # Your series name
   RESET_TO_VALUE = 1                # Reset to this number
   ```

2. **Run the patch**:
   ```bash
   bench --site your-site-name migrate
   ```

## Detailed Configuration Options

### 1. Change Naming Series Pattern

**What it does**: Changes the naming series pattern while preserving the counter value.

**Configuration**:
```python
MIGRATION_TYPE = "change_series"
OLD_SERIES = "SINV-.YYYY.-"      # Current pattern
NEW_SERIES = "INV-.YYYY.-"       # New pattern
```

**Result**: 
- Old: SINV-2024-0001, SINV-2024-0002, ...
- New: INV-2024-0001, INV-2024-0002, ...

### 2. Reset Counter

**What it does**: Resets the counter for a naming series to start from a specific number.

**Configuration**:
```python
MIGRATION_TYPE = "reset_counter"
NEW_SERIES = "INV-.YYYY.-"       # Series to reset
RESET_TO_VALUE = 1                # New starting number
```

### 3. Rename Existing Invoices (Advanced)

**⚠️ WARNING**: This will rename existing invoices. Use with extreme caution!

**Configuration**:
```python
MIGRATION_TYPE = "rename_existing"
RENAME_EXISTING = True            # Set to True to enable
OLD_SERIES = "SINV-.YYYY.-"      # Current pattern
NEW_SERIES = "INV-.YYYY.-"       # New pattern
```

**Result**: All existing invoices will be renamed from the old pattern to the new pattern.

## Manual Console Commands

You can also run these commands directly in the ERPNext console:

### Show Current Naming Series
```python
# In ERPNext console
from ae_project.patches.invoice_naming_series_migration import manual_show_series_info
manual_show_series_info()
```

### Change Naming Series Manually
```python
# In ERPNext console
from ae_project.patches.invoice_naming_series_migration import manual_change_series
manual_change_series("SINV-.YYYY.-", "INV-.YYYY.-")
```

### Reset Counter Manually
```python
# In ERPNext console
from ae_project.patches.invoice_naming_series_migration import manual_reset_counter
manual_reset_counter("INV-.YYYY.-", 1)
```

## Naming Series Patterns

### Supported Patterns

- `INV-.YYYY.-` - Year-based: INV-2024-0001, INV-2024-0002, ...
- `INV-.YYYY.-.MM.-` - Year and month: INV-2024-01-0001, INV-2024-01-0002, ...
- `INV-.YYYY.-.MM.-.DD.-` - Year, month, and day: INV-2024-01-15-0001, ...

### Pattern Components

- `INV` - Static prefix
- `.YYYY.` - 4-digit year
- `.MM.` - 2-digit month
- `.DD.` - 2-digit day
- `.` - Separator (required at the end)

## Safety Considerations

### Before Making Changes

1. **Backup your database**:
   ```bash
   bench --site your-site-name backup
   ```

2. **Test in a development environment first**

3. **Check existing invoices**:
   ```python
   # Count invoices with current series
   frappe.db.sql("SELECT COUNT(*) FROM `tabSales Invoice` WHERE name LIKE 'SINV%'")
   ```

### After Making Changes

1. **Verify the changes**:
   ```python
   # Check new series counter
   frappe.db.get_value("Series", "INV-.YYYY.-", "current")
   ```

2. **Test creating a new invoice** to ensure the new series works

## Troubleshooting

### Common Issues

1. **"Series already exists" error**:
   - The new naming series already exists in the database
   - Solution: Use a different series name or reset the existing one

2. **"Cannot rename invoice" error**:
   - Another invoice with the target name already exists
   - Solution: Check for naming conflicts or use a different pattern

3. **Counter not updating**:
   - The series might be locked or in use
   - Solution: Restart the ERPNext server and try again

### Recovery

If something goes wrong:

1. **Restore from backup**:
   ```bash
   bench --site your-site-name restore backup-file-path
   ```

2. **Manual counter reset**:
   ```python
   # Reset counter manually
   frappe.db.sql("UPDATE `tabSeries` SET current = 1 WHERE name = 'YOUR_SERIES'")
   ```

## Advanced Usage

### Custom Naming Series Logic

You can add custom logic in the `custom_naming_series_logic()` function:

```python
def custom_naming_series_logic():
    # Create multiple series for different invoice types
    series_configs = [
        {"name": "INV-STD-.YYYY.-", "start_counter": 1},
        {"name": "INV-PRO-.YYYY.-", "start_counter": 1},
        {"name": "INV-URG-.YYYY.-", "start_counter": 1},
    ]
    
    for config in series_configs:
        # Implementation here
        pass
```

### Integration with Custom Doctypes

If you have custom doctypes that reference Sales Invoices, you may need to update them as well:

```python
# Example: Update references in custom doctype
frappe.db.sql("""
    UPDATE `tabYour Custom Doctype` 
    SET invoice_reference = REPLACE(invoice_reference, 'SINV-', 'INV-')
    WHERE invoice_reference LIKE 'SINV%'
""")
```

## Support

If you encounter issues:

1. Check the ERPNext logs: `bench --site your-site-name logs`
2. Check the patch execution logs
3. Verify database permissions
4. Ensure the site is in maintenance mode during changes

## Best Practices

1. **Always backup before making changes**
2. **Test in development environment first**
3. **Use descriptive naming series patterns**
4. **Document your naming conventions**
5. **Monitor the changes after implementation**
6. **Keep the old series for a period before removing it**

---

**Note**: This guide assumes you have basic knowledge of ERPNext and Python. If you're unsure about any step, consult with your ERPNext administrator or developer.