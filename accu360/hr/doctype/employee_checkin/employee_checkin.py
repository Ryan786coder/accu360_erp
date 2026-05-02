# -*- coding: utf-8 -*-
# Copyright (c) 2019, Frappe Technologies Pvt. Ltd. and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import daffy
from daffy.utils import now, cint, get_datetime
from daffy.utils import now, cint, get_datetime, time_diff_in_seconds
from daffy.model.document import Document
from daffy import _

from accu360.hr.doctype.shift_assignment.shift_assignment import get_actual_start_end_datetime_of_shift, get_shift_details
from datetime import timedelta
import datetime as datetime
import time


import requests
import json
from daffy import enqueue
import re

class EmployeeCheckin(Document):
	def validate(self):
		if daffy.db.get_value("Employee", self.employee, "auto_shift"):
			self.process_auto_shift_data()
		else:
			self.fetch_shift()
		self.validate_duplicate_log()

	def validate_duplicate_log(self):
		doc = daffy.db.exists('Employee Checkin', {
			'employee': self.employee,
			'time': self.time,
			'name': ['!=', self.name]})
		if doc:
			doc_link = daffy.get_desk_link('Employee Checkin', doc)
			daffy.throw(_('This employee already has a log with the same timestamp.{0}')
				.format("<Br>" + doc_link))

	def fetch_shift(self):
		shift_actual_timings = get_actual_start_end_datetime_of_shift(self.employee, get_datetime(self.time), True)
		if shift_actual_timings[0] and shift_actual_timings[1]:
			if shift_actual_timings[2].shift_type.determine_check_in_and_check_out == 'Strictly based on Log Type in Employee Checkin' and not self.log_type and not self.skip_auto_attendance:
				daffy.throw(_('Log Type is required for check-ins falling in the shift: {0}.').format(shift_actual_timings[2].shift_type.name))
			if not self.attendance:
				self.shift = shift_actual_timings[2].shift_type.name
				self.shift_actual_start = shift_actual_timings[0]
				self.shift_actual_end = shift_actual_timings[1]
				self.shift_start = shift_actual_timings[2].start_datetime
				self.shift_end = shift_actual_timings[2].end_datetime
		else:
			self.shift = None

	# ----------- Use this method for shorctcut ------------
	def fetch_auto_shift(self, time, shift_type, shift):
		data = get_shift_details(shift, time)
		if not self.attendance:
			self.shift_actual_start = data.actual_start
			self.shift_actual_end = data.actual_end
			self.shift_start = data.start_datetime
			self.shift_end = data.end_datetime
			if not self.log_type or self.log_type == shift_type:
				self.log_type = shift_type
			self.log_type = shift_type
			self.auto_shift = 1
			self.shift = shift
		else:
			self.shift = None

	def process_auto_shift_data(self):
		shifts = daffy.db.sql("select name, start_time from `tabShift Type` where auto_shift = 1", as_dict=1)
		checkin_time = datetime.datetime.strptime(str(self.time), '%Y-%m-%d %H:%M:%S')
		checkin_time2 = checkin_time.time()
		checkin_time_string = checkin_time2.strftime('%H:%M:%S')

		times = []
		shft = []

		# """ Finding Shifts Closest to Checkin time """ 
		for i in shifts:
			start_time = datetime.datetime.strptime(str(i.start_time), "%H:%M:%S")
			start_time2 = start_time.time()
			start_time_string = start_time2.strftime("%H:%M:%S")

			if checkin_time2 >= start_time2:
				shft.append({"time": time_diff_in_seconds(checkin_time_string, start_time_string)/60, "shift": i.name})
				times.append(float(time_diff_in_seconds(checkin_time_string, start_time_string)/60))
					
			elif start_time2 >= checkin_time2:
				shft.append({"time": time_diff_in_seconds(start_time_string, checkin_time_string)/60, "shift": i.name})
				times.append(float(time_diff_in_seconds(start_time_string, checkin_time_string)/60))

		for i in shft:
			if i.get('time') == min(times):
				shift = i.get('shift')

		time_0_0 = str(checkin_time.date()) + str(" 00:05:00.0000")
		time_12_00 = str(checkin_time.date()) + str(" 23:59:00.0000")

		#-------- For Night Shift ---------
		#==================== Global Night Shift End Time ================
		night_shift = str(checkin_time.date()) + str(" 18:30:00") # Ends in Afternoon / PM
		#-----------------------------------------------------------------------------------------------------

		time_back_0_0 = str(checkin_time.date() - timedelta(days=1)) + str(" 00:00:30.0000")
		time_back_12_0 = str(checkin_time.date() - timedelta(days=1)) + str(" 23:59:00.0000")

		checkins = daffy.db.sql("""select shift, time from `tabEmployee Checkin`
					where employee=%s and log_type='IN' and time between %s and %s""",
					(self.employee, time_0_0, time_12_00), as_dict=1)

		if not checkins:
			# """ If First Checkin """
			self.fetch_auto_shift(checkin_time, "IN", shift)
			
			# """ If no checkin is found -- validate if its a Night Shift """
			if checkin_time < datetime.datetime.strptime(night_shift, '%Y-%m-%d %H:%M:%S'):
				check_ins = daffy.db.sql("""select shift, time from `tabEmployee Checkin`
							where employee=%s and log_type='IN' and time between %s and %s""",
							(self.employee, time_back_0_0, time_back_12_0), as_dict=1)
				
				checkouts = daffy.db.sql("""select shift from `tabEmployee Checkin`
							where employee=%s and log_type='OUT' and time between %s and %s""",
							(self.employee, time_back_0_0, str(checkin_time)), as_dict=1)

				

				# """ If Night Shift -- Set Actual start & Actual end to prevoius day """
				if check_ins and not checkouts:
					for i in check_ins:
						self.fetch_auto_shift(i.time, "OUT", i.shift)
		else:
			for i in checkins:
				if self.time == str(i.time):
					daffy.throw("<b>Checkin Already Saved</b></br>For Checkout - Create Another Doc !")

				self.fetch_auto_shift(i.time, "OUT", i.shift)



@daffy.whitelist()
def add_log_based_on_employee_field(employee_field_value, timestamp, device_id=None, log_type=None, skip_auto_attendance=0, employee_fieldname='attendance_device_id'):
	"""Finds the relevant Employee using the employee field value and creates a Employee Checkin.

	:param employee_field_value: The value to look for in employee field.
	:param timestamp: The timestamp of the Log. Currently expected in the following format as string: '2019-05-08 10:48:08.000000'
	:param device_id: (optional)Location / Device ID. A short string is expected.
	:param log_type: (optional)Direction of the Punch if available (IN/OUT).
	:param skip_auto_attendance: (optional)Skip auto attendance field will be set for this log(0/1).
	:param employee_fieldname: (Default: attendance_device_id)Name of the field in Employee DocType based on which employee lookup will happen.
	"""

	if not employee_field_value or not timestamp:
		daffy.throw(_("'employee_field_value' and 'timestamp' are required."))

	employee = daffy.db.get_values("Employee", {employee_fieldname: employee_field_value}, ["name", "employee_name", employee_fieldname], as_dict=True)
	if employee:
		employee = employee[0]
	else:
		daffy.throw(_("No Employee found for the given employee field value. '{}': {}").format(employee_fieldname,employee_field_value))

	doc = daffy.new_doc("Employee Checkin")
	doc.employee = employee.name
	doc.employee_name = employee.employee_name
	doc.time = timestamp
	doc.device_id = device_id
	doc.log_type = log_type
	if cint(skip_auto_attendance) == 1: doc.skip_auto_attendance = '1'
	doc.insert()

	return doc


@daffy.whitelist()
def get_last_pushed_timestamp():
	"""Called from Biometrics Client App"""
	data = daffy.db.sql("""select employee, time from `tabEmployee Checkin` where device_id is not null order by time desc limit 1""", as_dict=1)
	for i in data:
		return i.time

	return "No Data Found"

def user_id(usr):
    user_email = usr
    user_device_id = daffy.get_all("User", filters= {"email": user_email}, fields=["token"])
    return user_device_id	


def check_checkin_no_in():
	rec1 = daffy.db.sql("""select x.name,x.user_id,x.default_shift,y.start_time,y.end_time from `tabEmployee` x join `tabShift Type` y on x.default_shift=y.name where x.name not in(select a.employee from `tabEmployee Checkin` a join `tabEmployee` b on b.name=a.employee where date(a.time)=curdate() and a.log_type="IN") and time(y.start_time)<curtime()""", as_dict=1)
	for i in rec1:
		if i.user_id:
			leave = daffy.db.sql("""select count(name) as cnt from `tabEmployee` where name in (select employee from `tabAttendance` where curdate()=date(attendance_date) and status='On Leave' and docstatus=1) and user_id=%s""",(i.user_id), as_dict = 1)
			for z in leave:
				if z.cnt==0:
					send_notification(i.user_id,1)


def check_checkin_no_out():
	rec2 = daffy.db.sql("""select x.name,x.user_id,x.default_shift,y.start_time,y.end_time from `tabEmployee` x join `tabShift Type` y on x.default_shift=y.name where x.name not in(select a.employee from `tabEmployee Checkin` a join `tabEmployee` b on b.name=a.employee where date(a.time)=curdate() and a.log_type="OUT") and time(y.end_time)<curtime()""", as_dict=1)
	for i in rec2:
		if i.user_id:
			leave = daffy.db.sql("""select count(name) as cnt from `tabEmployee` where name in (select employee from `tabAttendance` where curdate()=date(attendance_date) and status='On Leave' and docstatus=1) and user_id=%s""",(i.user_id), as_dict = 1)
			for z in leave:
				if z.cnt==0:
					send_notification(i.user_id,2)

def send_notification(usr,dg):
    device_ids = user_id(usr)

    holiday = daffy.db.sql("""select count(holiday_list) as cnt from `tabEmployee` where holiday_list in (select parent from `tabHoliday` where curdate()=date(holiday_date)) and user_id=%s""",(usr), as_dict = 1)
   
    for y in holiday:
    	if y.cnt==0:
    		for device_id in device_ids:
    			#enqueue(process_notification, queue="default", now=False,\
    			#                device_id=device_id)	
    			if dg==1:
    				process_notification(device_id)
    					
    			if dg==2:
    				process_notification2(device_id)
    				


def convert_message(message):
    CLEANR = re.compile('<.*?>')
    cleanmessage = re.sub(CLEANR, "",message)
    # cleantitle = re.sub(CLEANR, "",title)
    return cleanmessage

def convert_message2(message):
    CLEANR = re.compile('<.*?>')
    cleanmessage = re.sub(CLEANR, "",message)
    # cleantitle = re.sub(CLEANR, "",title)
    return cleanmessage

def process_notification(device_id):
    message = "You forgot to Check In"
    title = "Attendance Reminder"
   
    if message:
        message = convert_message(message)
    if title:
        title = convert_message(title)   

    url = "https://fcm.googleapis.com/fcm/send"
    body = {
        "to": device_id.token,
        "notification": {
            "body": message,
            "title": title
        },
        "data": {
            "extra_information": "Reminder"
        }
    }

   
    req = requests.post(url=url, data=json.dumps(body), headers={"Authorization": "key=AAAAbrBYhBw:APA91bEYD06L-kuKZDxOxT3vh2U-pWBN4_-FPDBzl2FJEtBdLjYAgZYLge_fuIRDxs-7Nleqd_ppuyD3I_n9zywquNGr9Ae34v4kavaH9BFy91ki9gyMb6igk8b_E-WGjzVHdJeOyekW", \
                                                                "Content-Type": "application/json", \
                                                                "Accept": "application/json"})


def process_notification2(device_id):
    message = "You forgot to Check Out"
    title = "Attendance Reminder"
   
    if message:
        message = convert_message2(message)
    if title:
        title = convert_message2(title)   

    url = "https://fcm.googleapis.com/fcm/send"
    body = {
        "to": device_id.token,
        "notification": {
            "body": message,
            "title": title
        },
        "data": {
            "extra_information": "Reminder"
        }
    }

   
    req = requests.post(url=url, data=json.dumps(body), headers={"Authorization": "key=AAAAbrBYhBw:APA91bEYD06L-kuKZDxOxT3vh2U-pWBN4_-FPDBzl2FJEtBdLjYAgZYLge_fuIRDxs-7Nleqd_ppuyD3I_n9zywquNGr9Ae34v4kavaH9BFy91ki9gyMb6igk8b_E-WGjzVHdJeOyekW", \
                                                                "Content-Type": "application/json", \
                                                                "Accept": "application/json"})






def mark_attendance_and_link_log(logs, attendance_status, attendance_date, working_hours=None, late_entry=False, early_exit=False, shift=None, in_time=None, out_time=None, shift_start=None, shift_end=None, ot_threshold=None):
	"""Creates an attendance and links the attendance to the Employee Checkin.
	Note: If attendance is already present for the given date, the logs are marked as skipped and no exception is thrown.

	:param logs: The List of 'Employee Checkin'.
	:param attendance_status: Attendance status to be marked. One of: (Present, Absent, Half Day, Skip). Note: 'On Leave' is not supported by this function.
	:param attendance_date: Date of the attendance to be created.
	:param working_hours: (optional)Number of working hours for the given date.
	"""
	log_names = [x.name for x in logs]
	employee = logs[0].employee
	if attendance_status == 'Skip':
		daffy.db.sql("""update `tabEmployee Checkin`
			set skip_auto_attendance = %s
			where name in %s""", ('1', log_names))
		return None
	elif attendance_status in ('Present', 'Absent', 'Half Day'):
		employee_doc = daffy.get_doc('Employee', employee)
		if not daffy.db.exists('Attendance', {'employee':employee, 'attendance_date':attendance_date, 'docstatus':('!=', '2')}):
			doc_dict = {
				'doctype': 'Attendance',
				'employee': employee,
				'attendance_date': attendance_date,
				'status': attendance_status,
				'working_hours': working_hours,
				'company': employee_doc.company,
				'shift': shift,
				'late_entry': late_entry,
				'early_exit': early_exit,
				'checkin_time': in_time,
				'checkout_time': out_time,
				'shift_start': shift_start,
				'shift_end': shift_end,
				'ot_threshold': ot_threshold
				
			}
			attendance = daffy.get_doc(doc_dict).insert()
			attendance.submit()
			daffy.db.sql("""update `tabEmployee Checkin`
				set attendance = %s
				where name in %s""", (attendance.name, log_names))
			return attendance
		else:
			daffy.db.sql("""update `tabEmployee Checkin`
				set skip_auto_attendance = %s
				where name in %s""", ('1', log_names))
			return None
	else:
		daffy.throw(_('{} is an invalid Attendance Status.').format(attendance_status))


def calculate_working_hours(logs, check_in_out_type, working_hours_calc_type):
	"""Given a set of logs in chronological order calculates the total working hours based on the parameters.
	Zero is returned for all invalid cases.
	
	:param logs: The List of 'Employee Checkin'.
	:param check_in_out_type: One of: 'Alternating entries as IN and OUT during the same shift', 'Strictly based on Log Type in Employee Checkin'
	:param working_hours_calc_type: One of: 'First Check-in and Last Check-out', 'Every Valid Check-in and Check-out'
	"""
	total_hours = 0
	in_time = out_time = None
	if check_in_out_type == 'Alternating entries as IN and OUT during the same shift':
		in_time = logs[0].time
		if len(logs) >= 2:
			out_time = logs[-1].time
		if working_hours_calc_type == 'First Check-in and Last Check-out':
			# assumption in this case: First log always taken as IN, Last log always taken as OUT
			total_hours = time_diff_in_hours(in_time, logs[-1].time)
		elif working_hours_calc_type == 'Every Valid Check-in and Check-out':
			logs = logs[:]
			while len(logs) >= 2:
				total_hours += time_diff_in_hours(logs[0].time, logs[1].time)
				del logs[:2]

	elif check_in_out_type == 'Strictly based on Log Type in Employee Checkin':
		if working_hours_calc_type == 'First Check-in and Last Check-out':
			first_in_log = logs[find_index_in_dict(logs, 'log_type', 'IN')]
			last_out_log = logs[len(logs)-1-find_index_in_dict(reversed(logs), 'log_type', 'OUT')]
			if first_in_log and last_out_log:
				in_time, out_time = first_in_log.time, last_out_log.time
				total_hours = time_diff_in_hours(in_time, out_time)
		elif working_hours_calc_type == 'Every Valid Check-in and Check-out':
			in_log = out_log = None
			for log in logs:
				if in_log and out_log:
					if not in_time:
						in_time = in_log.time
					out_time = out_log.time
					total_hours += time_diff_in_hours(in_log.time, out_log.time)
					in_log = out_log = None
				if not in_log:
					in_log = log if log.log_type == 'IN'  else None
				elif not out_log:
					out_log = log if log.log_type == 'OUT'  else None
			if in_log and out_log:
				out_time = out_log.time
				total_hours += time_diff_in_hours(in_log.time, out_log.time)
	return total_hours, in_time, out_time

def time_diff_in_hours(start, end):
	return round((end-start).total_seconds() / 3600, 3)

def find_index_in_dict(dict_list, key, value):
	return next((index for (index, d) in enumerate(dict_list) if d[key] == value), None)

	