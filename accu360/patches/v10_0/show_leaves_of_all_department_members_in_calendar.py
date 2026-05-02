from __future__ import unicode_literals
import daffy

def execute():
	daffy.reload_doc("hr", "doctype", "hr_settings")
	daffy.db.set_value("HR Settings", None, "show_leaves_of_all_department_members_in_calendar", 1)