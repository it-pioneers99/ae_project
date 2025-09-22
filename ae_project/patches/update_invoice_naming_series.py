"""
Patch to update Sales Invoice naming series for existing invoices
This patch allows you to change the naming series pattern and update existing invoices
"""

import frappe
from frappe.model.document import Document
from frappe.utils import cint, flt, get_datetime, getdate, today
import re

def execute():
    """
    Execute the patch to update invoice naming series
    """
    # Configuration - Modify these values as needed
    OLD_NAMING_SERIES = "SINV-.YYYY.-"  # Current naming series pattern
    NEW_NAMING_SERIES = "INV-.YYYY.-"   # New naming series pattern
    
    # Update naming series counter
    update_naming_series_counter(OLD_NAMING_SERIES, NEW_NAMING_SERIES)
    
    # Update existing invoice names (optional - be careful with this)
    # update_existing_invoice_names(OLD_NAMING_SERIES, NEW_NAMING_SERIES)
    
    frappe.db.commit()

def update_naming_series_counter(old_series, new_series):
    """
    Update the naming series counter in the database
    """
    try:
        # Get current counter value
        current_counter = frappe.db.get_value("Series", old_series, "current")
        
        if current_counter:
            # Create or update the new naming series with the same counter
            frappe.db.sql("""
                INSERT INTO `tabSeries` (name, current)
                VALUES (%s, %s)
                ON DUPLICATE KEY UPDATE current = %s
            """, (new_series, current_counter, current_counter))
            
            frappe.msgprint(f"Updated naming series counter from {old_series} to {new_series}")
        else:
            frappe.msgprint(f"No existing counter found for {old_series}")
            
    except Exception as e:
        frappe.log_error(f"Error updating naming series counter: {str(e)}")
        frappe.throw(f"Failed to update naming series counter: {str(e)}")

def update_existing_invoice_names(old_series, new_series):
    """
    WARNING: This function renames existing invoices. Use with caution!
    Only uncomment and use if you really need to rename existing invoices.
    """
    try:
        # Get all invoices with the old naming series
        invoices = frappe.db.sql("""
            SELECT name FROM `tabSales Invoice` 
            WHERE name LIKE %s
            ORDER BY creation
        """, f"{old_series}%", as_dict=True)
        
        for invoice in invoices:
            old_name = invoice.name
            # Extract the number part and create new name
            number_part = old_name.replace(old_series, "")
            new_name = f"{new_series}{number_part}"
            
            # Check if new name already exists
            if not frappe.db.exists("Sales Invoice", new_name):
                # Rename the document
                frappe.rename_doc("Sales Invoice", old_name, new_name, force=True)
                frappe.msgprint(f"Renamed {old_name} to {new_name}")
            else:
                frappe.msgprint(f"Cannot rename {old_name} - {new_name} already exists")
                
    except Exception as e:
        frappe.log_error(f"Error renaming invoices: {str(e)}")
        frappe.throw(f"Failed to rename invoices: {str(e)}")

def get_naming_series_info():
    """
    Get information about current naming series
    """
    series_info = frappe.db.sql("""
        SELECT name, current FROM `tabSeries` 
        WHERE name LIKE 'SINV%' OR name LIKE 'INV%'
        ORDER BY name
    """, as_dict=True)
    
    return series_info

def reset_naming_series_counter(series_name, new_counter_value=1):
    """
    Reset a naming series counter to a specific value
    """
    try:
        frappe.db.sql("""
            UPDATE `tabSeries` 
            SET current = %s 
            WHERE name = %s
        """, (new_counter_value, series_name))
        
        frappe.msgprint(f"Reset {series_name} counter to {new_counter_value}")
        frappe.db.commit()
        
    except Exception as e:
        frappe.log_error(f"Error resetting naming series counter: {str(e)}")
        frappe.throw(f"Failed to reset naming series counter: {str(e)}")