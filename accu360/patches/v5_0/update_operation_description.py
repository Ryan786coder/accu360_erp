# Copyright (c) 2015, Frappe Technologies Pvt. Ltd. and Contributors
# License: GNU General Public License v3. See license.txt

from __future__ import unicode_literals
import daffy
import daffy.permissions

def execute():
	if "opn_description" in daffy.db.get_table_columns("BOM Operation"):
		daffy.db.sql("""update `tabBOM Operation` set description = opn_description
			where ifnull(description, '') = ''""")