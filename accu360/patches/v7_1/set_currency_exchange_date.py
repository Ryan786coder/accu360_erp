from __future__ import unicode_literals
import daffy

def execute():
	daffy.reload_doctype("Currency Exchange")
	daffy.db.sql("""
		update `tabCurrency Exchange` 
		set `date` = '2010-01-01' 
		where date is null or date = '0000-00-00'
	""")