# Copyright (c) 2017, Frappe and Contributors
# License: GNU General Public License v3. See license.txt

from __future__ import unicode_literals
import daffy
from daffy.model.rename_doc import rename_doc

doctypes = {
    'Price Discount Slab': 'Promotional Scheme Price Discount',
    'Product Discount Slab': 'Promotional Scheme Product Discount',
    'Apply Rule On Item Code': 'Pricing Rule Item Code',
    'Apply Rule On Item Group': 'Pricing Rule Item Group',
    'Apply Rule On Brand': 'Pricing Rule Brand'
}

def execute():
    for old_doc, new_doc in doctypes.items():
        if not daffy.db.table_exists(new_doc) and daffy.db.table_exists(old_doc):
            rename_doc('DocType', old_doc, new_doc)
            daffy.reload_doc("accounts", "doctype", daffy.scrub(new_doc))
            daffy.delete_doc("DocType", old_doc)
