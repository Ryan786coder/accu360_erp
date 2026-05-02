# Copyright (c) 2015, Frappe Technologies Pvt. Ltd. and Contributors
# License: GNU General Public License v3. See license.txt

from __future__ import unicode_literals
import daffy
import datetime as datetime
from datetime import timedelta

from daffy.utils import getdate, nowdate
from daffy import _
from daffy.model.document import Document
from daffy.utils import cstr

class Attendance(Document):
	def validate_duplicate_record(self):
		res = daffy.db.sql("""select name from `tabAttendance` where employee = %s and attendance_date = %s
			and name != %s and docstatus != 2""",
			(self.employee, getdate(self.attendance_date), self.name))
		if res:
			daffy.throw(_("Attendance for employee {0} is already marked").format(self.employee))

	def check_leave_record(self):
		leave_record = daffy.db.sql("""select leave_type, half_day, half_day_date from `tabLeave Application`
			where employee = %s and %s between from_date and to_date and status = 'Approved'
			and docstatus = 1""", (self.employee, self.attendance_date), as_dict=True)
		if leave_record:
			for d in leave_record:
				if d.half_day_date == getdate(self.attendance_date):
					self.status = 'Half Day'
					daffy.msgprint(_("Employee {0} on Half day on {1}").format(self.employee, self.attendance_date))
				else:
					self.status = 'On Leave'
					self.leave_type = d.leave_type
					daffy.msgprint(_("Employee {0} is on Leave on {1}").format(self.employee, self.attendance_date))

		if self.status == "On Leave" and not leave_record:
			daffy.throw(_("No leave record found for employee {0} for {1}").format(self.employee, self.attendance_date))

	def validate_attendance_date(self):
		date_of_joining = daffy.db.get_value("Employee", self.employee, "date_of_joining")

		# leaves can be marked for future dates
		if self.status != 'On Leave' and not self.leave_application and getdate(self.attendance_date) > getdate(nowdate()):
			daffy.throw(_("Attendance can not be marked for future dates"))
		elif date_of_joining and getdate(self.attendance_date) < getdate(date_of_joining):
			daffy.throw(_("Attendance date can not be less than employee's joining date"))

	def validate_employee(self):
		emp = daffy.db.sql("select name from `tabEmployee` where name = %s and status = 'Active'",
		 	self.employee)
		if not emp:
			daffy.throw(_("Employee {0} is not active or does not exist").format(self.employee))

	def validate(self):
		from accu360.controllers.status_updater import validate_status
		validate_status(self.status, ["Present", "Absent", "On Leave", "Half Day"])
		self.validate_attendance_date()
		self.validate_duplicate_record()
		self.check_leave_record()
		

		if daffy.db.get_value('Employee', self.employee, 'enable_ot'):
			self.calculate_over_time_working_hours()

	def get_time_in_hms(self, time):
		hours = int(time)
		minutes = (time*60) % 60
		seconds = (time*3600) % 60
		return hours, minutes, seconds

	def calculate_over_time_working_hours(self):
		if self.checkin_time and self.checkout_time:
	
			total_working_hours = (self.checkout_time - self.checkin_time).total_seconds()/3600
			hours, minutes, seconds = self.get_time_in_hms(total_working_hours)

			if total_working_hours:
				self.total_working_hours = str(int(hours))+str(":")+str(int(minutes))+str(":")+str(int(seconds))

			if self.checkout_time and self.shift_end:
				if self.checkout_time > self.shift_end + timedelta(minutes=int(self.ot_threshold)):
					ot_hr = (self.checkout_time - self.shift_end).total_seconds()/3600
					ot_hours, ot_minutes, ot_seconds = self.get_time_in_hms(ot_hr)
					self.ot_hours = str(int(ot_hours))+str(":")+str(int(ot_minutes))+str(":")+str(int(ot_seconds))
					self.actual_ot_hours = str(ot_hr)

@daffy.whitelist()
def get_events(start, end, filters=None):
	events = []

	employee = daffy.db.get_value("Employee", {"user_id": daffy.session.user})

	if not employee:
		return events

	from daffy.desk.reportview import get_filters_cond
	conditions = get_filters_cond("Attendance", filters, [])
	add_attendance(events, start, end, conditions=conditions)
	return events

def add_attendance(events, start, end, conditions=None):
	query = """select name, attendance_date, status
		from `tabAttendance` where
		attendance_date between %(from_date)s and %(to_date)s
		and docstatus < 2"""
	if conditions:
		query += conditions

	for d in daffy.db.sql(query, {"from_date":start, "to_date":end}, as_dict=True):
		e = {
			"name": d.name,
			"doctype": "Attendance",
			"start": d.attendance_date,
			"end": d.attendance_date,
			"title": cstr(d.status),
			"docstatus": d.docstatus
		}
		if e not in events:
			events.append(e)

def mark_absent(employee, attendance_date, shift=None):
	employee_doc = daffy.get_doc('Employee', employee)
	if not daffy.db.exists('Attendance', {'employee':employee, 'attendance_date':attendance_date, 'docstatus':('!=', '2')}):
		doc_dict = {
			'doctype': 'Attendance',
			'employee': employee,
			'attendance_date': attendance_date,
			'status': 'Absent',
			'company': employee_doc.company,
			'shift': shift
		}
		attendance = daffy.get_doc(doc_dict).insert()
		attendance.submit()
		return attendance.name
