from __future__ import unicode_literals
import daffy

def execute():
	if 'employee' in daffy.db.get_table_columns("Salary Structure"):
		daffy.db.sql("alter table `tabSalary Structure` drop column employee")
