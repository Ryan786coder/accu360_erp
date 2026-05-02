from __future__ import unicode_literals
import daffy

def execute():
	daffy.reload_doc("accounts", "doctype", "account")
	
	daffy.db.sql(""" update tabAccount set account_type = "Stock"
		where account_type = "Warehouse" """)
	
	daffy.db.commit()