"""
Configuration management for Sales Invoice naming series
Provides a user-friendly interface for managing naming series
"""

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import cint, flt, get_datetime, getdate, today
import re
from datetime import datetime

def execute():
    """
    Configuration setup for naming series management
    """
    setup_naming_series_configuration()

def setup_naming_series_configuration():
    """
    Set up default naming series configurations
    """
    try:
        # Create naming series configurations
        series_configs = [
            {
                "name": "INV-.YYYY.-",
                "description": "Standard Invoice - Year based",
                "is_default": True,
                "start_counter": 1
            },
            {
                "name": "SINV-.YYYY.-", 
                "description": "Sales Invoice - Year based (Legacy)",
                "is_default": False,
                "start_counter": 1
            },
            {
                "name": "INV-MONTHLY-.YYYY.-.MM.-",
                "description": "Monthly Invoice - Year and Month based",
                "is_default": False,
                "start_counter": 1
            }
        ]
        
        for config in series_configs:
            create_or_update_series(config)
        
        frappe.msgprint("Naming series configurations set up successfully")
        
    except Exception as e:
        frappe.log_error(f"Error setting up naming series configuration: {str(e)}")
        raise

def create_or_update_series(config):
    """
    Create or update a naming series configuration
    """
    try:
        # Check if series already exists
        existing = frappe.db.get_value("Series", config["name"], "current")
        
        if existing is not None:
            # Update existing series
            frappe.db.sql("""
                UPDATE `tabSeries` 
                SET current = %s 
                WHERE name = %s
            """, (config["start_counter"], config["name"]))
        else:
            # Create new series
            frappe.db.sql("""
                INSERT INTO `tabSeries` (name, current)
                VALUES (%s, %s)
            """, (config["name"], config["start_counter"]))
        
        # Store configuration metadata (you can create a custom doctype for this)
        store_series_metadata(config)
        
    except Exception as e:
        frappe.log_error(f"Error creating/updating series {config['name']}: {str(e)}")
        raise

def store_series_metadata(config):
    """
    Store additional metadata about naming series
    """
    try:
        # Create a simple metadata table if it doesn't exist
        frappe.db.sql("""
            CREATE TABLE IF NOT EXISTS `tabNaming Series Config` (
                name varchar(140) primary key,
                series_name varchar(140),
                description text,
                is_default tinyint(1) default 0,
                created_on datetime default now(),
                updated_on datetime default now()
            )
        """)
        
        # Insert or update metadata
        frappe.db.sql("""
            INSERT INTO `tabNaming Series Config` 
            (name, series_name, description, is_default, updated_on)
            VALUES (%s, %s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE
            description = VALUES(description),
            is_default = VALUES(is_default),
            updated_on = VALUES(updated_on)
        """, (config["name"], config["name"], config["description"], 
              config["is_default"], datetime.now()))
        
    except Exception as e:
        frappe.log_error(f"Error storing series metadata: {str(e)}")
        # Don't raise here as this is optional metadata

def get_available_naming_series():
    """
    Get all available naming series with their configurations
    """
    try:
        series_info = frappe.db.sql("""
            SELECT 
                s.name,
                s.current,
                c.description,
                c.is_default,
                (SELECT COUNT(*) FROM `tabSales Invoice` WHERE name LIKE CONCAT(s.name, '%')) as invoice_count
            FROM `tabSeries` s
            LEFT JOIN `tabNaming Series Config` c ON s.name = c.series_name
            WHERE s.name LIKE 'INV%' OR s.name LIKE 'SINV%'
            ORDER BY c.is_default DESC, s.name
        """, as_dict=True)
        
        return series_info
        
    except Exception as e:
        frappe.log_error(f"Error getting naming series info: {str(e)}")
        return []

def validate_naming_series_pattern(pattern):
    """
    Validate naming series pattern
    """
    errors = []
    
    if not pattern:
        errors.append("Naming series pattern cannot be empty")
        return False, errors
    
    # Check for required components
    if not pattern.endswith('.'):
        errors.append("Naming series must end with a dot (.)")
    
    # Check for valid characters
    if not re.match(r'^[A-Za-z0-9\-\.]+$', pattern):
        errors.append("Naming series contains invalid characters. Only letters, numbers, hyphens, and dots are allowed")
    
    # Check for year placeholder
    if '.YYYY.' not in pattern:
        errors.append("Naming series should include .YYYY. for year")
    
    # Check for proper format
    if pattern.count('.') < 2:
        errors.append("Naming series should have at least two dots (e.g., INV-.YYYY.-)")
    
    return len(errors) == 0, errors

def create_custom_naming_series(series_name, description="", start_counter=1):
    """
    Create a custom naming series
    """
    try:
        # Validate the pattern
        is_valid, errors = validate_naming_series_pattern(series_name)
        if not is_valid:
            frappe.throw(f"Invalid naming series pattern: {'; '.join(errors)}")
        
        # Check if series already exists
        if frappe.db.exists("Series", series_name):
            frappe.throw(f"Naming series '{series_name}' already exists")
        
        # Create the series
        frappe.db.sql("""
            INSERT INTO `tabSeries` (name, current)
            VALUES (%s, %s)
        """, (series_name, start_counter))
        
        # Store metadata
        config = {
            "name": series_name,
            "description": description or f"Custom naming series: {series_name}",
            "is_default": False,
            "start_counter": start_counter
        }
        store_series_metadata(config)
        
        frappe.msgprint(f"Created naming series '{series_name}' with counter starting from {start_counter}")
        
    except Exception as e:
        frappe.log_error(f"Error creating custom naming series: {str(e)}")
        raise

def delete_naming_series(series_name):
    """
    Delete a naming series (with safety checks)
    """
    try:
        # Check if there are existing invoices with this series
        invoice_count = frappe.db.sql("""
            SELECT COUNT(*) as count FROM `tabSales Invoice` 
            WHERE name LIKE %s
        """, f"{series_name}%")[0][0]
        
        if invoice_count > 0:
            frappe.throw(f"Cannot delete naming series '{series_name}' - {invoice_count} invoices are using this series")
        
        # Delete the series
        frappe.db.sql("DELETE FROM `tabSeries` WHERE name = %s", series_name)
        
        # Delete metadata
        frappe.db.sql("DELETE FROM `tabNaming Series Config` WHERE series_name = %s", series_name)
        
        frappe.msgprint(f"Deleted naming series '{series_name}'")
        
    except Exception as e:
        frappe.log_error(f"Error deleting naming series: {str(e)}")
        raise

def reset_naming_series_counter(series_name, new_counter):
    """
    Reset naming series counter to a specific value
    """
    try:
        if not frappe.db.exists("Series", series_name):
            frappe.throw(f"Naming series '{series_name}' does not exist")
        
        frappe.db.sql("""
            UPDATE `tabSeries` 
            SET current = %s 
            WHERE name = %s
        """, (new_counter, series_name))
        
        frappe.msgprint(f"Reset '{series_name}' counter to {new_counter}")
        
    except Exception as e:
        frappe.log_error(f"Error resetting naming series counter: {str(e)}")
        raise

# Console utility functions
def show_naming_series_info():
    """Show all naming series information - can be called from console"""
    info = get_available_naming_series()
    print("\n=== Naming Series Information ===")
    for series in info:
        print(f"Series: {series.name}")
        print(f"  Counter: {series.current}")
        print(f"  Description: {series.description or 'No description'}")
        print(f"  Default: {'Yes' if series.is_default else 'No'}")
        print(f"  Existing Invoices: {series.invoice_count}")
        print()
    return info

def create_series_interactive():
    """Interactive function to create naming series - can be called from console"""
    series_name = input("Enter naming series pattern (e.g., INV-.YYYY.-): ")
    description = input("Enter description (optional): ")
    start_counter = int(input("Enter starting counter (default 1): ") or "1")
    
    create_custom_naming_series(series_name, description, start_counter)
    frappe.db.commit()