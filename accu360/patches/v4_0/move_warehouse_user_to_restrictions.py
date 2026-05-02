# Copyright (c) 2015, Frappe Technologies Pvt. Ltd. and Contributors
# License: GNU General Public License v3. See license.txt

from __future__ import unicode_literals
import daffy
import daffy.permissions

def execute():
	for warehouse, user in daffy.db.sql("""select parent, user from `tabWarehouse User`"""):
		daffy.permissions.add_user_permission("Warehouse", warehouse, user)

	daffy.delete_doc_if_exists("DocType", "Warehouse User")
	daffy.reload_doc("stock", "doctype", "warehouse")
