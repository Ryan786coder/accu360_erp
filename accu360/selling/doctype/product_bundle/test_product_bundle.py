
# Copyright (c) 2015, Frappe Technologies Pvt. Ltd. and Contributors
# License: GNU General Public License v3. See license.txt
from __future__ import unicode_literals


import daffy
test_records = daffy.get_test_records('Product Bundle')

def make_product_bundle(parent, items, qty=None):
	if daffy.db.exists("Product Bundle", parent):
		return daffy.get_doc("Product Bundle", parent)

	product_bundle = daffy.get_doc({
		"doctype": "Product Bundle",
		"new_item_code": parent
	})

	for item in items:
		product_bundle.append("items", {"item_code": item, "qty": qty or 1})

	product_bundle.insert()

	return product_bundle
