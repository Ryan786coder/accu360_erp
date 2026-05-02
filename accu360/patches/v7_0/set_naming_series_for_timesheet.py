# Copyright (c) 2015, Frappe Technologies Pvt. Ltd. and Contributors
# License: GNU General Public License v3. See license.txt

from __future__ import unicode_literals

import daffy
from daffy.custom.doctype.property_setter.property_setter import make_property_setter

def execute():
	daffy.reload_doc('projects', 'doctype', 'timesheet')
	daffy.reload_doc('projects', 'doctype', 'timesheet_detail')
	daffy.reload_doc('accounts', 'doctype', 'sales_invoice_timesheet')
	
	make_property_setter('Timesheet', "naming_series", "options", 'TS-', "Text")
	make_property_setter('Timesheet', "naming_series", "default", 'TS-', "Text")