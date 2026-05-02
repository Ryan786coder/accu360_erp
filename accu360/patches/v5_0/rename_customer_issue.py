from __future__ import unicode_literals
import daffy

def execute():
	if daffy.db.table_exists("Customer Issue"):
		daffy.rename_doc("DocType", "Customer Issue", "Warranty Claim")
