# Copyright (c) 2017, Frappe and Contributors
# License: GNU General Public License v3. See license.txt

from __future__ import unicode_literals
import daffy

def execute():
	daffy.reload_doctype('Material Request')
	daffy.reload_doctype('Material Request Item')

	daffy.db.sql(""" update `tabMaterial Request Item`
		set stock_uom = uom, stock_qty = qty, conversion_factor = 1.0""")