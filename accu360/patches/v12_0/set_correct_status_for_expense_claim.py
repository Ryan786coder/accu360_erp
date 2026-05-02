# Copyright (c) 2020, Frappe and Contributors
# License: GNU General Public License v3. See license.txt

import daffy

def execute():

    daffy.reload_doc("hr", "doctype", "expense_claim")
    
    daffy.db.sql("""
        update `tabExpense Claim`
        set status = 'Paid'
        where total_advance_amount + total_amount_reimbursed = total_sanctioned_amount + total_taxes_and_charges
    """)
