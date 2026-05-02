# Copyright (c) 2013, Web Notes Technologies Pvt. Ltd. and Contributors
# License: GNU General Public License v3. See license.txt

from __future__ import unicode_literals
import daffy
from daffy.utils import cint
from accu360.stock import get_warehouse_account_map
from accu360.controllers.stock_controller import update_gl_entries_after

def execute():
	company_list = daffy.db.sql_list("""Select name from tabCompany where enable_perpetual_inventory = 1""")
	daffy.reload_doc('accounts', 'doctype', 'sales_invoice')

	daffy.reload_doctype("Purchase Invoice")
	wh_account = get_warehouse_account_map()

	for pi in daffy.get_all("Purchase Invoice", fields=["name", "company"], filters={"docstatus": 1, "update_stock": 1}):
		if pi.company in company_list:
			pi_doc = daffy.get_doc("Purchase Invoice", pi.name)
			items, warehouses = pi_doc.get_items_and_warehouses()
			update_gl_entries_after(pi_doc.posting_date, pi_doc.posting_time,
				warehouses, items, wh_account, company = pi.company)

			daffy.db.commit()