from __future__ import unicode_literals
import daffy

def execute():
	if daffy.db.table_exists("Time Sheet") and not daffy.db.table_exists("Timesheet"):
		daffy.rename_doc("DocType", "Time Sheet", "Timesheet")
		daffy.rename_doc("DocType", "Time Sheet Detail", "Timesheet Detail")
		
		for doctype in ['Time Sheet', 'Time Sheet Detail']:
			daffy.delete_doc('DocType', doctype)
		
		report = "Daily Time Sheet Summary"
		if daffy.db.exists("Report", report):
			daffy.delete_doc('Report', report)
