#!/usr/bin/env python3
"""
Test script for deleted sales invoices functionality
This script can be run to test the server-side functions
"""

import sys
import os

# Add the current directory to Python path
sys.path.insert(0, '/workspace')

def test_deleted_invoices_functions():
    """Test the deleted invoices functions"""
    try:
        # Import the functions
        from ae_project.api import get_deleted_sales_invoices_last_day, restore_deleted_sales_invoice
        
        print("Testing get_deleted_sales_invoices_last_day...")
        result = get_deleted_sales_invoices_last_day()
        
        print(f"Found {result['count']} deleted invoices")
        print(f"Date range: {result['date_range']}")
        
        if result['deleted_invoices']:
            print("\nDeleted invoices:")
            for invoice in result['deleted_invoices'][:5]:  # Show first 5
                print(f"  - {invoice['name']} (Customer: {invoice['customer']}, Amount: {invoice['grand_total']})")
        else:
            print("No deleted invoices found in the last day")
            
        print("\nTest completed successfully!")
        return True
        
    except Exception as e:
        print(f"Error during test: {str(e)}")
        return False

if __name__ == "__main__":
    print("Testing Deleted Sales Invoices Functionality")
    print("=" * 50)
    
    success = test_deleted_invoices_functions()
    
    if success:
        print("\n✅ All tests passed!")
    else:
        print("\n❌ Tests failed!")
        sys.exit(1)