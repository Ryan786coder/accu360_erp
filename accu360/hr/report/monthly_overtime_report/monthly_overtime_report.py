# Copyright (c) 2013, Nano Informatics Pvt. Ltd. and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import daffy
from daffy.utils import cstr, cint, getdate
from daffy import msgprint, _
from calendar import monthrange

def execute(filters=None):
	if not filters: filters = {}

	conditions, filters = get_conditions(filters)
	columns = get_columns(filters)

	att_map, ltt_map = get_attendance_list(conditions, filters)
	emp_map = get_employee_details()

	holiday_list = [emp_map[d]["holiday_list"] for d in emp_map if emp_map[d]["holiday_list"]]
	default_holiday_list = daffy.get_cached_value('Company',  filters.get("company"),  "default_holiday_list")
	holiday_list.append(default_holiday_list)
	holiday_list = list(set(holiday_list))
	holiday_map = get_holiday(holiday_list, filters["month"])

	data = []
	for emp in sorted(att_map):
		emp_det = emp_map.get(emp)
		if not emp_det:
			continue

		row = [emp, emp_det.employee_name, emp_det.branch, emp_det.department, emp_det.designation,
			emp_det.company]

		total_p = total_a = total_l = 0.0

		for day in range(filters["total_days_in_month"]):
			status = att_map.get(emp).get(day + 1, "None")
			leave = ltt_map.get(emp).get(day + 1, "None")

			if status == "None" and holiday_map:
				emp_holiday_list = emp_det.holiday_list if emp_det.holiday_list else default_holiday_list
				if emp_holiday_list in holiday_map and (day+1) in holiday_map[emp_holiday_list]:
					status = "H"
			
			if status == "None":
				row.append("-")

			elif status == "H":
				row.append(status)

			elif leave == "On Leave":
				row.append("L")

			elif leave == "Absent":
				row.append("A")

			else:
				ot_hours, ot_minutes, ot_seconds = get_time_in_hms(status)
				ot_hours = str(int(ot_hours))+str(":")+str(int(ot_minutes))+str(":")+str(int(ot_seconds))
				row.append(ot_hours)

			if status and status != "H" and status != "None":
				total_p += float(status)

		ot_hours, ot_minutes, ot_seconds = get_time_in_hms(total_p)
		ot_hours_total = str(int(ot_hours))+str(":")+str(int(ot_minutes))+str(":")+str(int(ot_seconds))
		row += [ot_hours_total]
		data.append(row)

	return columns, data

def get_columns(filters):
	columns = [
		_("Employee") + ":Link/Employee:120", _("Employee Name") + "::140", _("Branch")+ ":Link/Branch:120",
		_("Department") + ":Link/Department:120", _("Designation") + ":Link/Designation:120",
		 _("Company") + ":Link/Company:120"
	]

	for day in range(filters["total_days_in_month"]):
		columns.append(cstr(day+1) +"::90")

	columns += [_("Total Overtime") + ":Data:120"]
	return columns

def get_conditions(filters):
	if not (filters.get("month") and filters.get("year")):
		msgprint(_("Please select month and year"), raise_exception=1)

	filters["month"] = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov",
		"Dec"].index(filters.month) + 1

	filters["total_days_in_month"] = monthrange(cint(filters.year), filters.month)[1]

	conditions = " and month(attendance_date) = %(month)s and year(attendance_date) = %(year)s"

	if filters.get("company"): conditions += " and company = %(company)s"
	if filters.get("employee"): conditions += " and employee = %(employee)s"

	return conditions, filters

def get_attendance_list(conditions, filters):
	attendance_list = daffy.db.sql("""select employee, day(attendance_date) as day_of_month,
		status, ot_hours, actual_ot_hours, leave_type from tabAttendance where docstatus = 1 %s order by employee, attendance_date""" %
		conditions, filters, as_dict=1)

	att_map = {}
	ltt_map = {}
	for d in attendance_list:
		att_map.setdefault(d.employee, daffy._dict()).setdefault(d.day_of_month,  "")
		ltt_map.setdefault(d.employee, daffy._dict()).setdefault(d.day_of_month, "")
		att_map[d.employee][d.day_of_month] = float(d.actual_ot_hours)
		ltt_map[d.employee][d.day_of_month] = d.status

	return att_map, ltt_map

def get_time_in_hms(time):
	hours = int(time)
	minutes = (time*60) % 60
	seconds = (time*3600) % 60
	return hours, minutes, seconds


def get_employee_details():
	emp_map = daffy._dict()
	for d in daffy.db.sql("""select name, employee_name, designation, department, branch, company,
		holiday_list from tabEmployee""", as_dict=1):
		emp_map.setdefault(d.name, d)

	return emp_map

def get_holiday(holiday_list, month):
	holiday_map = daffy._dict()
	for d in holiday_list:
		if d:
			holiday_map.setdefault(d, daffy.db.sql_list('''select day(holiday_date) from `tabHoliday`
				where parent=%s and month(holiday_date)=%s''', (d, month)))

	return holiday_map

@daffy.whitelist()
def get_attendance_years():
	year_list = daffy.db.sql_list("""select distinct YEAR(attendance_date) from tabAttendance ORDER BY YEAR(attendance_date) DESC""")
	if not year_list:
		year_list = [getdate().year]

	return "\n".join(str(year) for year in year_list)
