# Copyright (c) 2017, Frappe and Contributors
# License: GNU General Public License v3. See license.txt

from __future__ import unicode_literals
import daffy

def execute():
	daffy.reload_doc('manufacturing', 'doctype', 'bom_item')
	daffy.reload_doc('manufacturing', 'doctype', 'bom_explosion_item')
	daffy.reload_doc('manufacturing', 'doctype', 'bom_scrap_item')
	daffy.db.sql("update `tabBOM Item` set stock_qty = qty, uom = stock_uom, conversion_factor = 1")
	daffy.db.sql("update `tabBOM Explosion Item` set stock_qty = qty")
	if "qty" in daffy.db.get_table_columns("BOM Scrap Item"):
		daffy.db.sql("update `tabBOM Scrap Item` set stock_qty = qty")