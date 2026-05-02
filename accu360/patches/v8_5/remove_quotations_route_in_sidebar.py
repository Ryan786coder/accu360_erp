# Copyright (c) 2017, Frappe and Contributors
# License: GNU General Public License v3. See license.txt

from __future__ import unicode_literals
import daffy

def execute():
	daffy.reload_doctype("Portal Settings")

	daffy.db.sql("""
		delete from
			`tabPortal Menu Item`
		where
			(route = '/quotations' and title = 'Supplier Quotation')
		or (route = '/quotation' and title = 'Quotations')
	""")