# Copyright (c) 2013, Web Notes Technologies Pvt. Ltd. and Contributors
# License: GNU General Public License v3. See license.txt

from __future__ import unicode_literals
import daffy

def execute():
	daffy.reload_doctype('Company')
	enabled = daffy.db.get_single_value("Accounts Settings", "auto_accounting_for_stock") or 0
	for data in daffy.get_all('Company', fields = ["name"]):
		doc = daffy.get_doc('Company', data.name)
		doc.enable_perpetual_inventory = enabled
		doc.db_update()