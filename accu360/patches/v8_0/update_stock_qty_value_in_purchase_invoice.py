# Copyright (c) 2017, Frappe and Contributors
# License: GNU General Public License v3. See license.txt

from __future__ import unicode_literals
import daffy

def execute():
	daffy.reload_doc('accounts', 'doctype', 'purchase_invoice_item')
	daffy.db.sql("update `tabPurchase Invoice Item` set stock_qty = qty, stock_uom = uom")