from __future__ import unicode_literals
import daffy

def execute():
	daffy.reload_doc("accounts", "doctype", "budget")
	daffy.db.sql("""
		update
			`tabBudget`
		set
			budget_against = 'Cost Center'
		""")
