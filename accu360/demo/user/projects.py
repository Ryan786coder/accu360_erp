# Copyright (c) 2015, Frappe Technologies Pvt. Ltd. and Contributors
# License: GNU General Public License v3. See license.txt

from __future__ import unicode_literals

import daffy, accu360
from daffy.utils import flt
from daffy.utils.make_random import get_random
from accu360.projects.doctype.timesheet.test_timesheet import make_timesheet
from accu360.demo.user.hr import make_sales_invoice_for_timesheet

def run_projects(current_date):
	daffy.set_user(daffy.db.get_global('demo_projects_user'))
	if daffy.db.get_global('demo_projects_user'):
		make_project(current_date)
		make_timesheet_for_projects(current_date)
		close_tasks(current_date)

def make_timesheet_for_projects(current_date	):
	for data in daffy.get_all("Task", ["name", "project"], {"status": "Open", "exp_end_date": ("<", current_date)}):
		employee = get_random("Employee")
		ts = make_timesheet(employee, simulate = True, billable = 1, company = accu360.get_default_company(),
			activity_type=get_random("Activity Type"), project=data.project, task =data.name)

		if flt(ts.total_billable_amount) > 0.0:
			make_sales_invoice_for_timesheet(ts.name)
			daffy.db.commit()

def close_tasks(current_date):
	for task in daffy.get_all("Task", ["name"], {"status": "Open", "exp_end_date": ("<", current_date)}):
		task = daffy.get_doc("Task", task.name)
		task.status = "Completed"
		task.save()

def make_project(current_date):
	if not daffy.db.exists('Project',
		"New Product Development " + current_date.strftime("%Y-%m-%d")):
		project = daffy.get_doc({
			"doctype": "Project",
			"project_name": "New Product Development " + current_date.strftime("%Y-%m-%d"),
		})
		project.insert()
