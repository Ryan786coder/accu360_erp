from __future__ import unicode_literals
import daffy

def execute():
	daffy.reload_doctype("Email Digest")
	daffy.db.sql("""update `tabEmail Digest` set expense_year_to_date =
		income_year_to_date""")

	if daffy.db.exists("Email Digest", "Scheduler Errors"):
		daffy.delete_doc("Email Digest", "Scheduler Errors")
