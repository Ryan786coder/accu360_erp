# Copyright (c) 2017, Frappe and Contributors
# License: GNU General Public License v3. See license.txt

from __future__ import unicode_literals
import daffy

def execute():
	daffy.reload_doc('stock', 'doctype', 'item_variant_settings')
	daffy.reload_doc('stock', 'doctype', 'variant_field')

	doc = daffy.get_doc('Item Variant Settings')
	doc.set_default_fields()
	doc.save()