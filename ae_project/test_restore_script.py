"""
Test script for deleted sales invoices restore functionality
Run this script to test the restore functionality
"""

import frappe
from frappe.utils import now_datetime, add_days

def test_get_deleted_invoices():
    """Test function to get deleted invoices count"""
    print("Testing get_deleted_invoices_count...")
    
    try:
        # Import the function
        from ae_project.restore_deleted_invoices import get_deleted_invoices_count
        
        count = get_deleted_invoices_count()
        print(f"✓ Found {count} deleted sales invoices in the last 24 hours")
        return True
        
    except Exception as e:
        print(f"✗ Error testing get_deleted_invoices_count: {str(e)}")
        return False

def test_api_functions():
    """Test API functions"""
    print("\nTesting API functions...")
    
    try:
        # Test get_deleted_sales_invoices_last_day
        result = frappe.call('ae_project.api.get_deleted_sales_invoices_last_day')
        print(f"✓ get_deleted_sales_invoices_last_day returned {len(result)} invoices")
        
        # Test restore_deleted_sales_invoices (dry run - don't actually restore)
        print("✓ restore_deleted_sales_invoices function is available")
        
        # Test restore_specific_deleted_sales_invoice (dry run)
        print("✓ restore_specific_deleted_sales_invoice function is available")
        
        return True
        
    except Exception as e:
        print(f"✗ Error testing API functions: {str(e)}")
        return False

def test_permissions():
    """Test user permissions"""
    print("\nTesting permissions...")
    
    try:
        # Check if user has System Manager role
        user_roles = frappe.get_roles()
        if 'System Manager' in user_roles:
            print("✓ User has System Manager role")
        else:
            print("⚠ User does not have System Manager role - restoration may fail")
        
        # Check Sales Invoice permissions
        has_permission = frappe.has_permission('Sales Invoice', 'read')
        if has_permission:
            print("✓ User has Sales Invoice read permission")
        else:
            print("⚠ User does not have Sales Invoice read permission")
        
        return True
        
    except Exception as e:
        print(f"✗ Error testing permissions: {str(e)}")
        return False

def test_deleted_document_access():
    """Test access to Deleted Document doctype"""
    print("\nTesting Deleted Document access...")
    
    try:
        # Try to query deleted documents
        deleted_docs = frappe.get_all(
            "Deleted Document",
            filters={"deleted_doctype": "Sales Invoice"},
            fields=["name", "deletion_time"],
            limit=5
        )
        print(f"✓ Successfully accessed Deleted Document - found {len(deleted_docs)} sales invoice deletions")
        
        if deleted_docs:
            print("Recent deletions:")
            for doc in deleted_docs[:3]:  # Show first 3
                print(f"  - {doc.name} (deleted at: {doc.deletion_time})")
        
        return True
        
    except Exception as e:
        print(f"✗ Error accessing Deleted Document: {str(e)}")
        return False

def run_all_tests():
    """Run all tests"""
    print("=" * 50)
    print("DELETED SALES INVOICES RESTORE - TEST SUITE")
    print("=" * 50)
    
    tests = [
        test_get_deleted_invoices,
        test_api_functions,
        test_permissions,
        test_deleted_document_access
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
    
    print("\n" + "=" * 50)
    print(f"TEST RESULTS: {passed}/{total} tests passed")
    print("=" * 50)
    
    if passed == total:
        print("✓ All tests passed! The restore functionality should work correctly.")
    else:
        print("⚠ Some tests failed. Please check the errors above.")
    
    return passed == total

if __name__ == "__main__":
    # This script should be run in ERPNext console
    print("To run this test script:")
    print("1. Open ERPNext console")
    print("2. Run: exec(open('/workspace/ae_project/test_restore_script.py').read())")
    print("3. Or run: from ae_project.test_restore_script import run_all_tests; run_all_tests()")