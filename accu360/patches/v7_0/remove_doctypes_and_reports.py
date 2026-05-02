from __future__ import unicode_literals
import daffy

def execute():
	if daffy.db.table_exists("Time Log"):
		daffy.db.sql("""delete from `tabDocType`
			where name in('Time Log Batch', 'Time Log Batch Detail', 'Time Log')""")

	daffy.db.sql("""delete from `tabDocField` where parent in ('Time Log', 'Time Log Batch')""")
	daffy.db.sql("""update `tabCustom Script` set dt = 'Timesheet' where dt = 'Time Log'""")

	for data in daffy.db.sql(""" select label, fieldname from  `tabCustom Field` where dt = 'Time Log'""", as_dict=1):
		custom_field = daffy.get_doc({
			'doctype': 'Custom Field',
			'label': data.label,
			'dt': 'Timesheet Detail',
			'fieldname': data.fieldname,
			'fieldtype': data.fieldtype or "Data"
		}).insert(ignore_permissions=True)

	daffy.db.sql("""delete from `tabCustom Field` where dt = 'Time Log'""")
	daffy.reload_doc('projects', 'doctype', 'timesheet')
	daffy.reload_doc('projects', 'doctype', 'timesheet_detail')

	report = "Daily Time Log Summary"
	if daffy.db.exists("Report", report):
		daffy.delete_doc('Report', report)
