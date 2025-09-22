// Client Script for Sales Invoice - Deleted Documents Management
frappe.listview_settings['Sales Invoice'] = {
    onload: function(listview) {
        // Add custom button to restore deleted sales invoices
        listview.page.add_inner_button(__('Restore Deleted Invoices (Last 24h)'), function() {
            show_deleted_invoices_dialog();
        }, __('<b>Restore</b>'));
        
        // Add button to view deleted invoices without restoring
        listview.page.add_inner_button(__('View Deleted Invoices (Last 24h)'), function() {
            show_deleted_invoices_list();
        }, __('<b>View</b>'));
    }
};

// Function to show deleted invoices dialog with restore options
function show_deleted_invoices_dialog() {
    frappe.call({
        method: 'ae_project.api.get_deleted_sales_invoices_last_day',
        callback: function(response) {
            if (response.message && response.message.length > 0) {
                show_deleted_invoices_restore_dialog(response.message);
            } else {
                frappe.msgprint({
                    title: __('No Deleted Invoices'),
                    message: __('No Sales Invoices were deleted in the last 24 hours.'),
                    indicator: 'blue'
                });
            }
        }
    });
}

// Function to show deleted invoices list (view only)
function show_deleted_invoices_list() {
    frappe.call({
        method: 'ae_project.api.get_deleted_sales_invoices_last_day',
        callback: function(response) {
            if (response.message && response.message.length > 0) {
                show_deleted_invoices_view_dialog(response.message);
            } else {
                frappe.msgprint({
                    title: __('No Deleted Invoices'),
                    message: __('No Sales Invoices were deleted in the last 24 hours.'),
                    indicator: 'blue'
                });
            }
        }
    });
}

// Dialog to show deleted invoices with restore options
function show_deleted_invoices_restore_dialog(deleted_invoices) {
    const table_fields = [
        {
            fieldtype: "Data",
            fieldname: "original_name",
            label: __("Original Name"),
            read_only: 1,
            in_list_view: 1,
            columns: 2
        },
        {
            fieldtype: "Datetime",
            fieldname: "deletion_time",
            label: __("Deleted At"),
            read_only: 1,
            in_list_view: 1,
            columns: 2
        },
        {
            fieldtype: "Data",
            fieldname: "deleted_by",
            label: __("Deleted By"),
            read_only: 1,
            in_list_view: 1,
            columns: 2
        }
    ];

    const dialog = new frappe.ui.Dialog({
        title: __("Restore Deleted Sales Invoices (Last 24 Hours)"),
        fields: [
            {
                fieldname: "deleted_invoices",
                fieldtype: "Table",
                cannot_add_rows: true,
                cannot_delete_rows: true,
                in_place_edit: false,
                reqd: 1,
                data: deleted_invoices,
                fields: table_fields
            },
            {
                fieldname: "restore_all",
                fieldtype: "Check",
                label: __("Restore All Invoices"),
                default: 0
            }
        ],
        primary_action: function() {
            const selected_invoices = dialog.fields_dict.deleted_invoices.grid.get_selected_children();
            const restore_all = dialog.fields_dict.restore_all.get_value();
            
            if (restore_all) {
                // Restore all deleted invoices
                frappe.call({
                    method: 'ae_project.api.restore_deleted_sales_invoices',
                    callback: function(response) {
                        if (response.message.status === 'success') {
                            frappe.msgprint({
                                title: __('Success'),
                                message: response.message.message,
                                indicator: 'green'
                            });
                            // Refresh the list view
                            frappe.set_route('List', 'Sales Invoice');
                        } else {
                            frappe.msgprint({
                                title: __('Error'),
                                message: response.message.message,
                                indicator: 'red'
                            });
                        }
                    }
                });
            } else if (selected_invoices.length > 0) {
                // Restore selected invoices
                restore_selected_invoices(selected_invoices);
            } else {
                frappe.msgprint({
                    title: __('No Selection'),
                    message: __('Please select invoices to restore or check "Restore All Invoices".'),
                    indicator: 'orange'
                });
            }
            dialog.hide();
        },
        primary_action_label: __('Restore'),
        secondary_action: function() {
            dialog.hide();
        },
        secondary_action_label: __('Cancel')
    });
    
    dialog.show();
}

// Dialog to show deleted invoices (view only)
function show_deleted_invoices_view_dialog(deleted_invoices) {
    const table_fields = [
        {
            fieldtype: "Data",
            fieldname: "original_name",
            label: __("Original Name"),
            read_only: 1,
            in_list_view: 1,
            columns: 2
        },
        {
            fieldtype: "Datetime",
            fieldname: "deletion_time",
            label: __("Deleted At"),
            read_only: 1,
            in_list_view: 1,
            columns: 2
        },
        {
            fieldtype: "Data",
            fieldname: "deleted_by",
            label: __("Deleted By"),
            read_only: 1,
            in_list_view: 1,
            columns: 2
        }
    ];

    const dialog = new frappe.ui.Dialog({
        title: __("Deleted Sales Invoices (Last 24 Hours)"),
        fields: [
            {
                fieldname: "deleted_invoices",
                fieldtype: "Table",
                cannot_add_rows: true,
                cannot_delete_rows: true,
                in_place_edit: false,
                reqd: 1,
                data: deleted_invoices,
                fields: table_fields
            }
        ],
        primary_action: function() {
            dialog.hide();
        },
        primary_action_label: __('Close')
    });
    
    dialog.show();
}

// Function to restore selected invoices
function restore_selected_invoices(selected_invoices) {
    let restored_count = 0;
    let errors = [];
    
    // Show progress dialog
    const progress_dialog = new frappe.ui.Dialog({
        title: __('Restoring Invoices...'),
        fields: [
            {
                fieldtype: "HTML",
                fieldname: "progress_html",
                options: `<div id="progress-content">Restoring ${selected_invoices.length} invoices...</div>`
            }
        ]
    });
    progress_dialog.show();
    
    // Restore each selected invoice
    selected_invoices.forEach((invoice, index) => {
        frappe.call({
            method: 'ae_project.api.restore_specific_deleted_sales_invoice',
            args: {
                deleted_doc_name: invoice.original_name
            },
            callback: function(response) {
                if (response.message.status === 'success') {
                    restored_count++;
                } else {
                    errors.push({
                        invoice: invoice.original_name,
                        error: response.message.message
                    });
                }
                
                // Update progress
                const progress_html = document.getElementById('progress-content');
                if (progress_html) {
                    progress_html.innerHTML = `Restored ${restored_count} of ${selected_invoices.length} invoices...`;
                }
                
                // Check if all invoices have been processed
                if (index === selected_invoices.length - 1) {
                    progress_dialog.hide();
                    
                    if (restored_count > 0) {
                        frappe.msgprint({
                            title: __('Success'),
                            message: `Successfully restored ${restored_count} out of ${selected_invoices.length} invoices.`,
                            indicator: 'green'
                        });
                        // Refresh the list view
                        frappe.set_route('List', 'Sales Invoice');
                    }
                    
                    if (errors.length > 0) {
                        let error_message = 'Some invoices could not be restored:\n';
                        errors.forEach(error => {
                            error_message += `- ${error.invoice}: ${error.error}\n`;
                        });
                        frappe.msgprint({
                            title: __('Partial Success'),
                            message: error_message,
                            indicator: 'orange'
                        });
                    }
                }
            }
        });
    });
}