# Copyright (c) 2017, Frappe and Contributors
# License: GNU General Public License v3. See license.txt

from __future__ import unicode_literals
import daffy

def execute():
	# copy supplier_address to address_display, and set supplier_address to blank

	stock_entries = daffy.db.sql(""" select name, purchase_order, supplier_address from `tabStock Entry`
		where ifnull(supplier_address, '') <> ''""", as_dict=True)

	daffy.reload_doc('stock', 'doctype', 'stock_entry')

	for stock_entry in stock_entries:
		# move supplier address to address_display, and fetch the supplier address from purchase order

		se = daffy.get_doc("Stock Entry", stock_entry.get("name"))
		se.address_display = stock_entry.get("supplier_address")
		se.supplier_address = daffy.db.get_value("Purchase Order", stock_entry.get("purchase_order"),"supplier_address") or None

		se.db_update()
