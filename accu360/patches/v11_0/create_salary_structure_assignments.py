# Copyright (c) 2017, Frappe and Contributors
# License: GNU General Public License v3. See license.txt

from __future__ import unicode_literals
import daffy
from datetime import datetime
from daffy.utils import getdate
from accu360.hr.doctype.salary_structure_assignment.salary_structure_assignment import DuplicateAssignment

def execute():
	daffy.reload_doc('hr', 'doctype', 'salary_structure')
	daffy.reload_doc("hr", "doctype", "salary_structure_assignment")
	daffy.db.sql("""
		delete from `tabSalary Structure Assignment`
		where salary_structure in (select name from `tabSalary Structure` where is_active='No' or docstatus!=1)
	""")
	if daffy.db.table_exists('Salary Structure Employee'):
		ss_details = daffy.db.sql("""
			select sse.employee, sse.employee_name, sse.from_date, sse.to_date,
				sse.base, sse.variable, sse.parent as salary_structure, ss.company
			from `tabSalary Structure Employee` sse, `tabSalary Structure` ss
			where ss.name = sse.parent AND ss.is_active='Yes'
			AND sse.employee in (select name from `tabEmployee` where ifNull(status, '') != 'Left')""", as_dict=1)
	else:
		cols = ""
		if "base" in daffy.db.get_table_columns("Salary Structure"):
			cols = ", base, variable"

		ss_details = daffy.db.sql("""
			select name as salary_structure, employee, employee_name, from_date, to_date, company {0}
			from `tabSalary Structure`
			where is_active='Yes'
			AND employee in (select name from `tabEmployee` where ifNull(status, '') != 'Left')
		""".format(cols), as_dict=1)

	for d in ss_details:
		try:
			joining_date, relieving_date = daffy.db.get_value("Employee", d.employee,
				["date_of_joining", "relieving_date"])
			from_date = d.from_date
			if joining_date and getdate(from_date) < joining_date:
				from_date = joining_date
			elif relieving_date and getdate(from_date) > relieving_date:
				continue

			s = daffy.new_doc("Salary Structure Assignment")
			s.employee = d.employee
			s.employee_name = d.employee_name
			s.salary_structure = d.salary_structure
			s.from_date = from_date
			s.to_date = d.to_date if isinstance(d.to_date, datetime) else None
			s.base = d.get("base")
			s.variable = d.get("variable")
			s.company = d.company

			# to migrate the data of the old employees
			s.flags.old_employee = True
			s.save()
			s.submit()
		except DuplicateAssignment:
			pass

	daffy.db.sql("update `tabSalary Structure` set docstatus=1")