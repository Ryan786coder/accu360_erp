# Copyright (c) 2015, Frappe Technologies Pvt. Ltd. and Contributors
# License: GNU General Public License v3. See license.txt

from __future__ import unicode_literals
import daffy

def execute():
	daffy.reload_doc('manufacturing', 'doctype', 'bom_operation')
	for d in daffy.db.sql("""select name from `tabBOM` where docstatus < 2""", as_dict=1):
		try:
			bom = daffy.get_doc('BOM', d.name)
			bom.flags.ignore_validate_update_after_submit = True
			bom.calculate_cost()
			bom.save()
			daffy.db.commit()
		except:
			daffy.db.rollback()
