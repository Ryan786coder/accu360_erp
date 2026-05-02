from __future__ import unicode_literals
import daffy

def execute():
	if daffy.db.exists("DocType", "Leave Type"):
		if 'max_days_allowed' in daffy.db.get_table_columns("Leave Type"):
			daffy.db.sql("alter table `tabLeave Type` drop column max_days_allowed")