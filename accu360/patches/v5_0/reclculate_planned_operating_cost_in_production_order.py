# Copyright (c) 2015, Frappe Technologies Pvt. Ltd. and Contributors
# License: GNU General Public License v3. See license.txt

from __future__ import unicode_literals
import daffy

def execute():					
	for wo in daffy.db.sql("""select name from `tabWork Order` where docstatus < 2""", as_dict=1):
		work_order = daffy.get_doc("Work Order", wo.name)
		if work_order.operations:
			work_order.flags.ignore_validate_update_after_submit = True
			work_order.calculate_time()
			work_order.save()