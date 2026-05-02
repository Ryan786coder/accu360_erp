from __future__ import unicode_literals
import daffy

def execute():
	daffy.reload_doctype("Project")
	daffy.db.sql("update `tabProject` set expected_start_date = project_start_date, \
		expected_end_date = completion_date, actual_end_date = act_completion_date, \
		estimated_costing = project_value, gross_margin = gross_margin_value")