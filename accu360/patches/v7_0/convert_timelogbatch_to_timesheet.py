from __future__ import unicode_literals
import daffy
from daffy.utils import cint

def execute():
	if not daffy.db.exists("DocType", "Time Log Batch"):
		return

	from accu360.manufacturing.doctype.work_order.work_order import add_timesheet_detail

	for tlb in daffy.get_all('Time Log Batch', fields=["*"], 
		filters = [["docstatus", "<", "2"]]):
		time_sheet = daffy.new_doc('Timesheet')
		time_sheet.employee= ""
		time_sheet.company = daffy.db.get_single_value('Global Defaults', 'default_company')
		time_sheet.sales_invoice = tlb.sales_invoice

		for data in daffy.get_all('Time Log Batch Detail', fields=["*"],
			filters = {'parent': tlb.name}):
			args = get_timesheet_data(data)
			add_timesheet_detail(time_sheet, args)

		time_sheet.docstatus = tlb.docstatus
		time_sheet.flags.ignore_links = True
		time_sheet.save(ignore_permissions=True)

def get_timesheet_data(data):
	from accu360.patches.v7_0.convert_timelog_to_timesheet import get_timelog_data

	time_log = daffy.get_all('Time Log', fields=["*"], filters = {'name': data.time_log})
	if time_log:
		return get_timelog_data(time_log[0])