# Copyright (c) 2015, Frappe Technologies Pvt. Ltd. and Contributors
# License: GNU General Public License v3. See license.txt

from __future__ import unicode_literals
import daffy

def execute():
	reference_date = guess_reference_date()
	for name in daffy.db.sql_list("""select name from `tabJournal Entry`
			where date(creation)>=%s""", reference_date):
		jv = daffy.get_doc("Journal Entry", name)
		try:
			jv.create_remarks()
		except daffy.MandatoryError:
			pass
		else:
			daffy.db.set_value("Journal Entry", jv.name, "remark", jv.remark)

def guess_reference_date():
	return (daffy.db.get_value("Patch Log", {"patch": "accu360.patches.v4_0.validate_v3_patch"}, "creation")
		or "2014-05-06")
