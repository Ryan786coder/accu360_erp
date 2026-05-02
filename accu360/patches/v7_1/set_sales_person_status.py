from __future__ import unicode_literals
import daffy

def execute():
	daffy.reload_doc('setup','doctype','sales_person')
	daffy.db.sql("""update `tabSales Person` set enabled=1 
		where (employee is null or employee = '' 
			or employee IN (select employee from tabEmployee where status != "Left"))""")
