"""
Comprehensive migration script for Sales Invoice naming series changes
This script provides multiple options for managing invoice naming series
"""

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import cint, flt, get_datetime, getdate, today, add_days
import re
from datetime import datetime

def execute():
    """
    Main execution function - modify the parameters below as needed
    """
    
    # ===== CONFIGURATION SECTION - MODIFY THESE VALUES =====
    
    # Option 1: Simple naming series change (recommended)
    MIGRATION_TYPE = "change_series"  # Options: change_series, reset_counter, rename_existing, custom
    
    # Current and new naming series patterns
    OLD_SERIES = "SINV-.YYYY.-"      # Current series pattern
    NEW_SERIES = "INV-.YYYY.-"       # New series pattern
    
    # For reset_counter option
    RESET_TO_VALUE = 1                # Reset counter to this value
    
    # For rename_existing option (WARNING: This will rename existing invoices)
    RENAME_EXISTING = False           # Set to True only if you want to rename existing invoices
    
    # ===== END CONFIGURATION SECTION =====
    
    try:
        if MIGRATION_TYPE == "change_series":
            change_naming_series(OLD_SERIES, NEW_SERIES)
            
        elif MIGRATION_TYPE == "reset_counter":
            reset_naming_series_counter(NEW_SERIES, RESET_TO_VALUE)
            
        elif MIGRATION_TYPE == "rename_existing":
            if RENAME_EXISTING:
                rename_existing_invoices(OLD_SERIES, NEW_SERIES)
            else:
                frappe.msgprint("RENAME_EXISTING is set to False. No invoices will be renamed.")
                
        elif MIGRATION_TYPE == "custom":
            # Add your custom logic here
            custom_naming_series_logic()
            
        else:
            frappe.throw(f"Invalid migration type: {MIGRATION_TYPE}")
            
        frappe.db.commit()
        frappe.msgprint("Naming series migration completed successfully!")
        
    except Exception as e:
        frappe.log_error(f"Error in naming series migration: {str(e)}")
        frappe.throw(f"Migration failed: {str(e)}")

def change_naming_series(old_series, new_series):
    """
    Change the naming series pattern while preserving the counter
    """
    try:
        # Get current counter value
        current_counter = frappe.db.get_value("Series", old_series, "current")
        
        if current_counter is not None:
            # Create new series with same counter
            frappe.db.sql("""
                INSERT INTO `tabSeries` (name, current)
                VALUES (%s, %s)
                ON DUPLICATE KEY UPDATE current = %s
            """, (new_series, current_counter, current_counter))
            
            # Optionally remove old series (uncomment if needed)
            # frappe.db.sql("DELETE FROM `tabSeries` WHERE name = %s", old_series)
            
            frappe.msgprint(f"Successfully changed naming series from {old_series} to {new_series}")
            frappe.msgprint(f"Counter value: {current_counter}")
            
        else:
            # Create new series with counter starting from 1
            frappe.db.sql("""
                INSERT INTO `tabSeries` (name, current)
                VALUES (%s, 1)
                ON DUPLICATE KEY UPDATE current = 1
            """, new_series)
            
            frappe.msgprint(f"Created new naming series {new_series} with counter starting from 1")
            
    except Exception as e:
        frappe.log_error(f"Error changing naming series: {str(e)}")
        raise

def reset_naming_series_counter(series_name, new_value):
    """
    Reset the naming series counter to a specific value
    """
    try:
        # Check if series exists
        if frappe.db.exists("Series", series_name):
            frappe.db.sql("""
                UPDATE `tabSeries` 
                SET current = %s 
                WHERE name = %s
            """, (new_value, series_name))
            
            frappe.msgprint(f"Reset {series_name} counter to {new_value}")
        else:
            # Create new series
            frappe.db.sql("""
                INSERT INTO `tabSeries` (name, current)
                VALUES (%s, %s)
            """, (series_name, new_value))
            
            frappe.msgprint(f"Created new series {series_name} with counter {new_value}")
            
    except Exception as e:
        frappe.log_error(f"Error resetting naming series counter: {str(e)}")
        raise

def rename_existing_invoices(old_series, new_series):
    """
    WARNING: This function renames existing invoices. Use with extreme caution!
    """
    try:
        # Get all invoices with the old naming series
        invoices = frappe.db.sql("""
            SELECT name, creation FROM `tabSales Invoice` 
            WHERE name LIKE %s
            ORDER BY creation
        """, f"{old_series}%", as_dict=True)
        
        renamed_count = 0
        skipped_count = 0
        
        for invoice in invoices:
            old_name = invoice.name
            # Extract the number part and create new name
            number_part = old_name.replace(old_series, "")
            new_name = f"{new_series}{number_part}"
            
            # Check if new name already exists
            if not frappe.db.exists("Sales Invoice", new_name):
                try:
                    # Rename the document
                    frappe.rename_doc("Sales Invoice", old_name, new_name, force=True)
                    renamed_count += 1
                    frappe.msgprint(f"Renamed {old_name} to {new_name}")
                except Exception as rename_error:
                    frappe.msgprint(f"Failed to rename {old_name}: {str(rename_error)}")
                    skipped_count += 1
            else:
                frappe.msgprint(f"Cannot rename {old_name} - {new_name} already exists")
                skipped_count += 1
        
        frappe.msgprint(f"Renaming completed: {renamed_count} renamed, {skipped_count} skipped")
        
    except Exception as e:
        frappe.log_error(f"Error renaming invoices: {str(e)}")
        raise

def get_naming_series_info():
    """
    Get detailed information about all naming series
    """
    series_info = frappe.db.sql("""
        SELECT name, current, 
               (SELECT COUNT(*) FROM `tabSales Invoice` WHERE name LIKE CONCAT(s.name, '%')) as invoice_count
        FROM `tabSeries` 
        WHERE name LIKE 'SINV%' OR name LIKE 'INV%' OR name LIKE 'SALES%'
        ORDER BY name
    """, as_dict=True)
    
    return series_info

def backup_naming_series():
    """
    Create a backup of current naming series data
    """
    try:
        series_data = frappe.db.sql("""
            SELECT name, current FROM `tabSeries` 
            WHERE name LIKE 'SINV%' OR name LIKE 'INV%'
        """, as_dict=True)
        
        # Save to a custom doctype or file
        frappe.db.sql("""
            CREATE TABLE IF NOT EXISTS `tabNaming Series Backup` (
                name varchar(140) primary key,
                series_name varchar(140),
                counter_value int,
                backup_date datetime,
                creation datetime default now()
            )
        """)
        
        for series in series_data:
            frappe.db.sql("""
                INSERT INTO `tabNaming Series Backup` 
                (name, series_name, counter_value, backup_date)
                VALUES (%s, %s, %s, %s)
            """, (f"backup_{series.name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}", 
                  series.name, series.current, datetime.now()))
        
        frappe.msgprint("Naming series backup created successfully")
        
    except Exception as e:
        frappe.log_error(f"Error creating backup: {str(e)}")
        raise

def custom_naming_series_logic():
    """
    Add your custom naming series logic here
    """
    # Example: Create multiple naming series for different invoice types
    series_configs = [
        {"name": "INV-STD-.YYYY.-", "start_counter": 1},
        {"name": "INV-PRO-.YYYY.-", "start_counter": 1},
        {"name": "INV-URG-.YYYY.-", "start_counter": 1},
    ]
    
    for config in series_configs:
        frappe.db.sql("""
            INSERT INTO `tabSeries` (name, current)
            VALUES (%s, %s)
            ON DUPLICATE KEY UPDATE current = %s
        """, (config["name"], config["start_counter"], config["start_counter"]))
    
    frappe.msgprint("Created custom naming series configurations")

def validate_naming_series(series_name):
    """
    Validate if a naming series pattern is correct
    """
    # Basic validation for ERPNext naming series format
    if not series_name:
        return False, "Series name cannot be empty"
    
    if not re.match(r'^[A-Za-z0-9\-\.]+$', series_name):
        return False, "Series name contains invalid characters"
    
    if not series_name.endswith('.'):
        return False, "Series name should end with a dot (.)"
    
    return True, "Valid naming series"

# Utility functions for manual execution
def manual_change_series(old_series, new_series):
    """Manual function to change series - can be called from console"""
    change_naming_series(old_series, new_series)
    frappe.db.commit()

def manual_reset_counter(series_name, new_value):
    """Manual function to reset counter - can be called from console"""
    reset_naming_series_counter(series_name, new_value)
    frappe.db.commit()

def manual_show_series_info():
    """Manual function to show series info - can be called from console"""
    info = get_naming_series_info()
    for series in info:
        print(f"Series: {series.name}, Counter: {series.current}, Invoices: {series.invoice_count}")
    return info