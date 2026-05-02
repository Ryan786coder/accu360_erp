# -*- coding: utf-8 -*-
# Copyright (c) 2017, Frappe Technologies Pvt. Ltd. and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import daffy
from daffy.model.document import Document
from daffy.desk.form import assign_to
from daffy import throw, _
from daffy.utils import add_days, add_months, add_years, getdate, nowdate, today

class AssetMaintenance(Document):

	def before_insert(self):
		if self.asset_name and daffy.db.get_value("Asset",  self.asset_name, "serial_no"):
			self.serial_no = daffy.db.get_value("Asset",  self.asset_name, "serial_no")
			
	def validate(self):
		for task in self.get('asset_maintenance_tasks'):
			if task.periodicity == "On Meter Reading" and not task.opening_meter:
				daffy.throw("Opening Meter is required for Row #{0}".format(task.idx))
			if task.periodicity == "On Meter Reading" and not task.difference_meter:
				daffy.throw("Difference Meter is required for Row #{0}".format(task.idx))
			if task.periodicity == "On Meter Reading" and not task.closing_meter:
				daffy.throw("Closing Meter is required for Row #{0}".format(task.idx))
			
			
			if task.periodicity == "On Meter Reading" and task.opening_meter and not task.current_meter:
				task.current_meter = task.opening_meter
					
			
			if not task.periodicity == "On Meter Reading":
				if task.end_date and (getdate(task.start_date) >= getdate(task.end_date)):
					throw(_("Start date should be less than end date for task {0}").format(task.maintenance_task))
				if getdate(task.next_due_date) < getdate(nowdate()):
					task.maintenance_status = "Overdue"
				if not task.assign_to and self.docstatus == 0:
					throw(_("Row #{}: Please asign task to a member.").format(task.idx))
		self.set_notification_status()
		self.set_contact_no()


	def set_contact_no(self):
		manager = daffy.db.get_value("Asset Maintenance Team", self.maintenance_team, "maintenance_manager")
		if manager:
			self.contact_number = daffy.db.get_value("User", manager, "mobile_no")



	def set_notification_status(self):
		for task in self.get('asset_maintenance_tasks'):
			if task.maintenance_status not in ["Cancelled", "Completed"]:
				task.is_ok_status = 1
			else:
				task.is_ok_status = 0

			# Set Notification start time to last_pushed_timestamp
			if task.notification_start_date and not task.notification_last_pushed:
				task.notification_last_pushed = task.notification_start_date

	def on_update(self):
		for task in self.get('asset_maintenance_tasks'):
			assign_tasks(self.name, task.assign_to, task.maintenance_task, task.next_due_date)
		self.sync_maintenance_tasks()
		self.set_notification_status()

	def sync_maintenance_tasks(self):
		tasks_names = []
		for task in self.get('asset_maintenance_tasks'):
			if not task.periodicity == "On Meter Reading":
				tasks_names.append(task.name)
				update_maintenance_log(asset_maintenance = self.name, item_code = self.item_code, item_name = self.item_name, task = task)


		# below code for cancelling all prevoius logs
		"""
		asset_maintenance_logs = daffy.get_all("Asset Maintenance Log", fields=["name"], filters = {"asset_maintenance": self.name,
			"task": ("not in", tasks_names)})
		if asset_maintenance_logs:
			for asset_maintenance_log in asset_maintenance_logs:
				maintenance_log = daffy.get_doc('Asset Maintenance Log', asset_maintenance_log.name)
				maintenance_log.db_set('maintenance_status', 'Cancelled')
		"""

	def create_meter_reading_log(self, docname=None, meter_reading=None):

		for task in self.get('asset_maintenance_tasks'):
			if task.maintenance_task == docname:
				doc = task
				if doc.current_meter >= doc.closing_meter:
					doc.db_set("maintenance_status", "Completed")

		ammr = daffy.new_doc("Asset Maintenance Meter Readings")
		ammr.maintenance_task = doc.maintenance_task
		ammr.maintenance_task_id = doc.name
		ammr.maintenance_type = doc.maintenance_type
		ammr.maintenance_status = doc.maintenance_status
		ammr.periodicity = doc.periodicity
		ammr.assigned_to = doc.assign_to
		ammr.opening_meter = doc.opening_meter
		ammr.last_meter_reading = meter_reading
		ammr.closing_meter = doc.closing_meter
		ammr.asset_maintenance = doc.parent

		ammr.insert()
		daffy.msgprint("Asset Maintenance Meter Reading created")

		if (meter_reading - doc.current_meter) >= doc.difference_meter and meter_reading <= doc.closing_meter:
			item_code, item_name = daffy.db.get_value('Asset Maintenance', doc.parent, ['item_code', 'item_name'])
			maintenance_status = daffy.db.get_value('Asset Maintenance Task', doc.name, "maintenance_status")
			if not maintenance_status == "Completed":
				update_maintenance_log(doc.parent, item_code, item_name, doc)
				

		# set current meter in child table
		doc.db_set("current_meter", meter_reading)
		

@daffy.whitelist()
def assign_tasks(asset_maintenance_name, assign_to_member, maintenance_task, next_due_date):
	team_member = daffy.db.get_value('User', assign_to_member, "email")
	args = {
		'doctype' : 'Asset Maintenance',
		'assign_to' : team_member,
		'name' : asset_maintenance_name,
		'description' : maintenance_task,
		'date' : next_due_date
	}
	if not daffy.db.sql("""select owner from `tabToDo`
		where reference_type=%(doctype)s and reference_name=%(name)s and status="Open"
		and owner=%(assign_to)s""", args):
		assign_to.add(args)

@daffy.whitelist()
def calculate_next_due_date(periodicity, start_date = None, end_date = None, last_completion_date = None, next_due_date = None):
	if not start_date and not last_completion_date:
		start_date = daffy.utils.now()

	if last_completion_date and ((start_date and last_completion_date > start_date) or not start_date):
		start_date = last_completion_date
	if periodicity == 'Daily':
		next_due_date = add_days(start_date, 1)
	if periodicity == 'Weekly':
		next_due_date = add_days(start_date, 7)
	if periodicity == 'Monthly':
		next_due_date = add_months(start_date, 1)
	if periodicity == 'Yearly':
		next_due_date = add_years(start_date, 1)
	if periodicity == '2 Yearly':
		next_due_date = add_years(start_date, 2)
	if periodicity == 'Quarterly':
		next_due_date = add_months(start_date, 3)
	if end_date and ((start_date and start_date >= end_date) or (last_completion_date and last_completion_date >= end_date) or next_due_date):
		next_due_date = ""
	return next_due_date

@daffy.whitelist()
def calculate_next_due_date_(periodicity, multiplied_by, start_date = None, end_date = None, last_completion_date = None, next_due_date = None):
	from daffy.utils import add_days, add_months, add_to_date

	if not start_date and not last_completion_date:
		start_date = daffy.utils.now()

	if last_completion_date and ((start_date and last_completion_date > start_date) or not start_date):
		start_date = last_completion_date

	if periodicity == 'Hours':
		next_due_date = add_to_date(start_date, hours=int(multiplied_by))
	if periodicity == 'Days':
		next_due_date = add_days(start_date, int(multiplied_by))
	if periodicity == 'Weeks':
		next_due_date = add_days(start_date, 7*int(multiplied_by))
	if periodicity == 'Months':
		next_due_date = add_months(start_date, int(multiplied_by))
	if periodicity == 'Years':
		next_due_date = add_months(start_date, 12*int(multiplied_by))
	if end_date and ((start_date and start_date >= end_date) or (last_completion_date and last_completion_date >= end_date) or next_due_date):
		next_due_date = ""

	return next_due_date


def update_maintenance_log(asset_maintenance, item_code, item_name, task):
	asset_maintenance_log = daffy.get_value("Asset Maintenance Log", {"asset_maintenance": asset_maintenance,
		"task": task.name, "maintenance_status": ('in',['Planned','Overdue'])})
	mobile_no = daffy.db.get_value("User", task.assign_to, "mobile_no")
	maintenance_team = daffy.db.get_value("Asset Maintenance", asset_maintenance, "maintenance_team")

	

	if not asset_maintenance_log:
		asset_maintenance_log = daffy.get_doc({
			"doctype": "Asset Maintenance Log",
			"asset_maintenance": asset_maintenance,
			"asset_name": asset_maintenance,
			"item_code": item_code,
			"item_name": item_name,
			"task": task.name,
			"has_certificate": task.certificate_required,
			"description": task.description,
			"assign_to_name": task.assign_to_name,
			"periodicity": str(task.periodicity),
			"maintenance_type": task.maintenance_type,
			"due_date": task.next_due_date if task.next_due_date else today(),
			"contact_no": mobile_no,
			"maintenance_team": maintenance_team
		})
		asset_maintenance_log.insert()
	else:
		
		
		maintenance_log = daffy.get_doc('Asset Maintenance Log', asset_maintenance_log)
		maintenance_log.assign_to_name = task.assign_to_name
		maintenance_log.has_certificate = task.certificate_required
		maintenance_log.description = task.description
		maintenance_log.periodicity = str(task.periodicity)
		maintenance_log.maintenance_type = task.maintenance_type
		maintenance_log.due_date = task.next_due_date
		maintenance_log.contact_no = mobile_no
		maintenance_log.maintenance_team = maintenance_team
		maintenance_log.save()

@daffy.whitelist()
@daffy.validate_and_sanitize_search_inputs
def get_team_members(doctype, txt, searchfield, start, page_len, filters):
	return daffy.db.get_values('Maintenance Team Member', { 'parent': filters.get("maintenance_team") }, "team_member")

@daffy.whitelist()
def get_maintenance_log(asset_name):
    return daffy.db.sql("""
        select maintenance_status, count(asset_name) as count, asset_name
        from `tabAsset Maintenance Log`
        where asset_name=%s group by maintenance_status""",
        (asset_name), as_dict=1)
