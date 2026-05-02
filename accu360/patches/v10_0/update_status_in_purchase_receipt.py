from __future__ import unicode_literals
import daffy

def execute():
	daffy.reload_doc("stock", "doctype", "purchase_receipt")
	daffy.db.sql('''
		UPDATE `tabPurchase Receipt` SET status = "Completed" WHERE per_billed = 100 AND docstatus = 1
	''')