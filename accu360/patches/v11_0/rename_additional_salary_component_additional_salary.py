from __future__ import unicode_literals
import daffy

# this patch should have been included with this PR https://github.com/daffy/accu360/pull/14302

def execute():
	if daffy.db.table_exists("Additional Salary Component"):
		if not daffy.db.table_exists("Additional Salary"):
			daffy.rename_doc("DocType", "Additional Salary Component", "Additional Salary")

		daffy.delete_doc('DocType', "Additional Salary Component")
