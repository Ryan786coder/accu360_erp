
# Copyright (c) 2015, Frappe Technologies Pvt. Ltd. and Contributors
# License: GNU General Public License v3. See license.txt

from __future__ import unicode_literals
import daffy
import json
from daffy.utils import cint, getdate, formatdate, today
from daffy import throw, _
from daffy.model.document import Document
from six import iteritems
from  datetime import date,datetime


class OverlapError(daffy.ValidationError): pass

class HolidayList(Document):
	def validate(self):
		self.validate_days()
		self.total_holidays = len(self.holidays)

	def get_employees(self, args):
		conditions, values = [], []
		for field, value in iteritems(args):
			if value:
				conditions.append("{0}=%s".format(field))
				values.append(value)

		condition_str = " and " + " and ".join(conditions) if len(conditions) else ""

		employees = daffy._dict(daffy.db.sql("select name, date_of_joining from tabEmployee where status='Active' {condition}" #nosec
			.format(condition=condition_str), tuple(values)))

		return employees

	def assign_holiday_list(self, grade=None, department=None, designation=None, employee=None):
		employee_records = self.get_employees({
			"grade": grade,
			"department": department,
			"designation": designation,
			"name": employee
		})
		if employee_records:
			for employee in employee_records.keys():
				doc = daffy.get_doc("Employee", employee)
				doc.holiday_list = self.name
				doc.save()
			return len(employee_records)
		else:

			daffy.msgprint(_("No Employee Found"))

	def get_weekly_off_dates(self):
		self.validate_values()
		date_list = self.get_weekly_off_date_list(self.from_date, self.to_date)
		last_idx = max([cint(d.idx) for d in self.get("holidays")] or [0,])
		for i, d in enumerate(date_list):
			ch = self.append('holidays', {})
			ch.description = self.weekly_off
			ch.holiday_date = d
			ch.idx = last_idx + i + 1


	def validate_values(self):
		if not self.weekly_off:
			throw(_("Please select weekly off day"))


	def validate_days(self):
		if getdate(self.from_date) > getdate(self.to_date):
			throw(_("To Date cannot be before From Date"))

		for day in self.get("holidays"):
			if not (getdate(self.from_date) <= getdate(day.holiday_date) <= getdate(self.to_date)):
				daffy.throw(_("The holiday on {0} is not between From Date and To Date").format(formatdate(day.holiday_date)))

	def get_weekly_off_date_list(self, start_date, end_date):
		start_date, end_date = getdate(start_date), getdate(end_date)

		from dateutil import relativedelta
		from datetime import timedelta
		import calendar

		date_list = []
		existing_date_list = []
		weekday = getattr(calendar, (self.weekly_off).upper())
		reference_date = start_date + relativedelta.relativedelta(weekday=weekday)

		existing_date_list = [getdate(holiday.holiday_date) for holiday in self.get("holidays")]

		while reference_date <= end_date:
			if reference_date not in existing_date_list:
				date_list.append(reference_date)
			reference_date += timedelta(days=7)

		return date_list

	def clear_table(self):
		self.set('holidays', [])

@daffy.whitelist()
def get_events(start, end, filters=None):
	"""Returns events for Gantt / Calendar view rendering.

	:param start: Start date-time.
	:param end: End date-time.
	:param filters: Filters (JSON).
	"""
	if filters:
		filters = json.loads(filters)
	else:
		filters = []

	if start:
		filters.append(['Holiday', 'holiday_date', '>', getdate(start)])
	if end:
		filters.append(['Holiday', 'holiday_date', '<', getdate(end)])

	return daffy.get_list('Holiday List',
		fields=['name', '`tabHoliday`.holiday_date', '`tabHoliday`.description', '`tabHoliday List`.color'],
		filters = filters,
		update={"allDay": 1})


@daffy.whitelist()
def get_saturdays(starting_date):
		
		jp = datetime.strptime(starting_date, '%Y-%m-%d')
		year=jp.year   # change this to use year as input
		month=jp.month # change this to use month as input

		dt=date(year,month,1)    # first day of month
		first_w=dt.isoweekday()  # weekday of 1st day of the month
		if(first_w==7): # if it is Sunday return 0 
			first_w=0
		saturday2=14-first_w
		dt1=date(year,month,saturday2)

		saturday4=28-first_w
		dt2=date(year,month,saturday4)

		ss = dt1.year,dt1.month,dt1.day
		ff = dt2.year,dt2.month,dt2.day
		ss1 = convert(ss)
		ff1 = convert(ff)
		return ss1,ff1
		
def convert(list):
     
    # Converting integer list to string list
    s = [str(i) for i in list]
     
    # Join list items using join()
    res = str("-".join(s))
     
    return(res)

def is_holiday(holiday_list, date=today()):
	"""Returns true if the given date is a holiday in the given holiday list
	"""
	if holiday_list:
		return bool(daffy.get_all('Holiday List',
			dict(name=holiday_list, holiday_date=date)))
	else:
		return False

