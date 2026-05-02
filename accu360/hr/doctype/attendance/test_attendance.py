# Copyright (c) 2015, Frappe Technologies Pvt. Ltd. and Contributors and Contributors
# See license.txt
from __future__ import unicode_literals

import daffy
import unittest
from daffy.utils import nowdate

test_records = daffy.get_test_records('Attendance')

class TestAttendance(unittest.TestCase):
	def test_mark_absent(self):
		from accu360.hr.doctype.employee.test_employee import make_employee
		employee = make_employee("test_mark_absent@example.com")
		date = nowdate()
		daffy.db.delete('Attendance', {'employee':employee, 'attendance_date':date})
		from accu360.hr.doctype.attendance.attendance import mark_absent
		attendance = mark_absent(employee, date)
		fetch_attendance = daffy.get_value('Attendance', {'employee':employee, 'attendance_date':date, 'status':'Absent'})
		self.assertEqual(attendance, fetch_attendance)
