# Copyright (c) 2015, Frappe Technologies Pvt. Ltd. and Contributors
# License: GNU General Public License v3. See license.txt

from __future__ import unicode_literals
import daffy

def execute():
	if daffy.db.exists("DocType", "Scheduling Tool"):
		daffy.delete_doc("DocType", "Scheduling Tool", ignore_permissions=True)
