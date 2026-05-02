# Copyright (c) 2013, Frappe Technologies Pvt. Ltd. and Contributors
# License: GNU General Public License v3. See license.txt

from __future__ import unicode_literals
import daffy

def execute():
	daffy.reload_doctype("Appraisal")
	daffy.db.sql("update `tabAppraisal` set remarks = comments")