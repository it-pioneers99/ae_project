# Deleted Sales Invoices Restore Scripts

This module provides functionality to retrieve and restore deleted Sales Invoice documents from the last 24 hours in ERPNext.

## Features

1. **Server Scripts** - Backend functions to handle deleted invoice operations
2. **Client Scripts** - Frontend interface with action buttons
3. **Scheduled Task** - Automatic restoration of deleted invoices
4. **Manual Restoration** - User-triggered restoration with selection options

## Files Created

### 1. Server Scripts (`api.py`)
- `get_deleted_sales_invoices_last_day()` - Retrieves deleted invoices from last 24 hours
- `restore_deleted_sales_invoices()` - Restores all deleted invoices from last 24 hours
- `restore_specific_deleted_sales_invoice(deleted_doc_name)` - Restores a specific invoice

### 2. Client Scripts (`public/js/sales_invoice.js`)
- Action buttons in Sales Invoice list view
- Dialog interfaces for viewing and restoring deleted invoices
- Progress tracking for bulk restoration

### 3. Scheduled Task (`restore_deleted_invoices.py`)
- `execute()` - Scheduled task function
- `manual_restore()` - Manual execution function
- `get_deleted_invoices_count()` - Count deleted invoices

## Installation & Setup

### 1. Update Hooks
The `hooks.py` file has been updated to include the Sales Invoice client script:
```python
doctype_js = {
    "Project" : "public/js/project.js",
    "Sales Invoice" : "public/js/sales_invoice.js"
}
```

### 2. Set Up Scheduled Task (Optional)
To enable automatic restoration, add this to your `hooks.py`:
```python
scheduler_events = {
    "hourly": [
        "ae_project.restore_deleted_invoices.execute"
    ]
}
```

### 3. Permissions
Ensure users have the following permissions:
- **System Manager Role** - Required for restoring deleted documents
- **Sales Invoice** - Read/Write permissions
- **Deleted Document** - Read permissions

## Usage

### 1. Manual Restoration via UI

1. Navigate to **Sales Invoice** list view
2. Click **"Restore Deleted Invoices (Last 24h)"** button
3. Select invoices to restore or check "Restore All Invoices"
4. Click **"Restore"** to restore selected invoices

### 2. View Deleted Invoices

1. Navigate to **Sales Invoice** list view
2. Click **"View Deleted Invoices (Last 24h)"** button
3. View list of deleted invoices (read-only)

### 3. Server Script Execution

#### Get Deleted Invoices
```python
import frappe
deleted_invoices = frappe.call('ae_project.api.get_deleted_sales_invoices_last_day')
print(deleted_invoices)
```

#### Restore All Deleted Invoices
```python
import frappe
result = frappe.call('ae_project.api.restore_deleted_sales_invoices')
print(result)
```

#### Restore Specific Invoice
```python
import frappe
result = frappe.call('ae_project.api.restore_specific_deleted_sales_invoice', {
    'deleted_doc_name': 'DEL-2024-00001'
})
print(result)
```

### 4. Scheduled Task Execution

#### Manual Execution
```python
from ae_project.restore_deleted_invoices import manual_restore
result = manual_restore()
print(result)
```

#### Check Deleted Invoices Count
```python
from ae_project.restore_deleted_invoices import get_deleted_invoices_count
count = get_deleted_invoices_count()
print(f"Deleted invoices in last 24h: {count}")
```

## API Response Format

### Success Response
```json
{
    "status": "success",
    "restored_count": 3,
    "restored_invoices": [
        {
            "original_name": "DEL-2024-00001",
            "restored_name": "SINV-2024-00001",
            "deletion_time": "2024-01-15 10:30:00",
            "deleted_by": "Administrator"
        }
    ],
    "message": "Successfully restored 3 deleted Sales Invoices from the last 24 hours."
}
```

### Error Response
```json
{
    "status": "error",
    "message": "Error restoring deleted sales invoices: [error details]"
}
```

## Important Notes

1. **Time Window**: Scripts only work with invoices deleted in the last 24 hours
2. **Permissions**: Only users with System Manager role can restore deleted documents
3. **Naming**: Restored documents will have new names according to the naming series
4. **Status**: Restored documents will be in Draft status
5. **Logging**: All operations are logged for audit purposes

## Troubleshooting

### Common Issues

1. **Permission Denied**
   - Ensure user has System Manager role
   - Check Sales Invoice permissions

2. **No Deleted Invoices Found**
   - Verify invoices were deleted within last 24 hours
   - Check if invoices were permanently deleted

3. **Restoration Failed**
   - Check ERPNext logs for detailed error messages
   - Ensure document data is not corrupted

### Debug Mode

Enable debug mode in ERPNext to see detailed logs:
```python
frappe.conf.developer_mode = 1
```

## Customization

### Change Time Window
To change from 24 hours to a different period, modify the `add_days` function:
```python
# For 48 hours
time_threshold = add_days(now_datetime(), -2)

# For 1 week
time_threshold = add_days(now_datetime(), -7)
```

### Add Email Notifications
Add email notifications after successful restoration:
```python
frappe.sendmail(
    recipients=['admin@company.com'],
    subject='Deleted Invoices Restored',
    message=f'Successfully restored {restored_count} deleted invoices.'
)
```

## Security Considerations

1. **Access Control**: Restrict access to restoration functions
2. **Audit Trail**: All restoration activities are logged
3. **Validation**: Validate user permissions before restoration
4. **Rate Limiting**: Consider implementing rate limiting for bulk operations

## Support

For issues or questions regarding this implementation, please check:
1. ERPNext documentation
2. Frappe framework documentation
3. System logs for error details