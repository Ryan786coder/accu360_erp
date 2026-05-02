from __future__ import unicode_literals
import daffy

def execute():
	daffy.reload_doc("accounts", "doctype", "payment_entry")

	daffy.db.sql(""" UPDATE `tabPayment Entry` set status = 'Cancelled' WHERE docstatus = 2 """)