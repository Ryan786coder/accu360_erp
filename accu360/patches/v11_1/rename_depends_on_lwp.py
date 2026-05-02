# Copyright (c) 2015, Frappe Technologies Pvt. Ltd. and Contributors
# License: GNU General Public License v3. See license.txt

from __future__ import unicode_literals
import daffy
from daffy import scrub
from daffy.model.utils.rename_field import rename_field

def execute():
	for doctype in ("Salary Component", "Salary Detail"):
		if "depends_on_lwp" in daffy.db.get_table_columns(doctype):
			daffy.reload_doc("hr", "doctype", scrub(doctype))
			rename_field(doctype, "depends_on_lwp", "depends_on_payment_days")