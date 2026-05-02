from __future__ import unicode_literals
import daffy

def execute():
	daffy.reload_doc("education", "doctype", "student_attendance")
	daffy.db.sql('''
		update `tabStudent Attendance` set
			docstatus=0
		where
			docstatus=1''')