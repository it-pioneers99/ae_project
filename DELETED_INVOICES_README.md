# Deleted Sales Invoices Management

This ERPNext customization provides functionality to retrieve and restore deleted sales invoices from the last 1 day.

## Features

- **Retrieve Deleted Invoices**: Get a list of all sales invoices that were deleted in the last 24 hours
- **Restore Invoices**: Restore selected deleted invoices back to their submitted state
- **User-Friendly Interface**: Easy-to-use dialog with checkboxes for selection
- **Bulk Operations**: Select and restore multiple invoices at once

## How to Use

### From Project Form
1. Open any Project document
2. Click the "Manage" button in the toolbar
3. Select "Deleted Sales Invoices" from the dropdown
4. A dialog will open showing all deleted invoices from the last day
5. Select the invoices you want to restore
6. Click "Restore Selected" to restore them

### From Sales Invoice Form
1. Open any Sales Invoice document
2. Click the "Manage" button in the toolbar
3. Select "Deleted Sales Invoices" from the dropdown
4. Follow the same steps as above

## Technical Details

### Server-Side Functions (api.py)

1. **`get_deleted_sales_invoices_last_day()`**
   - Retrieves all sales invoices with `docstatus = 2` (deleted) from the last 24 hours
   - Returns invoice details including name, customer, posting date, grand total, etc.

2. **`restore_deleted_sales_invoice(invoice_name)`**
   - Restores a single deleted sales invoice by changing `docstatus` from 2 to 1
   - Includes error handling and validation

3. **`restore_multiple_deleted_sales_invoices(invoice_names)`**
   - Restores multiple deleted sales invoices in batch
   - Returns detailed results for each invoice

### Client-Side Functions (project.js)

1. **`show_deleted_sales_invoices_dialog(frm)`**
   - Initiates the process by calling the server function
   - Opens the management dialog

2. **`display_deleted_invoices_dialog(data)`**
   - Creates and displays the user interface dialog
   - Shows invoice details in a table format with checkboxes

3. **`restore_selected_invoices(dialog)`**
   - Handles the restoration of selected invoices
   - Includes confirmation dialog and progress indicators

## Installation

1. The functionality is automatically available after the app is installed
2. The client script is loaded for both Project and Sales Invoice doctypes
3. No additional configuration is required

## Security

- All server functions are properly whitelisted with `@frappe.whitelist()`
- Error handling is implemented to prevent system crashes
- User permissions are respected (uses `ignore_permissions=True` only for restoration)

## Error Handling

- Validates that invoices are actually deleted before attempting restoration
- Provides detailed error messages for failed operations
- Logs errors for debugging purposes
- Shows success/failure counts for bulk operations

## Notes

- Only invoices deleted in the last 24 hours are shown
- The restoration process changes the `docstatus` from 2 (deleted) to 1 (submitted)
- All operations are logged for audit purposes
- The interface is responsive and user-friendly