# Copyright (c) 2013, Frappe Technologies Pvt. Ltd. and Contributors
# License: GNU General Public License v3. See license.txt

from __future__ import unicode_literals
import daffy

def execute():
	daffy.reload_doctype("Time Log")
	for d in daffy.get_all("Time Log"):
		time_log = daffy.get_doc("Time Log", d.name)
		time_log.set_title()
		daffy.db.set_value("Time Log", time_log.name, "title", time_log.title)
