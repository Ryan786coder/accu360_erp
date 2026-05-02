# Copyright (c) 2019, Web Notes Technologies Pvt. Ltd. and Contributors
# License: GNU General Public License v3. See license.txt

from __future__ import unicode_literals
import daffy

def execute():
	from accu360.stock.stock_balance import update_bin_qty, get_indented_qty

	count=0
	for item_code, warehouse in daffy.db.sql("""select distinct item_code, warehouse
		from `tabMaterial Request Item` where docstatus = 1 and stock_uom<>uom"""):
			try:
				count += 1
				update_bin_qty(item_code, warehouse, {
					"indented_qty": get_indented_qty(item_code, warehouse),
				})
				if count % 200 == 0:
					daffy.db.commit()
			except:
				daffy.db.rollback()
