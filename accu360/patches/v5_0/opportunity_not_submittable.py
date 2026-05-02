# Copyright (c) 2015, Frappe Technologies Pvt. Ltd. and Contributors
# License: GNU General Public License v3. See license.txt

from __future__ import unicode_literals
import daffy

def execute():
	daffy.reload_doctype("Opportunity")
	daffy.db.sql("update tabDocPerm set submit=0, cancel=0, amend=0 where parent='Opportunity'")
	daffy.db.sql("update tabOpportunity set docstatus=0 where docstatus=1")
