# Copyright (c) 2017, Frappe and Contributors
# License: GNU General Public License v3. See license.txt

from __future__ import unicode_literals

import daffy


def execute():
	daffy.reload_doc("stock", "doctype", "item_barcode")
	if daffy.get_all("Item Barcode", limit=1): return
	if "barcode" not in daffy.db.get_table_columns("Item"): return

	items_barcode = daffy.db.sql("select name, barcode from tabItem where barcode is not null", as_dict=True)
	daffy.reload_doc("stock", "doctype", "item")



	for item in items_barcode:
		barcode = item.barcode.strip()

		if barcode and '<' not in barcode:
			try:
				daffy.get_doc({
					'idx': 0,
					'doctype': 'Item Barcode',
					'barcode': barcode,
					'parenttype': 'Item',
					'parent': item.name,
					'parentfield': 'barcodes'
				}).insert()
			except (daffy.DuplicateEntryError, daffy.UniqueValidationError):
				continue
