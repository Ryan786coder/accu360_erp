# Copyright (c) 2015, Frappe Technologies Pvt. Ltd. and Contributors
# License: GNU General Public License v3. See license.txt

from __future__ import unicode_literals
import daffy

def execute():
	daffy.reload_doc("support", "doctype", "schedules")
	daffy.reload_doc("support", "doctype", "maintenance_schedule_item")
	
	daffy.db.sql("""update `tabMaintenance Schedule Detail` set sales_person=incharge_name""")
	daffy.db.sql("""update `tabMaintenance Schedule Item` set sales_person=incharge_name""")