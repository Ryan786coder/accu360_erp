# Copyright (c) 2015, Frappe Technologies Pvt. Ltd. and Contributors
# License: GNU General Public License v3. See license.txt

from __future__ import unicode_literals
import daffy
from daffy.model.rename_doc import rename_doc

def execute():
	if daffy.db.table_exists("Asset Adjustment") and not daffy.db.table_exists("Asset Value Adjustment"):
		rename_doc('DocType', 'Asset Adjustment', 'Asset Value Adjustment', force=True)
		daffy.reload_doc('assets', 'doctype', 'asset_value_adjustment')