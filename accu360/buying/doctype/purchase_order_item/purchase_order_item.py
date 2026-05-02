# Copyright (c) 2015, Frappe Technologies Pvt. Ltd. and Contributors
# License: GNU General Public License v3. See license.txt

from __future__ import unicode_literals
import daffy

from daffy.model.document import Document

from accu360.controllers.print_settings import print_settings_for_item_table

class PurchaseOrderItem(Document):
	def __setup__(self):
		print_settings_for_item_table(self)

def on_doctype_update():
	daffy.db.add_index("Purchase Order Item", ["item_code", "warehouse"])