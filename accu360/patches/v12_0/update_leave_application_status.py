from __future__ import unicode_literals
import daffy

def execute():
    # daffy.reload_doc('HR', 'doctype', 'leave_application')
    daffy.db.sql("""
            UPDATE `tabLeave Application` SET 
            status = 'Cancelled'
            WHERE status = 'Approved' and docstatus = 2
            """)