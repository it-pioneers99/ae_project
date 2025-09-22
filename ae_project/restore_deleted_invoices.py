"""
Server Script for ERPNext - Restore Deleted Sales Invoices
This script can be used as a scheduled task or manual execution
"""

import frappe
from frappe.utils import now_datetime, add_days

def execute():
    """
    Scheduled task to automatically restore deleted sales invoices from the last 24 hours
    This function is called by the scheduler
    """
    try:
        # Calculate the timestamp for 24 hours ago
        time_threshold = add_days(now_datetime(), -1)
        
        # Fetch deleted Sales Invoices from the Deleted Document list
        deleted_invoices = frappe.get_all(
            "Deleted Document",
            filters={
                "deleted_doctype": "Sales Invoice",
                "deletion_time": [">=", time_threshold]
            },
            fields=["name", "data", "deletion_time", "deleted_by"]
        )
        
        restored_count = 0
        restored_invoices = []
        
        for doc in deleted_invoices:
            try:
                # Restore each deleted Sales Invoice
                deleted_doc = frappe.get_doc("Deleted Document", doc.name)
                restored_doc = deleted_doc.restore()
                
                restored_invoices.append({
                    "original_name": doc.name,
                    "restored_name": restored_doc.name,
                    "deletion_time": str(doc.deletion_time),
                    "deleted_by": doc.deleted_by
                })
                restored_count += 1
                
                frappe.logger().info(f"Restored Sales Invoice: {restored_doc.name}")
                
            except Exception as e:
                frappe.logger().error(f"Error restoring deleted document {doc.name}: {str(e)}")
                continue
        
        if restored_count > 0:
            frappe.logger().info(f"Successfully restored {restored_count} deleted Sales Invoices from the last 24 hours.")
            
            # Send notification to System Manager
            frappe.publish_realtime(
                event="restore_deleted_invoices",
                message={
                    "restored_count": restored_count,
                    "restored_invoices": restored_invoices
                },
                user=frappe.session.user
            )
        
        return {
            "status": "success",
            "restored_count": restored_count,
            "restored_invoices": restored_invoices,
            "message": f"Successfully restored {restored_count} deleted Sales Invoices from the last 24 hours."
        }
        
    except Exception as e:
        frappe.logger().error(f"Error in restore_deleted_invoices scheduled task: {str(e)}")
        return {
            "status": "error",
            "message": f"Error restoring deleted sales invoices: {str(e)}"
        }

def manual_restore():
    """
    Manual execution function for restoring deleted sales invoices
    This can be called from the console or custom scripts
    """
    return execute()

def get_deleted_invoices_count():
    """
    Get count of deleted sales invoices from the last 24 hours
    """
    time_threshold = add_days(now_datetime(), -1)
    
    count = frappe.db.count(
        "Deleted Document",
        filters={
            "deleted_doctype": "Sales Invoice",
            "deletion_time": [">=", time_threshold]
        }
    )
    
    return count