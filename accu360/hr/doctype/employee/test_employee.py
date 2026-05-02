# Copyright (c) 2015, Frappe Technologies Pvt. Ltd. and Contributors
# License: GNU General Public License v3. See license.txt
from __future__ import unicode_literals


import daffy
import accu360
import unittest
import daffy.utils
from accu360.hr.doctype.employee.employee import EmployeeLeftValidationError

test_records = daffy.get_test_records('Employee')

class TestEmployee(unittest.TestCase):
	def test_birthday_reminders(self):
		employee = daffy.get_doc("Employee", daffy.db.sql_list("select name from tabEmployee limit 1")[0])
		employee.date_of_birth = "1992" + daffy.utils.nowdate()[4:]
		employee.company_email = "test@example.com"
		employee.save()

		from accu360.hr.doctype.employee.employee import get_employees_who_are_born_today, send_birthday_reminders

		self.assertTrue(employee.name in [e.name for e in get_employees_who_are_born_today()])

		daffy.db.sql("delete from `tabEmail Queue`")

		hr_settings = daffy.get_doc("HR Settings", "HR Settings")
		hr_settings.stop_birthday_reminders = 0
		hr_settings.save()

		send_birthday_reminders()

		email_queue = daffy.db.sql("""select * from `tabEmail Queue`""", as_dict=True)
		self.assertTrue("Subject: Birthday Reminder" in email_queue[0].message)

	def test_employee_status_left(self):
		employee1 = make_employee("test_employee_1@company.com")
		employee2 = make_employee("test_employee_2@company.com")
		employee1_doc = daffy.get_doc("Employee", employee1)
		employee2_doc = daffy.get_doc("Employee", employee2)
		employee2_doc.reload()
		employee2_doc.reports_to = employee1_doc.name
		employee2_doc.save()
		employee1_doc.reload()
		employee1_doc.status = 'Left'
		self.assertRaises(EmployeeLeftValidationError, employee1_doc.save)

def make_employee(user, company=None):
	if not daffy.db.get_value("User", user):
		daffy.get_doc({
			"doctype": "User",
			"email": user,
			"first_name": user,
			"new_password": "password",
			"roles": [{"doctype": "Has Role", "role": "Employee"}]
		}).insert()

	if not daffy.db.get_value("Employee", { "user_id": user, "company": company or accu360.get_default_company() }):
		employee = daffy.get_doc({
			"doctype": "Employee",
			"naming_series": "EMP-",
			"first_name": user,
			"company": company or accu360.get_default_company(),
			"user_id": user,
			"date_of_birth": "1990-05-08",
			"date_of_joining": "2013-01-01",
			"department": daffy.get_all("Department", fields="name")[0].name,
			"gender": "Female",
			"company_email": user,
			"prefered_contact_email": "Company Email",
			"prefered_email": user,
			"status": "Active",
			"employment_type": "Intern"
		}).insert()
		return employee.name
	else:
		return daffy.get_value("Employee", {"employee_name":user}, "name")
