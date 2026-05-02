# Copyright (c) 2015, Frappe Technologies Pvt. Ltd. and Contributors
# License: GNU General Public License v3. See license.txt

from __future__ import unicode_literals
import daffy

def execute():
	daffy.reload_doc("manufacturing", "doctype", "bom")
	company = daffy.db.get_value("Global Defaults", None, "default_company")
	daffy.db.sql("""update  `tabBOM` set company = %s""",company)
